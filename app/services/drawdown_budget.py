"""PR 180.2 (D163): the drawdown budget beside the goal, and the guard at 75% of it.

Owner, 2026-12-06: a drawdown budget of 20%, and it wins over the 30%/yr goal when the two
conflict. Owner, 2026-12-07: the book was then 23.1% below its 2026-09-28 high -- already past
the whole budget -- so the budget is measured FROM ITS START (the day it was first read),
not from that old high: "From today's level". The book's drawdown guard measures from the
same start and fires its urgent de-risk card at 75% of the budget (15% by default).

State: `kv_settings["drawdown_budget:<email>"] = {"since": "YYYY-MM-DD"}` -- written once, on
the first read. The budget itself is a setting (`drawdown_budget_pct`).
"""
from __future__ import annotations

import json
import logging
from datetime import date

logger = logging.getLogger(__name__)

BUDGET_PCT = 20.0
GUARD_SHARE = 0.75
KV_PREFIX = "drawdown_budget:"
BOOK = "__BOOK__"


def budget_pct() -> float:
    from app.services import thresholds
    try:
        return float(thresholds.get("drawdown_budget_pct", BUDGET_PCT))
    except Exception:  # noqa: BLE001
        return BUDGET_PCT


def guard_level(budget: float | None = None) -> float | None:
    """PURE (with `budget`). Where the book's guard fires: 75% of the budget, to the half point."""
    b = budget_pct() if budget is None else float(budget)
    if b <= 0:
        return None
    return round(round(b * GUARD_SHARE * 2) / 2, 1)


async def since(session, user, *, create: bool = True, today: date | None = None) -> str | None:
    """The day the budget is measured from. Written on the first read (flushed, not committed).
    With no budget (0) there is no start: the guard measures from the all-time high, as before."""
    if budget_pct() <= 0:
        return None
    from app.models.tables import KVSetting
    key = KV_PREFIX + user.email
    row = await session.get(KVSetting, key)
    if row is not None:
        try:
            return (json.loads(row.value or "{}") or {}).get("since")
        except ValueError:
            return None
    if not create:
        return None
    d = (today or date.today()).isoformat()
    try:
        async with session.begin_nested():
            session.add(KVSetting(key=key, value=json.dumps({"since": d})))
    except Exception as exc:  # noqa: BLE001 -- a parallel request wrote it first
        logger.info("drawdown budget start not written (%s)", exc)
        row = await session.get(KVSetting, key)
        return (json.loads(row.value or "{}") or {}).get("since") if row is not None else d
    return d


async def sync_guard(session, user) -> dict | None:
    """Hold the book's drawdown guard at 75% of the budget: create it when missing, move its
    level when it differs, record the move in the rule history (`by: budget`). Flushes,
    never commits, never raises. Returns {"rule_id", "from", "to"} when it changed something."""
    try:
        from sqlalchemy import select

        from app.models.tables import RuleEvent, TradingRule
        lvl = guard_level()
        if lvl is None:
            return None
        rows = (await session.execute(select(TradingRule).where(
            TradingRule.subject == user.email, TradingRule.rule_type == "drawdown_guard",
            TradingRule.ticker == BOOK))).scalars().all()
        rule = next((r for r in rows if r.active), rows[0] if rows else None)
        if rule is not None and abs(float(rule.level or 0) - lvl) < 1e-9:
            return None
        before = float(rule.level) if rule is not None else None
        note = f"held at 75% of your {budget_pct():g}% drawdown budget (D163)"
        if rule is None:
            rule = TradingRule(subject=user.email, ticker=BOOK, rule_type="drawdown_guard", mode="pct",
                               level=lvl, active=True, note=note)
            session.add(rule)
        else:
            rule.level = lvl
            rule.note = note
        await session.flush()
        from datetime import datetime, timezone
        session.add(RuleEvent(subject=user.email, rule_id=str(rule.id), ticker=BOOK, rule_type="drawdown_guard",
                              title=(f"Set by your drawdown budget: book guard {lvl:g}%"
                                     + (f" (was {before:g}%)" if before is not None else "")),
                              outcome="edited" if before is not None else "created",
                              outcome_at=datetime.now(timezone.utc), action={"by": "budget"}))
        await session.flush()
        return {"rule_id": str(rule.id), "from": before, "to": lvl}
    except Exception as exc:  # noqa: BLE001
        logger.warning("drawdown guard not synced: %s", exc)
        return None


def cap_levels(levels: list, budget: float | None = None) -> list:
    """PURE. The guard levels the protection tuner may try: none above 75% of the budget, and
    never "no guard" (the budget needs it). Always at least the cap itself."""
    cap = guard_level(budget)
    if cap is None:
        return list(levels)
    out = [x for x in levels if x is not None and float(x) <= cap + 1e-9]
    return out or [cap]


async def view(session, user, nav: float | None = None) -> dict:
    """What the Plan tab shows beside the goal: the budget, since when, where the guard fires,
    and how far the book is below its high since the budget began. Never raises."""
    out = {"pct": budget_pct(), "guard_pct": guard_level(), "since": None, "dd_pct": None, "peak_on": None}
    try:
        out["since"] = await since(session, user)
        from app.services.advanced_rules import book_drawdown
        b = await book_drawdown(session, user, nav_now=nav, since=out["since"])
        if b:
            out["dd_pct"], out["peak_on"] = b.get("dd_pct"), b.get("peak_on")
    except Exception as exc:  # noqa: BLE001
        logger.warning("drawdown budget view: %s", exc)
    return out
