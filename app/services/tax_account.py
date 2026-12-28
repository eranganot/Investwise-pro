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
their tax (tax / cgt_rate), which is exact for a gain and zero for a loss. So
the account alone counts those sells' gains and none of their losses.

PR 181 -- the losses those legs never recorded. 463 sells (2026-08 .. 11) had no
gain, so the 2026 account read "net gain 4,674, tax 1,169" on a book that had
lost money. The losses cannot be rebuilt sale by sale (the ledger cannot replay
the book before 2026-09-30), but their SUM is known from numbers the book holds:

    realised gain, after tax  = cost basis - money put in (- accepted baseline)
    realised gain, before tax = that + the tax charged (net of settlements)
    unrecorded losses         = min(0, that - the account's net gain)

It is written ONCE per year as an `Adjust` leg on CASH (`tax_loss_baseline`,
value 0, the signed loss in `gain_ils`) and the account counts it like a losing
sale; the ordinary settlement then refunds the over-charged tax. Bookkeeping,
not a trade. It never invents a gain, and only exists for a year that has sells
without a recorded gain. Cost basis is USD cost at today's FX, so currency moves
on what was held count as gain here: the refund errs small, never large.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone

logger = logging.getLogger("investwise.tax")

SOURCE = "tax_offset"
BASELINE_SOURCE = "tax_loss_baseline"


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
                                  Transaction.executed_at >= start))).scalars().all()
    legs, _before = _year_legs(rows, ledger)
    return settle_amount(legs, float(get_settings().cgt_rate))["net_gain_ils"]


def _year_legs(rows, ledger) -> tuple[list[dict], float]:
    """This year's rows as (legs the account counts, earlier settlements).

    Sells, plus the year's loss baseline (PR 181) as one tax-free losing leg."""
    legs, before = [], 0.0
    for r in rows:
        if r.txn_type == ledger.SELL:
            legs.append({"tax_ils": float(r.tax_ils or 0),
                         "gain_ils": (None if r.gain_ils is None else float(r.gain_ils))})
        elif r.txn_type == ledger.ADJUST and (r.source or "") == BASELINE_SOURCE:
            legs.append({"tax_ils": 0.0, "gain_ils": float(r.gain_ils or 0.0)})
        elif r.txn_type == ledger.ADJUST and (r.source or "") == SOURCE:
            before += float(r.tax_ils or 0)
    return legs, before


def unrecorded_losses(realised_after_tax_ils: float, legs: list[dict], cgt_rate: float,
                      settled_before: float = 0.0) -> dict:
    """PURE. The losses the year's sells never recorded, from the book's own totals.

    `realised_after_tax_ils`: cost basis minus money put in (minus any accepted
    baseline). Never positive: a book whose realised gain is ABOVE the account's
    is not this fault, and no gain is ever invented.
    """
    acct = settle_amount(legs, cgt_rate, settled_before)
    true_gain = float(realised_after_tax_ils) + acct["charged_ils"]
    loss = min(0.0, true_gain - acct["net_gain_ils"])
    after = settle_amount(legs + [{"tax_ils": 0.0, "gain_ils": loss}], cgt_rate, settled_before)
    return {"account_net_gain_ils": acct["net_gain_ils"], "charged_ils": acct["charged_ils"],
            "true_net_gain_ils": round(true_gain, 2), "unrecorded_loss_ils": round(loss, 2),
            "owed_after_ils": after["owed_ils"], "refund_ils": round(-after["settle_ils"], 2)}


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
        sells, before = _year_legs(rows, ledger)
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


async def loss_baseline(session, user, *, confirm: bool = False, now: datetime | None = None) -> dict:
    """PR 181. Preview (default) or write the year's unrecorded losses, then settle.

    Dry run unless `confirm`. Once per year: a second call changes nothing. Says
    every number it used, and NAV and cash before and after.
    """
    from sqlalchemy import select

    from app.core.config import get_settings
    from app.models.tables import Transaction
    from app.services import ledger_service as ledger
    from app.services.intake_service import get_cash
    from app.services.portfolio_view import holdings

    now = now or datetime.now(timezone.utc)
    start = datetime(now.year, 1, 1, tzinfo=timezone.utc)
    rows = (await session.execute(
        select(Transaction).where(Transaction.subject == getattr(user, "email", None),
                                  Transaction.executed_at >= start))).scalars().all()
    if any(r.txn_type == ledger.ADJUST and (r.source or "") == BASELINE_SOURCE for r in rows):
        return {"ok": False, "reason": f"{now.year}'s loss baseline is already recorded; nothing to do."}
    blind = [r for r in rows if r.txn_type == ledger.SELL and r.gain_ils is None]
    if not blind:
        return {"ok": False, "reason": "every sell this year recorded its gain; there is nothing unrecorded."}
    view = await holdings(session, user)
    if view.get("contributed_ils") is None:
        return {"ok": False, "reason": "no money put in is recorded, so the realised gain cannot be measured."}
    if view.get("unpriced_positions") or view.get("fx_unresolved_positions"):
        return {"ok": False, "reason": "a holding has no price or no FX rate right now; try again when the book is priced."}
    legs, before = _year_legs(rows, ledger)
    realised = float(view.get("unexplained_basis_ils") or 0.0)
    out = unrecorded_losses(realised, legs, float(get_settings().cgt_rate), before)
    cash = float(await get_cash(session, user) or 0.0)
    nav = float(view.get("nav_ils") or 0.0)
    out.update({
        "ok": True, "year": now.year, "applied": False,
        "sells_without_a_gain": len(blind),
        "inputs": {"cost_basis_ils": view.get("cost_basis_ils"), "contributed_ils": view.get("contributed_ils"),
                   "basis_baseline_ils": view.get("basis_baseline_ils"),
                   "realised_after_tax_ils": round(realised, 2)},
        "nav_before_ils": round(nav, 2), "nav_after_ils": round(nav + out["refund_ils"], 2),
        "cash_before_ils": round(cash, 2), "cash_after_ils": round(cash + out["refund_ils"], 2),
        "what_this_is": ("Bookkeeping on the model book, not a trade: nothing is bought or sold. It records "
                         "losses the year's earlier sells never recorded, and the tax account refunds the tax "
                         "charged on gains those losses offset."),
    })
    if out["unrecorded_loss_ils"] > -0.01:
        out.update({"ok": False, "reason": "the book's realised gain is not below the account's; nothing to record."})
        return out
    if not confirm:
        out["note"] = "nothing written. Re-send with confirm=true to record it."
        return out
    # The loss first, the refund second: if the settlement fails the record still
    # says what is owed back, and the next settlement pays it.
    await ledger.record_leg(
        session, user, ticker="CASH", txn_type=ledger.ADJUST, quantity=0.0, value_ils=0.0,
        tax_ils=0.0, gain_ils=out["unrecorded_loss_ils"], source=BASELINE_SOURCE,
        note=(f"{now.year} losses of {len(blind)} sells with no recorded gain: realised "
              f"{out['true_net_gain_ils']:,.2f} vs account {out['account_net_gain_ils']:,.2f}")[:255])
    settled = await settle(session, user, now=now)
    await session.commit()
    out.update({"applied": True, "settled": settled,
                "cash_after_ils": round(float(await get_cash(session, user) or 0.0), 2)})
    logger.info("tax loss baseline %s: %s recorded %.2f, refunded %.2f", now.year,
                getattr(user, "email", "?"), out["unrecorded_loss_ils"], -float(settled.get("settled_ils") or 0))
    return out
