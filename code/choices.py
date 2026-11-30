"""Registry of analysis choices (the "garden of forking paths").

Every judgement call in the analysis lives here, never hard-coded in a step.
Each choice has a default, the alternatives we considered, a one-line reason
for the default, and the first step that reads it.

To run with another value:      python run_all.py --set price_resolution=hourly
To compare several values:      python run_all.py --sweep price_resolution=native,hourly
Non-default runs write to variants/<name>/ so the default results stay intact.

When you add a choice here, also add a line to notes/decisions.md.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Choice:
    name: str
    default: str
    alternatives: tuple  # other values we considered
    reason: str  # one line: why the default
    first_step: str  # first step that reads it, e.g. "01_fetch"
    open_ended: bool = False  # True: any value of the right form is allowed


CHOICES = {
    c.name: c
    for c in [
        Choice(
            name="bidding_zone",
            default="FI",
            alternatives=("SE1", "SE3", "EE", "DE"),
            reason="The research question is about Finland; neighbours and DE "
                   "(a higher-price benchmark) allow comparison.",
            first_step="02_process",
        ),
        Choice(
            name="sample_start",
            default="2022-01-01",
            alternatives=("2015-01-01", "2023-01-01", "2025-10-01"),
            reason="Includes the 2022 price crisis; 2025-10-01 starts the 15-minute era.",
            first_step="02_process",
            open_ended=True,
        ),
        Choice(
            name="sample_end",
            default="2026-10-31",
            alternatives=("2025-09-30", "2025-12-31"),
            reason="Last full month before the project started; fixed so reruns agree.",
            first_step="02_process",
            open_ended=True,
        ),
        Choice(
            name="planning_day",
            default="helsinki",
            alternatives=("market",),
            reason="A Finnish household thinks in local days; 'market' is the "
                   "market's own day (00-24 Central European time, 01-01 Helsinki).",
            first_step="02_process",
        ),
        Choice(
            name="incomplete_days",
            default="drop",
            alternatives=("keep",),
            reason="A day with missing prices cannot be planned as a whole; only "
                   "DE's first days of 2015 and edge days are affected.",
            first_step="02_process",
        ),
        Choice(
            name="known_anomalies",
            default="keep",
            alternatives=("drop",),
            reason="FI 2023-11-24 (-500, a trader's erroneous bid) was a real "
                   "price that was paid; 'drop' shows how much one day matters.",
            first_step="02_process",
        ),
        Choice(
            name="price_resolution",
            default="native",
            alternatives=("hourly", "15min"),
            reason="Keep prices as traded: hourly until 2025-09-30, 15 minutes after.",
            first_step="02_process",
        ),
        # ---- step 04: what the household pays and gets (sources: notes/sources.md)
        Choice(
            name="tariff",
            default="household",
            alternatives=("household_no_tax", "wholesale"),
            reason="A Finnish household pays fees, tax and VAT on what it buys; "
                   "'wholesale' (spot both ways) is the benchmark without them.",
            first_step="04_tariff",
        ),
        Choice(
            name="distribution_tariff",
            default="caruna_general",
            alternatives=("caruna_night", "oulu_general", "pks_general"),
            reason="Caruna is the largest distribution company; its fee lies between "
                   "Oulu (low) and PKS (high). Night tariffs make charging cheaper.",
            first_step="04_tariff",
        ),
        Choice(
            name="buy_margin",
            default="0.39",
            alternatives=("0", "2.41"),
            reason="Retailer's spot margin in c/kWh excl. VAT: 0.39 is a low-cost "
                   "offer (Vare 0.49 incl. VAT), 2.41 Helen's Market Price Electricity.",
            first_step="04_tariff",
            open_ended=True,
        ),
        Choice(
            name="sell_margin",
            default="0.30",
            alternatives=("0", "0.60"),
            reason="Deducted from spot when selling, c/kWh: 0.2-0.6 is the usual "
                   "range (2024 comparison); 0.30 is Helen's.",
            first_step="04_tariff",
            open_ended=True,
        ),
        Choice(
            name="roundtrip_efficiency",
            default="0.90",
            alternatives=("0.85", "0.95"),
            reason="Share of the charged energy that comes back out; 90 % is a common "
                   "figure for home lithium batteries including the inverter.",
            first_step="04_tariff",
            open_ended=True,
        ),
        # ---- step 05: the battery and its economics
        Choice(
            name="battery_kwh",
            default="10",
            alternatives=("5", "20"),
            reason="A typical home battery size.",
            first_step="05_battery",
            open_ended=True,
        ),
        Choice(
            name="battery_kw",
            default="5",
            alternatives=("2.5", "10"),
            reason="5 kW with 10 kWh fills or empties in 2 hours, matching the "
                   "2-hour spread of step 03.",
            first_step="05_battery",
            open_ended=True,
        ),
        Choice(
            name="soc_start",
            default="empty",
            alternatives=("half",),
            reason="Each planning day starts and ends at the same charge; empty is "
                   "the simplest and keeps days independent.",
            first_step="05_battery",
        ),
        Choice(
            name="forbid_simultaneous",
            default="yes",
            alternatives=("no",),
            reason="A binary variable stops charging and discharging at once (MILP); "
                   "'no' is the plain LP, which can burn energy at negative prices.",
            first_step="05_battery",
        ),
        Choice(
            name="wear_cost",
            default="0",
            alternatives=("0.02", "0.05"),
            reason="EUR per kWh discharged; 0 because the break-even battery price "
                   "already prices the battery. A wear cost only makes it trade less.",
            first_step="05_battery",
            open_ended=True,
        ),
        Choice(
            name="lifetime_years",
            default="15",
            alternatives=("10", "20"),
            reason="Years the battery earns, for the break-even battery price.",
            first_step="05_battery",
            open_ended=True,
        ),
        Choice(
            name="discount_rate",
            default="0.04",
            alternatives=("0", "0.08"),
            reason="Yearly rate to discount future earnings for the break-even price.",
            first_step="05_battery",
            open_ended=True,
        ),
        Choice(
            name="headline_from",
            default="2023",
            alternatives=("2022",),
            reason="The 2022 crisis year dominates averages; the headline uses the "
                   "full years from 2023, with 2022 shown next to it.",
            first_step="05_battery",
        ),
    ]
}


def check_value(name, value):
    """Return value if it is allowed for choice `name`, else raise ValueError."""
    if name not in CHOICES:
        known = ", ".join(sorted(CHOICES))
        raise ValueError(f"Unknown choice '{name}'. Known choices: {known}")
    choice = CHOICES[name]
    allowed = (choice.default,) + choice.alternatives
    if choice.open_ended or value in allowed:
        return value
    raise ValueError(
        f"Value '{value}' not allowed for '{name}'. Allowed: {', '.join(allowed)}"
    )


def resolve(overrides):
    """All choices with their values: defaults, replaced by any overrides."""
    settings = {name: c.default for name, c in CHOICES.items()}
    for name, value in overrides.items():
        settings[name] = check_value(name, value)
    return settings


def variant_name(settings):
    """Folder name for a run, or None when every choice is at its default.

    Only non-default choices appear, sorted by name, so the same settings
    always give the same folder: e.g. 'price_resolution-hourly__sample_start-2023-01-01'.
    """
    changed = [
        f"{name}-{value}"
        for name, value in sorted(settings.items())
        if value != CHOICES[name].default
    ]
    return "__".join(changed) if changed else None
