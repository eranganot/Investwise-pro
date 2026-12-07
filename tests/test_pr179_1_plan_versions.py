"""PR 179.1 (D160): every version of the plan, one change a month, and what a switch costs.

The 2026-12-06 review counted ~7 reshapes between Oct 23 and Dec 1 and VTI's
target moving nine times, and the app had recorded none of it: `plan_applications`
saw only the target solver. These tests pin what a version is (the intent, not a
sleeve's own signal or a goal field), the 30-day minimum with its logged override
on the Plan routes and on Today, each version's record, and the switching cost a
plan card shows.

Not financial advice.
"""
import logging
import os
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import plan_versions as pv  # noqa: E402
from app.services import trade_ticket as tt  # noqa: E402

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


# ---------------------------------------------------------------- what a version is

def _intent(**kw):
    base = {"objective": "Grow", "cash_target_pct": 2.0, "cash_target_ils": None, "core": "grow_quality",
            "sleeves": {"btm_qqq_hold": 19.0, "btm_trend_soxl": 10.0},
            "limits": {"leveraged_ceiling_pct": None, "commodities_carve_out_pct": None}}
    base.update(kw)
    return base


def test_the_fingerprint_is_the_intent_and_nothing_else():
    a = _intent()
    b = _intent(sleeves={"btm_trend_soxl": 10.0, "btm_qqq_hold": 19.0})       # same, other order
    assert pv.fingerprint(a) == pv.fingerprint(b) and len(pv.fingerprint(a)) == 16
    assert pv.fingerprint(a) != pv.fingerprint(_intent(core="grow_diversified"))
    assert pv.fingerprint(a) != pv.fingerprint(_intent(sleeves={"btm_qqq_hold": 20.0, "btm_trend_soxl": 10.0}))


def test_a_goal_field_is_not_a_plan_change():
    cur = _intent()
    assert pv.intent_changes({"objective": "Balanced"}, cur)
    assert not pv.intent_changes({"objective": "Grow"}, cur)
    assert not pv.intent_changes({"target_roi_pct": 30.0, "kelly_fraction": 0.5}, cur)
    assert pv.intent_changes({"cash_target_pct": 5.0}, cur)
    assert pv.intent_changes({"thresholds": {"leveraged_ceiling_pct": 20.0}}, cur)
    assert not pv.intent_changes({"thresholds": {"min_card_trade_ils": 300}}, cur)
    assert not pv.is_plan_card({"apply": {"kind": "set_plan", "fields": {"target_roi_pct": 25}}})
    assert pv.is_plan_card({"apply": {"kind": "set_plan", "fields": {"objective": "Balanced"}}})
    assert pv.is_plan_card({"apply": {"kind": "frontier_core", "strategy_id": "grow_quality"}})
    assert not pv.is_plan_card({"apply": {"kind": "trim", "ticker": "VTI"}})


# ---------------------------------------------------------------- the 30 days

def _row(days_ago, source="route:set_core"):
    return SimpleNamespace(created_at=NOW - timedelta(days=days_ago), source=source)


def test_one_change_a_month_and_the_first_record_does_not_count():
    assert not pv.cooldown_of([_row(2, "baseline")], now=NOW, min_days=30)["active"]
    cd = pv.cooldown_of([_row(40, "baseline"), _row(10)], now=NOW, min_days=30)
    assert cd["active"] and cd["days_since"] == 10
    assert cd["next_at"].startswith((NOW + timedelta(days=20)).date().isoformat())
    assert not pv.cooldown_of([_row(31)], now=NOW, min_days=30)["active"]
    assert not pv.cooldown_of([_row(1)], now=NOW, min_days=0)["active"]
    # A change made through no path (the safety net) still starts the 30 days.
    assert pv.cooldown_of([_row(3, "observed")], now=NOW, min_days=30)["active"]


# ---------------------------------------------------------------- the record

def test_the_record_is_the_book_and_spy_between_two_dates():
    dates = ["2026-11-01", "2026-11-10", "2026-11-20", "2026-12-01"]
    book = [0.0, 10.0, 5.0, 21.0]          # cumulative %, as nav-history serves it
    spy = [0.0, 2.0, 4.0, 6.0]
    r = pv.since(dates, book, spy, "2026-11-10")
    assert r["from"] == "2026-11-10" and r["to"] == "2026-12-01"
    assert r["book_pct"] == pytest.approx(10.0)                  # 1.21 / 1.10 - 1
    assert r["spy_pct"] == pytest.approx(3.92, abs=0.01)         # 1.06 / 1.02 - 1
    assert r["vs_spy_pts"] == pytest.approx(6.08, abs=0.01)
    assert pv.since(dates, book, spy, "2026-11-10", "2026-11-20")["book_pct"] == pytest.approx(-4.55, abs=0.01)
    assert pv.since(dates, book, spy, "2026-12-01") is None        # one point is no record


