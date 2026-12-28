"""PR 177: urgent trades now, everything else on one weekly ticket (D158).

The 2026-12-06 trade review: 924 legs and 1.08M ILS traded on a ~20k book in a
quarter (~54x NAV); 143 ticker-days with the same ticker bought AND sold (27% of
volume); "Bring your core back" (`rec_f6f017`) accepted 24 times since 10-23.
Every generator was right about its own target and nothing stood between the
cards and the button, so they took turns undoing each other -- the C30-C47
backlog family, fixed one pair at a time.

This is the gate between the generators and Today (owner, 2026-12-06: "daily
and weekly, depends on the urgency"; defaults approved with the plan, D155):

* URGENT -- a protective exit (stop-loss, trailing stop, profit-protect, trend
  break), the drawdown guard, a full sale a stop asked for, a decision about a
  fired rule. Shown at once, every day, untouched by everything below.
* ROUTINE -- every other card that trades: realign, rebalance, bands and caps,
  cash redeploy, sleeve funding, buy ideas, swaps, resizes. Held until the
  weekly ticket opens (default Sunday 20:00 Israel time, open 28 hours), so
  they are decided together, once a week, instead of one at a time all week.
* COOLDOWN -- in the window too, a routine card waits if it is the same card as
  one accepted in the last N trading days (default 10), or if it would trade a
  ticker the other way from a routine decision in that time.
* Cards that change no holding (rules, plan settings, standing orders) pass.

A held card is not hidden: it is served under `ticket.held` with its reason and
when it is due, and can still be accepted from there (logged like any accept).
The minimum card size moves with the plan (min_card_trade 300 ILS / 1.5% of the
book, `headsup`). True netting of the week's cards into one set of trades is the
next step (BACKLOG TQ); this PR holds and groups them.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Jerusalem")

# Defaults (D155). Each is a setting (`thresholds`): ticket_weekday,
# ticket_hour, ticket_open_hours, cooldown_trading_days.
TICKET_WEEKDAY = 6          # Python's weekday: Monday 0 ... Sunday 6
TICKET_HOUR = 20            # local, Asia/Jerusalem
TICKET_OPEN_HOURS = 28      # Sunday 20:00 -> Monday midnight; 168 = always open (gate off)
COOLDOWN_TRADING_DAYS = 10
# PR 178 (owner 2026-12-06): routine trading per calendar quarter, in multiples of
# the book (0 = no budget); and a card family's track record -- held once this
# many of its decisions are scored at +20 trading days and they lost money.
TURNOVER_BUDGET_X = 4.0
TRACK_RECORD_MIN_SCORED = 10
SPREAD_PCT = 0.05          # estimated round-trip cost of a leg, % of its value

PROTECTIVE = frozenset({"stop_loss", "trailing_stop", "profit_protect", "trend_break",
                        "drawdown_guard"})
# The kinds that change a holding. Everything else (rules, settings, plan fields)
# changes no holding, so it is never held.
STOP_RETUNE_DAYS = 30     # PR 179.2 (D161): stop widths change with the plan, or monthly
STOP_WIDTH_KINDS = frozenset({"protection_plan", "frontier_rules"})
# PR 179.2: the trades a plan change mandates -- exempt from the turnover budget for the
# 30 days after a real version (the reshape window), when they are the switch itself.
TRANSITION_KINDS = frozenset({"core_to_basket", "rebalance_to_objective", "set_objective_and_rebalance",
                              "fund_sleeve", "fund_plan", "sleeve_fund"})


def changes_stop_widths(card: dict) -> bool:
    """PURE. Does this card widen, narrow, pause or remove an existing stop -- and add none?
    A card that adds a missing stop is protection first and is never held."""
    ap = card.get("apply") if isinstance(card.get("apply"), dict) else {}
    kind = ap.get("kind")
    if kind not in STOP_WIDTH_KINDS:
        return False
    if kind == "protection_plan":
        if ap.get("create"):
            return False
        return bool(ap.get("edit") or ap.get("delete"))
    return bool(ap.get("pause_rule_ids") or ap.get("widen") or ap.get("rules") or ap.get("changes")
                or ap.get("guard"))


TRADING_KINDS = frozenset({
    "trim", "sell_losers", "sell_position", "fee_swap", "rebalance_to_objective",
    "set_objective_and_rebalance", "buy_funded", "redeploy_cash", "fund_sleeve", "fund_plan",
    "core_to_basket", "frontier_resize", "frontier_core", "held_cash", "sleeve_move",
    "overweight_choice", "rule_vs_sleeve"})
# Always urgent by kind: a full exit a rule asked for, and a decision about a fired rule.
URGENT_KINDS = frozenset({"sell_position", "rule_vs_sleeve"})
_SELL_KINDS = frozenset({"trim", "sell_position", "sell_losers"})
_BUY_KINDS = frozenset({"buy_funded"})


def _setting(key: str, default):
    from app.services import thresholds
    try:
        return thresholds.get(key, default)
    except Exception:  # noqa: BLE001 -- a settings hiccup keeps the default
        return default


def rule_type_of(card: dict) -> str:
    ap = card.get("apply") if isinstance(card.get("apply"), dict) else {}
    meta = card.get("meta") if isinstance(card.get("meta"), dict) else {}
    return str(ap.get("rule_type") or meta.get("rule_type") or "").lower()


def tier_of(card: dict) -> str:
    """PURE. "urgent", "routine" or "none" (the card changes no holding)."""
    ap = card.get("apply") if isinstance(card.get("apply"), dict) else {}
    kind = str(ap.get("kind") or "none")
    if kind not in TRADING_KINDS:
        return "none"
    pri = card.get("priority") if isinstance(card.get("priority"), dict) else {}
    if kind in URGENT_KINDS or pri.get("protective") or rule_type_of(card) in PROTECTIVE:
        return "urgent"
    return "routine"


def card_sides(card: dict) -> dict[str, str]:
    """PURE. The tickers a card says it trades, and which way. {} when it does not say.

    Read from the card's own fields only (`apply.ticker`, `apply.tickers`,
    `apply.legs`, `meta.funding`), never from its prose.
    """
    ap = card.get("apply") if isinstance(card.get("apply"), dict) else {}
    meta = card.get("meta") if isinstance(card.get("meta"), dict) else {}
    kind = str(ap.get("kind") or "")
    out: dict[str, str] = {}

    def put(tk, side):
        t = str(tk or "").upper()
        if t and t != "CASH":
            out[t] = side if out.get(t, side) == side else "both"

    if ap.get("ticker") and kind in _SELL_KINDS:
        put(ap["ticker"], "Sell")
    elif ap.get("ticker") and kind in _BUY_KINDS:
        put(ap["ticker"], "Buy")
    for t in (ap.get("tickers") or []) if kind in _SELL_KINDS else []:
        put(t, "Sell")
    for leg in ap.get("legs") or []:
        if isinstance(leg, dict) and leg.get("ticker"):
            side = str(leg.get("side") or leg.get("action") or "buy").lower()
            put(leg["ticker"], "Sell" if side.startswith("sell") else "Buy")
    fund = meta.get("funding") if isinstance(meta.get("funding"), dict) else {}
    for s in (fund.get("sells") or []) + (ap.get("sells") or []):
        if isinstance(s, dict) and s.get("ticker"):
            put(s["ticker"], "Sell")       # a funded buy names what it sells (PR 178)
    return out


def card_tax_ils(card: dict) -> float | None:
    """PURE. The stand-alone tax a card's own preview estimates, or None if it says none."""
    ap = card.get("apply") if isinstance(card.get("apply"), dict) else {}
    meta = card.get("meta") if isinstance(card.get("meta"), dict) else {}
    sells = [x for x in (ap.get("sells") or []) if isinstance(x, dict)]
    if sells:
        return round(sum(float(x.get("tax_ils") or 0) for x in sells), 2)
    for src in (meta.get("plan"), meta.get("funding"), meta):
        if isinstance(src, dict):
            for k in ("tax_ils", "rebalance_tax_ils"):
                if src.get(k) is not None:
                    return round(float(src[k]), 2)
    if card.get("tax_ils") is not None:
        return round(float(card["tax_ils"]), 2)
    return None


