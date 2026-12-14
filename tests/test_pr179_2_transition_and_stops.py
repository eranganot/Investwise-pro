"""PR 179.2 (D161): a big move is done in steps, a plan switch is not budget-blocked, and stop
widths change with the plan or monthly.

The 2026-12-06 review: realigns moved ~54x the book in a quarter, and SMH's trailing stop was
set 12 times (24.9%..90%) by cards that re-solved it every few days. These tests pin the
per-ticket cap (card and Accept agree), the transition's exemption from the turnover budget,
and the stop-width cadence -- with a card that adds a missing stop never held.

Not financial advice.
"""
import os
from datetime import datetime, timedelta, timezone

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import core_realign  # noqa: E402
from app.services import trade_ticket as tt  # noqa: E402

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


# ---------------------------------------------------------------- the step

def _plan():
    return {"ok": True, "legs": [
        {"action": "sell", "ticker": "XLE", "ils": 600.0, "full_exit": True, "why": "not in the core's basket"},
        {"action": "buy", "ticker": "VXUS", "ils": 400.0, "wanted_ils": 400.0, "why": "to reach its leg"}],
        "sells_ils": 600.0, "sleeve_trim_ils": 0.0, "cash_used_ils": 0.0, "buys_ils": 400.0,
        "tax_ils": 30.0, "to_cash_ils": 170.0}


def test_a_big_realign_moves_a_fifth_of_the_book_in_one_ticket():
    out = core_realign.cap_step(_plan(), 400.0)               # 20% of a 2,000 book
    assert out["step"] == {"fraction": 0.4, "this_ticket_ils": 400.0, "whole_move_ils": 1000.0,
                           "left_ils": 600.0}
    sell, buy = out["legs"]
    assert sell["ils"] == 240.0 and sell["full_exit"] is False and "this ticket" in sell["why"]
    assert buy["ils"] == 160.0
    assert (out["sells_ils"], out["buys_ils"], out["tax_ils"], out["to_cash_ils"]) == (240.0, 160.0, 12.0, 68.0)
    assert out["sells_ils"] + out["buys_ils"] == pytest.approx(400.0)


def test_a_small_realign_is_untouched():
    p = _plan()
    assert core_realign.cap_step(p, 1000.0) is p
    assert core_realign.cap_step(p, 0.0) is p                 # 0 = off


def _pos(ticker, qty, price=100.0, cls="Equities"):
    return {"ticker": ticker, "market": "NASDAQ", "asset_class": cls, "depth": 3,
            "spot_price": price, "listing_price": price, "quantity": qty,
            "cost_basis": 100.0, "expected_return_pct": 8, "volatility_pct": 20}


@pytest.fixture
def quotes(monkeypatch):
    from types import SimpleNamespace as NS

    from app.providers import registry
    from app.services import pricing_service, strategy_service

    def _q(tk):
        return NS(ticker=(tk or "").upper(), price=100.0, currency="USD", market="NASDAQ")
    for mod in (registry, pricing_service, strategy_service):
        monkeypatch.setattr(mod, "guarded_quote", _q, raising=False)


def test_the_card_and_its_accept_move_the_same_capped_amount(quotes, monkeypatch):
    import app.services.recommendations as rr
    from tests._cards import all_cards
    monkeypatch.setattr(rr, "REALIGN_STEP_PCT", 20.0)
    with TestClient(m.app) as c:
        c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
            _pos("VTI", 40.0), _pos("QQQ", 20.0), _pos("XLE", 20.0), _pos("XLF", 20.0)]})
        c.post("/api/v1/recommendations/restore")
        c.post("/api/v1/recommendations/restore-completed")
        assert c.post("/api/v1/plan/core", json={"strategy_id": "grow_diversified"}).status_code == 200
        nav = 100 * 100.0 * 3.71       # 100 shares at 100 USD, the test FX table's 3.71
        core = [x for x in all_cards(c.get("/api/v1/recommendations").json())
                if (x.get("apply") or {}).get("kind") == "core_to_basket"]
        assert core, "the core holds XLE and XLF; there must be a core card"
        step = core[0]["meta"]["plan"].get("step")
        assert step and step["this_ticket_ils"] == pytest.approx(0.2 * nav, rel=0.01), core[0]["meta"]["plan"]
        assert "the rest comes in a later ticket" in core[0]["impact"]
        r = c.post(f"/api/v1/recommendations/{core[0]['id']}/accept")
        assert r.status_code == 200, r.text
        j = r.json()
        moved = (sum(float(x.get("value_ils") or 0) for x in j.get("sold") or [])
                 + sum(float(x.get("value_ils") or 0) for x in j.get("bought") or [] if isinstance(x, dict)))
        assert moved <= 0.2 * nav * 1.02, j
        pos = {p["ticker"]: p for p in c.get("/api/v1/portfolio").json()["positions"]}
        assert {"XLE", "XLF"} & set(pos), "a capped step sells part of the off-basket names, not all"


