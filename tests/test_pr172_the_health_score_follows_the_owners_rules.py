"""PR 172: "On plan" scored the book down for following the owner's own decisions.

Live, 2026-12-01 (`GET /health-check`): On plan 69 --
  concentration 0, "BIL 57.0% vs your 35% limit": the plan asks for BIL at 59%
    (2x Gold 35% + Quality Momentum 5 24%, both parked in T-bills), and D150 ("plan
    wins", 2026-11-16) lets a planned name be held up to its planned weight. The trim
    card and funding already apply it; the health score used the bare cap.
  rules 20, "1 of 5 holdings have a stop": D132 gives a stop only to a sleeve or
    2x/3x holding (core funds are protected by bands and the drawdown guard) and D141
    gives none to a T-bill fund. The one holding due a stop (SMH) had it.
Both parts now judge by the same rules the rest of the app follows. Not financial advice.
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from tests.test_the_sleeve_holds_what_the_rule_wants import _pos, _store_signal  # noqa: E402

GOLD, QM, SEMIS = "div_2x_gold_trend", "r2_quality_momentum_5", "btm_trend_soxl"


async def _book(c, own_session, *, smh_stop=True):
    """The owner's book after the switch, in shape: BIL 57%, SMH 10%, core 32%."""
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        _pos("BIL", 10964.0, gain=0.01, cls="Fixed Income"), _pos("SMH", 1926.0),
        _pos("JEPI", 2147.0), _pos("SCHD", 2032.0), _pos("HYG", 2019.0, cls="Fixed Income")]})
    c.put("/api/v1/plan", json={"objective": "Grow", "risk_tolerance": "High", "cash_target_ils": 150})
    for sid, pct in ((GOLD, 35), (QM, 24), (SEMIS, 10)):
        assert c.post(f"/api/v1/strategies/{sid}/apply?sleeve_pct={pct}").json().get("ok"), sid
    for sid, tgt in ((GOLD, {"BIL": 1.0}), (QM, {"BIL": 1.0}), (SEMIS, {"SMH": 1.0})):
        await _store_signal(own_session, sid, tgt, as_of="2026-11-30")
    if smh_stop:
        assert c.post("/api/v1/rules", json={"ticker": "SMH", "rule_type": "trailing_stop",
                                             "mode": "pct", "level": 27.4}).status_code < 400


async def test_a_ticker_held_at_its_planned_weight_is_not_a_concentration_breach(own_session):
    with TestClient(m.app) as c:
        await _book(c, own_session)
        part = c.get("/api/v1/health-check").json()["plan_parts"]["concentration"]
    # On HEAD: 0, "BIL 57.0% vs your 35% limit".
    assert part["score"] == 100, part


async def test_only_the_holdings_due_a_stop_are_counted(own_session):
    with TestClient(m.app) as c:
        await _book(c, own_session)
        part = c.get("/api/v1/health-check").json()["plan_parts"]["rules"]
    # On HEAD: 20, "1 of 5 holdings have a stop".
    assert part["score"] == 100, part
    assert part["detail"].startswith("1 of 1 holding that take"), part


async def test_a_sleeve_holding_without_its_stop_still_costs_the_score(own_session):
    with TestClient(m.app) as c:
        await _book(c, own_session, smh_stop=False)
        part = c.get("/api/v1/health-check").json()["plan_parts"]["rules"]
    assert part["score"] == 0 and part["detail"].startswith("0 of 1"), part
