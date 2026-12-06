"""The decision journal: every accepted card, and later whether it worked (PR 176.2).

The 2026-12-06 trade review had to rebuild 879 ledger legs by hand to learn
that the protective exits earned about +22.9k ILS against holding while the
sleeve re-buys lost 24.5k. Nothing in the app recorded a DECISION -- only legs
-- so nothing could say which kind of card earns its keep.

Here each Accept that traded writes one `Decision`: its card, its FAMILY (the
groups the review scored), the plan it was made under, and its legs. A nightly
job scores it at +5, +20 and +60 trading days against NOT DOING IT:

    market effect = sum over legs of  side x value_ils x (P_ils(t+h) / P_ils(t0) - 1)

with buys +1 and sells -1, prices in shekels (close x USD/ILS for a dollar
fund), t0 the decision's day. A buy that then rose added value; a sell that then
rose cost it. The tax the decision paid is shown beside it ("after tax" =
effect - tax), and SPY in shekels over the same days is the yardstick.

Backfill: decisions are rebuilt from the ledger from 2026-10-23 on (the review
found the ledger before that cannot rebuild the book), one per card note, or
one per source and minute for legs a card did not name.
"""
from __future__ import annotations

import bisect
import hashlib
import logging
import re
from datetime import date, datetime, timedelta, timezone

logger = logging.getLogger("investwise.decisions")

HORIZONS = (5, 20, 60)
BACKFILL_FROM = "2026-10-23"
# Bumped when the rebuild changes: rows of an older rebuild are replaced once.
# v2 (PR 176.3): a card id is reused on later days, so one accept is a card AND a minute.
BACKFILL_VERSION = 2
FX_TICKER = "ILS=X"
BENCHMARK = "SPY"

FAMILY_LABELS = {
    "exit": "Protective exits",
    "band": "Band and cap trims",
    "realign": "Core realign and rebalances",
    "sleeve": "Sleeve funding",
    "cash": "Cash put to work",
    "idea": "Buy ideas and swaps",
    "plan": "Plan changes",
    "other": "Other",
}
_PROTECTIVE = {"stop_loss", "trailing_stop", "profit_protect", "trend_break", "drawdown_guard"}
_BANDS = {"rebalance_band", "max_weight"}
_BY_KIND = {
    "sell_position": "exit", "sell_losers": "exit", "rule_vs_sleeve": "exit",
    "overweight_choice": "band",
    "core_to_basket": "realign", "rebalance_to_objective": "realign",
    "set_objective_and_rebalance": "realign", "frontier_core": "realign",
    "rebalance_repair": "realign",
    "fund_sleeve": "sleeve", "fund_plan": "sleeve", "sleeve_fund": "sleeve",
    "sleeve_move": "sleeve", "relevel_sleeve_caps": "sleeve",
    "redeploy_cash": "cash", "held_cash": "cash", "held_cash_redeploy": "cash",
    "buy_funded": "idea", "fee_swap": "idea",
    "frontier_resize": "plan", "set_plan": "plan",
}


def family_of(kind: str, rule_type: str | None = None) -> str:
    """PURE. The family a card belongs to, from its kind and (for rule cards) rule type."""
    k = (kind or "").lower()
    rt = (rule_type or "").lower()
    if rt in _PROTECTIVE:
        return "exit"
    if rt in _BANDS:
        return "band"
    if k == "trim":
        return "band" if rt else "exit"
    return _BY_KIND.get(k, "other")


# ------------------------------------------------------------------ the legs