# ---------------------------------------------------------------- the budget

def _card(cid, kind, **apply):
    return {"id": cid, "title": cid, "apply": {"kind": kind, **apply}}


def test_after_a_plan_change_its_realign_is_not_held_by_the_budget():
    cards = [_card("realign", "core_to_basket", objective="Grow"),
             _card("trim", "trim", ticker="VTI", shares=1.0, rule_type="rebalance_band")]
    kw = dict(now=NOW, decisions=[], open_hours=168, cooldown_days=0, budget_x=4.0, nav=1000.0,
              quarter_turnover_ils=10000.0)
    after_change = tt.gate([dict(x) for x in cards], reshape={"active": True}, **kw)
    assert [c["id"] for c in after_change["held"]] == ["trim"]
    no_change = tt.gate([dict(x) for x in cards], reshape={"active": False}, **kw)
    assert sorted(c["id"] for c in no_change["held"]) == ["realign", "trim"]


# ---------------------------------------------------------------- stop widths

def test_a_card_that_only_re_sets_stops_waits_a_month():
    widen = _card("one_exit", "protection_plan", edit=[{"rule_id": "r1", "ticker": "SMH", "to_level": 55.6}],
                  delete=[], create=[])
    add = _card("one_exit_add", "protection_plan", edit=[{"rule_id": "r1", "ticker": "SMH", "to_level": 55.6}],
                delete=[], create=[{"ticker": "QQQ", "rule_type": "trailing_stop", "level": 20.0}])
    retune = _card("retune", "frontier_rules", pause_rule_ids=[], widen=[{"rule_id": "r2", "to": 40.0}])
    last = (NOW - timedelta(days=9)).isoformat()
    out = tt.gate([widen, add, retune], now=NOW, decisions=[], open_hours=168,
                  stops={"last_change_at": last, "plan_changed_since": False, "min_days": 30})
    held = {c["id"]: c["ticket_hold"] for c in out["held"]}
    assert set(held) == {"one_exit", "retune"}
    assert held["one_exit"]["reason"] == "stop_cadence"
    assert held["one_exit"]["until"].startswith((NOW + timedelta(days=21)).date().isoformat())
    assert [c["id"] for c in out["shown"]] == ["one_exit_add"]          # protection first


def test_a_plan_change_or_a_month_lets_stops_be_re_set():
    widen = _card("one_exit", "protection_plan", edit=[{"rule_id": "r1"}], delete=[], create=[])
    for stops in ({"last_change_at": (NOW - timedelta(days=9)).isoformat(), "plan_changed_since": True, "min_days": 30},
                  {"last_change_at": (NOW - timedelta(days=31)).isoformat(), "plan_changed_since": False, "min_days": 30},
                  {"last_change_at": None, "plan_changed_since": False, "min_days": 30},
                  {"last_change_at": (NOW - timedelta(days=1)).isoformat(), "plan_changed_since": False, "min_days": 0}):
        out = tt.gate([dict(widen)], now=NOW, decisions=[], open_hours=168, stops=stops)
        assert not out["held"], stops


@pytest.mark.asyncio
async def test_the_last_width_change_is_read_from_the_cards_own_rule_events(own_session):
    from sqlalchemy import select

    from app.models.tables import PlanVersion, RuleEvent, User
    with TestClient(m.app) as c:
        c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [_pos("SMH", 5.0)]})
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        t_card = NOW - timedelta(days=5)
        s.add(RuleEvent(subject=user.email, rule_id="r1", ticker="SMH", rule_type="trailing_stop",
                        title="Set by 'One exit per holding': SMH trailing stop 55.6%", outcome="edited",
                        outcome_at=t_card, action={"by": "card", "card": "rec_protection_one_exit"}))
        s.add(RuleEvent(subject=user.email, rule_id="r1", ticker="SMH", rule_type="trailing_stop",
                        title="Paused by you: SMH trailing stop", outcome="paused",
                        outcome_at=NOW - timedelta(days=1), action={"by": "you"}))
        await s.commit()
        st = await tt.stop_changes(s, user)
        assert st["last_change_at"].startswith(t_card.date().isoformat()) and not st["plan_changed_since"]
        s.add(PlanVersion(subject=user.email, fingerprint="x", source="route:set_core",
                          created_at=NOW - timedelta(days=2)))
        await s.commit()
        assert (await tt.stop_changes(s, user))["plan_changed_since"] is True
