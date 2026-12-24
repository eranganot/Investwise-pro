"""PR 180.2 (D163): the drawdown budget beside the goal, measured from its start, and the
book's guard at 75% of it.

PR 183 (D167) changed what the guard is held at: the 20% budget is now the WARNING level, the
hard limit is 35%, and the guard -- the one card that sells -- fires AT the limit. The tests
below keep their names where the property is the same and say the new level.

Owner, 2026-12-06: a 20% drawdown budget that wins over the 30%/yr goal. Owner, 2026-12-07:
the book was 23.1% below its 2026-09-28 high -- past the whole budget -- so the budget is
measured "from today's level", and the guard (moved from 25% to 15%) measures from the same
day rather than firing an urgent de-risk card at once.

Not financial advice.
"""
import logging
import os
from datetime import date

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import advanced_rules as ar  # noqa: E402
from app.services import drawdown_budget as db  # noqa: E402


@pytest.fixture
def budget(monkeypatch):
    monkeypatch.setattr(db, "BUDGET_PCT", 20.0)
    monkeypatch.setattr(db, "LIMIT_PCT", 35.0)


def test_the_guard_fires_at_the_hard_limit():
    assert db.guard_level(35.0) == 35.0
    assert db.guard_level(27.3) == 27.5                       # to the half point
    assert db.guard_level(0.0) is None


def test_the_tuner_may_not_lift_the_guard_past_it_or_remove_it():
    assert db.cap_levels([40.0, 15.0, 17.5, 35.0], 35.0) == [15.0, 17.5, 35.0]
    assert db.cap_levels([None, 15.0, 25.0, 45.0], 35.0) == [15.0, 25.0]
    assert db.cap_levels([45.0], 35.0) == [35.0]              # nothing allowed: the cap itself
    assert db.cap_levels([None, 25.0], 0.0) == [None, 25.0]   # no limit: as before


def _pts(navs, start=1):
    return [{"as_of": f"2026-11-{start + i:02d}", "nav_ils": v, "invested_ils": 100.0, "positions": 3}
            for i, v in enumerate(navs)]


def test_the_high_is_looked_for_from_the_budgets_start():
    pts = _pts([100.0, 130.0, 110.0, 100.0, 105.0, 102.0])   # high 130 on 11-02, then a lower range
    whole = ar.drawdown_from(pts, [], None)
    assert whole["peak_on"] == "2026-11-02" and whole["dd_pct"] == pytest.approx(21.54, abs=0.01)
    fresh = ar.drawdown_from(pts, [], None, since="2026-11-04")
    assert fresh["peak_on"] == "2026-11-05" and fresh["dd_pct"] == pytest.approx(2.86, abs=0.01)
    assert fresh["since"] == "2026-11-04"
    today = ar.drawdown_from(pts, [], None, since="2026-12-31")         # nothing after it yet
    assert today["dd_pct"] == 0.0


def _seed(c):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "VTI", "market": "NYSE", "asset_class": "Equities", "depth": 1, "spot_price": 300.0,
         "listing_price": 300.0, "quantity": 10.0, "cost_basis": 250.0, "expected_return_pct": 7,
         "volatility_pct": 15}]})


@pytest.mark.asyncio
async def test_the_start_is_written_once_and_the_guard_is_held_at_the_limit(own_session, budget):
    from sqlalchemy import select

    from app.models.tables import RuleEvent, TradingRule, User
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
    finally:
        logging.disable(logging.NOTSET)
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        d1 = await db.since(s, user, today=date(2026, 12, 7))
        d2 = await db.since(s, user, today=date(2027, 1, 1))
        assert d1 == d2 == "2026-12-07"
        s.add(TradingRule(subject=user.email, ticker="__BOOK__", rule_type="drawdown_guard", mode="pct",
                          level=25.0, active=True, note="armed by the goal's protection card"))
        await s.commit()
        moved = await db.sync_guard(s, user)
        await s.commit()
        assert moved["from"] == 25.0 and moved["to"] == 35.0
        assert await db.sync_guard(s, user) is None                      # already there
        rules = (await s.execute(select(TradingRule).where(TradingRule.rule_type == "drawdown_guard"))).scalars().all()
        assert [(r.level, r.active) for r in rules] == [(35.0, True)]
        ev = (await s.execute(select(RuleEvent).where(RuleEvent.rule_type == "drawdown_guard"))).scalars().all()
        assert len(ev) == 1 and ev[0].action == {"by": "budget"} and "was 25%" in ev[0].title