def cost_of(card: dict, *, year_gain_ils: float, cgt_rate: float,
            spread_pct: float = SPREAD_PCT) -> dict | None:
    """PURE. What a routine card costs to act on: tax read against this year's net
    gain (`tax_account.marginal_tax`) plus an estimated spread on what it trades."""
    from app.services.tax_account import marginal_tax
    size = abs(float(card.get("est_amount") or 0.0))
    if size <= 0:
        return None
    t = card_tax_ils(card)
    tax = marginal_tax(t, year_gain_ils, cgt_rate) if t is not None else 0.0
    spread = round(size * float(spread_pct) / 100.0, 2)
    return {"tax_ils": tax, "tax_standalone_ils": t, "spread_ils": spread,
            "total_ils": round(tax + spread, 2), "pct_of_trade": round((tax + spread) / size * 100.0, 2),
            "basis": ("tax after this year's realised losses and gains so far; spread "
                      f"{spread_pct:g}% of the trade" + ("" if t is not None else "; tax not estimated by the card"))}


def trading_days_between(a: date, b: date) -> int:
    """PURE. Weekdays after `a` up to and including `b` (holidays not modelled)."""
    if b <= a:
        return 0
    n, d = 0, a
    while d < b:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def add_trading_days(a: date, n: int) -> date:
    d, left = a, int(n)
    while left > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            left -= 1
    return d


