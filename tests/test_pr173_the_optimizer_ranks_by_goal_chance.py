"""PR 173 (D152, owner 2026-12-02: "fix it"): the book optimiser ranks by goal chance again.

Seen live: the night after the owner set Gold 35 / QM5 24 / Semis 10, the 05:11 run
proposed going back to a TQQQ book. Its first step removed the Semis sleeve, taking the
goal chance 2.9% -> 0.0% for ~1,014 more at the 65% bar (D130 ranked by that amount), and
the review card drew each option's arrow from another solve's baseline (C43). These tests
replay those numbers.

Not financial advice.
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import book_optimizer as bo  # noqa: E402
from tests.test_pr136a_book_optimizer import _book as _plan_book  # noqa: E402
from tests.test_pr136b_optimizer_card import VOL, _book, _cards, _store  # noqa: E402

GOLD, QM, SEMIS, TQQQ = "div_2x_gold_trend", "r2_quality_momentum_5", "btm_trend_soxl", "btm_trend_tqqq"


def _row(p, amount, halve=1.3, roi=6.7):
    return {"p_goal_pct": p, "p_halve_pct": halve, "amount_at_confidence": amount, "roi_at_confidence_pct": roi}


# --------------------------------------------------------------------------- #
# the verdict (pure), on the live step
# --------------------------------------------------------------------------- #
def test_the_live_step_that_cost_the_goal_chance_is_refused():
    """Step 1 of the 05:11 run: remove Semis, 2.9% -> 0.0%, +1,014 at the bar (+3.7%)."""
    j = bo._judge(_row(2.9, 27502.0), _row(0.0, 28516.0, 0.2, 6.8), 0.5)
    assert j["tier"] == 0 and not j["material"], "a change that costs 2.9 points of goal chance is never offered"
    assert j["amount_pct"] > bo._amount_step_pct(), "...even though it clears the old 2% amount bar (D130)"


def test_a_goal_chance_gain_beats_any_amount_and_a_flat_chance_falls_back_to_the_amount():
    up = bo._judge(_row(10.0, 29000.0), _row(11.5, 29100.0), 1.0)
    flat_rich = bo._judge(_row(10.0, 29000.0), _row(10.2, 31000.0), 1.0)
    flat_poor = bo._judge(_row(10.0, 29000.0), _row(10.2, 29300.0), 1.0)
    small_drop = bo._judge(_row(10.0, 29000.0), _row(9.4, 31000.0), 1.0)
    assert up["material"] and up["tier"] == 2
    assert flat_rich["material"] and flat_rich["tier"] == 1 and flat_rich["basis"] == "amount"
    assert not flat_poor["material"], "1% at the bar is under the 2% tie-break"
    assert small_drop["material"] and small_drop["tier"] == 1, "0.6 points is inside the noise band"
    assert up["key"] > flat_rich["key"] > small_drop["key"]


def test_without_the_amount_only_the_goal_chance_counts():
    a = {"p_goal_pct": 5.0}
    assert bo._judge(a, {"p_goal_pct": 6.5}, 1.0)["material"]
    assert not bo._judge(a, {"p_goal_pct": 5.5}, 1.0)["material"]


# --------------------------------------------------------------------------- #
# the search, on a stand-in scorer shaped like the live book
# --------------------------------------------------------------------------- #
def _live_like(goal: dict, amount: dict, *, base_goal=2.9, base_amount=27502.0):
    async def fake(session, user, books, *, extra_sleeves=None, nominal_nav=None, full=False):
        out = []
        for b in books:
            p = max(0.0, base_goal + sum(goal.get(s, 0.0) for s in b))
            amt = base_amount + sum(amount.get(s, 0.0) for s in b)
            out.append({"ok": True, "p_goal_pct": p, "p_halve_pct": 1.0, "median": 1.0, "growth_cagr_pct": 1.0,
                        "amount_at_confidence": amt, "roi_at_confidence_pct": amt / 4000.0, "proposed": {}})
        return {"ok": True, "scores": out}
    return fake


async def test_the_optimiser_never_trades_goal_chance_for_the_amount_at_the_bar(own_session, monkeypatch):
    from app.services import frontier_service as fs
    from app.services.feed_service import ensure_superadmin
    # Semis held: removing it adds 1,014 at the bar and costs 2.9 points (live). div_dbmf adds 1.2 points.
    monkeypatch.setattr(fs, "score_books", _live_like({SEMIS: 2.9, "div_dbmf": 1.2}, {SEMIS: -1014.0}))
    await _plan_book(own_session, {GOLD: 35.0, QM: 24.0, SEMIS: 10.0})
    async with own_session() as s:
        out = await bo.optimize(s, await ensure_superadmin(s))
    kinds = [(x["kind"], x["sleeve"]) for x in out["steps"]]
    assert ("remove", SEMIS) not in kinds
    assert kinds and kinds[0] == ("add", "div_dbmf"), "the step that raises the goal chance wins"
    assert all(x["goal_pts"] >= out["min_step_pts"] for x in out["steps"])
    assert not [o for o in out["review"]["options"] if o.get("sleeve") == SEMIS], \
        "the card never offers the change that cost the goal chance"
    for o in out["review"]["options"]:
        assert o["before"]["p_goal_pct"] is not None, "every option carries its own baseline"


# --------------------------------------------------------------------------- #
# the card: arrows from the option's own solve, and the rules it was measured on
# --------------------------------------------------------------------------- #
BM = {"ticker": "SPY", "label": "the S&P 500", "amount_at_confidence": 30313.0, "roi_at_confidence_pct": 8.0}


def _result(held, options, rules_fp=None):
    r = {"ok": True, "as_of": "2026-12-02T05:11:37+00:00", "starter": False, "held": held, "best": held,
         "halve_limit_pct": 30.0, "on_track_pct": 65.0, "min_step_pts": 1.0, "candidates_tried": 13,
         "steps": [], "before": {"p_goal_pct": 3.0, "p_halve_pct": 1.3}, "after": None,
         "protection": None, "core": None,
         "review": {"before": {**_row(3.0, 28452.0)}, "benchmark": BM, "options": options, "measured": 13,
                    "all_core": None, "amount_step_pct": 2.0, "min_step_pts": 1.0, "goal_drop_guard_pts": 1.0}}
    if rules_fp is not None:
        r["rules_fp"] = rules_fp
    return r


OPT = {"kind": "sleeve", "move": "add", "sleeve": "div_dbmf", "book": {VOL: 25.0, "div_dbmf": 15.0},
       "gain_ils": 700.0, "goal_pts": 1.5, "tier": 2, "key": [2, 1.5, 2.5],
       "before": _row(2.9, 27502.0), **_row(4.4, 28202.0)}


async def test_each_option_is_drawn_from_its_own_baseline_and_shows_the_goal_chance(own_session):
    with TestClient(m.app) as c:
        _book(c)
        await _store(own_session, _result({VOL: 40.0}, [OPT]))
        [card] = _cards(c)
    d = card["apply"]["ranked"][0]["detail"]
    assert d.startswith("goal chance 2.9% -> 4.4%; ")
    assert "₪27,502 -> ₪28,202 at the bar" in d, "not from the final solve's ₪28,452"
    assert "raises your goal chance by 1 points or more" in card["why"]


async def test_a_result_measured_on_rules_no_longer_armed_is_not_shown(own_session):
    import json

    from app.models.tables import KVSetting
    from app.services.feed_service import ensure_superadmin
    with TestClient(m.app) as c:
        _book(c)
        async with own_session() as s:
            fp = await bo.rules_fingerprint(s, await ensure_superadmin(s))
        await _store(own_session, _result({VOL: 40.0}, [OPT], rules_fp=fp))
        assert len(_cards(c)) == 1, "same rules: the card shows"
        async with own_session() as s:
            u = await ensure_superadmin(s)
            row = await s.get(KVSetting, bo.KV_PREFIX + u.email)
            row.value = json.dumps(_result({VOL: 40.0}, [OPT], rules_fp="0" * 16))
            await s.commit()
        assert _cards(c) == [], "measured on other rules (the SMH stop paused after the run): not shown"


def test_the_nightly_pass_applies_the_owners_thresholds():
    import inspect
    src = inspect.getsource(bo.refresh_all)
    assert "thresholds.use(" in src
