"""Daily evaluation of the user's active rule-based strategy.

A backtest says what a rule WOULD have done. This says what it wants today --
and, crucially, only speaks when that changes. A trend or swing rule emits a
target every session and almost always repeats yesterday's; notifying on the
target rather than on the change would produce a daily message saying nothing.

The execution firewall holds throughout: a flip becomes a card and a
notification, never an order. The app can tell you the rule fired; placing the
trade is yours.

Two deliberate refusals:

* No signal is emitted from stale prices. If the latest session in the feed is
  older than the freshness window the job abstains and says so, because "the
  rule says move to cash" derived from week-old closes is worse than silence.
* A flip stays pending until it is acted on or dismissed. Re-deriving it each
  day would let a signal you already declined reappear every morning.
"""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.engines import regime as rg
from app.engines import strategy_backtest as bt
from app.models.tables import StrategySignalState, User
from app.services import strategy_catalog
from app.services.intake_service import list_positions
from app.services.backtest_service import _fetch

logger = logging.getLogger(__name__)

# How old the newest close may be before a signal is refused. Three days covers
# a weekend plus a holiday without letting a genuinely stale feed through.
MAX_FEED_AGE_DAYS = 3

# Enough history for a 200-day average plus its confirmation window.
SIGNAL_DAYS = 400


def _describe(target: dict, catalog_entry: dict) -> str:
    if not target:
        return "no position"
    base = set(catalog_entry.get("base") or {})
    legs = ", ".join(f"{tk} {round(w * 100)}%" for tk, w in sorted(target.items()))
    if set(target) == base:
        return f"the core holding ({legs})"
    return legs


#: PR 168 (owner, 2026-11-30): a stock ranking skips the names with no fresh
#: close and ranks the rest, abstaining only when more than this share of its
#: universe is unusable. int() rounds down, which keeps a 5-ETF universe
#: (GTAA-5) as strict as before: 10% of 5 is 0, so one missing ETF abstains.
MAX_SKIPPED_SHARE = 0.10


def _last_date(rows) -> str:
    return max((d for d, _ in rows), default="") if rows else ""


def usable(spec: dict, series: dict) -> dict:
    """Which of a spec's tickers today's signal may use.

    Every ticker that anchors the rule (its base, gate, risk-off leg) must have a
    price -- the rule cannot run without it. A selection rule's universe members
    are different: one with no close, or whose newest close is older than the
    anchors', is SKIPPED and the rest are ranked, up to `MAX_SKIPPED_SHARE` of
    the universe. A skipped name is never ranked on an old, carried-forward price.

    Returns {ok, spec, series, skipped}, or an abstention {ok: False, reason, detail}.
    """
    o = spec.get("overlay") or {}
    uni = [str(t) for t in (o.get("universe") or [])] if o.get("kind") == "rank_select" else []
    need = bt.tickers_needed(spec)
    missing = sorted(tk for tk in need if tk not in uni and not series.get(tk))
    if missing:
        return {"ok": False, "reason": bt.MISSING_TICKER,
                "detail": f"no price history for {', '.join(missing)}"}
    if not uni:
        return {"ok": True, "spec": spec, "series": series, "skipped": []}
    late = bt.late_tickers(spec)
    anchors = [tk for tk in need if tk not in late]
    newest = max((_last_date(series[tk]) for tk in anchors), default="")
    skipped = sorted(tk for tk in uni if _last_date(series.get(tk)) < newest or not series.get(tk))
    allowed = int(len(uni) * MAX_SKIPPED_SHARE)
    if len(skipped) > allowed:
        return {"ok": False, "reason": bt.MISSING_TICKER,
                "detail": (f"no fresh price for {len(skipped)} of {len(uni)} names "
                           f"(at most {allowed} may be skipped): {', '.join(skipped[:12])}"
                           f"{' ...' if len(skipped) > 12 else ''}")}
    if not skipped:
        return {"ok": True, "spec": spec, "series": series, "skipped": []}
    keep = [tk for tk in uni if tk not in skipped]
    return {"ok": True, "spec": {**spec, "overlay": {**o, "universe": keep}}, "skipped": skipped,
            "series": {tk: rows for tk, rows in series.items() if tk not in skipped}}


