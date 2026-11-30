"""Tools for step 04 (tariff): from the spot price to what a household pays
when it buys and gets when it sells. Prices in EUR/MWh throughout.

    buy  = (spot + buy margin + distribution fee + electricity tax) x (1 + VAT)
    sell =  spot - sell margin - feed-in fee

Legal rates (VAT, electricity tax) change over time; they come from
data/external/tariff_law.csv. Distribution fees come from
data/external/distribution_tariffs.csv. Both list their sources.
The tariff choice:
    household         the formula above
    household_no_tax  as household, without electricity tax on buying
                      (as for registered grid storage)
    wholesale         buy = sell = spot (no fees, no taxes)
"""

import numpy as np
import pandas as pd

from common import ROOT

LAW = ROOT / "data" / "external" / "tariff_law.csv"
DISTRIBUTION = ROOT / "data" / "external" / "distribution_tariffs.csv"
HELSINKI = "Europe/Helsinki"
C_PER_KWH = 10.0  # 1 c/kWh = 10 EUR/MWh


def load_law(path=LAW):
    law = pd.read_csv(path, parse_dates=["valid_from", "valid_to"])
    return law


def rate_on(law, item, dates):
    """The rate of `item` on each date (Helsinki dates); error if a date is
    not covered by the table."""
    rows = law[law["item"] == item]
    dates = pd.to_datetime(pd.Series(dates))
    out = pd.Series(np.nan, index=dates.index)
    for _, r in rows.iterrows():
        inside = (dates >= r["valid_from"]) & (dates <= r["valid_to"])
        out[inside] = r["value"]
    if out.isna().any():
        first = dates[out.isna()].min().date()
        raise ValueError(f"No {item} rate in {LAW.name} for {first} (the table "
                         f"starts {rows['valid_from'].min().date()}).")
    return out.to_numpy()


def load_distribution(name, path=DISTRIBUTION):
    table = pd.read_csv(path)
    if name not in set(table["name"]):
        raise ValueError(f"Unknown distribution tariff '{name}' in {path.name}")
    return table.set_index("name").loc[name]


def distribution_fee(tariff_row, local_hours):
    """Distribution energy fee in c/kWh excl. VAT for each local hour."""
    hours = np.asarray(local_hours)
    night = (hours >= tariff_row["night_from"]) | (hours < tariff_row["night_to"])
    return np.where(night, tariff_row["night_fee"], tariff_row["day_fee"])


def household_prices(df, settings, law=None):
    """Add buy and sell prices (EUR/MWh) and their parts to a price table.

    df needs time_utc and price_eur_mwh (the spot price).
    """
    out = df.copy()
    spot = out["price_eur_mwh"].to_numpy()
    tariff = settings["tariff"]
    if tariff == "wholesale":
        zero = np.zeros(len(out))
        parts = {"vat": zero, "tax": zero, "distribution": zero,
                 "buy_margin": zero, "sell_margin": zero, "feed_in": zero}
    else:
        law = load_law() if law is None else law
        local = pd.DatetimeIndex(out["time_utc"]).tz_convert(HELSINKI)
        dates = local.tz_localize(None).normalize()
        dist = load_distribution(settings["distribution_tariff"])
        tax = rate_on(law, "electricity_tax", dates) * C_PER_KWH
        if tariff == "household_no_tax":
            tax = np.zeros(len(out))
        parts = {
            "vat": rate_on(law, "vat", dates),
            "tax": tax,
            "distribution": distribution_fee(dist, local.hour) * C_PER_KWH,
            "buy_margin": np.full(len(out), float(settings["buy_margin"]) * C_PER_KWH),
            "sell_margin": np.full(len(out), float(settings["sell_margin"]) * C_PER_KWH),
            "feed_in": np.full(len(out), float(dist["feed_in_fee"]) * C_PER_KWH),
        }
    out["buy_eur_mwh"] = ((spot + parts["buy_margin"] + parts["distribution"]
                           + parts["tax"]) * (1 + parts["vat"]))
    out["sell_eur_mwh"] = spot - parts["sell_margin"] - parts["feed_in"]
    for name, values in parts.items():
        out[name] = values
    return out


def trade_possible(buy, sell, roundtrip):
    """Can any charge-then-discharge earn money in this day? Only if the best
    selling price, after losses, beats the cheapest buying price."""
    return float(np.max(sell)) * roundtrip > float(np.min(buy))
