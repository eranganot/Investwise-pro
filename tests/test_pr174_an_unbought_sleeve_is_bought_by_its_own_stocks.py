"""PR 174: an unbought sleeve is bought with its own stocks, paid for by what is over plan.

Live 2026-12-03 (ledger + Today): Quality Momentum 5 got its five picks (24% of the book)
and held none of them, cash 14.6%.
  * The class rebalance read Equities 12 points under its 55% target -- 24 of those
    points are the unbought sleeve -- and filled it with core funds: the "rebalance the
    whole book" Accept at 10:14 bought JEPI, SCHD and SMH, then a "Buy Equities ~2,300,
    e.g. VTI" card followed, while JEPI / SCHD / SMH's own band rules said "sell".
  * Plan -> Fund sleeves (dry run) planned to pay for the five stocks with cash, ALL of
    HYG (under its plan weight) and some JEPI -- not the names over plan.
These tests build that book. Not financial advice.
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from tests.test_the_sleeve_holds_what_the_rule_wants import _pos, _store_signal  # noqa: E402

GOLD, QM, SEMIS = "div_2x_gold_trend", "r2_quality_momentum_5", "btm_trend_soxl"
PICKS = ("COP", "CVX", "KO", "MU", "XOM")
HELD = {"BIL": 6642.0, "SMH": 2526.0, "JEPI": 3223.0, "SCHD": 2417.0, "HYG": 1407.0}
CASH = 2761.0
# The plan's weights for the core names: the core (31% less the 150 cash reserve) x
# High-Yield Income (40/30/30) -- live 12.1% / 9.1% / 9.1%.
def _core_w(nav):
    core = 0.31 - 150.0 / nav
    return {"JEPI": core * 0.40, "SCHD": core * 0.30, "HYG": core * 0.30}


async def _book(c, own_session) -> float:
    fi = {"BIL", "HYG"}
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        _pos(t, v, gain=(-0.003 if t == "HYG" else 0.01), cls=("Fixed Income" if t in fi else "Equities"))
        for t, v in HELD.items()]})
    c.post("/api/v1/portfolio/cash", json={"amount_ils": CASH})
    c.put("/api/v1/plan", json={"objective": "Income", "risk_tolerance": "Medium", "cash_target_ils": 150})
    for sid, pct in ((GOLD, 35), (QM, 24), (SEMIS, 10)):
        assert c.post(f"/api/v1/strategies/{sid}/apply?sleeve_pct={pct}").json().get("ok"), sid
    assert c.post("/api/v1/plan/core", json={"strategy_id": "inc_high_yield"}).json().get("ok")
    for sid, tgt in ((GOLD, {"BIL": 1.0}), (QM, {t: 0.2 for t in PICKS}), (SEMIS, {"SMH": 1.0})):
        await _store_signal(own_session, sid, tgt, as_of="2026-12-02")
    return float(c.get("/api/v1/portfolio").json()["nav_ils"])


async def test_funding_the_sleeve_sells_what_is_over_plan_and_nothing_under_it(own_session):
    with TestClient(m.app) as c:
        nav = await _book(c, own_session)
        r = c.post("/api/v1/plan/sleeves/fund?dry_run=true").json()
    rows = {x["strategy_id"]: x for x in r["sleeves"]}
    assert rows[QM]["status"] == "funded", rows[QM]
    assert {b["ticker"] for b in rows[QM]["buys"]} == set(PICKS)
    sells = {s["ticker"]: s["value_ils"] for s in r["funding"]["sells"]}
    assert "HYG" not in sells, f"HYG is under its plan weight -- sold anyway: {sells}"
    assert set(sells) <= {"JEPI", "SCHD", "SMH"}, sells
    for t, v in sells.items():
        planned = _core_w(nav).get(t, 0.10) * nav
        assert HELD[t] - v >= planned - 1.0, f"{t} sold below its plan weight"


async def test_no_class_card_buys_core_funds_for_the_unbought_sleeve(own_session):
    """A guard, not the reproduction: in this test book the cash card outranks the class
    card on HEAD too. The reproduction is the next test, on the target the card and its
    Accept both read."""
    with TestClient(m.app) as c:
        await _book(c, own_session)
        j = c.get("/api/v1/recommendations").json()
    cards = j["recommendations"] + j.get("more_recommendations", [])
    buy_eq = [x for x in cards if (x.get("apply") or {}).get("kind") == "rebalance_to_objective"
              and (x.get("apply") or {}).get("asset_class") == "Equities"
              and (x.get("apply") or {}).get("direction") == "buy"]
    assert not buy_eq, [x["title"] for x in buy_eq]


async def test_the_whole_book_rebalance_buys_no_equities_for_it(own_session):
    from app.services.feed_service import ensure_superadmin
    from app.services.intake_service import list_positions
    from app.services.recommendations import _book_target, _rebalance_plan
    from app.services.book_target import park_unfunded_sleeves
    from app.services.buyback_hold import weights_of
    from app.services.fx import book_nav_ils
    from app.services.allocation_mix import classify_holding
    with TestClient(m.app) as c:
        await _book(c, own_session)
    async with own_session() as s:
        u = await ensure_superadmin(s)
        rows = await list_positions(s, u)
        nav = book_nav_ils(rows)
        bt = await _book_target(s, u, "Income")
        parked = park_unfunded_sleeves(bt, weights_of(rows, nav), nav, 100.0)
        plan = _rebalance_plan(rows, parked["target"])
    by_t = {r.ticker.upper(): classify_holding(r) for r in rows}
    eq_buys = [b for b in plan["buys"] if b["shares"] > 0 and by_t.get(b["ticker"].upper(), "Equities") == "Equities"]
    assert not eq_buys, eq_buys
    assert parked["unfunded_sleeves"].keys() == set(PICKS)


def test_parking_moves_the_unbought_share_to_cash_and_keeps_the_total():
    from app.services.book_target import park_unfunded_sleeves
    bt = {"target": {"Equities": 0.55, "Fixed Income": 0.44, "Cash": 0.01},
          "sleeves": {"Equities": 0.34, "Fixed Income": 0.35},
          "managed_sleeve_targets": {**{t: 0.048 for t in PICKS}, "SMH": 0.10, "BIL": 0.35}}
    w = {"SMH": 0.133, "BIL": 0.35}
    out = park_unfunded_sleeves(bt, w, 18976.0, 100.0)
    assert out["target"]["Equities"] == pytest.approx(0.31)
    assert out["target"]["Cash"] == pytest.approx(0.25)
    assert sum(out["target"].values()) == pytest.approx(1.0, abs=1e-3)
    assert out["sleeves"]["Equities"] == pytest.approx(0.10)
    assert park_unfunded_sleeves(bt, {**w, **{t: 0.048 for t in PICKS}}, 18976.0, 100.0) is bt
