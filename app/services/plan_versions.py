"""PR 179.1 (D160): every version of the plan, a month between reshapes, and what a switch costs.

A *version* is a change to the plan's INTENT -- the core, the sleeves and their
sizes, the objective, the cash target and the two limits `book_target` reads by
choice (`leveraged_ceiling_pct`, `commodities_carve_out_pct`). A sleeve's own
signal moving its target is not a version (that is the sleeve you chose doing its
job), and neither is a stop width or a card threshold.

The 2026-12-06 review counted ~7 reshapes between Oct 23 and Dec 1, VTI's target
moving nine times, and nothing in the app recording any of it. Every path that
changes the intent now calls `record`; `observe` (run on each Today build) records
a change no path reported, as `observed`, so the history cannot silently miss one.

The 30-day minimum (owner-approved plan, 2026-12-06): inside it a plan change is
refused by the Plan routes (409 RESHAPE_COOLDOWN, `?override=true` to go ahead)
and a plan-change card waits on Today, where accepting it IS the override. Either
way the override is written on the version row.
"""
from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timedelta, timezone

logger = logging.getLogger(__name__)

MIN_DAYS = 30
SPREAD_PCT = 0.05
REFUSED = "RESHAPE_COOLDOWN"
# Card kinds that change the plan's intent. `book_review` resolves to a sleeve move
# (or a rules retune) on Accept; `set_plan` only when it touches an intent field.
PLAN_CARD_KINDS = frozenset({"frontier_core", "frontier_resize", "sleeve_move",
                             "set_objective_and_rebalance", "set_plan", "book_review"})
INTENT_PLAN_FIELDS = ("objective", "cash_target_pct", "cash_target_ils")
INTENT_THRESHOLDS = ("leveraged_ceiling_pct", "commodities_carve_out_pct")
# Sources that do not start the 30 days: the first row written for a book, and one
# recorded by the safety net rather than by a path someone chose.
_NOT_A_RESHAPE = frozenset({"baseline"})


def is_plan_card(card: dict) -> bool:
    """PURE. Does accepting this card change the plan's intent?"""
    ap = card.get("apply") if isinstance(card.get("apply"), dict) else {}
    kind = ap.get("kind")
    if kind not in PLAN_CARD_KINDS:
        return False
    if kind == "set_plan":
        return any(k in (ap.get("fields") or {}) for k in INTENT_PLAN_FIELDS)
    return True


def _min_days() -> int:
    from app.services import thresholds
    try:
        return int(thresholds.get("reshape_min_days", MIN_DAYS))
    except Exception:  # noqa: BLE001
        return MIN_DAYS


# ------------------------------------------------------------------ the intent

def _num(v):
    try:
        return None if v is None else round(float(v), 4)
    except (TypeError, ValueError):
        return None


async def intent_of(session, user) -> dict:
    """What the plan says, by choice. Pure reads; no target is composed here."""
    from app.services import sleeve_service as sv
    from app.services.plan_service import get_plan
    plan = await get_plan(session, user)
    th = dict(getattr(plan, "thresholds", None) or {})
    return {
        # No plan row yet reads as the column default, so the first save of an untouched
        # plan is not mistaken for a change nobody made.
        "objective": str(getattr(plan, "objective", None) or "Balanced"),
        "cash_target_pct": _num(getattr(plan, "cash_target_pct", None)),
        "cash_target_ils": _num(getattr(plan, "cash_target_ils", None)),
        "core": await sv.core_strategy_id(session, user),
        "sleeves": {s.strategy_id: round(float(s.sleeve_pct or 0.0), 4)
                    for s in await sv.list_sleeves(session, user)},
        "limits": {k: _num(th.get(k)) for k in INTENT_THRESHOLDS},
    }


def fingerprint(intent: dict) -> str:
    """PURE. 16 hex characters of the intent, key order irrelevant."""
    return hashlib.sha1(json.dumps(intent or {}, sort_keys=True, default=str).encode()).hexdigest()[:16]


