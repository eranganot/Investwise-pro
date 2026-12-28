"""PR 181: the losses 2026's earlier sells never recorded, and the tax they refund.

Owner, 2026-12-23: the model book is down and paid 1,169 ILS of tax. Root cause
(PROVEN, production ledger): all 463 sells of 2026-08 .. 11 carry no `gain_ils`,
and `tax_account` reads such a leg's gain back from its tax -- exact for a gain,
zero for a loss. The year's account said "net gain 4,674" (= 1,168.61 / 25%, the
winners alone) on a book whose cost basis sat 871 BELOW the money put in.

The losses cannot be rebuilt sale by sale; their sum follows from the book's own
totals. Recorded once as a `tax_loss_baseline` leg, counted by the account like a
losing sale; the ordinary settlement refunds the difference.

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

def test_production_2026_the_account_counted_the_winners_alone():
    # Read live 2026-12-23: charged 1,168.61 net of three small settlements; the
    # account's net gain 4,674.43; cost basis 19,128.52 against 20,000 put in.
    legs = [{"tax_ils": 1184.24, "gain_ils": None}, {"tax_ils": 0.0, "gain_ils": -62.53}]
    out = ta.unrecorded_losses(19128.52 - 20000.0, legs, CGT, settled_before=-15.63)
    assert out["account_net_gain_ils"] == pytest.approx(4674.43, abs=0.01)
    assert out["true_net_gain_ils"] == pytest.approx(297.13, abs=0.01)
    assert out["unrecorded_loss_ils"] == pytest.approx(-4377.30, abs=0.01)
    assert out["owed_after_ils"] == pytest.approx(74.28, abs=0.01)
    assert out["refund_ils"] == pytest.approx(1094.33, abs=0.02)


def test_a_net_losing_year_gets_back_everything_charged_and_no_more():
    out = ta.unrecorded_losses(-900.0, [{"tax_ils": 100.0, "gain_ils": None}], CGT)
    assert out["true_net_gain_ils"] == -800.0 and out["owed_after_ils"] == 0.0
    assert out["refund_ils"] == 100.0, "never more than was charged"


def test_it_never_invents_a_gain():
    # Realised gain ABOVE the account's (basis re-stamped some other way): not
    # this fault. No loss, no refund, and certainly no extra tax.
    out = ta.unrecorded_losses(500.0, [{"tax_ils": 50.0, "gain_ils": None}], CGT)
    assert out["unrecorded_loss_ils"] == 0.0 and out["refund_ils"] == 0.0


def test_the_account_counts_the_baseline_like_a_losing_sale():
    class R:  # the three row shapes `_year_legs` reads
        def __init__(self, t, source=None, tax=0.0, gain=None):
            self.txn_type, self.source, self.tax_ils, self.gain_ils = t, source, tax, gain

    from app.services import ledger_service as ledger
    legs, before = ta._year_legs([R("Sell", tax=100.0), R("Adjust", ta.BASELINE_SOURCE, gain=-300.0),
                                  R("Adjust", ta.SOURCE, tax=-10.0), R("Buy")], ledger)
    assert before == -10.0 and len(legs) == 2
    out = ta.settle_amount(legs, CGT, before)
    assert out["net_gain_ils"] == 100.0 and out["settle_ils"] == pytest.approx(-65.0)


# ---------------------------------------------------------------- through the endpoint

def _seed(c):
    # Cost basis 1,000 + cash; 2,000 put in: the book REALISED a 500 loss after tax.
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "SCHD", "market": "TASE", "asset_class": "Equities", "depth": 1,
         "spot_price": 100.0, "listing_price": 100.0, "quantity": 10.0,
         "cost_basis": 100.0, "expected_return_pct": 7, "volatility_pct": 15}]})
    c.post("/api/v1/portfolio/cash", json={"amount_ils": 500.0})


@pytest.mark.asyncio
async def test_preview_writes_nothing_apply_refunds_once(own_session):
    from sqlalchemy import delete, select

    from app.models.tables import Contribution, Transaction, User
    from app.services import ledger_service as ledger
    from app.services.intake_service import get_cash

    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            async with own_session() as s:
                user = (await s.execute(select(User))).scalars().first()
                await s.execute(delete(Transaction).where(Transaction.subject == user.email))
                await s.execute(delete(Contribution).where(Contribution.subject == user.email))
                s.add(Contribution(subject=user.email, amount_ils=2000.0))
                # Before PR 176.1: a winner taxed 100 (gain 400) and a loser of 700
                # that recorded nothing. True year: -300. The account: +400.
                await ledger.record_leg(s, user, ticker="SOXL", txn_type="Sell", quantity=1, price=1,
                                        value_ils=1000.0, tax_ils=100.0, source="trim")
                await ledger.record_leg(s, user, ticker="XLE", txn_type="Sell", quantity=1, price=1,
                                        value_ils=300.0, tax_ils=0.0, source="trim")
                await s.commit()
                cash0 = await get_cash(s, user)
            pre = c.get("/api/v1/portfolio/tax/loss-baseline").json()
            dry = c.post("/api/v1/portfolio/tax/loss-baseline", json={}).json()
            async with own_session() as s:
                n_dry = len((await s.execute(select(Transaction).where(
                    Transaction.subject == user.email))).scalars().all())
                cash_dry = await get_cash(s, user)
            done = c.post("/api/v1/portfolio/tax/loss-baseline", json={"confirm": True}).json()
            again = c.post("/api/v1/portfolio/tax/loss-baseline", json={"confirm": True})
            async with own_session() as s:
                rows = (await s.execute(select(Transaction).where(
                    Transaction.subject == user.email))).scalars().all()
                cash1 = await get_cash(s, user)
                year = await ta.year_net_gain(s, user)
    finally:
        logging.disable(logging.NOTSET)
    # basis 1,000 + cash 500 - 2,000 put in = -500 after tax; +100 charged = -400 before tax.
    assert pre["ok"] and pre["applied"] is False, pre
    assert pre["sells_without_a_gain"] == 2
    assert pre["true_net_gain_ils"] == pytest.approx(-400.0) and pre["account_net_gain_ils"] == pytest.approx(400.0)
    assert pre["unrecorded_loss_ils"] == pytest.approx(-800.0) and pre["refund_ils"] == pytest.approx(100.0)
    assert pre["nav_after_ils"] - pre["nav_before_ils"] == pytest.approx(100.0)
    assert dry["applied"] is False and n_dry == 2 and cash_dry == cash0, "a dry run wrote something"
    assert done["applied"] is True and cash1 - cash0 == pytest.approx(100.0, abs=0.02), done
    base = [r for r in rows if r.source == ta.BASELINE_SOURCE]
    offs = [r for r in rows if r.source == ta.SOURCE]
    assert len(base) == 1 and float(base[0].gain_ils) == pytest.approx(-800.0)
    assert float(base[0].value_ils) == 0.0 and float(base[0].tax_ils) == 0.0, "not a deposit, not a tax"
    assert len(offs) == 1 and float(offs[0].tax_ils) == pytest.approx(-100.0)
    assert year == pytest.approx(-400.0), "new cards read the corrected year"
    assert again.status_code == 422 and "already recorded" in again.json()["detail"]


@pytest.mark.asyncio
async def test_a_year_whose_sells_all_kept_their_gain_has_nothing_to_record(own_session):
    from sqlalchemy import delete, select

    from app.models.tables import Transaction, User
    from app.services import ledger_service as ledger

    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            async with own_session() as s:
                user = (await s.execute(select(User))).scalars().first()
                await s.execute(delete(Transaction).where(Transaction.subject == user.email))
                await ledger.record_leg(s, user, ticker="XLE", txn_type="Sell", quantity=1, price=1,
                                        value_ils=300.0, tax_ils=0.0, gain_ils=-700.0, source="trim")
                await s.commit()
            r = c.post("/api/v1/portfolio/tax/loss-baseline", json={"confirm": True})
    finally:
        logging.disable(logging.NOTSET)
    assert r.status_code == 422 and "nothing unrecorded" in r.json()["detail"]
