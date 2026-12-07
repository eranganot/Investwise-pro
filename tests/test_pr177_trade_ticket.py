"""PR 177 (D158): urgent trades now, routine ones on one weekly ticket.

The 2026-12-06 trade review: 924 legs, ~54x NAV traded in a quarter; 143
ticker-days with the same ticker bought and sold; "Bring your core back"
(`rec_f6f017`) accepted 24 times since 10-23. Nothing stood between the cards
and the button. These tests pin the gate: which cards are urgent, the weekly
window in Israel time, the cooldown (same card, or a reversing ticker), and
that a held card is listed -- and still acceptable -- rather than lost.

Not financial advice.
"""
import logging
import os
from datetime import date, datetime, timezone

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import trade_ticket as tt  # noqa: E402

# 2026-12-06 is a Sunday. 17:00 UTC = 19:00 Israel (closed), 18:30 UTC = 20:30 (open).
SUN_CLOSED = datetime(2026, 12, 6, 17, 0, tzinfo=timezone.utc)
SUN_OPEN = datetime(2026, 12, 6, 18, 30, tzinfo=timezone.utc)
MON_LATE = datetime(2026, 12, 7, 21, 59, tzinfo=timezone.utc)   # 23:59 Israel, still open
TUE = datetime(2026, 12, 8, 9, 0, tzinfo=timezone.utc)
SETTINGS = {"weekday": 6, "hour": 20, "open_hours": 28, "cooldown_days": 10}


def card(cid, kind, **apply):
    return {"id": cid, "title": cid, "apply": {"kind": kind, **apply}}


# ---------------------------------------------------------------- tiers

@pytest.mark.parametrize("c,tier", [
    (card("rule_aa", "trim", ticker="SMH", shares=1, rule_type="trailing_stop"), "urgent"),
    (card("rule_bb", "sell_position", ticker="SOXL"), "urgent"),
    ({**card("x", "trim", ticker="QQQ"), "priority": {"protective": True}}, "urgent"),
    (card("rule_cc", "trim", ticker="JEPI", rule_type="rebalance_band"), "routine"),
    (card("rec_f6f017", "core_to_basket"), "routine"),
    (card("rec_cash", "redeploy_cash", legs=[{"ticker": "BIL"}]), "routine"),
    (card("rec_rule", "create_rules", rules=[]), "none"),
    (card("rec_goal", "set_plan", fields={}), "none"),
])
def test_only_protective_trades_are_urgent(c, tier):
    assert tt.tier_of(c) == tier


def test_a_card_says_which_way_it_trades():
    assert tt.card_sides(card("a", "trim", ticker="vti")) == {"VTI": "Sell"}
    assert tt.card_sides(card("b", "buy_funded", ticker="SCHD")) == {"SCHD": "Buy"}
    assert tt.card_sides(card("c", "sell_losers", tickers=["XLE", "USO"])) == {"XLE": "Sell", "USO": "Sell"}
    assert tt.card_sides(card("d", "redeploy_cash", legs=[{"ticker": "BND"}, {"ticker": "CASH"}])) == {"BND": "Buy"}
    assert tt.card_sides(card("e", "core_to_basket")) == {}, "a card that does not say is not guessed"


# ---------------------------------------------------------------- the window

def test_the_window_opens_sunday_20_israel_for_28_hours():
    assert not tt.window(SUN_CLOSED, weekday=6, hour=20, open_hours=28)["open"]
    w = tt.window(SUN_OPEN, weekday=6, hour=20, open_hours=28)
    assert w["open"] and w["opened_at"].startswith("2026-12-06T20:00")
    assert tt.window(MON_LATE, weekday=6, hour=20, open_hours=28)["open"]
    w = tt.window(TUE, weekday=6, hour=20, open_hours=28)
    assert not w["open"] and w["next_opens_at"].startswith("2026-12-13T20:00")
    assert tt.window(TUE, weekday=6, hour=20, open_hours=168)["open"], "168 hours = always open"


def test_outside_the_window_routine_waits_and_urgent_does_not():
    stop = card("rule_aa", "trim", ticker="SMH", shares=1, rule_type="trailing_stop")
    realign = card("rec_f6f017", "core_to_basket")
    rule = card("rec_rule", "create_rules", rules=[])
    out = tt.gate([stop, realign, rule], now=TUE, decisions=[], **SETTINGS)
    assert [c["id"] for c in out["shown"]] == ["rule_aa", "rec_rule"]
    assert [c["id"] for c in out["held"]] == ["rec_f6f017"]
    h = out["held"][0]["ticket_hold"]
    assert h["reason"] == "ticket" and h["until"].startswith("2026-12-13T20:00")
    inside = tt.gate([card("rec_f6f017", "core_to_basket")], now=SUN_OPEN, decisions=[], **SETTINGS)
    assert [c["id"] for c in inside["shown"]] == ["rec_f6f017"]