def evaluate(strategy_id: str, series: dict) -> dict:
    """Today's target for one strategy, or an abstention with a reason."""
    entry = strategy_catalog.get(strategy_id)
    if entry is None:
        return {"ok": False, "reason": "UNKNOWN_STRATEGY", "detail": strategy_id}
    spec = strategy_catalog.backtestable(only=[strategy_id])
    if not spec:
        return {"ok": False, "reason": "UNKNOWN_STRATEGY", "detail": strategy_id}
    u = usable(spec[0], series)
    if not u["ok"]:
        return u
    spec, series, skipped = u["spec"], u["series"], u["skipped"]
    # Aligned as the backtest aligns (PR 126): a universe member JOINS the
    # calendar rather than defining it, so one young or gapped stock cannot cut
    # the window -- or, as its newest date, make the whole feed read as stale.
    dates, px = bt.align(series, late=bt.late_tickers(spec))
    if len(dates) < 260:
        return {"ok": False, "reason": bt.INSUFFICIENT_HISTORY,
                "detail": f"{len(dates)} sessions"}

    # A signal derived from stale closes is worse than no signal: it reads as
    # today's instruction while describing last week's market.
    latest = dates[-1]
    try:
        age = (datetime.now(timezone.utc).date() - datetime.fromisoformat(latest).date()).days
    except ValueError:
        age = 0
    if age > MAX_FEED_AGE_DAYS:
        return {"ok": False, "reason": "STALE_FEED",
                "detail": f"newest close is {latest} ({age} days old)"}

    targets = bt.targets_for(px, spec)
    if isinstance(targets, dict):
        return targets

    # Today's regime, from the SAME function the backtest gates on -- the last
    # element of the identical computation, not a parallel one. This is the whole
    # point of deriving the regime from prices: if the live read and the measured
    # numbers came from different rules, the card would stop describing what runs.
    #
    # Reported, NOT applied. The gate ships off everywhere until the gated and
    # ungated backtests have been compared by a human, so the target below is
    # unchanged by whatever the regime says.
    regime = rg.latest(px)
    regime["applied"] = False

    target = {k: round(v, 4) for k, v in (targets[-1] or {}).items() if v > 0.005}
    out = {"ok": True, "target": target, "as_of": latest,
           "describes": _describe(target, entry),
           "regime": regime,
           "strategy_name": entry.get("name")}
    if skipped:
        ranked = len((spec.get("overlay") or {}).get("universe") or [])
        out["skipped"] = skipped
        out["ranked_of"] = [ranked, ranked + len(skipped)]
    return out


def signal_card_id(strategy_id: str) -> str:
    """The Today card id for a sleeve's pending flip.

    One function so the producer and everything that has to match a card back to
    its sleeve cannot disagree about the truncation.
    """
    return f"stratsig_{strategy_id[:12]}"


async def _state(session: AsyncSession, subject: str, strategy_id: str) -> StrategySignalState | None:
    return (await session.execute(
        select(StrategySignalState).where(StrategySignalState.subject == subject,
                                          StrategySignalState.strategy_id == strategy_id)
    )).scalar_one_or_none()


async def active_strategy_ids(session: AsyncSession, user: User) -> list[str]:
    """Every rule-based sleeve on this book, oldest first (C4).

    Reads ``plan_sleeves``. It used to read ``plans.strategy`` -- one column,
    one strategy -- so on a book running two sleeves every signal, every
    discipline rule and every drift card described whichever one had been
    applied most recently, and the other was invisible.

    Falls back to the legacy column when there are no sleeve rows, so a book
    that predates the C1 backfill keeps working exactly as it did.
    """
    from app.services import sleeve_service as sv

    ids = [s.strategy_id for s in await sv.list_sleeves(session, user)
           if strategy_catalog.get(s.strategy_id)]
    # No fallback to `plans.strategy`. One id in a column cannot describe a
    # book running two sleeves, and on 2026-08-25 it named the smaller of them
    # at a size 23 points out of date.
    return ids