def legs_of(detail: dict) -> list[dict]:
    """PURE. The traded legs an apply handler reported, in one shape.

    Handlers describe their work three ways (see `recommendations._record_apply`):
    dicts, ticker strings with `shares` / `gross_ils` beside them, or a single
    bought ticker. CASH and zero legs are dropped.
    """
    out: list[dict] = []
    tax = float(detail.get("tax_ils") or 0.0)
    gain = detail.get("gain_ils")
    sold = detail.get("sold") or []
    for i, s in enumerate(sold):
        if isinstance(s, dict):
            leg = {"ticker": s.get("ticker"), "side": "Sell", "shares": s.get("shares"),
                   "price": s.get("price"), "value_ils": s.get("value_ils") or s.get("ils"),
                   "tax_ils": s.get("tax_ils"), "gain_ils": s.get("gain_ils"),
                   "market": s.get("market")}
        elif isinstance(s, str):
            parts = s.split()
            if len(parts) == 2 and parts[0].replace(".", "", 1).isdigit():
                leg = {"ticker": parts[1], "side": "Sell", "shares": float(parts[0])}
            else:
                leg = {"ticker": s, "side": "Sell", "shares": detail.get("shares"),
                       "price": detail.get("price"), "value_ils": detail.get("gross_ils")}
        else:
            continue
        if leg.get("tax_ils") is None:
            leg["tax_ils"] = tax if i == 0 else 0.0
        if leg.get("gain_ils") is None and gain is not None:
            leg["gain_ils"] = float(gain) if i == 0 else 0.0
        out.append(leg)
    bought = detail.get("bought")
    if isinstance(bought, list):
        for b in bought:
            if isinstance(b, dict):
                out.append({"ticker": b.get("ticker"), "side": "Buy", "shares": b.get("shares"),
                            "price": b.get("price"),
                            "value_ils": (b.get("amount_ils") or b.get("value_ils") or b.get("ils")),
                            "market": b.get("market")})
    elif isinstance(bought, str):
        out.append({"ticker": bought, "side": "Buy", "shares": detail.get("shares"),
                    "price": detail.get("price"), "value_ils": detail.get("value_ils")})
    clean = []
    for leg in out:
        tk = str(leg.get("ticker") or "").upper()
        v = float(leg.get("value_ils") or 0.0)
        if not tk or tk == "CASH" or v <= 0:
            continue
        clean.append({"ticker": tk, "side": leg["side"],
                      "shares": round(float(leg.get("shares") or 0.0), 6),
                      "price": round(float(leg.get("price") or 0.0), 4),
                      "value_ils": round(v, 2),
                      "tax_ils": round(float(leg.get("tax_ils") or 0.0), 2),
                      "gain_ils": (None if leg.get("gain_ils") is None
                                   else round(float(leg["gain_ils"]), 2)),
                      "market": leg.get("market")})
    return clean


async def plan_version(session, user) -> str | None:
    """A short fingerprint of the plan a decision was made under: objective + sleeves."""
    from sqlalchemy import select

    from app.models.tables import PlanSleeve
    from app.services.plan_service import get_plan
    try:
        plan = await get_plan(session, user)
        rows = (await session.execute(select(PlanSleeve).where(
            PlanSleeve.subject == getattr(user, "email", None)))).scalars().all()
        parts = [str(getattr(plan, "objective", "") or "")]
        parts += sorted(f"{r.strategy_id}:{float(r.sleeve_pct or 0):.2f}:{int(bool(r.is_core))}"
                        for r in rows)
        return hashlib.sha1("|".join(parts).encode()).hexdigest()[:12]
    except Exception:  # noqa: BLE001
        return None


async def record(session, user, *, card_id: str, kind: str, title: str = "",
                 reason: str = "", rule_type: str | None = None, detail: dict,
                 decided_at: datetime | None = None, ticket_id: str | None = None) -> object | None:
    """Write one decision for an Accept that traded. Never raises; nothing if no legs."""
    from app.models.tables import Decision
    try:
        legs = legs_of(detail or {})
        if not legs:
            return None
        row = Decision(subject=getattr(user, "email", None) or "", card_id=(card_id or "")[:64],
                       kind=(kind or "")[:40], family=family_of(kind, rule_type),
                       title=(title or "")[:200], reason=(reason or "")[:500],
                       plan_version=await plan_version(session, user),
                       decided_at=decided_at or datetime.now(timezone.utc),
                       legs=legs, benchmark={"ticker": BENCHMARK, "basis": "ILS",
                                             # PR 177b: accepted as part of one weekly ticket.
                                             **({"ticket": ticket_id} if ticket_id else {})})
        session.add(row)
        await session.flush()
        return row
    except Exception as exc:  # noqa: BLE001 -- the journal must not cost a trade
        logger.warning("decision journal: could not record %s (%s): %s", kind, card_id, exc)
        return None


# ------------------------------------------------------------------ backfill

_CARD = re.compile(r"card (\S+)")