def intent_changes(fields: dict, current: dict) -> bool:
    """PURE. Would a `PUT /plan` body change the intent? Only the fields it names count."""
    for k in INTENT_PLAN_FIELDS:
        if fields.get(k) is not None and (
                str(fields[k]) if k == "objective" else _num(fields[k])) != current.get(k):
            return True
    th = fields.get("thresholds") or {}
    for k in INTENT_THRESHOLDS:
        if k in th and _num(th.get(k)) != (current.get("limits") or {}).get(k):
            return True
    return False


async def latest(session, user):
    from sqlalchemy import select

    from app.models.tables import PlanVersion
    return (await session.execute(
        select(PlanVersion).where(PlanVersion.subject == user.email)
        .order_by(PlanVersion.created_at.desc()).limit(1))).scalars().first()


async def _book_now(session, user) -> dict:
    """The composed target at this moment, per class and per ticker (for the record)."""
    try:
        from app.services.plan_service import get_plan
        from app.services.recommendations import _book_target, plan_ticker_targets
        plan = await get_plan(session, user)
        bt = await _book_target(session, user, getattr(plan, "objective", None) or "Balanced")
        tk = await plan_ticker_targets(session, user, btgt=bt)
        return {"classes": {k: round(float(v), 4) for k, v in (bt.get("target") or {}).items()},
                "tickers": {k: round(float(v), 4) for k, v in tk.items() if v},
                "core_pct": _num(bt.get("core_pct"))}
    except Exception as exc:  # noqa: BLE001 -- the version is recorded without its book
        return {"error": str(exc)[:200]}


async def record(session, user, source: str, *, override: bool = False, note: str = "",
                 now: datetime | None = None):
    """Write a version if the intent changed since the last one. Flushes, never commits,
    never raises. Returns the new row or None."""
    try:
        from app.models.tables import PlanVersion
        intent = await intent_of(session, user)
        fp = fingerprint(intent)
        last = await latest(session, user)
        if last is not None and last.fingerprint == fp:
            return None
        row = PlanVersion(subject=user.email, fingerprint=fp,
                          source=(source if last is not None else "baseline")[:48],
                          intent=intent, book=await _book_now(session, user),
                          override=bool(override and last is not None), note=(note or "")[:500])
        # Stamped here, to the microsecond: a server default is the transaction's start on
        # Postgres and whole seconds on SQLite, so a baseline and the change right after it
        # could tie and list in the wrong order.
        row.created_at = now or datetime.now(timezone.utc)
        session.add(row)
        await session.flush()
        return row
    except Exception as exc:  # noqa: BLE001 -- a record must never cost the change itself
        logger.warning("plan version not recorded (%s): %s", source, exc)
        return None


async def observe(session, user):
    """The safety net: record a change no path reported. Runs in a savepoint so a
    failure here cannot abort the caller's transaction (Postgres)."""
    try:
        async with session.begin_nested():
            return await record(session, user, "observed")
    except Exception as exc:  # noqa: BLE001
        logger.warning("plan version observe failed: %s", exc)
        return None


# ------------------------------------------------------------------ the 30 days

def cooldown_of(rows: list, *, now: datetime, min_days: int = MIN_DAYS) -> dict:
    """PURE. `rows`: versions, any order, each with `created_at` and `source`. The last
    reshape (a version that is not the baseline) starts `min_days`."""
    real = [r for r in rows if (getattr(r, "source", "") or "") not in _NOT_A_RESHAPE
            and getattr(r, "created_at", None) is not None]
    if not real or min_days <= 0:
        return {"active": False, "last_at": None, "next_at": None, "days_since": None,
                "min_days": min_days}
    last = max(r.created_at for r in real)
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    nxt = last + timedelta(days=min_days)
    return {"active": now < nxt, "last_at": last.isoformat(), "next_at": nxt.isoformat(),
            "days_since": max(0, (now - last).days), "min_days": min_days}