async def active_strategy_id(session: AsyncSession, user: User) -> str | None:
    """The FIRST rule-based sleeve, for callers that still handle only one.

    Kept so nothing breaks mid-migration, and deliberately not deleted quietly:
    any remaining caller of this is a place that still cannot see a second
    sleeve. Prefer ``active_strategy_ids``.
    """
    ids = await active_strategy_ids(session, user)
    return ids[0] if ids else None


async def evaluate_user(session: AsyncSession, user: User) -> dict:
    """Evaluate EVERY sleeve on the book and record a flip per sleeve (C4).

    ``StrategySignalState`` was already keyed ``(subject, strategy_id)``, so the
    storage needed nothing -- only the caller was single-strategy. One sleeve
    failing (a missing ticker, a stale feed) must not silence the others, so each
    is evaluated independently and the failures are returned rather than raised.
    """
    ids = await active_strategy_ids(session, user)
    if not ids:
        return {"ok": False, "reason": "NO_RULE_STRATEGY"}
    per: dict[str, dict] = {}
    for sid in ids:
        try:
            per[sid] = await _evaluate_one(session, user, sid)
        except Exception as exc:  # noqa: BLE001
            logger.warning("signal failed for %s", sid, exc_info=True)
            per[sid] = {"ok": False, "reason": "ERROR", "detail": str(exc)[:120]}
    ok = [r for r in per.values() if r.get("ok")]
    # Counts get their own names. Spreading a single sleeve's result would
    # otherwise overwrite an int count with that sleeve's `flipped` bool, and a
    # field that means two things depending on how many sleeves you run is the
    # kind of thing that reads fine until it does not.
    return {"ok": bool(ok), "sleeves": per,
            "sleeves_checked": len(ok),
            "sleeves_flipped": sum(1 for r in ok if r.get("flipped")),
            # The single-sleeve shape, kept so existing callers and the job's
            # log line keep reading the same fields on a one-sleeve book.
            **(next(iter(ok), {}) if len(ids) == 1 else {})}


async def _evaluate_one(session: AsyncSession, user: User, sid: str) -> dict:
    spec = strategy_catalog.backtestable(only=[sid])[0]
    series, _no_data = _fetch(bt.tickers_needed(spec, regime_gate=True))
    # The regime indexes are observational for now, so losing one degrades the
    # regime read rather than silencing the strategy signal entirely. What the
    # rule itself needs is judged by `usable` inside `evaluate` (PR 168): a
    # missing anchor abstains, a few missing universe stocks are skipped.

    res = evaluate(sid, series)
    if not res.get("ok"):
        return {**res, "strategy_id": sid}
    res = {**res, "strategy_id": sid}
    await _store_skipped(session, user, sid, res)

    row = await _state(session, user.email, sid)
    target = res["target"]
    if row is None:
        # First evaluation establishes a baseline. Announcing it as a flip would
        # tell the user their strategy "changed" the moment they applied it.
        session.add(StrategySignalState(subject=user.email, strategy_id=sid,
                                        target=target, as_of=res["as_of"]))
        await session.commit()
        return {**res, "flipped": False, "first_run": True,
                "holds_released": await _step_stop_holds(session, user, sid, target)}

    changed = target != (row.target or {})
    if changed:
        row.previous_target = row.target or {}
        row.target = target
        row.flipped_at = datetime.now(timezone.utc)
        row.notified = False
    row.as_of = res["as_of"]
    await session.commit()
    return {**res, "flipped": changed, "pending": row.flipped_at is not None,
            "previous_target": row.previous_target or {},
            "holds_released": await _step_stop_holds(session, user, sid, target)}


SKIPPED_KV = "sigskip:"   # kv_settings.key is String(80): keep the prefix short


