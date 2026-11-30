"""External benchmarks: the CSV is well formed; ours use local calendar years."""

from pathlib import Path

import pandas as pd
import pytest

import describe_tools as dt
import fetch_tools as ft

CSV = Path(__file__).resolve().parent.parent / "data" / "external" / "benchmarks.csv"
MEASURES = {"mean_price", "negative_hours", "negative_or_zero_hours"}


def test_benchmark_file_is_complete():
    b = pd.read_csv(CSV)
    assert list(b.columns) == ["zone", "year", "measure", "published", "published_unit",
                               "comparable", "conversion", "source", "url", "accessed"]
    assert set(b["zone"]) <= set(ft.ZONES)
    assert set(b["measure"]) <= MEASURES
    assert b["url"].str.startswith("https://").all()
    assert b[["published", "comparable", "conversion", "source"]].notna().all().all()
    assert not b.duplicated(["zone", "year", "measure"]).any()


def year_of_hours(zone, year, price=10.0):
    """Every hour of one local calendar year of `zone`, all at `price`."""
    tz = dt.LOCAL_TZ[zone]
    idx = pd.date_range(pd.Timestamp(f"{year}-01-01", tz=tz),
                        pd.Timestamp(f"{year + 1}-01-01", tz=tz),
                        freq="h", inclusive="left").tz_convert("UTC")
    return pd.DataFrame({"zone": zone, "time_utc": idx, "price_eur_mwh": price,
                         "minutes": 60})


def test_calendar_year_is_local_and_complete_years_are_flagged():
    de = year_of_hours("DE", 2024)
    # an extra hour just before the year: Berlin 2023-12-31 23:00
    before = de.iloc[[0]].assign(time_utc=de["time_utc"].iloc[0] - pd.Timedelta(hours=1),
                                 price_eur_mwh=-5.0)
    every = pd.concat([before, de], ignore_index=True)
    every["zone"] = pd.Categorical(every["zone"])
    stats = dt.calendar_year_stats(every).set_index("year")
    assert stats.loc[2024, "hours"] == 8784 and stats.loc[2024, "complete"]
    assert stats.loc[2024, "mean_price"] == pytest.approx(10.0)  # the -5 is in 2023
    assert not stats.loc[2023, "complete"]


def test_ours_is_empty_when_the_year_is_incomplete():
    every = pd.concat([year_of_hours("DE", 2024)], ignore_index=True)
    every["zone"] = pd.Categorical(every["zone"])
    bench = pd.DataFrame([
        {"zone": "DE", "year": 2024, "measure": "mean_price", "comparable": 10.0},
        {"zone": "DE", "year": 2023, "measure": "mean_price", "comparable": 95.18},
    ])
    out = dt.compare_benchmarks(bench, dt.calendar_year_stats(every))
    assert out.loc[0, "difference"] == pytest.approx(0.0)
    assert pd.isna(out.loc[1, "ours"])


def test_zero_prices_count_as_negative_or_zero_but_not_negative():
    every = year_of_hours("FI", 2024, price=0.0)
    every["zone"] = pd.Categorical(every["zone"])
    s = dt.calendar_year_stats(every).iloc[0]
    assert s["negative_hours"] == 0 and s["negative_or_zero_hours"] == 8784
