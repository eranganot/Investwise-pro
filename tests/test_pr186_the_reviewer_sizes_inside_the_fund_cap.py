"""PR 186 (BACKLOG C49): the reviewer never sizes a sleeve past what its 2x/3x fund may be held at.

Live 2026-12-24 19:42 UTC, hours after PR 184 capped one 3x fund at 15% of the book: the book
review's best option read "Add 3x Nasdaq Trend to Cash at 35%". Root cause (PROVEN, read in
`goal_solve` and reproduced below): the goal model's upper bound for every sleeve was the
plan's concentration cap alone (35% on the owner's plan), and `candidates` sized an add at the
catalogue default -- neither knew a fund cap existed. Accepting it would have set a 35% sleeve
that the plan manages to 15% TQQQ with 20 points in the core: the card's goal chance and worst
fall described a book the app would not hold.

Not financial advice.
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402

from app.services import book_optimizer as bo  # noqa: E402
from app.services import leveraged_ceiling as lc  # noqa: E402

CASH3X, BRAKE, VOLT, GOLD2X, RP2X, QM5 = ("btm_tqqq_trend_cash", "btm_tqqq_trend_vol_brake", "btm_vol_target_tqqq",
                                         "div_2x_gold_trend", "div_2x_trend_risk_parity", "r2_quality_momentum_5")


@pytest.fixture
def cap(monkeypatch):
    monkeypatch.setattr(lc, "FUND_CAP_3X_PCT", 15.0)


def test_a_sleeve_is_as_large_as_its_fund_may_be_held(cap):
    assert lc.sleeve_cap_pct(CASH3X) == 15.0                    # all TQQQ, a 3x fund
    assert lc.sleeve_cap_pct(GOLD2X) == 22.5                    # all UGL, a 2x fund
    assert lc.sleeve_cap_pct(RP2X) == 67.5                      # a third each in three 2x funds
    assert lc.sleeve_cap_pct(QM5) is None                       # no 2x/3x fund


def test_two_sleeves_in_one_fund_share_its_cap(cap):
    assert lc.sleeve_cap_pct(BRAKE, {CASH3X: 10.0}) == 5.0      # 15 less the 10 already asked of TQQQ
    assert lc.sleeve_cap_pct(BRAKE, {CASH3X: 15.0}) == 0.0
    assert lc.sleeve_cap_pct(BRAKE, {GOLD2X: 35.0}) == 15.0     # another fund: no claim on TQQQ
    assert lc.sleeve_cap_pct(GOLD2X, {RP2X: 30.0}) == 12.5      # risk parity holds 10 points of UGL


def test_no_cap_per_fund_no_cap_per_sleeve():
    assert lc.FUND_CAP_3X_PCT == 0.0                            # the suite's default (conftest)
    assert lc.sleeve_cap_pct(CASH3X) is None


def test_the_reviewer_adds_a_leveraged_sleeve_at_no_more_than_the_cap(cap):
    """On f3d2a39..1460124 `btm_vol_target_tqqq` was proposed at its catalogue 25%."""
    adds = {c["sleeve"]: c["book"][c["sleeve"]] for c in bo.candidates({GOLD2X: 35.0, QM5: 24.0}, None)
            if c["kind"] == "add"}
    assert adds[VOLT] == 15.0, adds
    assert adds[CASH3X] == 15.0
    # and with one TQQQ sleeve held at the cap, another is not proposed at all
    more = {c["sleeve"] for c in bo.candidates({CASH3X: 15.0}, None) if c["kind"] == "add"}
    assert BRAKE not in more and VOLT not in more


def test_without_the_cap_the_catalogue_size_stands():
    adds = {c["sleeve"]: c["book"][c["sleeve"]] for c in bo.candidates({}, None) if c["kind"] == "add"}
    assert adds[VOLT] == 25.0


def test_the_goal_model_cannot_size_a_3x_sleeve_past_its_fund(cap):
    """The live 35%: the solver's ceiling for a sleeve was the concentration cap alone."""
    import numpy as np
    src = open("app/services/frontier_service.py", encoding="utf-8").read()
    assert "np.minimum(sleeve_cap_pct, _fund_caps)" in src
    # the bound itself, as `goal_solve` builds it: a new 3x sleeve, a held 2x one above its cap, a plain one
    ids, now, conc = [CASH3X, GOLD2X, QM5], {CASH3X: 0.0, GOLD2X: 35.0, QM5: 24.0}, 35.0
    now_s = np.array([now[s] / 100.0 for s in ids])
    caps = np.array([(lc.sleeve_cap_pct(s, now) if lc.sleeve_cap_pct(s) is not None else 1e9) for s in ids])
    upper = np.maximum(now_s, np.minimum(conc, caps) / 100.0)
    assert upper.tolist() == pytest.approx([0.15, 0.35, 0.35])   # 3x: 15, not 35; held gold keeps its 35


@pytest.mark.asyncio
async def test_the_card_says_when_a_held_sleeve_is_scored_past_its_cap(own_session, cap):
    """The owner's 2x Gold Trend: chosen 35%, its fund held to 22.5%."""
    from sqlalchemy import select

    from app.models.tables import User
    held = {"p_goal_pct": 3.0, "p_halve_pct": 0.4, "amount_at_confidence": 25605.0, "roi_at_confidence_pct": 7.0,
            "worst_fall_at_bar_pct": 18.0, "p_beat_benchmark_pct": 55.0}
    after = {**held, "p_goal_pct": 6.0, "amount_at_confidence": 27000.0}
    bench = {"ticker": "SPY", "name": "the S&P 500", "amount_at_confidence": 28000.0, "roi_at_confidence_pct": 6.6}
    j = bo._judge(held, after, 1.0)
    single = {"kind": "add", "sleeve": CASH3X, "book": {GOLD2X: 35.0, CASH3X: 15.0}, "basis": j["basis"],
              "gain": j["amount_ils"], "goal_pts": j["goal_pts"], "tier": j["tier"], "key": list(j["key"]),
              "material": True, "over_budget": False, "fall_pts": None, "within_halving": True,
              "before": {k: held.get(k) for k in bo._ROW_KEYS}, "after": {k: after.get(k) for k in bo._ROW_KEYS}}
    rv = bo._review([single], [], {GOLD2X: 35.0}, {GOLD2X: 35.0}, {**held, "benchmark": bench, "ok": True},
                    None, None, 1.0, budget=None)
    r = {"review": rv, "before": held, "on_track_pct": 70.0, "halve_limit_pct": 1.0, "as_of": "2026-12-25"}
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        if user is None:
            from app.services.feed_service import ensure_superadmin
            user = await ensure_superadmin(s)
        over = await bo._review_card(s, user, r, {GOLD2X: 35.0})
        inside = await bo._review_card(s, user, r, {GOLD2X: 22.5})
    assert ("2x Gold Trend is set to 35% but its fund is held to 22.5% of the book" in over[0]["why"]
            and "these numbers score it at 35%" in over[0]["why"])
    assert "is held to" not in inside[0]["why"]
