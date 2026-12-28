"""PR 180.3 (D164): the optimiser treats the drawdown budget as a hard limit and shows what
breaking it would buy.

Owner, 2026-12-06: the 20% drawdown budget wins over the 30%/yr goal. Owner, 2026-12-07:
"Hard limit, show the cost". Production that day: the book's worst fall at the goal's bar
was 38.5% (SPY 18.7%) -- over the budget -- so the reviewer's first job is a book back
inside it, whatever that does to the goal's chance.

Not financial advice.
"""
import pytest

from app.services import book_optimizer as bo
from tests.test_c29_the_book_vs_spy_review import BEFORE
from tests.test_pr136b_optimizer_card import VOL


def _row(p, amount, fall, roi=5.0, halve=0.5):
    return {"p_goal_pct": p, "p_halve_pct": halve, "amount_at_confidence": amount,
            "roi_at_confidence_pct": roi, "worst_fall_at_bar_pct": fall}


def _j(b, a, budget=20.0):
    return bo._judge_budget(b, a, budget, bo._judge(b, a, 1.0))


# ---------------------------------------------------------------- the judge

def test_inside_the_budget_a_change_that_breaks_it_is_never_offered():
    j = _j(_row(10.0, 30000.0, 18.0), _row(14.0, 33000.0, 24.0))
    assert j["tier"] == 0 and j["over_budget"] and not j["material"] and j["goal_pts"] == 4.0
    ok = _j(_row(10.0, 30000.0, 18.0), _row(14.0, 33000.0, 19.5))
    assert ok["tier"] == 2 and ok["material"] and not ok["over_budget"]


def test_over_the_budget_getting_back_inside_comes_first_whatever_the_goal():
    b = _row(9.2, 30000.0, 38.5)
    inside = _j(b, _row(4.0, 26000.0, 19.0))                     # costs 5 points of goal chance
    closer = _j(b, _row(9.0, 29500.0, 30.0))
    goal_only = _j(b, _row(12.0, 31000.0, 38.7))                # the fall barely moves: _judge stands
    deeper = _j(b, _row(15.0, 34000.0, 45.0))
    assert inside["tier"] == 3 and inside["material"] and inside["basis"] == "budget"
    assert closer["tier"] == 2.5 and closer["material"]
    assert goal_only["tier"] == 2 and not goal_only["over_budget"]
    assert deeper["tier"] == 0 and deeper["over_budget"]
    order = sorted([("inside", inside), ("closer", closer), ("goal", goal_only)],
                   key=lambda x: tuple(x[1]["key"]), reverse=True)
    assert [n for n, _ in order] == ["inside", "closer", "goal"]
    nearer = _j(b, _row(9.0, 29500.0, 25.0))
    assert tuple(nearer["key"]) > tuple(closer["key"]), "the smaller fall first"


def test_no_budget_or_no_fall_leaves_the_goal_ranking_alone():
    b, a = _row(10.0, 30000.0, 18.0), _row(14.0, 33000.0, 40.0)
    assert _j(b, a, budget=None) == {**bo._judge(b, a, 1.0), "over_budget": False, "fall_pts": None}
    no_fall = {k: v for k, v in a.items() if k != "worst_fall_at_bar_pct"}
    assert _j(b, no_fall)["tier"] == 2


# ---------------------------------------------------------------- the review

def _single(kind, sleeve, book, b, a, budget=20.0):
    j = _j(b, a, budget)
    return {"kind": kind, "sleeve": sleeve, "book": book, "basis": j["basis"], "gain": j["amount_ils"],
            "goal_pts": j["goal_pts"], "tier": j["tier"], "key": list(j["key"]), "material": bool(j["material"]),
            "over_budget": bool(j.get("over_budget")), "fall_pts": j.get("fall_pts"), "within_halving": True,
            "before": b, "after": a}