# ---------------------------------------------------------------- switching cost

def test_a_switch_costs_its_tax_after_this_years_losses_and_its_spread():
    held = {"A": 600.0, "B": 400.0}
    c = pv.move_cost(held_ils=held, nav=1000.0, target={"A": 0.5, "B": 0.5},
                     gain_frac={"A": 0.5, "B": 0.0}, year_gain_ils=0.0, cgt_rate=0.25)
    assert (c["sells_ils"], c["buys_ils"]) == (100.0, 100.0)
    assert c["tax_ils"] == pytest.approx(12.5)                   # 100 sold, half of it gain, 25%
    assert c["spread_ils"] == pytest.approx(0.1)
    assert c["turnover_pct_of_book"] == 20.0
    inside_losses = pv.move_cost(held_ils=held, nav=1000.0, target={"A": 0.5, "B": 0.5},
                                 gain_frac={"A": 0.5}, year_gain_ils=-500.0, cgt_rate=0.25)
    assert inside_losses["tax_ils"] == 0.0                       # this year's losses absorb it
    s = pv.switch_cost(held_ils=held, nav=1000.0, now_target={"A": 0.6, "B": 0.4},
                       new_target={"A": 0.5, "B": 0.5}, gain_frac={"A": 0.5})
    assert s["anyway_ils"] == 0.0 and s["extra_ils"] == pytest.approx(s["total_ils"])


def test_a_core_switch_keeps_the_cores_share_and_changes_its_basket():
    baskets = {"old": {"VTI": 1.0}, "new": {"VTI": 0.5, "VXUS": 0.5}}
    contrib = {"s1": {"QQQ": 0.2}}
    after = pv.target_after({"apply": {"kind": "frontier_core", "strategy_id": "new"}},
                            now_target={}, sleeve_contrib=contrib, core_basket_of=baskets.get,
                            core_id="old", core_pct=0.7, sleeve_target_of=lambda s, p: {})
    assert after == pytest.approx({"QQQ": 0.2, "VTI": 0.35, "VXUS": 0.35})


def test_a_sleeve_move_gives_what_it_frees_to_the_core():
    baskets = {"core": {"VTI": 1.0}}
    contrib = {"s1": {"QQQ": 0.2}, "s2": {"SOXL": 0.1}}
    after = pv.target_after({"apply": {"kind": "sleeve_move", "book": {"s1": 10.0}}},
                            now_target={}, sleeve_contrib=contrib, core_basket_of=baskets.get,
                            core_id="core", core_pct=0.6,
                            sleeve_target_of=lambda sid, pct: {"QQQ": pct / 100.0})
    # s1 20% -> 10%, s2 10% -> removed: 20 points go to the core.
    assert after == pytest.approx({"QQQ": 0.1, "VTI": 0.8})


# ---------------------------------------------------------------- Today

def _card(cid, kind, **apply):
    return {"id": cid, "title": cid, "apply": {"kind": kind, **apply}}


def test_inside_the_month_a_plan_card_waits_and_a_routine_card_does_not():
    cards = [_card("core", "frontier_core", strategy_id="grow_quality"),
             _card("goal", "set_plan", fields={"target_roi_pct": 25}),
             _card("trim", "trim", ticker="VTI", shares=1.0, rule_type="rebalance_band")]
    out = tt.gate(cards, now=NOW, decisions=[], open_hours=168, cooldown_days=0, budget_x=0,
                  reshape={"active": True, "days_since": 6, "min_days": 30, "next_at": "2026-12-31T00:00:00+00:00"})
    held = {c["id"]: c["ticket_hold"] for c in out["held"]}
    assert set(held) == {"core"} and held["core"]["reason"] == "reshape"
    assert "Accept it here to change it anyway" in held["core"]["why"]
    assert {c["id"] for c in out["shown"]} == {"goal", "trim"}


def test_the_turnover_budget_does_not_hold_a_plan_change():
    cards = [_card("resize", "frontier_resize", resizes=[]),
             _card("trim", "trim", ticker="VTI", shares=1.0, rule_type="rebalance_band")]
    out = tt.gate(cards, now=NOW, decisions=[], open_hours=168, cooldown_days=0, budget_x=4.0,
                  nav=1000.0, quarter_turnover_ils=10000.0, reshape={"active": False})
    assert [c["id"] for c in out["held"]] == ["trim"]
    assert out["held"][0]["ticket_hold"]["reason"] == "budget"