def group_ledger(rows: list[dict], *, since: str = BACKFILL_FROM) -> list[dict]:
    """PURE. Ledger legs -> decisions: one per card note and minute, else per source and minute.

    A card's id is stable across days (the core realign card `rec_f6f017` was
    accepted on 2026-10-23 and again on 10-31), so the card alone merged a week
    of accepts into one decision -- 99 legs, 120k ILS (PR 176.3). One accept
    writes its legs within the same minute.

    `rows` are ledger dicts (`ledger_service.recent` shape plus `at`). Only Buy and
    Sell legs from `since` on; CASH and zero-value legs dropped.
    """
    groups: dict[tuple, dict] = {}
    for r in sorted(rows, key=lambda x: str(x.get("at") or "")):
        at = str(r.get("at") or "")
        if at[:10] < since or r.get("side") not in ("Buy", "Sell"):
            continue
        tk = str(r.get("ticker") or "").upper()
        if not tk or tk == "CASH" or float(r.get("value_ils") or 0) <= 0:
            continue
        m = _CARD.search(str(r.get("note") or ""))
        key = (r.get("source") or "", m.group(1) if m else "", at[:16])
        g = groups.setdefault(key, {"card_id": m.group(1) if m else "", "kind": r.get("source") or "",
                                    "decided_at": at, "legs": []})
        g["legs"].append({"ticker": tk, "side": r["side"],
                          "shares": round(float(r.get("quantity") or 0), 6),
                          "price": round(float(r.get("price") or 0), 4),
                          "value_ils": round(float(r.get("value_ils") or 0), 2),
                          "tax_ils": round(float(r.get("tax_ils") or 0), 2),
                          "gain_ils": r.get("gain_ils"), "market": r.get("market")})
    return list(groups.values())


async def backfill(session, user) -> int:
    """Rebuild decisions from the ledger since BACKFILL_FROM, once. Returns rows written."""
    from sqlalchemy import select

    from app.models.tables import Decision, RuleEvent, Transaction
    subj = getattr(user, "email", None)
    mine = (await session.execute(select(Decision).where(Decision.subject == subj))).scalars().all()
    rebuilt = [d for d in mine if (d.benchmark or {}).get("backfilled")]
    if rebuilt and all((d.benchmark or {}).get("backfilled") == BACKFILL_VERSION for d in rebuilt):
        return 0
    live = [d for d in mine if not (d.benchmark or {}).get("backfilled")]
    for d in rebuilt:                     # an older rebuild is replaced, once
        await session.delete(d)
    await session.flush()
    start = datetime.fromisoformat(BACKFILL_FROM).replace(tzinfo=timezone.utc)
    q = select(Transaction).where(Transaction.subject == subj, Transaction.executed_at >= start)
    if live:
        # Accepts since PR 176.2 wrote their own decision: the ledger fills in only before them.
        q = q.where(Transaction.executed_at < min(d.decided_at for d in live))
    txs = (await session.execute(q)).scalars().all()
    rows = [{"at": t.executed_at.isoformat() if t.executed_at else "", "ticker": t.ticker,
             "side": t.txn_type, "quantity": float(t.quantity or 0), "price": float(t.price or 0),
             "value_ils": float(t.value_ils or 0), "tax_ils": float(t.tax_ils or 0),
             "gain_ils": (None if t.gain_ils is None else float(t.gain_ils)),
             "source": t.source, "note": t.note, "market": t.market} for t in txs]
    # A rule card's note names "rule_<id prefix>": its rule type says exit or band.
    events = (await session.execute(select(RuleEvent).where(
        RuleEvent.subject == subj))).scalars().all() if hasattr(RuleEvent, "subject") else []
    rule_types = {str(e.rule_id).replace("-", "")[:8]: (e.rule_type or "") for e in events
                  if getattr(e, "rule_id", None)}
    n = 0
    for g in group_ledger(rows):
        rt = None
        cid = g["card_id"]
        if cid.startswith("rule_"):
            rt = rule_types.get(cid[5:13])
        try:
            at = datetime.fromisoformat(g["decided_at"])
        except ValueError:
            continue
        session.add(Decision(subject=subj or "", card_id=cid[:64], kind=g["kind"][:40],
                             family=family_of(g["kind"], rt), title="(rebuilt from the ledger)",
                             reason="", plan_version=None, decided_at=at, legs=g["legs"],
                             benchmark={"ticker": BENCHMARK, "basis": "ILS",
                                        "backfilled": BACKFILL_VERSION}))
        n += 1
    await session.flush()
    return n


# ------------------------------------------------------------------ scoring

def _at(index: dict, keys: list, d: str):
    i = bisect.bisect_right(keys, d) - 1
    return index[keys[i]] if i >= 0 else None