def window(now: datetime, *, weekday: int | None = None, hour: int | None = None,
           open_hours: float | None = None) -> dict:
    """PURE. Is the weekly ticket open at `now`, and when it opened / closes / opens next."""
    weekday = int(TICKET_WEEKDAY if weekday is None else weekday)
    hour = int(TICKET_HOUR if hour is None else hour)
    open_hours = float(TICKET_OPEN_HOURS if open_hours is None else open_hours)
    local = now.astimezone(TZ)
    back = (local.weekday() - weekday) % 7
    start = (local - timedelta(days=back)).replace(hour=hour, minute=0, second=0, microsecond=0)
    if start > local:
        start -= timedelta(days=7)
    end = start + timedelta(hours=open_hours)
    is_open = open_hours >= 168 or local < end
    nxt = start + timedelta(days=7)
    return {"open": bool(is_open), "opened_at": start.isoformat(),
            "closes_at": end.isoformat(), "next_opens_at": nxt.isoformat()}


def gate(cards: list[dict], *, now: datetime, decisions: list[dict],
         weekday: int | None = None, hour: int | None = None,
         open_hours: float | None = None, cooldown_days: int | None = None,
         nav: float = 0.0, quarter_turnover_ils: float = 0.0, budget_x: float | None = None,
         family_records: dict | None = None, min_scored: int | None = None,
         year_gain_ils: float = 0.0, cgt_rate: float = 0.25,
         reshape: dict | None = None, stops: dict | None = None) -> dict:
    """PURE. Split Today's cards into the ones shown now and the ones held.

    `decisions`: recent routine decisions as {"card_id", "decided_on" (date), "family",
    "legs": [{"ticker", "side"}]} -- the journal (PR 176.2). Returns
    {"shown": [...], "held": [...], "window": {...}}; a held card carries
    `ticket_hold = {"reason", "why", "until"}` and every trading card its `tier`.
    `reshape`: `plan_versions.cooldown` -- inside it a plan-change card waits (PR 179.1).
    `stops`: {"last_change_at", "plan_changed_since", "min_days"} -- a card that changes stop
    widths waits for a plan change or `min_days` since a card last changed one (PR 179.2).
    """
    cooldown_days = int(COOLDOWN_TRADING_DAYS if cooldown_days is None else cooldown_days)
    budget_x = float(TURNOVER_BUDGET_X if budget_x is None else budget_x)
    min_scored = int(TRACK_RECORD_MIN_SCORED if min_scored is None else min_scored)
    from app.services.decision_journal import FAMILY_LABELS, family_of
    over_budget = bool(budget_x > 0 and nav > 0 and quarter_turnover_ils >= budget_x * nav)
    win = window(now, weekday=weekday, hour=hour, open_hours=open_hours)
    today = now.astimezone(TZ).date()
    recent = []
    for d in decisions or []:
        day = d.get("decided_on")
        if isinstance(day, str):
            day = date.fromisoformat(day[:10])
        if day is None or trading_days_between(day, today) >= cooldown_days:
            continue
        recent.append({**d, "decided_on": day})
    from app.services.plan_versions import is_plan_card
    shown, held = [], []
    for c in cards:
        tier = tier_of(c)
        plan_card = is_plan_card(c)
        if plan_card and reshape and reshape.get("active"):
            # PR 179.1 (D160): one plan version a month. Accepting it here is the
            # one-tap override, and the version it makes records that it was one.
            if tier != "none":
                c["tier"] = tier
            c["ticket_hold"] = {
                "reason": "reshape",
                "why": (f"Your plan last changed {reshape.get('days_since')} day(s) ago. It changes at most once "
                        f"in {reshape.get('min_days')} days, so each version has time to show whether it works. "
                        f"Accept it here to change it anyway; the override is recorded."),
                "until": reshape.get("next_at")}
            held.append(c)
            continue
        if stops and changes_stop_widths(c):
            hold = _stop_hold(stops, now)
            if hold:
                c["ticket_hold"] = hold
                held.append(c)
                continue
        if tier == "none":
            shown.append(c)
            continue
        c["tier"] = tier
        if tier == "urgent":
            shown.append(c)
            continue
        cost = cost_of(c, year_gain_ils=year_gain_ils, cgt_rate=cgt_rate)
        if cost:
            c["cost"] = cost
        hold = None
        cid = str(c.get("id") or "")
        ap = c.get("apply") if isinstance(c.get("apply"), dict) else {}
        fam = family_of(str(ap.get("kind") or ""), rule_type_of(c) or None)
        rec = (family_records or {}).get(fam) or {}
        if int(rec.get("scored") or 0) >= min_scored and float(rec.get("after_tax_ils") or 0.0) < 0:
            hold = {"reason": "track_record",
                    "why": (f"{FAMILY_LABELS.get(fam, fam)}: your last {int(rec['scored'])} such decisions, "
                            f"scored 20 trading days on, lost {abs(float(rec['after_tax_ils'])):,.0f} ILS after tax "
                            f"against not making them. Accept it here if you still want it."),
                    "until": None, "family": fam}
        transition = bool(reshape and reshape.get("active")
                          and str(ap.get("kind") or "") in TRANSITION_KINDS)
        if hold is None and over_budget and not plan_card and not transition:
            # A plan change has its own limit (one a month); the budget is for routine trading.
            q_end = _quarter_end(now)
            hold = {"reason": "budget",
                    "why": (f"Routine trading this quarter is {quarter_turnover_ils:,.0f} ILS, past your budget of "
                            f"{budget_x:g}x the book ({budget_x * nav:,.0f} ILS). Protective exits still run."),
                    "until": q_end}
        same = [d for d in recent if cid and d.get("card_id") == cid]
        if hold is None and same:
            last = max(d["decided_on"] for d in same)
            hold = {"reason": "cooldown",
                    "why": f"You accepted this card on {last.isoformat()}; it rests "
                           f"{cooldown_days} trading days before it can trade again.",
                    "until": add_trading_days(last, cooldown_days).isoformat()}
        if hold is None:
            sides = card_sides(c)
            for d in sorted(recent, key=lambda x: x["decided_on"], reverse=True):
                for leg in d.get("legs") or []:
                    tk = str(leg.get("ticker") or "").upper()
                    mine = sides.get(tk)
                    if mine and mine != "both" and leg.get("side") and mine != leg["side"]:
                        hold = {"reason": "cooldown",
                                "why": (f"It would {mine.lower()} {tk}, which you "
                                        f"{'bought' if leg['side'] == 'Buy' else 'sold'} on "
                                        f"{d['decided_on'].isoformat()}; a routine trade does not "
                                        f"reverse another within {cooldown_days} trading days."),
                                "until": add_trading_days(d["decided_on"], cooldown_days).isoformat()}
                        break
                if hold:
                    break
        if hold is None and not win["open"]:
            hold = {"reason": "ticket",
                    "why": "Routine trades wait for the weekly trade ticket, so they are decided "
                           "together instead of one at a time.",
                    "until": win["next_opens_at"]}
        if hold:
            c["ticket_hold"] = hold
            held.append(c)
        else:
            shown.append(c)
    return {"shown": shown, "held": held, "window": win,
            "budget": {"quarter_turnover_ils": round(float(quarter_turnover_ils or 0.0), 2),
                       "budget_ils": round(budget_x * float(nav or 0.0), 2) if budget_x > 0 else None,
                       "over": over_budget}}