@pytest.mark.asyncio
async def test_with_no_guard_one_is_armed(own_session, budget):
    from sqlalchemy import select

    from app.models.tables import TradingRule, User
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
    finally:
        logging.disable(logging.NOTSET)
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        made = await db.sync_guard(s, user)
        await s.commit()
        assert made["from"] is None and made["to"] == 35.0
        r = (await s.execute(select(TradingRule).where(TradingRule.ticker == "__BOOK__"))).scalars().one()
        assert r.rule_type == "drawdown_guard" and r.level == 35.0 and r.active


@pytest.mark.asyncio
async def test_no_budget_changes_nothing(own_session):
    from sqlalchemy import select

    from app.models.tables import User
    assert db.BUDGET_PCT == 0.0 and db.LIMIT_PCT == 0.0                  # the suite's default
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
    finally:
        logging.disable(logging.NOTSET)
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        assert await db.since(s, user) is None
        assert await db.sync_guard(s, user) is None


@pytest.mark.asyncio
async def test_a_retune_measured_before_the_budget_cannot_lift_the_guard(own_session, budget):
    from sqlalchemy import select

    from app.models.tables import User
    from app.services import frontier_service as fs
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
    finally:
        logging.disable(logging.NOTSET)
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        out = await fs.apply_rules_tuning(s, user, {"pause_rule_ids": [], "widen": [],
                                                    "guard": {"rule_id": None, "from_pct": 35.0, "to_pct": 40.0}})
    assert out["ok"] is False and out["refused"] == "OVER_DRAWDOWN_BUDGET"
    assert "35% drawdown limit" in out["error"]


def test_the_plan_shows_the_budget_beside_the_goal(budget):
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            p = c.get("/api/v1/plan").json()
            again = c.get("/api/v1/plan").json()
    finally:
        logging.disable(logging.NOTSET)
    b = p["drawdown_budget"]
    assert b["pct"] == 20.0 and b["limit_pct"] == 35.0 and b["guard_pct"] == 35.0
    assert b["since"] == date.today().isoformat()
    assert again["drawdown_budget"]["since"] == b["since"]
    assert p["thresholds_defaults"]["drawdown_budget_pct"] == 20.0
    assert p["thresholds_defaults"]["drawdown_limit_pct"] == 35.0


@pytest.mark.asyncio
async def test_the_guard_move_survives_a_today_build_that_commits_nothing_else(own_session, budget, monkeypatch):
    """Production a9e39ca: GET /recommendations commits only when a card is newly sighted
    (C34). The second build of the day sighted nothing new, so the guard's move was flushed
    and rolled back -- it stayed at 25%. Reproduced here with no new sightings."""
    from sqlalchemy import select

    from app.models.tables import PlanVersion, TradingRule, User
    from app.services import card_sightings

    async def _none_new(*a, **k):
        return 0
    monkeypatch.setattr(card_sightings, "record", _none_new)
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            async with own_session() as s:
                u = (await s.execute(select(User))).scalars().first()
                s.add(TradingRule(subject=u.email, ticker="__BOOK__", rule_type="drawdown_guard", mode="pct",
                                  level=25.0, active=True))
                await s.commit()
            assert c.get("/api/v1/recommendations").status_code == 200
            async with own_session() as s:
                lv = [r.level for r in (await s.execute(select(TradingRule).where(
                    TradingRule.ticker == "__BOOK__"))).scalars().all()]
                versions = (await s.execute(select(PlanVersion))).scalars().all()
    finally:
        logging.disable(logging.NOTSET)
    assert lv == [35.0]
    assert [v.source for v in versions] == ["baseline"], "PR 179.1's safety net is kept the same way"
