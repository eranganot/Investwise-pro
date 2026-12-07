"""PR 177b: the open weekly ticket is accepted in ONE action.

Each routine card runs through the same Accept as a single card, highest
priority first, sized on the book the ones before it left; a card an earlier
trade on the same ticket put to rest (it would reverse it) is skipped, not run;
a card the owner unticked is skipped; every decision carries the ticket's id.
Closed ticket -> refused (409), single cards still work.

Not financial advice.
"""
import logging
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import trade_ticket as tt  # noqa: E402

SELL_SOXL = {"id": "rec_band_soxl", "title": "Trim SOXL back to its band", "dimension": "holding",
             "est_amount": 650.0, "severity": "HIGH",
             "apply": {"kind": "trim", "ticker": "SOXL", "shares": 5.0, "rule_type": "rebalance_band"}}
BUY_SOXL = {"id": "rec_buy_soxl", "title": "Add to SOXL", "dimension": "holding", "est_amount": 400.0,
            "severity": "MEDIUM", "apply": {"kind": "buy_funded", "ticker": "SOXL", "amount_ils": 400.0}}
TRIM_XLE = {"id": "rec_trim_xle", "title": "Trim XLE", "dimension": "holding", "est_amount": 400.0,
            "severity": "LOW", "apply": {"kind": "trim", "ticker": "XLE", "shares": 5.0,
                                         "rule_type": "max_weight"}}


def _seed(c):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "SOXL", "market": "TASE", "asset_class": "Equities", "depth": 3,
         "spot_price": 130.0, "listing_price": 130.0, "quantity": 20.0,
         "cost_basis": 110.0, "expected_return_pct": 7, "volatility_pct": 60},
        {"ticker": "XLE", "market": "TASE", "asset_class": "Equities", "depth": 1,
         "spot_price": 80.0, "listing_price": 80.0, "quantity": 20.0,
         "cost_basis": 100.0, "expected_return_pct": 7, "volatility_pct": 20}]})
    c.post("/api/v1/portfolio/cash", json={"amount_ils": 500.0})


def _inject(monkeypatch, cards):
    real = tt.apply_gate

    async def _gate(session, user, shown, now=None, nav=0.0):
        return await real(session, user, shown + [dict(c, apply=dict(c["apply"])) for c in cards], now=now,
                          nav=nav)

    monkeypatch.setattr(tt, "apply_gate", _gate)


@pytest.mark.asyncio
async def test_one_accept_runs_the_ticket_and_stops_a_reversal(own_session, monkeypatch):
    from sqlalchemy import select

    from app.models.tables import Decision, User
    monkeypatch.setattr(tt, "COOLDOWN_TRADING_DAYS", 10)
    _inject(monkeypatch, [SELL_SOXL, BUY_SOXL, TRIM_XLE])
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            res = c.post("/api/v1/trade-ticket/accept", json={"skip": ["rec_trim_xle"]})
            async with own_session() as s:
                rows = (await s.execute(select(Decision))).scalars().all()
                user = (await s.execute(select(User))).scalars().first()
    finally:
        logging.disable(logging.NOTSET)
    assert res.status_code == 200, res.text
    j = res.json()
    # The book's own generators add routine cards too (a bond idea, a tax-loss
    # harvest...); what matters is what happens to the three we put on the ticket.
    acc = [a["id"] for a in j["accepted"]]
    assert "rec_band_soxl" in acc and "rec_buy_soxl" not in acc and "rec_trim_xle" not in acc, j
    assert len(acc) <= tt.MAX_TICKET_CARDS
    sk = {x["id"]: x["why"] for x in j["skipped"]}
    assert {"rec_buy_soxl", "rec_trim_xle"} <= set(sk), j
    assert "earlier trade" in sk["rec_buy_soxl"], "buying back what the ticket just sold is skipped"
    assert sk["rec_trim_xle"] == "you skipped it"
    mine = [d for d in rows if d.subject == user.email and d.card_id in acc]
    assert len(mine) == len(acc), "one decision per accepted card"
    assert {(d.benchmark or {}).get("ticket") for d in mine} == {j["ticket_id"]}


def test_a_closed_ticket_is_refused(monkeypatch):
    monkeypatch.setattr(tt, "TICKET_OPEN_HOURS", 1)
    monkeypatch.setattr(tt, "window", lambda now, **kw: {"open": False, "opened_at": "x", "closes_at": "x",
                                                         "next_opens_at": "2026-12-13T20:00:00+02:00"})
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            res = c.post("/api/v1/trade-ticket/accept", json={})
    finally:
        logging.disable(logging.NOTSET)
    assert res.status_code == 409 and "closed" in res.json()["detail"]
