"""PR 170: a sleeve ADDED after the goal solve left the old chance labelled current.

Live, 2026-11-30/12-01: the 04:10 UTC solve covered `[2x Gold 35%]`. At ~09:40 UTC
the owner added Trend-Filtered Leveraged Nasdaq at 35% and funded it. Until the
next nightly solve the Plan tab read "0.1% chance" with `goal_chance.current: true`
(18.6 hours old) -- the chance of a book that no longer existed. A re-solve read 3.0%.

`goal_stale_reason` looped over the VERDICT's sleeves and compared each with the
live size: a sleeve resized or removed was caught, a sleeve added was never looked
at. Now every live sleeve must be in the solve -- or in its `excluded` list, where
a solve records a sleeve it could not model, so such a book does not read stale
forever. Not financial advice.
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from tests.test_frontier_goal import _goal_verdict, _seed  # noqa: E402
from tests.test_frontier_resize import _store_verdict  # noqa: E402

HEADLINE = {"basis": "rules", "p_goal_pct": 0.1, "without_rules_pct": 0.1}
ADDED = "div_2x_gold_trend"


def _chance(c):
    return c.get("/api/v1/plan").json().get("goal_chance") or {}


async def test_a_verdict_for_the_same_sleeves_is_current(own_session):
    with TestClient(m.app) as c:
        cur = _seed(c, 10)
        await _store_verdict(own_session, _goal_verdict(cur, headline=HEADLINE))
        g = _chance(c)
        assert g.get("current") is True, g


async def test_a_sleeve_added_since_the_solve_makes_the_chance_stale(own_session):
    with TestClient(m.app) as c:
        cur = _seed(c, 10)
        await _store_verdict(own_session, _goal_verdict(cur, headline=HEADLINE))
        assert c.post(f"/api/v1/strategies/{ADDED}/apply?sleeve_pct=15").json().get("ok")
        g = _chance(c)
        # On HEAD: current True, stale_reason None.
        assert g.get("current") is False and g.get("stale_reason") == "SLEEVES_CHANGED", g
        assert "sleeves changed" in g["stale_text"]
        assert g["p_goal_pct"] == 0.1    # still quoted, labelled -- not withheld (D96)


async def test_a_sleeve_the_solve_could_not_model_does_not_make_it_stale_forever(own_session):
    with TestClient(m.app) as c:
        cur = _seed(c, 10)
        assert c.post(f"/api/v1/strategies/{ADDED}/apply?sleeve_pct=15").json().get("ok")
        await _store_verdict(own_session, _goal_verdict(
            cur, headline=HEADLINE,
            excluded=[{"id": ADDED, "reason": "NO_PRICE_HISTORY", "tickers": ["UGL"]}]))
        g = _chance(c)
        assert g.get("current") is True, g
