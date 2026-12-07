"""PR 171: two sleeves parked in one ticker -- the card said "add 3,890", funding bought nothing.

Live, 2026-12-01: 2x Gold Trend (35%) and Quality Momentum 5 (20%) both hold BIL while
their signals are off. The book held 6,706 of BIL against 55% wanted. Today's card --
"BIL has drifted to 35% of a 55% sleeve: add about 3,890 of BIL" -- carries the
whole-plan funding (`fund_plan`), and its dry run answered "Nothing to fund": gold read
the whole 6,706 against its 35% (37 short) and Quality Momentum 5 read the SAME 6,706
against its 20% ("already held at roughly its target"). The card claimed a change its
action did not produce (CLAUDE.md, the card-claim invariant).

Funding now credits each sleeve only its D95 share of a ticker another sleeve also
targets -- pro-rata to target weight, the split the Plan tab already shows.
Not financial advice.
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from tests.test_the_sleeve_holds_what_the_rule_wants import _pos, _store_signal  # noqa: E402

GOLD, NASDAQ, QM = "div_2x_gold_trend", "btm_trend_tqqq", "r2_quality_momentum_5"
BIL_HELD = 6706.0


async def _book(c, own_session):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        _pos("BIL", BIL_HELD, gain=0.01, cls="Fixed Income"), _pos("QQQ", 6814.0),
        _pos("JEPI", 2237.0), _pos("SCHD", 1672.0), _pos("HYG", 1683.0, cls="Fixed Income")]})
    c.put("/api/v1/plan", json={"objective": "Grow", "risk_tolerance": "High"})
    for sid, pct in ((GOLD, 35), (NASDAQ, 35), (QM, 20)):
        assert c.post(f"/api/v1/strategies/{sid}/apply?sleeve_pct={pct}").json().get("ok"), sid
    for sid, tgt in ((GOLD, {"BIL": 1.0}), (NASDAQ, {"QQQ": 1.0}), (QM, {"BIL": 1.0})):
        await _store_signal(own_session, sid, tgt, as_of="2026-11-30")
    nav = c.get("/api/v1/portfolio").json()["nav_ils"]
    return float(nav)


async def test_the_whole_plan_funds_the_shared_ticker_up_to_the_summed_target(own_session):
    with TestClient(m.app) as c:
        nav = await _book(c, own_session)
        r = c.post("/api/v1/plan/sleeves/fund?dry_run=true").json()
    rows = {x["strategy_id"]: x for x in r["sleeves"]}
    bought = sum(float(x.get("amount_ils") or 0.0) for x in rows.values())
    # On HEAD: 0 -- gold "37 under", Quality Momentum 5 "already held".
    want = 0.55 * nav - BIL_HELD
    assert bought == pytest.approx(want, rel=0.02), rows
    # Each sleeve buys its own short: target minus its pro-rata share of what is held.
    assert rows[GOLD]["amount_ils"] == pytest.approx(0.35 * nav - BIL_HELD * 35 / 55, rel=0.02)
    assert rows[QM]["amount_ils"] == pytest.approx(0.20 * nav - BIL_HELD * 20 / 55, rel=0.02)
    assert rows[NASDAQ]["status"] == "nothing_to_do"


async def test_fund_this_sleeve_buys_only_its_share(own_session):
    with TestClient(m.app) as c:
        nav = await _book(c, own_session)
        r = c.post(f"/api/v1/strategies/{QM}/load-basket",
                   json={"sleeve_pct": 20, "mode": "fund", "dry_run": True}).json()
    assert not r.get("nothing_to_do"), r
    buys = {b["ticker"]: b["buy_ils"] for b in r["buys"]}
    assert buys == {"BIL": pytest.approx(0.20 * nav - BIL_HELD * 20 / 55, rel=0.02)}


def test_a_ticker_only_one_sleeve_wants_is_credited_whole():
    from app.services.strategy_service import _sleeve_held
    held = {"BIL": 6706.0, "QQQ": 6814.0}
    allt = {GOLD: {"BIL": 0.35}, NASDAQ: {"QQQ": 0.35}, QM: {"BIL": 0.20}}
    assert _sleeve_held(held, NASDAQ, allt)["QQQ"] == pytest.approx(6814.0)
    assert _sleeve_held(held, GOLD, allt)["BIL"] == pytest.approx(6706.0 * 35 / 55)
    assert _sleeve_held(held, QM, allt)["BIL"] == pytest.approx(6706.0 * 20 / 55)
