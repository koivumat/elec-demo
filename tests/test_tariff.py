"""Step 04 (tariff): buy and sell prices from spot, by hand. Offline."""

import pandas as pd
import pytest

import tariff_tools as tt

SETTINGS = {"tariff": "household", "distribution_tariff": "caruna_general",
            "buy_margin": "0.39", "sell_margin": "0.30"}


def one_interval(when, spot):
    t = pd.Timestamp(when, tz="Europe/Helsinki").tz_convert("UTC")
    return pd.DataFrame({"time_utc": [t], "price_eur_mwh": [spot], "minutes": [60]})


def test_household_prices_by_hand():
    out = tt.household_prices(one_interval("2025-06-01 12:00", 50.0), SETTINGS).iloc[0]
    # (50 + 3.9 margin + 41.9 Caruna + 22.53 tax) x 1.255 ; sell 50 - 3
    assert out["buy_eur_mwh"] == pytest.approx((50 + 3.9 + 41.9 + 22.53) * 1.255)
    assert out["sell_eur_mwh"] == pytest.approx(47.0)


def test_vat_was_10_percent_in_early_2023():
    out = tt.household_prices(one_interval("2023-02-01 12:00", 0.0), SETTINGS).iloc[0]
    assert out["vat"] == pytest.approx(0.10)


def test_tax_rises_on_1_april_2026():
    before = tt.household_prices(one_interval("2026-03-31 23:00", 0.0), SETTINGS).iloc[0]
    after = tt.household_prices(one_interval("2026-04-01 00:00", 0.0), SETTINGS).iloc[0]
    assert (before["tax"], after["tax"]) == (pytest.approx(22.53), pytest.approx(23.25))


def test_night_tariff_is_cheaper_at_night_only():
    s = {**SETTINGS, "distribution_tariff": "caruna_night"}
    night = tt.household_prices(one_interval("2025-06-01 23:00", 0.0), s).iloc[0]
    day = tt.household_prices(one_interval("2025-06-01 12:00", 0.0), s).iloc[0]
    assert night["distribution"] == pytest.approx(24.9)
    assert day["distribution"] == pytest.approx(40.7)


def test_no_tax_and_wholesale():
    no_tax = tt.household_prices(one_interval("2025-06-01 12:00", 50.0),
                                 {**SETTINGS, "tariff": "household_no_tax"}).iloc[0]
    assert no_tax["tax"] == 0
    whole = tt.household_prices(one_interval("2025-06-01 12:00", 50.0),
                                {**SETTINGS, "tariff": "wholesale"}).iloc[0]
    assert whole["buy_eur_mwh"] == whole["sell_eur_mwh"] == 50.0


def test_a_date_outside_the_law_table_is_an_error():
    with pytest.raises(ValueError, match="No .* rate in tariff_law.csv"):
        tt.household_prices(one_interval("2015-06-01 12:00", 50.0), SETTINGS)


def test_law_and_tariff_files_cover_their_items():
    law = tt.load_law()
    assert set(law["item"]) == {"vat", "electricity_tax"}
    assert law["url"].str.startswith("https://").all()
    for name in ["caruna_general", "caruna_night", "oulu_general", "pks_general"]:
        assert tt.load_distribution(name)["day_fee"] > 0