async def _store_skipped(session: AsyncSession, user: User, sid: str, res: dict) -> None:
    """PR 168: the names a stock ranking skipped today, for the flip card to say.

    Kept in `kv_settings` beside the signal state rather than in a new column:
    it is a caption for the card, not part of what the rule decided."""
    import json

    from app.models.tables import KVSetting
    key = f"{SKIPPED_KV}{user.email}:{sid}"
    row = await session.get(KVSetting, key)
    if not res.get("skipped"):
        if row is not None:
            await session.delete(row)
        return
    val = json.dumps({"skipped": res["skipped"], "ranked_of": res.get("ranked_of"), "as_of": res.get("as_of")})
    if row is None:
        session.add(KVSetting(key=key, value=val))
    else:
        row.value = val


async def _skipped_line(session: AsyncSession, user: User, sid: str) -> str | None:
    import json

    from app.models.tables import KVSetting
    row = await session.get(KVSetting, f"{SKIPPED_KV}{user.email}:{sid}")
    if row is None:
        return None
    try:
        d = json.loads(row.value or "{}")
    except ValueError:
        return None
    names, of = d.get("skipped") or [], d.get("ranked_of") or [None, None]
    if not names:
        return None
    return (f"Ranked {of[0]} of {of[1]} names: no fresh price for {', '.join(names)}, "
            f"so they were left out of this month's pick.")


async def _step_stop_holds(session: AsyncSession, user: User, sid: str, target: dict) -> list[str]:
    """PR 139: a stop hold on a ticker this sleeve owns ends at the sleeve's next
    re-entry after it went out. Raises on failure: a hold that silently never
    releases is a sleeve that silently never refills, and the job records it."""
    from app.services import buyback_hold as bh
    gone = await bh.step_signal(session, user, sid, target)
    await session.commit()
    if gone:
        logger.info("stop hold released by %s re-entry: %s", sid, ", ".join(gone))
    return gone


async def peek_user(session: AsyncSession, user: User) -> dict:
    """Evaluate without writing. For a diagnostic read; the job owns the state.

    Kept separate from ``evaluate_user`` on purpose: a GET that silently records
    a flip would mean opening a status page could consume the very signal it was
    showing you, and whether you were notified would depend on whether you
    happened to look.
    """
    ids = await active_strategy_ids(session, user)
    if not ids:
        return {"ok": False, "reason": "NO_RULE_STRATEGY"}
    per = [await _peek_one(session, user, sid) for sid in ids]
    first = next((r for r in per if r.get("ok")), per[0])
    # `sleeves` is the truth; the flattened first sleeve is kept so a one-sleeve
    # book reads exactly as it did before C4.
    return {**first, "sleeves": per}


async def _peek_one(session: AsyncSession, user: User, sid: str) -> dict:
    spec = strategy_catalog.backtestable(only=[sid])[0]
    series, _no_data = _fetch(bt.tickers_needed(spec, regime_gate=True))
    # The regime indexes are observational for now, so losing one degrades the
    # regime read rather than silencing the strategy signal entirely. What the
    # rule itself needs is judged by `usable` inside `evaluate` (PR 168): a
    # missing anchor abstains, a few missing universe stocks are skipped.
    res = evaluate(sid, series)
    row = await _state(session, user.email, sid)
    return {**res, "strategy_id": sid,
            "stored_target": (row.target if row else None),
            "pending": bool(row and row.flipped_at),
            "last_evaluated": (row.as_of if row else None)}


async def pending_signal_recs(session: AsyncSession, user: User) -> list[dict]:
    """A Today card for a flip the user has not yet acted on.

    Guidance, not an order: applying it rebalances the tracked book toward the
    new target, and the card says plainly that no brokerage order is placed.
    """
    out: list[dict] = []
    for sid in await active_strategy_ids(session, user):
        out.extend(await _pending_one(session, user, sid))
    return out