async def cooldown(session, user, *, now: datetime | None = None) -> dict:
    from sqlalchemy import select

    from app.models.tables import PlanVersion
    rows = (await session.execute(select(PlanVersion).where(
        PlanVersion.subject == user.email))).scalars().all()
    return cooldown_of(rows, now=now or datetime.now(timezone.utc), min_days=_min_days())


async def refusal(session, user, *, override: bool) -> dict | None:
    """What a Plan route answers inside the 30 days, or None to go ahead."""
    cd = await cooldown(session, user)
    if not cd["active"] or override:
        return None
    return {"ok": False, "refused": REFUSED, "cooldown": cd,
            "error": (f"Your plan last changed {cd['days_since']} day(s) ago; it changes at most once in "
                      f"{cd['min_days']} days so each version gets time to show whether it works. "
                      f"Send override=true to change it anyway (it is recorded).")}


# ------------------------------------------------------------------ the record

def since(dates: list, pct: list, bench: list | None, start: str, end: str | None = None) -> dict | None:
    """PURE. The book's and SPY's return between `start` and `end` (ISO dates, end None =
    the last point), from the cumulative-% series nav-history serves."""
    pts = [(d, p, (bench[i] if bench and i < len(bench) else None))
           for i, (d, p) in enumerate(zip(dates or [], pct or []))]
    inside = [x for x in pts if x[0] >= start[:10] and (end is None or x[0] <= end[:10])]
    if len(inside) < 2:
        return None
    (d0, p0, b0), (d1, p1, b1) = inside[0], inside[-1]
    out = {"from": d0, "to": d1, "book_pct": round(((1 + p1 / 100) / (1 + p0 / 100) - 1) * 100, 2)}
    if b0 is not None and b1 is not None:
        out["spy_pct"] = round(((1 + b1 / 100) / (1 + b0 / 100) - 1) * 100, 2)
        out["vs_spy_pts"] = round(out["book_pct"] - out["spy_pct"], 2)
    return out


async def history(session, user, *, limit: int = 20) -> dict:
    """Every version, newest first, each with its record: how long it ran, the book against
    SPY in shekels while it did, and the decisions made under it (scored at +20 days)."""
    from sqlalchemy import select

    from app.models.tables import Decision, PlanVersion
    from app.services import nav_history
    rows = (await session.execute(select(PlanVersion).where(PlanVersion.subject == user.email)
                                  .order_by(PlanVersion.created_at.desc()).limit(max(1, min(limit, 100))))
            ).scalars().all()
    try:
        s = await nav_history.series_for(session, user, range_key="1Y")
    except Exception:  # noqa: BLE001
        s = {}
    dates, pct = s.get("dates") or [], s.get("pct") or []
    bench = (s.get("benchmark") or {}).get("pct")
    decs = (await session.execute(select(Decision).where(Decision.subject == user.email))).scalars().all()
    now = datetime.now(timezone.utc)
    out, end = [], None
    for r in rows:                                   # newest first: each ends where the next began
        start = r.created_at if r.created_at.tzinfo else r.created_at.replace(tzinfo=timezone.utc)
        stop = end or now
        under = [d for d in decs if d.decided_at and start <= (d.decided_at if d.decided_at.tzinfo
                                                                   else d.decided_at.replace(tzinfo=timezone.utc)) < stop]
        scored = [((d.scores or {}).get("h20") or {}) for d in under]
        scored = [x for x in scored if x.get("after_tax_ils") is not None]
        out.append({"id": str(r.id), "at": start.isoformat(), "source": r.source, "override": bool(r.override),
                    "note": r.note, "intent": r.intent, "book": r.book, "current": end is None,
                    "days": max(0, (stop - start).days),
                    "record": since(dates, pct, bench, start.date().isoformat(),
                                    None if end is None else end.date().isoformat()),
                    "decisions": len(under), "scored_h20": len(scored),
                    "after_tax_ils_h20": round(sum(float(x["after_tax_ils"]) for x in scored), 2)})
        end = start
    return {"ok": True, "min_days": _min_days(), "cooldown": await cooldown(session, user),
            "versions": out}


