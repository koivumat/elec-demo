"""Step 06 (robustness): scenarios and claim verdicts. Offline, no solver."""

import pandas as pd

import choices
import robustness_tools as rt

BASE = choices.resolve({})


def test_one_choice_scenarios_cover_every_alternative():
    labels = {s.label for s in rt.build_scenarios(BASE)}
    for name in rt.SWEPT:
        c = choices.CHOICES[name]
        for value in c.alternatives:
            assert f"{name} = {value}" in labels
    assert "as chosen now" in labels


def test_every_choice_is_swept_or_explained():
    covered = set(rt.SWEPT) | set(rt.ECONOMICS) | set(rt.NOT_SWEPT)
    assert covered == set(choices.CHOICES)


def test_combined_cases_use_allowed_values():
    for changes in (rt.FAVOURABLE, rt.UNFAVOURABLE):
        choices.resolve(changes)  # raises if a value is not allowed


def test_identical_settings_share_one_run():
    scenarios = rt.build_scenarios(BASE)
    by_label = {s.label: s for s in scenarios}
    assert (rt.settings_key(by_label["tariff = wholesale"], BASE)
            == rt.settings_key(by_label["FI, wholesale, wear 0"], BASE))


def results_table(house_best, wholesale_fi, ee):
    """A tiny results table with the columns claims() reads."""
    def r(group, label, changes, be, eur=50.0, be22=None, top=0.8, traded=0.3):
        return {"group": group, "label": label, "changes": changes, "years": "2023",
                "eur_per_year": eur, "break_even": be,
                "eur_per_year_incl_2022": eur * 2, "break_even_incl_2022": be22 or be,
                "cycles_per_year": 80, "days_traded_share": traded, "top10_share": top}
    return pd.DataFrame([
        r("now", "as chosen now", "-", 66),
        r("one choice", "tariff = wholesale", "tariff=wholesale", wholesale_fi, eur=300),
        r("one choice", "soc_start = half", "soc_start=half", 60),
        r("combined", "favourable for the household", "x=1", house_best),
        r("zone", "FI, wholesale, wear 0", "x=1", wholesale_fi),
        r("zone", "EE, wholesale, wear 0", "x=1", ee),
    ])


PRICES = pd.DataFrame({"label": ["cheap", "dear"], "eur_per_kwh": [500.0, 700.0]})


def verdicts(table):
    return {row[0]: row[1] for row in rt.claims(table, BASE, PRICES)}


def test_main_claim_holds_when_every_household_scenario_is_below_the_price():
    v = verdicts(results_table(house_best=133, wholesale_fi=327, ee=683))
    main = [k for k in v if k.startswith("Under Finnish household prices")][0]
    assert v[main] == "supported"


def test_main_claim_fails_when_a_scenario_reaches_the_price():
    v = verdicts(results_table(house_best=520, wholesale_fi=327, ee=683))
    main = [k for k in v if k.startswith("Under Finnish household prices")][0]
    assert v[main] == "not supported"


def test_a_small_margin_is_called_narrow():
    assert rt.margin_verdict(448, 500) == "supported, narrowly"
    assert rt.margin_verdict(300, 500) == "supported"
    assert rt.margin_verdict(500, 500) == "not supported"


def test_zone_claim_names_the_zones_above_the_price():
    rows = rt.claims(results_table(house_best=133, wholesale_fi=327, ee=683), BASE, PRICES)
    zone = [r for r in rows if r[0].startswith("With wholesale prices")][0]
    assert zone[1] == "supported" and "EE" in zone[2]
    rows = rt.claims(results_table(house_best=133, wholesale_fi=327, ee=400), BASE, PRICES)
    zone = [r for r in rows if r[0].startswith("With wholesale prices")][0]
    assert zone[1] == "not supported"


def test_anomaly_day_is_measured_directly():
    rows = rt.claims(results_table(133, 327, 683), BASE, PRICES,
                     anomaly={"day": "2023-11-24", "eur": 6.0, "year_eur": 60.0})
    spikes = [r for r in rows if r[0].startswith("The earnings depend")][0]
    assert "10 % of that year's earnings" in spikes[2]
