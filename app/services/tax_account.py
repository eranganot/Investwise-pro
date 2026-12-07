"""The year's capital-gains tax account: losses offset gains (PR 176.1, BACKLOG T1).

Every sale in the model book is charged CGT on its own gain at the moment it
happens (`recommendations._sale_value_ils`), and a losing sale owed nothing --
but it also offset nothing. Israeli CGT nets realised losses against realised
gains within the tax year, and the owner decided the model should do the same
(2026-12-06: "the model should offset gains and losses").

So after any accept that sells, the year is settled as a whole:

    net gain G  = the signed gains of this calendar year's Sell legs
    owed        = cgt_rate x max(0, G)
    charged     = the tax those legs paid + every earlier settlement this year
    settle      = owed - charged

A negative settlement is a refund to cash (a loss after gains gives tax back);
a positive one is a debit. It is recorded as one `Adjust` leg on CASH with
value 0 (so `net_flows_ils` never reads it as a deposit) and the settled amount
in `tax_ils`. The year starts clean on 1 January: the account never carries a
loss forward across years (a decision left for later, not made here).

Legs written before PR 176.1 carry no `gain_ils`; their gain is read back from
their tax (tax / cgt_rate), which is exact for a gain and zero for a loss --
so 2026's earlier losses cannot be recovered, only its gains counted.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

logger = logging.getLogger("investwise.tax")

SOURCE = "tax_offset"


def settle_amount(legs: list[dict], cgt_rate: float, settled_before: float = 0.0) -> dict:
    """PURE. What the year owes against what it was charged.

    `legs`: this year's Sell legs as {"tax_ils", "gain_ils" (or None)}.
    `settled_before`: the sum of this year's earlier settlements (signed).
    """
    rate = float(cgt_rate or 0.0)
    g = 0.0
    charged = float(settled_before or 0.0)
    for leg in legs:
        tax = float(leg.get("tax_ils") or 0.0)
        gain = leg.get("gain_ils")
        if gain is None:
            gain = (tax / rate) if rate > 0 else 0.0
        g += float(gain)
        charged += tax
    owed = rate * max(0.0, g)
    return {"net_gain_ils": round(g, 2), "owed_ils": round(owed, 2),
            "charged_ils": round(charged, 2), "settle_ils": round(owed - charged, 2)}


async def year_net_gain(session, user, *, now: datetime | None = None) -> float:
    """This calendar year's net realised gain so far (PR 178: a card's tax is read
    against it -- in a year that is net down, a gain costs less tax, or none)."""
    from sqlalchemy import select

    from app.core.config import get_settings
    from app.models.tables import Transaction
    from app.services import ledger_service as ledger
    now = now or datetime.now(timezone.utc)
    start = datetime(now.year, 1, 1, tzinfo=timezone.utc)
    rows = (await session.execute(
        select(Transaction).where(Transaction.subject == getattr(user, "email", None),
                                  Transaction.executed_at >= start,
                                  Transaction.txn_type == ledger.SELL))).scalars().all()
    legs = [{"tax_ils": float(r.tax_ils or 0), "gain_ils": (None if r.gain_ils is None else float(r.gain_ils))}
            for r in rows]
    return settle_amount(legs, float(get_settings().cgt_rate))["net_gain_ils"]


def marginal_tax(card_tax_ils: float, year_gain_ils: float, cgt_rate: float) -> float:
    """PURE. What a sale whose stand-alone tax is `card_tax_ils` adds to the year's
    tax, given the year's net gain so far. A loss year absorbs gains first."""
    rate = float(cgt_rate or 0.0)
    if rate <= 0 or card_tax_ils <= 0:
        return 0.0
    gain = float(card_tax_ils) / rate
    g = float(year_gain_ils or 0.0)
    return round(rate * (max(0.0, g + gain) - max(0.0, g)), 2)


async def settle(session, user, *, now: datetime | None = None) -> dict:
    """Settle this calendar year's tax for `user`: refund or charge the difference.

    Never raises -- like the ledger, bookkeeping must not cost a trade. Returns
    the arithmetic and `settled_ils` (0.0 when nothing moved).
    """
    from sqlalchemy import select

    from app.core.config import get_settings
    from app.models.tables import Transaction
    from app.services import ledger_service as ledger
    from app.services.intake_service import credit_cash, get_cash, set_cash

    try:
        now = now or datetime.now(timezone.utc)
        start = datetime(now.year, 1, 1, tzinfo=timezone.utc)
        rows = (await session.execute(
            select(Transaction).where(Transaction.subject == getattr(user, "email", None),
                                      Transaction.executed_at >= start))).scalars().all()
        sells, before = [], 0.0
        for r in rows:
            if r.txn_type == ledger.SELL:
                sells.append({"tax_ils": float(r.tax_ils or 0),
                              "gain_ils": (None if r.gain_ils is None else float(r.gain_ils))})
            elif r.txn_type == ledger.ADJUST and (r.source or "") == SOURCE:
                before += float(r.tax_ils or 0)
        out = settle_amount(sells, float(get_settings().cgt_rate), before)
        out["year"] = now.year
        delta = out["settle_ils"]
        if abs(delta) < 0.01:
            out["settled_ils"] = 0.0
            return out
        if delta < 0:
            await credit_cash(session, user, -delta, commit=False)
        else:
            # A debit never takes cash below zero: what cannot be paid now stays
            # owed and the next settlement charges it again.
            cash = float(await get_cash(session, user) or 0.0)
            delta = round(min(delta, max(0.0, cash)), 2)
            if delta < 0.01:
                out["settled_ils"] = 0.0
                return out
            await set_cash(session, user, cash - delta)
        await ledger.record_leg(
            session, user, ticker="CASH", txn_type=ledger.ADJUST, quantity=0.0,
            value_ils=0.0, tax_ils=delta, source=SOURCE,
            note=(f"{now.year} tax account: net gain {out['net_gain_ils']:,.2f}, owed "
                  f"{out['owed_ils']:,.2f}, charged {out['charged_ils']:,.2f}")[:255])
        out["settled_ils"] = round(delta, 2)
        logger.info("tax account %s: %s settled %+.2f (net gain %.2f)",
                    now.year, getattr(user, "email", "?"), delta, out["net_gain_ils"])
        return out
    except Exception as exc:  # noqa: BLE001
        logger.warning("tax account: could not settle: %s", exc)
        return {"settled_ils": 0.0, "error": str(exc)}