async def _pending_one(session: AsyncSession, user: User, sid: str) -> list[dict]:
    row = await _state(session, user.email, sid)
    if row is None or row.flipped_at is None:
        return []
    entry = strategy_catalog.get(sid) or {}
    now_txt = _describe(row.target or {}, entry)
    was_txt = _describe(row.previous_target or {}, entry)
    skipped = await _skipped_line(session, user, sid)
    return [{
        "id": signal_card_id(sid),
        "dimension": "strategy",
        "severity": "HIGH",
        "title": f"{entry.get('name', sid)}: the rule changed what it wants to hold",
        "action": f"Move from {was_txt} to {now_txt}.",
        "why": entry.get("rule") or strategy_catalog.rule_summary(entry),
        "impact": ("This is the discipline you chose firing. Acting late is the main "
                   "reason a rule underperforms its own backtest."),
        # STILL GUIDANCE, AND THE REASON HAS CHANGED. The first version carried
        # {"kind": "set_plan", "strategy": sid}, but that handler reads
        # spec["fields"] -- so Accept would have called upsert_plan() with
        # nothing, changed no holding, and still reported success. Claiming an
        # edit that did not happen is the exact failure the actionable/guidance
        # split was introduced to kill.
        #
        # The old comment went on: "Moving a sleeve honestly means sizing and
        # funding real trades; until that exists this card says what to do and
        # admits the app is not doing it." SINCE PR 63 THAT EXISTS. The sleeve's
        # target follows this signal, so the drift and cold-start cards size the
        # move against the leg the rule now wants, and PR 61's `steps_back_to`
        # rule lets Accept perform it in one tap when the money comes from the
        # instrument being stepped back from.
        #
        # This card stays guidance because it is the NEWS, not the trade -- one
        # card announcing a flip and another performing it is the honest split.
        #
        # THE "not moving anything for you" LINE STAYS, and I nearly removed it.
        # It reads as stale once the target follows the signal, so the first
        # version of this change replaced it -- and two existing tests caught
        # that, because the sentence is still true OF THIS CARD: nothing moves
        # until something is tapped, and no brokerage order is ever placed. What
        # was missing is not a correction but a pointer, so the pointer is added
        # and the promise is kept.
        "apply": {"kind": "none", "strategy": sid},
        "how": [
            f"Signal derived from closes up to {row.as_of}.",
            "The app is not moving anything for you — place the change at your broker "
            "and mirror it in Holdings.",
            "Your sleeve's target has already moved to match, so the funding card on "
            "Today can size and apply the tracked-book side in one tap.",
            "Mark as done once you have acted; Ignore records that you declined.",
        ] + ([skipped] if skipped else []),
    }]


async def discipline_recs(session: AsyncSession, user: User) -> list[dict]:
    """Offer the standing rules that make the applied strategy survivable.

    The gap between a strategy's backtested return and its lived one is mostly
    the days the rule was not followed. These keep firing when the user is not
    looking -- but they are OFFERED, never armed automatically: a stop the user
    did not choose is a stop that surprises them into a sale.

    Skipped entirely when the strategy has no stored backtest, because the
    levels are derived from its measured volatility. An invented stop is worse
    than none: it looks calculated.
    """
    out: list[dict] = []
    for sid in await active_strategy_ids(session, user):
        # Each sleeve's levels come from ITS OWN measured volatility, so the
        # rules cannot be merged into one card without inventing a number that
        # belongs to neither strategy.
        out.extend(await _discipline_one(session, user, sid))
    return out