def score_one(legs: list[dict], decided_on: str, calendar: list[str], closes: dict,
              fx: dict, ccy: dict, *, horizons=HORIZONS) -> dict:
    """PURE. A decision's market effect at each horizon it has reached.

    `calendar`: the benchmark's trading days, sorted. `closes`: ticker -> {date: close}.
    `fx`: {date: USD/ILS}. `ccy`: ticker -> "USD" | "ILS". Includes the benchmark
    (key `BENCHMARK`) for the yardstick. A horizon not reached yet, or a leg with no
    price at either end, is left out (and the horizon is then not scored).
    """
    fkeys = sorted(fx)

    def p_ils(tk, d):
        idx = closes.get(tk) or {}
        keys = sorted(idx)
        c = _at(idx, keys, d)
        if c is None:
            return None
        if ccy.get(tk, "USD") == "ILS":
            return float(c)
        r = _at(fx, fkeys, d)
        return float(c) * float(r) if r else None

    i0 = bisect.bisect_right(calendar, decided_on) - 1
    out = {}
    if i0 < 0:
        return out
    d0 = calendar[i0]
    tax = sum(float(leg.get("tax_ils") or 0) for leg in legs)
    for h in horizons:
        if i0 + h >= len(calendar):
            continue
        dh = calendar[i0 + h]
        effect, ok = 0.0, True
        for leg in legs:
            a, b = p_ils(leg["ticker"], d0), p_ils(leg["ticker"], dh)
            if not a or not b:
                ok = False
                break
            sign = 1.0 if leg["side"] == "Buy" else -1.0
            effect += sign * float(leg["value_ils"]) * (b / a - 1.0)
        if not ok:
            continue
        sa, sb = p_ils(BENCHMARK, d0), p_ils(BENCHMARK, dh)
        out[f"h{h}"] = {"from": d0, "to": dh, "effect_ils": round(effect, 2),
                        "tax_ils": round(tax, 2), "after_tax_ils": round(effect - tax, 2),
                        "spy_pct": (round((sb / sa - 1.0) * 100, 2) if sa and sb else None)}
    return out


async def score_pending(session, user, *, history=None) -> dict:
    """Score every decision with a horizon still open. `history(ticker, days)` -> [(date, close)]."""
    from sqlalchemy import select

    from app.models.tables import Decision
    from app.services.fx import price_currency
    if history is None:
        from app.providers.registry import guarded_history as history
    subj = getattr(user, "email", None)
    rows = (await session.execute(select(Decision).where(Decision.subject == subj))).scalars().all()
    todo = [r for r in rows if len((r.scores or {})) < len(HORIZONS)]
    if not todo:
        return {"scored": 0, "open": 0}
    oldest = min(r.decided_at for r in todo).date()
    days = max(60, (date.today() - oldest).days + 120)
    series = {}
    tickers = {BENCHMARK, FX_TICKER}
    ccy = {BENCHMARK: "USD"}
    for r in todo:
        for leg in r.legs or []:
            tickers.add(leg["ticker"])
            ccy[leg["ticker"]] = price_currency(leg.get("market"), {})
    for tk in sorted(tickers):
        try:
            series[tk] = {str(d)[:10]: float(c) for d, c in (history(tk, days) or []) if c}
        except Exception as exc:  # noqa: BLE001 -- one ticker's feed must not stop the rest
            logger.warning("decision scoring: no history for %s: %s", tk, exc)
            series[tk] = {}
    calendar = sorted(series.get(BENCHMARK) or {})
    fx = series.pop(FX_TICKER, {})
    if not calendar or not fx:
        raise RuntimeError("decision scoring: no benchmark or USD/ILS history")
    scored = 0
    now = datetime.now(timezone.utc)
    for r in todo:
        s = score_one(r.legs or [], r.decided_at.date().isoformat(), calendar, series, fx, ccy)
        if len(s) > len(r.scores or {}):
            r.scores = {**(r.scores or {}), **s}
            r.scored_at = now
            scored += 1
    await session.flush()
    return {"scored": scored, "open": len(todo)}


