"""Step 05 (battery): the day optimisation on days solvable by hand. Offline."""

import numpy as np
import pytest

import battery_tools as bt

HOURS = [60] * 24


def battery(roundtrip=1.0, binary=True, wear=0.0, soc="empty"):
    return bt.Battery(kwh=10, kw=5, roundtrip=roundtrip, soc_start=soc, wear=wear,
                      binary=binary)


def test_flat_prices_mean_doing_nothing():
    r = bt.solve_day(np.full(24, 50.0), np.full(24, 50.0), HOURS, battery())
    assert r["profit_eur"] == 0 and not r["solved"]


def test_two_price_day_is_one_full_cycle():
    p = np.array([0.0] * 12 + [100.0] * 12)
    r = bt.solve_day(p, p, HOURS, battery())
    assert r["profit_eur"] == pytest.approx(1.0)  # 10 kWh x 100 EUR/MWh
    assert r["discharged_kwh"] == pytest.approx(10.0)


def test_losses_by_hand():
    p = np.array([0.0] * 12 + [100.0] * 12)
    r = bt.solve_day(p, p, HOURS, battery(roundtrip=0.9))
    # fill 10 kWh from free power, feed 10 x sqrt(0.9) kWh into the grid at 100
    assert r["profit_eur"] == pytest.approx(10 * np.sqrt(0.9) * 0.1, rel=1e-6)
    assert r["charged_kwh"] == pytest.approx(10 / np.sqrt(0.9), rel=1e-6)


def test_order_matters_when_starting_empty():
    p = np.array([100.0] * 12 + [0.0] * 12)  # expensive first, cheap later
    assert bt.solve_day(p, p, HOURS, battery())["profit_eur"] == pytest.approx(0)
    half = bt.solve_day(p, p, HOURS, battery(soc="half"))  # can sell first
    assert half["profit_eur"] == pytest.approx(0.5)


def test_a_gap_too_small_for_the_losses_is_not_traded():
    buy = np.array([100.0] * 24)
    sell = np.array([105.0] * 24)  # 105 x 0.9 < 100
    assert not bt.trade_can_pay(buy, sell, battery(roundtrip=0.9))


def test_profit_is_never_negative_and_physics_hold():
    rng = np.random.default_rng(7)
    for _ in range(5):
        spot = rng.normal(60, 50, 24)
        buy, sell = spot + 20, spot - 3
        b = battery(roundtrip=0.9)
        r = bt.solve_day(buy, sell, HOURS, b)
        assert r["profit_eur"] >= -1e-9
        if r["solved"]:
            c = bt.check_schedule(r, HOURS, b)
            assert c["balance"] < 1e-6 and c["soc_out_of_range"] < 1e-6
            assert c["power_over_limit"] < 1e-6 and c["simultaneous"] == 0


def test_lp_earns_more_than_milp_only_at_negative_prices():
    q = np.array([-50.0] * 12 + [0.0] * 12)
    milp = bt.solve_day(q, q, HOURS, battery(roundtrip=0.9))
    lp = bt.solve_day(q, q, HOURS, battery(roundtrip=0.9, binary=False))
    assert lp["profit_eur"] > milp["profit_eur"] + 0.01
    assert bt.check_schedule(lp, HOURS, battery(binary=False))["simultaneous"] > 0
    p = np.array([10.0] * 12 + [100.0] * 12)  # no negative price: the same
    a = bt.solve_day(p, p, HOURS, battery(roundtrip=0.9))
    b = bt.solve_day(p, p, HOURS, battery(roundtrip=0.9, binary=False))
    assert a["profit_eur"] == pytest.approx(b["profit_eur"])


def test_wear_cost_reduces_trading():
    p = np.array([0.0] * 12 + [30.0] * 12)  # gap 30 EUR/MWh = 0.03 EUR/kWh
    assert bt.solve_day(p, p, HOURS, battery())["profit_eur"] > 0
    assert bt.solve_day(p, p, HOURS, battery(wear=0.05))["profit_eur"] == 0


def test_quarter_hours_work_like_hours():
    p = np.array([0.0] * 48 + [100.0] * 48)
    r = bt.solve_day(p, p, [15] * 96, battery())
    assert r["profit_eur"] == pytest.approx(1.0)


def test_break_even_price():
    assert bt.annuity_factor(10, 0) == 10
    assert bt.annuity_factor(15, 0.04) == pytest.approx(11.1184, rel=1e-4)
    # 100 EUR a year for 10 years, no discounting, 10 kWh: 100 EUR/kWh
    assert bt.break_even_price(100, battery(), 10, 0) == pytest.approx(100)