async def _discipline_one(session: AsyncSession, user: User, sid: str) -> list[dict]:
    from app.services.backtest_service import get_many
    from app.services.rules_service import list_rules

    measured = (await get_many(session, [sid])).get(sid)
    if not measured or not measured.get("ok"):
        return []
    rows = await list_positions(session, user)
    held = {(p.ticker or "").upper() for p in rows}

    # No weights needed any more: the sleeve cap moved to apply-time, where it is
    # armed at the size the slider says rather than suggested at 1.5x it.
    specs = strategy_catalog.discipline_rules(sid, measured)
    # Only for tickers actually held: a stop on something you do not own is
    # noise, and it would sit armed and never fire.
    specs = [r for r in specs if r["ticker"].upper() in held]
    # Entry/exit rules are the exception: an ENTRY rule on a ticker you do not
    # hold yet is exactly the point -- it is how you find out the strategy wants
    # in. Exits still require the position.
    for r in strategy_catalog.signal_rules(sid, measured):
        if r["mode"] == "entry" or r["ticker"].upper() in held:
            specs.append(r)
    if not specs:
        return []
    existing = {(r["ticker"].upper(), r["rule_type"]) for r in await list_rules(session, user)}
    specs = [r for r in specs if (r["ticker"].upper(), r["rule_type"]) not in existing]
    if not specs:
        return []

    entry = strategy_catalog.get(sid) or {}
    vol = (measured.get("metrics") or {}).get("volatility_pct")
    def _line(r):
        if r["rule_type"] == "strategy_signal":
            return f"{r['mode']} on {r['ticker']} when the strategy signals it"
        return f"{r['rule_type'].replace('_', ' ')} on {r['ticker']} at {r['level']:g}%"
    lines = ", ".join(_line(r) for r in specs)
    # The measured per-trade record, carried so an armed entry/exit rule is not
    # an opinion. Only present when the strategy has a stored backtest.
    _stats = next((r.get("stats") for r in specs if r.get("stats")), None)
    return [{
        "id": f"stratrules_{sid[:12]}",
        "dimension": "strategy",
        "severity": "MEDIUM",
        "title": f"Arm the discipline for {entry.get('name', sid)}",
        "action": f"Set {lines}.",
        "why": (f"This strategy measured {vol:.0f}% annual volatility. The levels are "
                f"derived from that, not picked round, so they sit outside its "
                f"ordinary noise instead of firing on a quiet Tuesday."),
        "impact": ("A strategy is a rule you intend to follow, and the gap between its "
                   "backtested return and your real one is mostly the days you did not. "
                   "These keep working when you are not looking."),
        "apply": {"kind": "create_rules", "rules": [
            {k: v for k, v in r.items()
             if k in ("ticker", "rule_type", "mode", "level", "note", "strategy_id")}
            for r in specs]},
        "stats": _stats,
        "how": ["Accept arms these as trading rules — you can edit or remove any of them "
                "under Trading rules.",
                "They raise an alert and a Today to-do when they fire; no order is placed.",
                "Ignore leaves your book and your rules untouched."],
    }]


async def resolve_signal(session: AsyncSession, user: User, strategy_id: str) -> bool:
    """Clear a pending flip once the user has acted on or dismissed it."""
    row = await _state(session, user.email, strategy_id)
    if row is None or row.flipped_at is None:
        return False
    row.flipped_at = None
    row.notified = True
    await session.commit()
    return True


async def evaluate_all(session: AsyncSession) -> dict:
    users = (await session.execute(select(User))).scalars().all()
    checked, flipped = 0, 0
    for user in users:
        try:
            res = await evaluate_user(session, user)
        except Exception:  # noqa: BLE001
            logger.warning("strategy signal failed for a user", exc_info=True)
            continue
        if res.get("ok"):
            # Sleeves, not users: a book running two sleeves that both flip is
            # two things the user needs told, and counting it as one hid that.
            checked += int(res.get("sleeves_checked") or 0)
            flipped += int(res.get("sleeves_flipped") or 0)
    return {"checked": checked, "flipped": flipped}


async def _evaluate_all_job() -> dict:
    engine = create_async_engine(get_settings().database_url, pool_pre_ping=True)
    Session = async_sessionmaker(engine, expire_on_commit=False)
    try:
        async with Session() as session:
            return await evaluate_all(session)
    finally:
        await engine.dispose()


def run_strategy_signals_blocking() -> dict:
    """Sync entrypoint for APScheduler (runs in its own thread).

    PR 107 (C4): a failure raises, so `_guarded` records it (this returned the
    healthy-empty shape on any exception).
    """
    res = asyncio.run(_evaluate_all_job())
    logger.info("strategy signals: %s", res)
    return res