def _stop_hold(stops: dict, now: datetime) -> dict | None:
    """PURE. The hold on a stop-width card, or None when it may run now."""
    days = int(stops.get("min_days") if stops.get("min_days") is not None else STOP_RETUNE_DAYS)
    last = stops.get("last_change_at")
    if days <= 0 or not last or stops.get("plan_changed_since"):
        return None
    if isinstance(last, str):
        last = datetime.fromisoformat(last)
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    nxt = last + timedelta(days=days)
    if now >= nxt:
        return None
    return {"reason": "stop_cadence",
            "why": (f"A card last changed a stop's width on {last.astimezone(TZ).date().isoformat()}. "
                    f"Stop widths change with your plan or once every {days} days, so a stop is not "
                    f"re-set every week. Accept it here if you want it now."),
            "until": nxt.isoformat()}


def _quarter_start(now: datetime) -> date:
    d = now.astimezone(TZ).date()
    return date(d.year, 3 * ((d.month - 1) // 3) + 1, 1)


def _quarter_end(now: datetime) -> str:
    s = _quarter_start(now)
    m = s.month + 3
    nxt = date(s.year + (m > 12), m - 12 if m > 12 else m, 1)
    return nxt.isoformat()


def family_records(rows: list, *, horizon: str = "h20") -> dict:
    """PURE. Per family: how many decisions are scored at `horizon`, and their summed
    after-tax result. `rows`: Decision-like (family, scores)."""
    out: dict[str, dict] = {}
    for r in rows:
        s = (getattr(r, "scores", None) or {}).get(horizon)
        if not s:
            continue
        f = out.setdefault(getattr(r, "family", "") or "other", {"scored": 0, "after_tax_ils": 0.0})
        f["scored"] += 1
        f["after_tax_ils"] = round(f["after_tax_ils"] + float(s.get("after_tax_ils") or 0.0), 2)
    return out


async def recent_decisions(session, user, *, days: int = 21) -> list[dict]:
    """Routine decisions of the last `days` calendar days, for the cooldown."""
    from sqlalchemy import select

    from app.models.tables import Decision
    since = datetime.now(timezone.utc) - timedelta(days=days)
    rows = (await session.execute(select(Decision).where(
        Decision.subject == getattr(user, "email", None),
        Decision.decided_at >= since))).scalars().all()
    out = []
    for r in rows:
        if r.family == "exit":
            continue          # a protective exit is never a reason to hold a routine card
        out.append({"card_id": r.card_id, "family": r.family,
                    "decided_on": r.decided_at.astimezone(TZ).date(),
                    "legs": [{"ticker": x.get("ticker"), "side": x.get("side")}
                             for x in (r.legs or [])]})
    return out


async def apply_gate(session, user, cards: list[dict], *, now: datetime | None = None,
                     nav: float = 0.0) -> dict:
    """The gate with the user's settings and journal. Never raises: on failure every
    card is shown, as before this PR, and the reason is returned."""
    try:
        from sqlalchemy import select

        from app.core.config import get_settings
        from app.models.tables import Decision
        from app.services.tax_account import year_net_gain
        now = now or datetime.now(timezone.utc)
        decisions = await recent_decisions(session, user)
        rows = (await session.execute(select(Decision).where(
            Decision.subject == getattr(user, "email", None)))).scalars().all()
        q0 = _quarter_start(now)
        quarter = sum(float(x.get("value_ils") or 0.0) for r in rows
                      if r.family != "exit" and r.decided_at and r.decided_at.astimezone(TZ).date() >= q0
                      for x in (r.legs or []))
        from app.services import drawdown_budget, plan_versions
        wrote = await plan_versions.observe(session, user) is not None
        # PR 180.2 (D163) / PR 183 (D167): the book's guard sits at the drawdown hard limit.
        wrote = (await drawdown_budget.sync_guard(session, user) is not None) or wrote
        if wrote:
            # PR 180.2 fix: GET /recommendations commits only when a card is newly sighted
            # (C34); on a later build these writes were flushed and then rolled back --
            # production kept the guard at 25% (smoke a9e39ca). Commit them where they are
            # made. The session does not expire on commit (database.py), so the build
            # reads on unchanged.
            await session.commit()
        reshape = await plan_versions.annotate(session, user, cards)
        stops = await stop_changes(session, user) if any(changes_stop_widths(c) for c in cards) else None
        return gate(cards, now=now, decisions=decisions, reshape=reshape, stops=stops,
                    weekday=int(_setting("ticket_weekday", TICKET_WEEKDAY)),
                    hour=int(_setting("ticket_hour", TICKET_HOUR)),
                    open_hours=float(_setting("ticket_open_hours", TICKET_OPEN_HOURS)),
                    cooldown_days=int(_setting("cooldown_trading_days", COOLDOWN_TRADING_DAYS)),
                    nav=float(nav or 0.0), quarter_turnover_ils=quarter,
                    budget_x=float(_setting("turnover_budget_x", TURNOVER_BUDGET_X)),
                    family_records=family_records(rows),
                    min_scored=int(_setting("track_record_min_scored", TRACK_RECORD_MIN_SCORED)),
                    year_gain_ils=await year_net_gain(session, user),
                    cgt_rate=float(get_settings().cgt_rate))
    except Exception as exc:  # noqa: BLE001 -- a gate failure must not hide cards
        return {"shown": cards, "held": [], "window": None, "error": str(exc)}


async def stop_changes(session, user) -> dict:
    """When a CARD last changed a stop's width (edited or removed one; the rule history
    marks these `by: card`), and whether the plan changed after it."""
    from sqlalchemy import select

    from app.models.tables import PlanVersion, RuleEvent
    evs = (await session.execute(select(RuleEvent).where(
        RuleEvent.subject == getattr(user, "email", None),
        RuleEvent.outcome.in_(("edited", "deleted"))))).scalars().all()
    times = [e.outcome_at or e.created_at for e in evs
             if isinstance(e.action, dict) and e.action.get("by") == "card"
             and str(e.rule_type or "") in PROTECTIVE and (e.outcome_at or e.created_at)]
    last = max(times) if times else None
    changed = False
    if last is not None:
        if last.tzinfo is None:
            last = last.replace(tzinfo=timezone.utc)
        vs = (await session.execute(select(PlanVersion).where(
            PlanVersion.subject == getattr(user, "email", None),
            PlanVersion.source != "baseline"))).scalars().all()
        changed = any((v.created_at if v.created_at.tzinfo else v.created_at.replace(tzinfo=timezone.utc)) > last
                      for v in vs)
    return {"last_change_at": last.isoformat() if last else None, "plan_changed_since": changed,
            "min_days": int(_setting("stop_retune_days", STOP_RETUNE_DAYS))}


# ------------------------------------------------------------------ PR 177b

MAX_TICKET_CARDS = 8      # one request; each card rebuilds Today (seconds each)


async def accept_ticket(session, user, *, skip: list[str] | None = None,
                        now: datetime | None = None) -> dict:
    """PR 177b: accept the open ticket's routine cards in ONE action.

    Runs the routine cards shown on Today, highest priority first, through the
    same Accept as a single card (`apply_recommendation`, which writes the
    ledger, the tax account, the conservation check and the decision). Between
    cards Today is rebuilt, so each one is sized on the book the previous ones
    left -- and a card the earlier legs put to rest (it would now reverse one of
    them) is skipped, not run. Every decision carries the ticket's id.

    This is sequencing with a stop, not arithmetic netting: two cards that sell
    different things to buy different things both run. The rest rule is what
    stops them undoing each other (D158). Refused while the ticket is closed --
    a single card can still be accepted then.
    """
    import uuid as _uuid

    from app.services import buyback_hold as _bh
    from app.services import recommendations as rr

    built = await rr.build_recommendations(session, user)
    win = (built.get("ticket") or {}).get("window") or {}
    if not win.get("open"):
        return {"ok": False, "error": "The trade ticket is closed.",
                "reason": f"It opens {win.get('next_opens_at') or 'on the ticket day'}; "
                          "a single card can still be accepted from its own Accept."}
    skip = {str(s) for s in (skip or [])}
    queue = [c for c in (built.get("recommendations", []) + built.get("more_recommendations", []))
             if c.get("tier") == "routine"]
    ticket_id = "tkt_" + _uuid.uuid4().hex[:10]
    done, skipped, failed = [], [], []
    for c in queue:
        cid = str(c.get("id") or "")
        if cid in skip:
            skipped.append({"id": cid, "title": c.get("title"), "why": "you skipped it"})
            continue
        if len(done) >= MAX_TICKET_CARDS:
            skipped.append({"id": cid, "title": c.get("title"),
                            "why": f"over {MAX_TICKET_CARDS} trades in one run -- accept it next"})
            continue
        try:
            out = await rr.apply_recommendation(session, user, cid, include_held=False,
                                                ticket_id=ticket_id)
        except _bh.HeldBack as exc:
            await session.rollback()
            failed.append({"id": cid, "title": c.get("title"), "why": str(exc)})
            continue
        if out is None:
            skipped.append({"id": cid, "title": c.get("title"),
                            "why": "an earlier trade on this ticket changed it, or it now rests "
                                   "after one -- it is no longer offered"})
            continue
        if out.get("ok") is False:
            failed.append({"id": cid, "title": c.get("title"),
                           "why": " ".join(str(x) for x in (out.get("error"), out.get("reason")) if x)
                           or "refused"})
            continue
        await rr.complete_recommendation(session, user, cid, None)
        done.append({"id": cid, "title": c.get("title"), "applied": out.get("applied"),
                     "decision_id": out.get("decision_id"),
                     "tax_ils": out.get("tax_ils"), "nav_drift_ils": out.get("nav_drift_ils")})
    return {"ok": True, "ticket_id": ticket_id, "accepted": done, "skipped": skipped,
            "failed": failed,
            "note": (f"{len(done)} trade(s) accepted as one ticket"
                     + (f", {len(skipped)} skipped" if skipped else "")
                     + (f", {len(failed)} refused" if failed else "") + ".")}