# ------------------------------------------------------------------ switching cost

def move_cost(*, held_ils: dict, nav: float, target: dict, gain_frac: dict,
              year_gain_ils: float = 0.0, cgt_rate: float = 0.25) -> dict:
    """PURE. The trades from today's holdings to `target` (ticker -> share of NAV): sells,
    buys, tax on the gains the sells realise after this year's losses, and the spread."""
    from app.services.tax_account import marginal_tax
    sells = buys = gains = 0.0
    for tk in set(held_ils) | set(target):
        d = float(target.get(tk, 0.0)) * nav - float(held_ils.get(tk, 0.0))
        if d < 0:
            sells += -d
            gains += -d * float(gain_frac.get(tk, 0.0))
        else:
            buys += d
    tax = marginal_tax(gains * cgt_rate, year_gain_ils, cgt_rate) if gains > 0 else 0.0
    spread = (sells + buys) * SPREAD_PCT / 100.0
    return {"sells_ils": round(sells, 2), "buys_ils": round(buys, 2), "tax_ils": round(tax, 2),
            "spread_ils": round(spread, 2), "total_ils": round(tax + spread, 2),
            "turnover_pct_of_book": round((sells + buys) / nav * 100.0, 1) if nav > 0 else None}


def switch_cost(*, held_ils: dict, nav: float, now_target: dict, new_target: dict, gain_frac: dict,
                year_gain_ils: float = 0.0, cgt_rate: float = 0.25) -> dict:
    """PURE. What moving to `new_target` costs, and how much of that the current plan
    would trade anyway (the book is rarely exactly on its target)."""
    new = move_cost(held_ils=held_ils, nav=nav, target=new_target, gain_frac=gain_frac,
                    year_gain_ils=year_gain_ils, cgt_rate=cgt_rate)
    cur = move_cost(held_ils=held_ils, nav=nav, target=now_target, gain_frac=gain_frac,
                    year_gain_ils=year_gain_ils, cgt_rate=cgt_rate)
    new["anyway_ils"] = cur["total_ils"]
    new["extra_ils"] = round(new["total_ils"] - cur["total_ils"], 2)
    new["basis"] = "estimate: today's prices, this year's gains, a 0.05% spread"
    return new


def target_after(card: dict, *, now_target: dict, sleeve_contrib: dict, core_basket_of, core_id,
                 core_pct: float, sleeve_target_of) -> dict | None:
    """PURE. The per-ticker target a plan card would leave, from what it changes:
    a core switch keeps the core's share and changes its basket; a sleeve move scales,
    removes or adds sleeves and the core takes up the difference. None if unknown."""
    ap = card.get("apply") if isinstance(card.get("apply"), dict) else {}
    kind = ap.get("kind")

    def with_core(sleeves_part: dict, cid, cpct: float) -> dict:
        out = dict(sleeves_part)
        basket = core_basket_of(cid) if cid else None
        if basket and cpct > 0:
            bsum = sum(w for w in basket.values() if w > 0)
            for tk, w in basket.items():
                if w > 0 and bsum > 0:
                    out[tk.upper()] = out.get(tk.upper(), 0.0) + w / bsum * cpct
        return out

    def summed(contrib: dict) -> dict:
        out: dict = {}
        for part in contrib.values():
            for tk, w in part.items():
                out[tk] = out.get(tk, 0.0) + w
        return out

    if kind == "frontier_core":
        if not core_basket_of(ap.get("strategy_id")):
            return None
        return with_core(summed(sleeve_contrib), ap.get("strategy_id"), core_pct)
    book = None
    if kind == "sleeve_move":
        # The card's book is the WHOLE set: a sleeve not in it is removed (`apply_move`).
        book = {**{k: 0.0 for k in sleeve_contrib}, **{k: float(v) for k, v in (ap.get("book") or {}).items()}}
    elif kind == "frontier_resize":
        book = {str(r.get("strategy_id")): float(r.get("to_pct") or 0.0) for r in ap.get("resizes") or []
                if r.get("strategy_id")}
        book = {**{k: None for k in sleeve_contrib}, **book}
    if book is None:
        return None
    contrib, delta = {}, 0.0
    for sid in set(sleeve_contrib) | set(book):
        old = sleeve_contrib.get(sid) or {}
        new_pct = book.get(sid)
        if new_pct is None:                          # not touched by a resize
            contrib[sid] = old
            continue
        part = sleeve_target_of(sid, new_pct) if new_pct > 0 else {}
        contrib[sid] = {k.upper(): float(v) for k, v in (part or {}).items()}
        delta += sum(contrib[sid].values()) - sum(old.values())
    return with_core(summed(contrib), core_id, max(0.0, core_pct - delta))


