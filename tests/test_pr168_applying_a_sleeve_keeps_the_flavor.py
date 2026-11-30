"""PR 168: applying a catalogue sleeve overwrote the owner's Investment flavor.

`strategy_catalog.as_legacy_strategy` hard-codes `preferred_depth: 3` for every
catalogue strategy, and `apply_strategy` wrote it into the plan on every apply:
choose Depth 1 on Risk dials, apply a sleeve, and the plan said Depth 3 again
with nothing on screen saying why. A sleeve is one part of the book; the flavor
is a plan-wide preference only the owner sets. (A whole-book static family still
brings its own objective, risk and flavor -- that is what choosing one means.)
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


def test_applying_a_sleeve_leaves_the_flavor_the_owner_chose():
    with TestClient(app) as c:
        assert c.put("/api/v1/plan", json={"objective": "Grow", "preferred_depth": 1}).status_code < 400
        r = c.post("/api/v1/strategies/div_treasury_trend/apply?sleeve_pct=15").json()
        assert r.get("ok"), r
        assert c.get("/api/v1/plan").json()["preferred_depth"] == 1


def test_applying_a_sleeve_does_not_invent_a_flavor_when_none_was_chosen():
    with TestClient(app) as c:
        assert c.put("/api/v1/plan", json={"objective": "Grow", "preferred_depth": 0}).status_code < 400
        r = c.post("/api/v1/strategies/div_kmlm/apply?sleeve_pct=15").json()
        assert r.get("ok"), r
        assert c.get("/api/v1/plan").json()["preferred_depth"] is None