def run_decision_scores_blocking() -> dict:
    """APScheduler entrypoint: backfill once, then score what is due, for every user
    with a ledger. Own NullPool engine in its own loop (CLAUDE.md, cross-loop)."""
    import asyncio

    async def _run() -> dict:
        from sqlalchemy import select
        from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
        from sqlalchemy.pool import NullPool

        from app.core.config import get_settings
        from app.models.tables import Transaction
        from app.services.feed_service import ensure_user

        engine = create_async_engine(get_settings().database_url, poolclass=NullPool)
        Session = async_sessionmaker(engine, expire_on_commit=False)
        users, backfilled, scored = 0, 0, 0
        try:
            async with Session() as session:
                subjects = [s for s in (await session.scalars(
                    select(Transaction.subject).distinct())).all() if s]
            for subj in subjects:
                async with Session() as session:
                    user = await ensure_user(session, subj)
                    backfilled += await backfill(session, user)
                    out = await score_pending(session, user)
                    scored += out.get("scored", 0)
                    await session.commit()
                    users += 1
        finally:
            await engine.dispose()
        return {"users": users, "backfilled": backfilled, "scored": scored}

    return asyncio.run(_run())


# ------------------------------------------------------------------ the view

def scorecard(rows: list, *, since: str | None = None) -> dict:
    """PURE. Per family: count, turnover, tax, and value added at each horizon.

    `rows`: Decision-like objects. Value added sums only the decisions scored at
    that horizon, and says how many that is.
    """
    fams: dict[str, dict] = {}
    best: list[tuple] = []
    for r in rows:
        when = r.decided_at.date().isoformat() if r.decided_at else ""
        if since and when < since:
            continue
        f = fams.setdefault(r.family or "other", {
            "family": r.family or "other", "label": FAMILY_LABELS.get(r.family or "other", r.family),
            "count": 0, "turnover_ils": 0.0, "tax_ils": 0.0,
            **{f"h{h}": {"after_tax_ils": 0.0, "effect_ils": 0.0, "scored": 0} for h in HORIZONS}})
        f["count"] += 1
        legs = r.legs or []
        f["turnover_ils"] += sum(float(x.get("value_ils") or 0) for x in legs)
        f["tax_ils"] += sum(float(x.get("tax_ils") or 0) for x in legs)
        sc = r.scores or {}
        for h in HORIZONS:
            s = sc.get(f"h{h}")
            if s:
                f[f"h{h}"]["after_tax_ils"] += float(s.get("after_tax_ils") or 0)
                f[f"h{h}"]["effect_ils"] += float(s.get("effect_ils") or 0)
                f[f"h{h}"]["scored"] += 1
        latest = next((sc[f"h{h}"] for h in reversed(HORIZONS) if sc.get(f"h{h}")), None)
        if latest:
            best.append((float(latest["after_tax_ils"]), {
                "id": str(r.id), "decided_on": when, "family": r.family, "kind": r.kind,
                "title": r.title, "tickers": sorted({x["ticker"] for x in legs}),
                "after_tax_ils": latest["after_tax_ils"], "horizon": latest["to"]}))
    out = []
    for f in fams.values():
        f["turnover_ils"] = round(f["turnover_ils"], 2)
        f["tax_ils"] = round(f["tax_ils"], 2)
        for h in HORIZONS:
            f[f"h{h}"]["after_tax_ils"] = round(f[f"h{h}"]["after_tax_ils"], 2)
            f[f"h{h}"]["effect_ils"] = round(f[f"h{h}"]["effect_ils"], 2)
        out.append(f)
    out.sort(key=lambda x: -x["turnover_ils"])
    best.sort(key=lambda t: t[0])
    total = {"count": sum(f["count"] for f in out),
             "turnover_ils": round(sum(f["turnover_ils"] for f in out), 2),
             "tax_ils": round(sum(f["tax_ils"] for f in out), 2)}
    return {"families": out, "total": total,
            "worst": [b for _, b in best[:5]], "best": [b for _, b in best[::-1][:5]],
            "horizons": list(HORIZONS)}


async def scorecard_for(session, user, *, days: int = 90) -> dict:
    from sqlalchemy import select

    from app.models.tables import Decision
    since = (date.today() - timedelta(days=int(days))).isoformat()
    # The first read rebuilds the journal from the ledger (DB only, once), so the
    # history shows the day this ships; the scores still come from the nightly job.
    try:
        if await backfill(session, user):
            await session.commit()
    except Exception as exc:  # noqa: BLE001 -- the view must still answer
        await session.rollback()
        logger.warning("decision journal: backfill on read failed: %s", exc)
    rows = (await session.execute(select(Decision).where(
        Decision.subject == getattr(user, "email", None)))).scalars().all()
    out = scorecard(rows, since=since)
    out["since"] = since
    out["days"] = int(days)
    out["basis"] = ("Each decision against not making it: buys +, sells -, prices in shekels "
                    "(close x USD/ILS), from the decision's day; after tax = effect - the tax it paid.")
    return out