async def annotate(session, user, cards: list[dict]) -> dict:
    """Plan-change cards on Today get their switching cost and the current version's
    record. Returns the cooldown. Never raises."""
    plan_cards = [c for c in cards if is_plan_card(c)]
    cd = {"active": False}
    try:
        cd = await cooldown(session, user)
        if not plan_cards:
            return cd
        hist = await history(session, user, limit=1)
        cur = (hist.get("versions") or [None])[0]
        from app.core.config import get_settings
        from app.services import sleeve_service as sv
        from app.services.fx import book_nav_ils, position_value_ils
        from app.services.intake_service import list_positions
        from app.services.plan_service import get_plan
        from app.services.recommendations import _book_target, _unrealized_ils, plan_ticker_targets
        from app.services.strategies import core_weights
        from app.services.strategy_service import sleeve_targets
        from app.services.tax_account import year_net_gain
        rows = [p for p in await list_positions(session, user) if float(p.quantity or 0) > 0]
        nav = book_nav_ils(rows)
        held, gfrac = {}, {}
        for p in rows:
            tk = (p.ticker or "").upper()
            v = position_value_ils(p)
            held[tk] = held.get(tk, 0.0) + v
            if v > 0:
                g = _unrealized_ils([p], None, +1) - _unrealized_ils([p], None, -1)
                gfrac[tk] = g / v
        plan = await get_plan(session, user)
        bt = await _book_target(session, user, getattr(plan, "objective", None) or "Balanced")
        now_t = await plan_ticker_targets(session, user, btgt=bt)
        live = await sv.live_sleeve_targets(session, user)
        contrib = {s.strategy_id: {k.upper(): float(v) for k, v in (sleeve_targets(
            s.strategy_id, s.sleeve_pct, live=sv._live_for(live, s.strategy_id)) or {}).items()}
            for s in await sv.list_sleeves(session, user)}

        def _sleeve_t(sid, pct):
            return sleeve_targets(sid, pct, live=sv._live_for(live, sid)) or {}
        yg = await year_net_gain(session, user)
        cgt = float(get_settings().cgt_rate)
        for c in plan_cards:
            if cur:
                c["plan_record"] = {"since": cur["at"], "days": cur["days"], "record": cur["record"],
                                    "decisions": cur["decisions"], "after_tax_ils_h20": cur["after_tax_ils_h20"],
                                    "scored_h20": cur["scored_h20"]}
            try:
                new_t = target_after(c, now_target=now_t, sleeve_contrib=contrib, core_basket_of=core_weights,
                                     core_id=bt.get("core_strategy_id"), core_pct=float(bt.get("core_pct") or 0.0),
                                     sleeve_target_of=_sleeve_t)
                if new_t and nav > 0:
                    c["switch_cost"] = switch_cost(held_ils=held, nav=nav, now_target=now_t, new_target=new_t,
                                                   gain_frac=gfrac, year_gain_ils=yg, cgt_rate=cgt)
            except Exception as exc:  # noqa: BLE001
                logger.warning("switch cost failed for %s: %s", c.get("id"), exc)
    except Exception as exc:  # noqa: BLE001
        logger.warning("plan cards not annotated: %s", exc)
    return cd
