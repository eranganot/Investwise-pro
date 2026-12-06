"""PR 176.1 (BACKLOG T1): a loss offsets gains in the same tax year.

Owner, 2026-12-06: "the model should offset gains and losses". Before this PR a
sale paid CGT on its own gain and a losing sale owed nothing -- but offset
nothing either (`_sale_value_ils`: `max(0, gain) x cgt_rate`), so the model book
paid 984 ILS of tax over 2026-09-06 -> 12-05 on a book that lost money.

Now every Sell leg keeps its signed gain and, after any accept that sells, the
calendar year is settled: owed = cgt x max(0, net gain), and the difference from
what was charged is refunded (or charged) to cash as one `tax_offset` leg.

Not financial advice.
"""
import logging
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import tax_account as ta  # noqa: E402

CGT = 0.25


# ---------------------------------------------------------------- the arithmetic

def test_a_loss_after_a_gain_gives_the_tax_back():
    out = ta.settle_amount([{"tax_ils": 50.0, "gain_ils": 200.0},
                            {"tax_ils": 0.0, "gain_ils": -120.0}], CGT)
    assert out["net_gain_ils"] == 80.0
    assert out["owed_ils"] == 20.0
    assert out["settle_ils"] == -30.0, "the loss refunds 25% of itself"


def test_a_net_loss_refunds_everything_charged_and_no_more():
    out = ta.settle_amount([{"tax_ils": 50.0, "gain_ils": 200.0},
                            {"tax_ils": 0.0, "gain_ils": -500.0}], CGT)
    assert out["owed_ils"] == 0.0 and out["settle_ils"] == -50.0


def test_an_earlier_settlement_counts_as_charged():
    legs = [{"tax_ils": 50.0, "gain_ils": 200.0}, {"tax_ils": 0.0, "gain_ils": -500.0}]
    assert ta.settle_amount(legs, CGT, settled_before=-50.0)["settle_ils"] == 0.0
    # A later gain inside the year's loss owes nothing: its own tax comes back.
    legs.append({"tax_ils": 25.0, "gain_ils": 100.0})
    assert ta.settle_amount(legs, CGT, settled_before=-50.0)["settle_ils"] == -25.0


def test_a_leg_written_before_this_pr_reads_its_gain_from_its_tax():
    out = ta.settle_amount([{"tax_ils": 50.0, "gain_ils": None},
                            {"tax_ils": 0.0, "gain_ils": -80.0}], CGT)
    assert out["net_gain_ils"] == 120.0 and out["settle_ils"] == -20.0


def test_gains_alone_settle_to_nothing():
    out = ta.settle_amount([{"tax_ils": 50.0, "gain_ils": 200.0},
                            {"tax_ils": 25.0, "gain_ils": 100.0}], CGT)
    assert out["settle_ils"] == 0.0


# ---------------------------------------------------------------- through Accept

def _seed(c):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "SOXL", "market": "TASE", "asset_class": "Equities", "depth": 3,
         "spot_price": 130.0, "listing_price": 130.0, "quantity": 20.0,
         "cost_basis": 110.0, "expected_return_pct": 7, "volatility_pct": 60},
        {"ticker": "XLE", "market": "TASE", "asset_class": "Equities", "depth": 1,
         "spot_price": 80.0, "listing_price": 80.0, "quantity": 20.0,
         "cost_basis": 100.0, "expected_return_pct": 7, "volatility_pct": 20}]})
    c.post("/api/v1/portfolio/cash", json={"amount_ils": 500.0})


@pytest.mark.asyncio
async def test_a_losing_trim_refunds_the_tax_a_winning_trim_paid(own_session, monkeypatch):
    from sqlalchemy import delete, select

    import app.services.recommendations as rr
    from app.models.tables import Transaction, User
    from app.services.intake_service import get_cash

    cards = {
        "rec_win": {"id": "rec_win", "title": "Trim SOXL", "dimension": "holding",
                    "apply": {"kind": "trim", "ticker": "SOXL", "shares": 10.0}},
        "rec_loss": {"id": "rec_loss", "title": "Trim XLE", "dimension": "holding",
                     "apply": {"kind": "trim", "ticker": "XLE", "shares": 10.0}},
    }
    live = {"card": None}

    async def _built(session, user, **kw):
        return {"recommendations": [live["card"]]}

    monkeypatch.setattr(rr, "build_recommendations", _built)
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            async with own_session() as s:
                user = (await s.execute(select(User))).scalars().first()
                await s.execute(delete(Transaction).where(Transaction.subject == user.email))
                await s.commit()
                cash0 = await get_cash(s, user)
                live["card"] = cards["rec_win"]
                won = await rr.apply_recommendation(s, user, "rec_win")
                cash1 = await get_cash(s, user)
                live["card"] = cards["rec_loss"]
                lost = await rr.apply_recommendation(s, user, "rec_loss")
                cash2 = await get_cash(s, user)
                rows = (await s.execute(select(Transaction).where(
                    Transaction.subject == user.email))).scalars().all()
    finally:
        logging.disable(logging.NOTSET)
    assert won.get("applied") == "trim" and lost.get("applied") == "trim", (won, lost)
    # The winner: 10 x (130 - 110) = 200 of gain, 50 of tax, proceeds 1,300 - 50.
    assert cash1 - cash0 == pytest.approx(1250.0, abs=0.02)
    # The loser: 10 x (80 - 100) = -200. Proceeds 800, and the 50 comes back.
    assert cash2 - cash1 == pytest.approx(850.0, abs=0.02), "the loss did not offset the gain"
    sells = {r.ticker: r for r in rows if r.txn_type == "Sell"}
    assert float(sells["SOXL"].gain_ils) == pytest.approx(200.0)
    assert float(sells["XLE"].gain_ils) == pytest.approx(-200.0)
    offsets = [r for r in rows if r.source == ta.SOURCE]
    assert len(offsets) == 1 and float(offsets[0].tax_ils) == pytest.approx(-50.0)
    assert float(offsets[0].value_ils) == 0.0, "a refund is not a deposit"
    # The conservation check reads the refund as (negative) tax: no breach.
    assert "nav_drift_ils" in lost and lost["nav_drift_ils"] == pytest.approx(0.0, abs=1.0), lost
    assert (lost.get("tax_offset") or {}).get("settled_ils") == pytest.approx(-50.0), "the reply shows it"
