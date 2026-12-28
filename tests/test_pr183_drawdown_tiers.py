"""PR 183 (D167): a drawdown WARNING from 20% and a HARD LIMIT above 35%.

Owner, 2026-12-24: "more than 35% --> hard limit; between 20%-35% --> warning". The hard 20%
of PR 180.3 ruled out the index itself (SPY's worst fall in the ten-year backtest: 33.7%)
after the owner put beating SPY first and the drawdown limit third (D166). Live that
afternoon: "Your book's worst fall (25.6%) is over your 20% drawdown budget", four options
all cutting the sleeves to get back under 20.

Not financial advice.
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402

from app.services import book_optimizer as bo  # noqa: E402
from app.services import drawdown_budget as db  # noqa: E402
from app.services import frontier_service as fs  # noqa: E402
from app.services import thresholds  # noqa: E402

VOL = "btm_tqqq_trend_vol_brake"
BEFORE = {"p_halve_pct": 0.4, "roi_at_confidence_pct": 7.6,
          "benchmark": {"ticker": "SPY", "name": "the S&P 500", "amount_at_confidence": 28000.0,
                        "roi_at_confidence_pct": 6.6}}


@pytest.fixture
def tiers(monkeypatch):
    monkeypatch.setattr(db, "BUDGET_PCT", 20.0)
    monkeypatch.setattr(db, "LIMIT_PCT", 35.0)


def _row(goal, amount, fall):
    return {"p_goal_pct": goal, "p_halve_pct": 0.4, "amount_at_confidence": amount,
            "roi_at_confidence_pct": 7.0, "worst_fall_at_bar_pct": fall, "p_beat_benchmark_pct": 55.0}


def test_the_three_zones(tiers):
    assert db.budget_pct() == 20.0 and db.limit_pct() == 35.0
    assert db.zone(12.0) == "inside" and db.zone(20.0) == "inside"
    assert db.zone(25.6) == "warning" and db.zone(35.0) == "warning"
    assert db.zone(35.1) == "over"
    assert db.zone(None) is None
    assert db.zone(50.0, budget=0.0, limit=0.0) is None          # neither level: no zone


def test_a_limit_under_the_warning_is_read_as_the_warning(tiers, monkeypatch):
    monkeypatch.setattr(db, "LIMIT_PCT", 10.0)
    assert db.limit_pct() == 20.0
    monkeypatch.setattr(db, "LIMIT_PCT", 0.0)
    assert db.limit_pct() == 0.0 and db.guard_level() is None    # no hard limit, no guard held


def test_both_levels_are_settings(tiers):
    d = thresholds.defaults()
    assert d["drawdown_budget_pct"] == 20.0 and d["drawdown_limit_pct"] == 35.0
    assert thresholds.clean({"drawdown_limit_pct": 40}) == {"drawdown_limit_pct": 40.0}
    with pytest.raises(ValueError):
        thresholds.clean({"drawdown_limit_pct": 95})


def test_the_reviewer_ranks_by_the_goal_inside_the_warning_band(tiers):
    """The live card of 2026-12-24: the book at 25.6%. On f3d2a39 every option that cut the
    fall under 20 led, whatever it cost; now 25.6 is a warning and `_judge` stands."""
    limit = bo._budget()
    assert limit == 35.0 and bo._warn() == 20.0
    held = _row(3.0, 25605.0, 25.6)
    cut = _row(0.0, 26078.0, 14.3)                # the old "best measured": no sleeves, goal 3 -> 0
    j = bo._judge_budget(held, cut, limit, bo._judge(held, cut, 1.0))
    assert j["tier"] == 0 and j.get("basis") != "budget", j      # it costs 3 points of goal chance
    up = _row(6.0, 27000.0, 31.0)                 # more chance, deeper, still inside 35
    j = bo._judge_budget(held, up, limit, bo._judge(held, up, 1.0))
    assert j["tier"] == 2 and not j["over_budget"]
    past = _row(9.0, 29000.0, 37.0)               # past the hard limit: never offered
    j = bo._judge_budget(held, past, limit, bo._judge(held, past, 1.0))
    assert j["tier"] == 0 and j["over_budget"]


def test_a_resize_is_refused_only_past_the_hard_limit(tiers):
    assert not fs.breaks_budget({"worst_fall_at_bar_pct": 18.0}, {"worst_fall_at_bar_pct": 24.0})
    assert not fs.breaks_budget({"worst_fall_at_bar_pct": 25.6}, {"worst_fall_at_bar_pct": 33.7})
    assert fs.breaks_budget({"worst_fall_at_bar_pct": 25.6}, {"worst_fall_at_bar_pct": 36.0})


async def _card(own_session, rv, held):
    from sqlalchemy import select

    from app.models.tables import User
    r = {"review": rv, "before": held, "on_track_pct": 70.0, "halve_limit_pct": 1.0, "as_of": "2026-12-24"}
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        if user is None:
            from app.services.feed_service import ensure_superadmin
            user = await ensure_superadmin(s)
        return await bo._review_card(s, user, r, {VOL: 35.0})


def _single(kind, sleeve, book, b, a, limit):
    j = bo._judge_budget(b, a, limit, bo._judge(b, a, 1.0))
    return {"kind": kind, "sleeve": sleeve, "book": book, "basis": j["basis"], "gain": j["amount_ils"],
            "goal_pts": j["goal_pts"], "tier": j["tier"], "key": list(j["key"]), "material": bool(j["material"]),
            "over_budget": bool(j.get("over_budget")), "fall_pts": j.get("fall_pts"), "within_halving": True,
            "before": {k: b.get(k) for k in bo._ROW_KEYS}, "after": {k: a.get(k) for k in bo._ROW_KEYS}}


@pytest.mark.asyncio
async def test_in_the_warning_band_the_card_warns_and_its_title_is_not_the_drawdown(own_session, tiers):
    held = _row(3.0, 25605.0, 25.6)
    singles = [_single("add", "div_dbmf", {VOL: 35.0, "div_dbmf": 15.0}, held, _row(6.0, 27000.0, 31.0), 35.0)]
    rv = bo._review(singles, [], {VOL: 35.0}, {VOL: 35.0}, {**BEFORE, **held, "ok": True}, None, None,
                    1.0, budget=35.0)
    assert rv["tiered"] and not rv["held_over_budget"]
    assert rv["drawdown_budget_pct"] == 35.0 and rv["drawdown_warning_pct"] == 20.0
    c = (await _card(own_session, rv, held))[0]
    assert "drawdown" not in c["title"], c["title"]
    assert "above your 20% warning level, inside your 35% hard limit" in c["why"]
    assert "A warning only" in c["why"]
    assert c["apply"]["ranked"][0]["worst_fall_at_bar_pct"] == 31.0


@pytest.mark.asyncio
async def test_past_the_limit_the_card_leads_with_it(own_session, tiers):
    held = _row(9.2, 30000.0, 38.5)
    singles = [_single("remove", VOL, {}, held, _row(6.0, 27000.0, 31.0), 35.0)]
    rv = bo._review(singles, [], {VOL: 35.0}, {VOL: 35.0}, {**BEFORE, **held, "ok": True}, None, None,
                    1.0, budget=35.0)
    c = (await _card(own_session, rv, held))[0]
    assert c["title"] == "Your book's worst fall (38.5%) is over your 35% drawdown limit"
    assert c["severity"] == "HIGH"


@pytest.mark.asyncio
async def test_a_review_solved_under_the_old_hard_20_is_not_shown(own_session, tiers):
    """Stored before this build: ranked "back inside 20 first". Showing it would offer the
    very options the owner declined on 2026-12-24."""
    held = _row(3.0, 25605.0, 25.6)
    rv = {"before": held, "benchmark": BEFORE["benchmark"], "measured": 16, "drawdown_budget_pct": 20.0,
          "held_over_budget": True, "over_budget": [], "options": [
              {"kind": "sleeve", "move": "remove_all", "book": {}, "tier": 3, "key": [3, 0, 0], "goal_pts": -3.0,
               "gain_ils": 473.0, "before": held, **_row(0.0, 26078.0, 14.3)}]}
    assert await _card(own_session, rv, held) == []