# ---------------------------------------------------------------- the routes

def _seed(c):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "VTI", "market": "NYSE", "asset_class": "Equities", "depth": 1,
         "spot_price": 300.0, "listing_price": 300.0, "quantity": 10.0,
         "cost_basis": 250.0, "expected_return_pct": 7, "volatility_pct": 15}]})


def test_a_second_change_inside_the_month_is_refused_and_an_override_is_recorded(monkeypatch):
    monkeypatch.setattr(pv, "MIN_DAYS", 30)
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            first = c.post("/api/v1/plan/core", json={"strategy_id": "grow_quality"})
            second = c.post("/api/v1/plan/core", json={"strategy_id": "grow_diversified"})
            same_goal = c.put("/api/v1/plan", json={"target_roi_pct": 25})
            forced = c.post("/api/v1/plan/core?override=true", json={"strategy_id": "grow_diversified"})
            v = c.get("/api/v1/plan/versions").json()
    finally:
        logging.disable(logging.NOTSET)
    assert first.status_code == 200 and first.json().get("ok"), first.text
    assert second.status_code == 409 and second.json()["detail"]["refused"] == "RESHAPE_COOLDOWN"
    assert second.json()["detail"]["cooldown"]["days_since"] == 0
    assert same_goal.status_code == 200, "a goal field is not a plan change"
    assert forced.status_code == 200 and forced.json().get("ok"), forced.text
    rows = v["versions"]
    assert [r["source"] for r in rows] == ["route:set_core", "route:set_core", "baseline"]
    assert [r["override"] for r in rows] == [True, False, False]
    assert rows[0]["current"] and rows[0]["intent"]["core"] == "grow_diversified"
    assert rows[2]["intent"]["core"] is None                    # the plan before the first change
    assert v["cooldown"]["active"] and v["min_days"] == 30


def test_a_change_no_path_reported_is_still_recorded():
    import asyncio

    from sqlalchemy import select

    async def _go():
        from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
        from sqlalchemy.pool import NullPool

        from app.core.config import get_settings
        from app.models.tables import PlanVersion, User
        from app.services import sleeve_service as sv
        eng = create_async_engine(get_settings().database_url, poolclass=NullPool)
        try:
            async with async_sessionmaker(eng, expire_on_commit=False)() as s:
                user = (await s.execute(select(User))).scalars().first()
                await pv.observe(s, user)
                await sv.set_core(s, user, "grow_quality")       # straight to the primitive
                await s.commit()
                again = await pv.observe(s, user)
                await s.commit()
                rows = (await s.execute(select(PlanVersion).where(PlanVersion.subject == user.email)
                                        .order_by(PlanVersion.created_at))).scalars().all()
                return again, [(r.source, (r.intent or {}).get("core")) for r in rows]
        finally:
            await eng.dispose()

    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
        again, rows = asyncio.run(_go())
    finally:
        logging.disable(logging.NOTSET)
    assert again is not None
    assert rows == [("baseline", None), ("observed", "grow_quality")]


@pytest.mark.asyncio
async def test_accepting_a_plan_card_that_waited_is_the_override(own_session, monkeypatch):
    from sqlalchemy import select

    import app.services.recommendations as rr
    from app.models.tables import PlanVersion, User

    card = {"id": "rec_pv01", "title": "Switch your objective to Balanced", "dimension": "plan",
            "apply": {"kind": "set_plan", "fields": {"objective": "Grow"}},
            "ticket_hold": {"reason": "reshape", "why": "...", "until": None}}

    async def _built(session, user, **kw):
        return {"recommendations": [], "ticket": {"held": [card]}}

    monkeypatch.setattr(rr, "build_recommendations", _built)
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            async with own_session() as s:
                user = (await s.execute(select(User))).scalars().first()
                await pv.observe(s, user)
                await s.commit()
                await rr.apply_recommendation(s, user, "rec_pv01")
                rows = (await s.execute(select(PlanVersion).where(PlanVersion.subject == user.email)
                                        .order_by(PlanVersion.created_at))).scalars().all()
    finally:
        logging.disable(logging.NOTSET)
    assert [(r.source, r.override, (r.intent or {}).get("objective")) for r in rows] == [
        ("baseline", False, "Balanced"), ("card:set_plan", True, "Grow")]
    assert rows[1].note.startswith("Switch your objective")