def test_over_budget_the_review_leads_with_the_way_back_and_lists_what_breaking_it_buys():
    held = _row(9.2, 30000.0, 38.5)
    singles = [_single("remove", VOL, {}, held, _row(6.0, 27000.0, 31.0)),            # closer
               _single("add", "div_dbmf", {VOL: 35.0, "div_dbmf": 15.0}, held, _row(11.0, 31000.0, 41.0)),  # deeper
               _single("remove_all", None, {}, held, _row(3.0, 25000.0, 17.0))]        # back inside
    rv = bo._review(singles, [], {VOL: 35.0}, {VOL: 35.0}, {**BEFORE, **held, "ok": True}, None, None,
                    1.0, budget=20.0)
    assert rv["held_over_budget"] and rv["drawdown_budget_pct"] == 20.0
    assert [(o["move"], o["sleeve"]) for o in rv["options"]] == [("remove_all", None), ("remove", VOL)]
    assert [(x["move"], x["goal_pts"]) for x in rv["over_budget"]] == [("add", 1.8)]
    assert rv["over_budget"][0]["worst_fall_at_bar_pct"] == 41.0


def test_inside_the_budget_all_core_is_still_only_said():
    held = _row(9.2, 30000.0, 15.0)
    singles = [_single("remove_all", None, {}, held, _row(3.0, 25000.0, 10.0)),
               _single("add", "div_dbmf", {VOL: 35.0, "div_dbmf": 15.0}, held, _row(14.0, 33000.0, 19.0))]
    rv = bo._review(singles, [], {VOL: 35.0}, {VOL: 35.0}, {**BEFORE, **held, "ok": True}, None, None,
                    1.0, budget=20.0)
    assert not rv["held_over_budget"]
    assert [(o["move"], o["sleeve"]) for o in rv["options"]] == [("add", "div_dbmf")]
    assert rv["all_core"]["worst_fall_at_bar_pct"] == 10.0


@pytest.mark.asyncio
async def test_the_card_says_the_book_is_over_its_budget(own_session):
    from sqlalchemy import select

    from app.models.tables import User
    held = _row(9.2, 30000.0, 38.5)
    singles = [_single("remove", VOL, {}, held, _row(6.0, 27000.0, 31.0)),
               _single("add", "div_dbmf", {VOL: 35.0, "div_dbmf": 15.0}, held, _row(11.0, 31000.0, 41.0))]
    rv = bo._review(singles, [], {VOL: 35.0}, {VOL: 35.0}, {**BEFORE, **held, "ok": True}, None, None,
                    1.0, budget=20.0)
    r = {"review": rv, "before": held, "on_track_pct": 70.0, "halve_limit_pct": 1.0, "as_of": "2026-12-08"}
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        if user is None:
            from app.services.feed_service import ensure_superadmin
            user = await ensure_superadmin(s)
        cards = await bo._review_card(s, user, r, {VOL: 35.0})
    c = cards[0]
    # PR 183 (D167): `budget` here is the hard limit; the words say "limit".
    assert c["title"] == "Your book's worst fall (38.5%) is over your 20% drawdown limit"
    assert c["severity"] == "HIGH"
    assert "past the limit it comes first" in c["why"]
    assert "Not offered, because they break the limit" in c["why"]
    assert "1.8 points of goal chance at a worst fall of 41%" in c["why"]
    assert c["apply"]["ranked"][0]["worst_fall_at_bar_pct"] == 31.0


def test_a_resize_that_deepens_the_fall_past_the_budget_is_not_offered():
    from app.services import frontier_service as fs
    assert fs.breaks_budget({"worst_fall_at_bar_pct": 18.0}, {"worst_fall_at_bar_pct": 24.0}, 20.0)
    assert fs.breaks_budget({"worst_fall_at_bar_pct": 38.5}, {"worst_fall_at_bar_pct": 41.0}, 20.0)
    assert not fs.breaks_budget({"worst_fall_at_bar_pct": 38.5}, {"worst_fall_at_bar_pct": 30.0}, 20.0), \
        "a book over budget may be moved closer"
    assert not fs.breaks_budget({"worst_fall_at_bar_pct": 15.0}, {"worst_fall_at_bar_pct": 19.0}, 20.0)
    assert not fs.breaks_budget({"worst_fall_at_bar_pct": 15.0}, {"worst_fall_at_bar_pct": 40.0}, 0.0)
    assert not fs.breaks_budget({}, {"worst_fall_at_bar_pct": 40.0}, 20.0)