# ---------------------------------------------------------------- the cooldown

def test_the_same_card_rests_after_it_was_accepted():
    """rec_f6f017 accepted 24 times since 10-23: once, then it rests."""
    d = [{"card_id": "rec_f6f017", "decided_on": date(2026, 12, 3), "legs": []}]
    out = tt.gate([card("rec_f6f017", "core_to_basket")], now=SUN_OPEN, decisions=d, **SETTINGS)
    assert not out["shown"] and out["held"][0]["ticket_hold"]["reason"] == "cooldown"
    assert out["held"][0]["ticket_hold"]["until"] == "2026-12-17"     # 10 trading days after 12-03
    later = datetime(2026, 12, 20, 18, 30, tzinfo=timezone.utc)       # the next Sunday ticket after it
    assert tt.gate([card("rec_f6f017", "core_to_basket")], now=later, decisions=d, **SETTINGS)["shown"]


def test_a_routine_card_does_not_reverse_a_recent_trade():
    """Oct 31: BND bought by the cash card, then sold by the realign a minute later."""
    d = [{"card_id": "rec_06541c", "decided_on": date(2026, 12, 4),
          "legs": [{"ticker": "BND", "side": "Buy"}]}]
    sell_bnd = card("rec_band", "trim", ticker="BND", shares=3, rule_type="rebalance_band")
    buy_more = card("rec_buy", "buy_funded", ticker="BND")
    out = tt.gate([sell_bnd, buy_more], now=SUN_OPEN, decisions=d, **SETTINGS)
    assert [c["id"] for c in out["held"]] == ["rec_band"], "selling what was just bought waits"
    assert "BND" in out["held"][0]["ticket_hold"]["why"]
    assert [c["id"] for c in out["shown"]] == ["rec_buy"], "adding to it the same way does not"


def test_a_stop_is_never_held_by_the_cooldown():
    d = [{"card_id": "rec_x", "decided_on": date(2026, 12, 4), "legs": [{"ticker": "SMH", "side": "Buy"}]}]
    stop = card("rule_aa", "trim", ticker="SMH", shares=1, rule_type="trailing_stop")
    assert tt.gate([stop], now=TUE, decisions=d, **SETTINGS)["shown"] == [stop]


def test_trading_days_skip_weekends():
    assert tt.trading_days_between(date(2026, 12, 4), date(2026, 12, 7)) == 1   # Fri -> Mon
    assert tt.add_trading_days(date(2026, 12, 4), 1) == date(2026, 12, 7)


# ---------------------------------------------------------------- through Today and Accept

def _seed(c):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "SOXL", "market": "TASE", "asset_class": "Equities", "depth": 3,
         "spot_price": 130.0, "listing_price": 130.0, "quantity": 20.0,
         "cost_basis": 110.0, "expected_return_pct": 7, "volatility_pct": 60}]})
    c.post("/api/v1/portfolio/cash", json={"amount_ils": 500.0})


@pytest.mark.asyncio
async def test_a_held_card_is_listed_and_can_still_be_accepted(own_session, monkeypatch):
    from sqlalchemy import select

    import app.services.recommendations as rr
    from app.models.tables import User

    held = {"id": "rec_trim_routine", "title": "Trim SOXL to its cap", "dimension": "holding",
            "est_amount": 650.0, "severity": "MEDIUM",
            "apply": {"kind": "trim", "ticker": "SOXL", "shares": 5.0, "rule_type": "max_weight"}}
    monkeypatch.setattr(tt, "TICKET_OPEN_HOURS", 28)
    monkeypatch.setattr(tt, "window", lambda now, **kw: {"open": False, "opened_at": "x",
                                                         "closes_at": "x", "next_opens_at": "2026-12-13T20:00:00+02:00"})
    real = tt.apply_gate

    async def _gate(session, user, cards, now=None, nav=0.0):
        return await real(session, user, cards + [dict(held)], now=now, nav=nav)

    monkeypatch.setattr(tt, "apply_gate", _gate)
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            body = c.get("/api/v1/recommendations").json()
            async with own_session() as s:
                user = (await s.execute(select(User))).scalars().first()
                out = await rr.apply_recommendation(s, user, "rec_trim_routine")
    finally:
        logging.disable(logging.NOTSET)
    shown = [r["id"] for r in body["recommendations"] + body["more_recommendations"]]
    held_ids = [r["id"] for r in body["ticket"]["held"]]
    assert "rec_trim_routine" in held_ids and "rec_trim_routine" not in shown
    assert body["ticket"]["held"][0]["ticket_hold"]["reason"] == "ticket"
    assert out and out.get("applied") == "trim", "a held card is still acceptable"
