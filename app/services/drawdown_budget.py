"""PR 180.2 (D163): the drawdown budget beside the goal, and the guard at 75% of it.

Owner, 2026-12-06: a drawdown budget of 20%, and it wins over the 30%/yr goal when the two
conflict. Owner, 2026-12-07: the book was then 23.1% below its 2026-09-28 high -- already past
the whole budget -- so the budget is measured FROM ITS START (the day it was first read),
not from that old high: "From today's level". The book's drawdown guard measures from the
same start and fires its urgent de-risk card at 75% of the budget (15% by default).

PR 183 (D167, owner 2026-12-24: "more than 35% --> hard limit; between 20%-35% --> warning").
Beating SPY is the first goal now and the drawdown limit the third (D166), and SPY's own
worst fall in the ten-year backtest is 33.7% -- a hard 20% ruled out the index itself. So
there are two levels:

  * `drawdown_budget_pct` (20) -- the WARNING level. Above it the screens say so; nothing is
    ranked, refused or sold because of it.
  * `drawdown_limit_pct` (35)  -- the HARD limit. The reviewer never offers a change that
    would end past it, a book past it is brought back first, and the book's guard -- the one
    card that sells -- fires AT it (not at 75% of the budget any more: a de-risk inside the
    warning band would be a hard action in a zone the owner asked to be a warning).

A limit below the budget is read as the budget; 0 = no hard limit (and no guard held).

State: `kv_settings["drawdown_budget:<email>"] = {"since": "YYYY-MM-DD"}` -- written once, on
the first read. The budget itself is a setting (`drawdown_budget_pct`).
"""
from __future__ import annotations

import json
import logging
from datetime import date

logger = logging.getLogger(__name__)

BUDGET_PCT = 20.0            # the warning level
LIMIT_PCT = 35.0             # PR 183: the hard limit
GUARD_SHARE = 1.0            # PR 183: the guard fires at the hard limit itself (was 0.75 of the budget)
KV_PREFIX = "drawdown_budget:"
BOOK = "__BOOK__"


def budget_pct() -> float:
    from app.services import thresholds
    try:
        return float(thresholds.get("drawdown_budget_pct", BUDGET_PCT))
    except Exception:  # noqa: BLE001
        return BUDGET_PCT


def limit_pct() -> float:
    """The hard limit: never below the warning level, 0 when there is none."""
    from app.services import thresholds
    try:
        lim = float(thresholds.get("drawdown_limit_pct", LIMIT_PCT))
    except Exception:  # noqa: BLE001
        lim = LIMIT_PCT
    if lim <= 0:
        return 0.0
    return max(lim, budget_pct())


def zone(fall_pct, budget: float | None = None, limit: float | None = None) -> str | None:
    """PURE (with both levels). "inside" / "warning" / "over" for a fall from a high; None
    when the fall is unknown or neither level is set."""
    if fall_pct is None:
        return None
    b = budget_pct() if budget is None else float(budget)
    lim = limit_pct() if limit is None else float(limit)
    f = float(fall_pct)
    if lim > 0 and f > lim:
        return "over"
    if b > 0 and f > b:
        return "warning"
    return "inside" if (b > 0 or lim > 0) else None


def guard_level(limit: float | None = None) -> float | None:
    """PURE (with `limit`). Where the book's guard fires: at the hard limit, to the half point."""
    lim = limit_pct() if limit is None else float(limit)
    if lim <= 0:
        return None
    return round(round(lim * GUARD_SHARE * 2) / 2, 1)


async def since(session, user, *, create: bool = True, today: date | None = None) -> str | None:
    """The day the budget is measured from. Written on the first read (flushed, not committed).
    With neither level set there is no start: the guard measures from the all-time high, as before."""
    if budget_pct() <= 0 and limit_pct() <= 0:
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
    """Hold the book's drawdown guard at the hard limit: create it when missing, move its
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
        note = f"held at your {limit_pct():g}% drawdown limit (D167)"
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
                              title=(f"Set by your drawdown limit: book guard {lvl:g}%"
                                     + (f" (was {before:g}%)" if before is not None else "")),
                              outcome="edited" if before is not None else "created",
                              outcome_at=datetime.now(timezone.utc), action={"by": "budget"}))
        await session.flush()
        return {"rule_id": str(rule.id), "from": before, "to": lvl}
    except Exception as exc:  # noqa: BLE001
        logger.warning("drawdown guard not synced: %s", exc)
        return None


def cap_levels(levels: list, limit: float | None = None) -> list:
    """PURE. The guard levels the protection tuner may try: none above the hard limit, and
    never "no guard" (the limit needs it). Always at least the cap itself."""
    cap = guard_level(limit)
    if cap is None:
        return list(levels)
    out = [x for x in levels if x is not None and float(x) <= cap + 1e-9]
    return out or [cap]


async def view(session, user, nav: float | None = None) -> dict:
    """What the Plan tab shows beside the goal: the budget, since when, where the guard fires,
    and how far the book is below its high since the budget began. Never raises."""
    out = {"pct": budget_pct(), "limit_pct": limit_pct(), "guard_pct": guard_level(), "since": None,
           "dd_pct": None, "peak_on": None, "zone": None}
    try:
        out["since"] = await since(session, user)
        from app.services.advanced_rules import book_drawdown
        b = await book_drawdown(session, user, nav_now=nav, since=out["since"])
        if b:
            out["dd_pct"], out["peak_on"] = b.get("dd_pct"), b.get("peak_on")
            out["zone"] = zone(out["dd_pct"])
    except Exception as exc:  # noqa: BLE001
        logger.warning("drawdown budget view: %s", exc)
    return out
