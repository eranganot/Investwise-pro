"""PR 136a (wave 5): the best book the app can measure for the goal, goal unchanged.

The sleeve plan's wave 5 (owner-approved; design 2026-10-18 in SLEEVE_OVERLAP_PLAN_2026-10-14.md):

**Step A -- which sleeves, what sizes**, scored by the goal model with the rules as armed. From the book as it is,
each step tries adding every catalogue strategy (never a same-bet look-alike of what is held, never Explore-only)
and removing each sleeve. Every candidate is scored beside the current book in ONE solve, so both read the same
price window (PR 135c). The best candidate is then re-sized by the goal model's own proposal and re-checked. A step
is kept only when it raises the goal chance by `optimizer_min_step_pts` or more -- or, the chance flat, adds 2% at the
confidence bar -- and the chance of halving stays within `halve_limit_pct` (or no higher than today's, when today's
is already over it). No step may cost GOAL_DROP_GUARD_PTS of goal chance (PR 173, D152; `_judge`). At most
`MAX_STEPS` steps.

**Step B -- protection and core**: the best book through the full solve -- the protection retune against the halving
limit and the core choice -- reported beside it (their own cards act on them after the next solve).

**An empty book** (a new user) starts all core -- the user's own core, read at run time, never a fixed mix (owner) --
and the search only adds. A "%/yr" goal is scored on a nominal amount (its chance does not depend on the amount).

Nightly (job `book_optimizer`, 05:10) and on demand; stored per user in `kv_settings`. Read-only on the book.

Not financial advice.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger("investwise")

KV_PREFIX = "book_optimizer:"
MAX_STEPS = 3
MIN_STEP_PTS = 1.0                 # default; the setting is `optimizer_min_step_pts`. PR 173: was 0.5,
                                   # under the 0.3-0.8 pt window noise measured on one pair live 2026-12-02
NOMINAL_NAV = 10_000.0             # an empty book's stand-in amount (a %/yr goal is scale-free)


def _min_step() -> float:
    from app.services import thresholds
    return float(thresholds.get("optimizer_min_step_pts", MIN_STEP_PTS))


def _cat():
    from app.services import strategy_catalog
    return strategy_catalog


def candidates(current: dict[str, float], corr: dict | None, *, cash_floor_pct: float = 0.0,
               blocked: set | frozenset = frozenset()) -> list[dict]:
    """One step's candidate books. Pure. Each: {kind, sleeve, book}.
    PR 185 (D169): `blocked` are strategies the admission gate would refuse as a new sleeve --
    never proposed as an add (a card may not offer what its Accept will refuse)."""
    from app.services import sleeve_diversity as div
    cat = _cat()
    out = []
    room = 100.0 - sum(current.values()) - cash_floor_pct
    for sid in cat.active_ids():
        e = cat.get(sid) or {}
        if sid in current or e.get("explore_only") or sid in blocked:
            continue
        if div.same_bets_for(sid, list(current), corr):
            continue
        size = min(float(e.get("sleeve_pct") or 0.0), room)
        # PR 186 (C49): never past what its 2x/3x fund may be held at, the sleeves beside it counted.
        from app.services import leveraged_ceiling as _lc
        fund_cap = _lc.sleeve_cap_pct(sid, current)
        if fund_cap is not None:
            size = min(size, fund_cap)
        if size < 1.0:
            continue
        out.append({"kind": "add", "sleeve": sid, "book": {**current, sid: size}})
    for sid in current:
        out.append({"kind": "remove", "sleeve": sid, "book": {k: v for k, v in current.items() if k != sid}})
    return out


def _amount_step_pct() -> float:
    """C29: with the goal chance unchanged, a change counts when it adds this share of the
    amount at the bar (A2r's bar). PR 173: measured live 2026-12-02, the same pair of books
    scored in four windows moved their amount gap by at most ~0.6% of the amount, so 2% is
    above the noise once both books come from one solve."""
    from app.services.frontier_service import RETUNE_MATERIAL_AMOUNT_PCT
    return float(RETUNE_MATERIAL_AMOUNT_PCT)


GOAL_DROP_GUARD_PTS = 1.0   # PR 173 (D152): no change may cost this much goal chance or more


FALL_STEP_PTS = 2.0          # PR 180.3 (D164): a step toward the budget counts from 2 points of worst fall
FALL_SLACK_PTS = 0.5         # noise between two solves of one window


def _budget() -> float | None:
    """PR 183 (D167): the HARD limit (35) -- what `_judge_budget` and `_review` judge against.
    The warning level (20) ranks nothing; `_warn()` carries it for the card's words."""
    from app.services import drawdown_budget
    b = drawdown_budget.limit_pct()
    return b if b > 0 else None


def _warn() -> float | None:
    from app.services import drawdown_budget
    b = drawdown_budget.budget_pct()
    return b if b > 0 else None


def _fall(row: dict) -> float | None:
    x = (row or {}).get("worst_fall_at_bar_pct")
    return float(x) if x is not None else None


def _judge_budget(b: dict, a: dict, budget: float | None, base: dict) -> dict:
    """PURE. PR 180.3 (D164): the drawdown budget is a hard limit and it wins over the goal
    (owner, 2026-12-06 and 2026-12-07). Applied over `_judge`'s verdict (`base`):

      * the held book within budget, the change over it -> tier 0, `over_budget` (never
        recommended; listed with what it would buy);
      * the held book OVER budget:
          - the change brings it within -> tier 3 (first, whatever it does to the goal);
          - it stays over but cuts the worst fall by FALL_STEP_PTS or more -> tier 2.5,
            the smaller fall first;
          - it deepens the fall -> tier 0, `over_budget`;
          - otherwise `_judge` stands (a goal change that leaves the fall where it is).
    A row without a worst fall (a stand-in, or a solve without one) leaves `_judge` standing."""
    out = {**base, "over_budget": False, "fall_pts": None}
    fb, fa = _fall(b), _fall(a)
    if budget is None or fb is None or fa is None:
        return out
    out["fall_pts"] = round(fa - fb, 2)
    goal, amount_pct = base["goal_pts"], base.get("amount_pct") or 0.0
    if fb <= budget:
        if fa > budget:
            out.update(tier=0, material=False, over_budget=True, key=(0, goal, amount_pct))
        return out
    if fa <= budget:
        out.update(tier=3, material=True, key=(3, goal, amount_pct), basis="budget")
    elif fa <= fb - FALL_STEP_PTS:
        out.update(tier=2.5, material=True, key=(2.5, -fa, goal), basis="budget")
    elif fa > fb + FALL_SLACK_PTS:
        out.update(tier=0, material=False, over_budget=True, key=(0, goal, amount_pct))
    return out


def _judge(b: dict, a: dict, min_step: float) -> dict:
    """PR 173 (D152, owner 2026-12-02, supersedes D130's ranking): how a change compares
    with its baseline from the SAME solve. Pure.

    The goal chance comes first again. D130 ranked by the amount at the bar because every
    book read 0.1-1.2% then; once the sleeves made the chance differ (0% to over 10%), that
    ranking accepted a step taking it 3.0% -> 0.0% for ~1,000 more at the bar (live
    2026-12-02, stored optimiser run 05:11). So:
      * tier 2 -- the chance rises by `min_step` or more: ranked by the points it adds;
      * tier 1 -- the chance is flat (under `min_step` up, under GOAL_DROP_GUARD_PTS down):
        the amount at the bar breaks the tie, and counts from `_amount_step_pct()`;
      * tier 0 -- the chance falls by GOAL_DROP_GUARD_PTS or more: never offered, whatever
        it adds at the bar.
    A row without the amount (a stand-in) can only be tier 2 or 0."""
    goal = float(a["p_goal_pct"]) - float(b["p_goal_pct"])
    ab, aa = b.get("amount_at_confidence"), a.get("amount_at_confidence")
    amount = (float(aa) - float(ab)) if (ab and aa is not None) else None
    amount_pct = (amount / float(ab) * 100.0) if amount is not None else None
    if goal >= min_step:
        tier, material = 2, True
    elif goal <= -GOAL_DROP_GUARD_PTS:
        tier, material = 0, False
    else:
        tier = 1
        material = amount_pct is not None and amount_pct >= _amount_step_pct()
    ap = amount_pct if amount_pct is not None else 0.0
    key = (tier, goal, ap) if tier == 2 else (tier, ap, goal)   # the other number breaks a tie
    return {"goal_pts": round(goal, 2), "amount_ils": (round(amount, 2) if amount is not None else None),
            "amount_pct": (round(amount_pct, 2) if amount_pct is not None else None),
            "tier": tier, "material": material, "key": key,
            "basis": "p_goal" if tier == 2 or amount is None else "amount"}


def _ok_halve(after: float | None, before: float | None, limit: float) -> bool:
    if after is None:
        return False
    return after <= limit or (before is not None and after <= before)


async def optimize(session, user) -> dict:
    """Run steps A and B. Read-only."""
    from app.services import frontier_service as fs
    from app.services import sleeve_diversity as div
    from app.services import sleeve_service as sv
    from app.services.intake_service import list_positions
    from app.services.plan_service import get_plan
    from app.services.strategy_service import _snapshot

    plan = await get_plan(session, user)
    if plan is None or getattr(plan, "target_roi_pct", None) is None:
        return {"ok": False, "reason": "NO_GOAL",
                "detail": "the goal model needs a yearly return target and a deadline on the plan"}
    held = {s.strategy_id: float(s.sleeve_pct or 0.0) for s in await sv.list_sleeves(session, user)}
    nav = float(_snapshot(await list_positions(session, user)).get("nav") or 0.0)
    nominal = NOMINAL_NAV if nav <= 0 else None
    limit = float(fs.settings_of(plan)["halve_limit_pct"])
    corr = await div.load_correlations(session)
    min_step = _min_step()
    budget = _budget()
    from app.services import admission_gate
    blocked = await admission_gate.blocked_ids(session)      # PR 185: never proposed as an add

    async def pair(cur: dict, cand: dict, adds: list[str]) -> tuple[dict, dict] | None:
        res = await fs.score_books(session, user, [cur, cand], extra_sleeves=adds or None, nominal_nav=nominal)
        if not res.get("ok") or not all(s.get("ok") for s in res["scores"]):
            return None
        return res["scores"][0], res["scores"][1]

    current = dict(held)
    start = await fs.score_books(session, user, [current], nominal_nav=nominal)
    if not start.get("ok") or not start["scores"][0].get("ok"):
        return {"ok": False, "reason": start.get("reason") or start["scores"][0].get("reason")}
    steps, tried, singles = [], 0, []
    for step_no in range(MAX_STEPS):
        best = None
        cands = candidates(current, corr, blocked=blocked)
        if step_no == 0 and len(current) > 1:
            # C29: the plainest alternative to the sleeves -- none of them, all core.
            cands.append({"kind": "remove_all", "sleeve": None, "book": {}})
        for c in cands:
            adds = [s for s in c["book"] if s not in held]
            got = await pair(current, c["book"], adds)
            tried += 1
            if not got:
                continue
            b, a = got
            j = _judge_budget(b, a, budget, _judge(b, a, min_step))
            ok_h = _ok_halve(a.get("p_halve_pct"), b.get("p_halve_pct"), limit)
            if step_no == 0:
                # C29: every single change measured from the book as held, for the review card.
                # PR 173: with ITS OWN baseline -- the held book from the same solve.
                singles.append({"kind": c["kind"], "sleeve": c["sleeve"], "book": c["book"], "basis": j["basis"],
                                "gain": j["amount_ils"], "goal_pts": j["goal_pts"], "tier": j["tier"],
                                "key": list(j["key"]), "material": bool(j["material"]),
                                "over_budget": bool(j.get("over_budget")), "fall_pts": j.get("fall_pts"),
                                "within_halving": bool(ok_h),
                                "before": {k: b.get(k) for k in _ROW_KEYS},
                                "after": {k: a.get(k) for k in _ROW_KEYS}})
            if c["kind"] == "remove_all":
                continue
            if j["material"] and ok_h:
                if best is None or j["key"] > best["key"]:
                    best = {**c, "key": j["key"], "adds": adds, "after": a, "before": b}
        if best is None:
            break
        # Re-size the winning set the way the goal model would, and keep that if it is at least as good.
        # PR 173: "as good" compares each book with its own baseline (C43: two solves, two windows).
        book = best["book"]
        prop = {k: float(v) for k, v in (best["after"].get("proposed") or {}).items() if k in book}
        if prop and prop != book:
            got = await pair(current, prop, best["adds"])
            if got:
                jr = _judge_budget(got[0], got[1], budget, _judge(got[0], got[1], min_step))
                if jr["material"] and jr["key"] >= best["key"] \
                        and _ok_halve(got[1].get("p_halve_pct"), got[0].get("p_halve_pct"), limit):
                    book, best["before"], best["after"], best["key"] = prop, got[0], got[1], jr["key"]
                    if step_no == 0:
                        sb = next((x for x in singles if x["kind"] == best["kind"] and x["sleeve"] == best["sleeve"]),
                                  None)
                        if sb is not None:
                            sb.update(book=prop, resized=True, before={k: got[0].get(k) for k in _ROW_KEYS},
                                      after={k: got[1].get(k) for k in _ROW_KEYS}, gain=jr["amount_ils"],
                                      goal_pts=jr["goal_pts"], tier=jr["tier"], key=list(jr["key"]))
        jb = _judge_budget(best["before"], best["after"], budget, _judge(best["before"], best["after"], min_step))
        steps.append({"kind": best["kind"], "sleeve": best["sleeve"], "book": book,
                      "goal_pts": jb["goal_pts"], "gain": jb["amount_ils"],
                      "after": {k: best["after"].get(k) for k in ("p_goal_pct", "p_halve_pct", "amount_at_confidence",
                                                                  "roi_at_confidence_pct")}})
        current = book

    # The whole change in one solve (one window), and step B on the result.
    adds = [s for s in current if s not in held]
    final = await fs.score_books(session, user, [held, current], extra_sleeves=adds or None,
                                 nominal_nav=nominal, full=True)
    fin_before, fin_after = (final["scores"] if final.get("ok") and len(final["scores"]) == 2 else (None, None))
    keys = ("p_goal_pct", "p_halve_pct", "median", "growth_cagr_pct", "p_goal_without_rules_pct",
            "p_halve_without_rules_pct", "amount_at_confidence", "roi_at_confidence_pct")
    return {"ok": True, "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "starter": nav <= 0, "nominal_nav": nominal, "held": held, "best": current,
            "halve_limit_pct": limit, "min_step_pts": min_step, "candidates_tried": tried,
            "on_track_pct": round(float(fs.settings_of(plan)["goal_confidence"]) * 100.0, 1),
            "steps": steps,
            "before": {k: (fin_before or start["scores"][0]).get(k) for k in keys},
            "after": {k: fin_after.get(k) for k in keys} if fin_after and fin_after.get("ok") else None,
            "protection": (fin_after or {}).get("protection"), "core": (fin_after or {}).get("core"),
            "converged": len(steps) < MAX_STEPS,
            "review": _review(singles, steps, held, current, fin_before, fin_after, start["scores"][0], min_step,
                              budget=budget),
            "drawdown_budget_pct": budget, "drawdown_warning_pct": _warn(),
            "rules_fp": await rules_fingerprint(session, user)}


_ROW_KEYS = ("p_goal_pct", "p_halve_pct", "amount_at_confidence", "roi_at_confidence_pct",
             # PR 180.1 (D162): beside the goal's chance, every option's worst fall and its chance
             # to end ahead of SPY, path by path.
             "worst_fall_at_bar_pct", "worst_fall_median_pct", "p_beat_benchmark_pct")


async def rules_fingerprint(session, user) -> str:
    """PR 173: the armed rules the result was measured with -- the goal model replays them.

    Seen live 2026-12-02: the 05:11 run scored the book with the SMH trailing stop armed
    (goal chance 3.0%); the owner paused it at 05:46, the same book then measured 10.5%,
    and Today kept showing the 05:11 numbers. A card measured on rules that are no longer
    the user's is not shown (`card`)."""
    import hashlib

    from sqlalchemy import select

    from app.models.tables import TradingRule
    rows = (await session.scalars(select(TradingRule).where(TradingRule.subject == user.email,
                                                            TradingRule.active.is_(True)))).all()
    parts = sorted(f"{r.id}|{r.rule_type}|{r.ticker}|{float(r.level or 0.0):.6f}|{r.mode}" for r in rows)
    return hashlib.sha1("\n".join(parts).encode()).hexdigest()[:16]


def _review(singles, steps, held, best_book, fin_before, fin_after, start_row, min_step: float = MIN_STEP_PTS,
            *, budget: float | None = None) -> dict:
    """C29: the book against the index, and every measured change, best first.

    PR 173 (D152): best first means the goal chance first, the amount at the bar only to
    break a tie (`_judge`), and a change that costs GOAL_DROP_GUARD_PTS of chance is never
    an option. Each option carries the baseline FROM ITS OWN SOLVE: the card used to draw
    every arrow from the final solve's baseline while the option came from another solve,
    and a ~1,000 window difference read as gain (C43). Each option is measured alone
    against the book as held, so the numbers are not additive; the combined set is its own
    option. Pure."""
    base = fin_before or start_row or {}
    opts = []
    for x in singles:
        # PR 180.3: "all core" is an option only as a way back inside the drawdown budget.
        if (x["kind"] == "remove_all" and float(x.get("tier") or 0) < 2.5) \
                or not (x["material"] and x["within_halving"]):
            continue
        opts.append({"kind": "sleeve", "move": x["kind"], "sleeve": x["sleeve"], "book": x["book"],
                     "resized": bool(x.get("resized")), "gain_ils": x.get("gain"), "goal_pts": x.get("goal_pts"),
                     "tier": x.get("tier"), "key": x.get("key"), "before": x.get("before"), **x["after"]})
    if len(steps) > 1 and fin_before and fin_after and fin_after.get("ok"):
        j = _judge_budget(fin_before, fin_after, budget, _judge(fin_before, fin_after, min_step))
        if j["material"]:
            opts.append({"kind": "sleeve", "move": "set", "sleeve": None, "book": best_book,
                         "steps": [{"kind": s["kind"], "sleeve": s["sleeve"]} for s in steps],
                         "gain_ils": j["amount_ils"], "goal_pts": j["goal_pts"], "tier": j["tier"],
                         "key": list(j["key"]), "before": {k: fin_before.get(k) for k in _ROW_KEYS},
                         **{k: fin_after.get(k) for k in _ROW_KEYS}})
    pr = (fin_before or {}).get("protection") or {}
    ch = pr.get("changes") or {}
    cur_a, best_a = pr.get("current_amount_at_confidence"), pr.get("best_amount_at_confidence")
    if pr.get("material") and cur_a and best_a and float(best_a) > float(cur_a) \
            and (ch.get("widen") or ch.get("pause_rule_ids") or ch.get("guard") or ch.get("guard_settings")):
        p_before = {"p_goal_pct": base.get("p_goal_pct"), "p_halve_pct": base.get("p_halve_pct"),
                    "amount_at_confidence": cur_a, "roi_at_confidence_pct": base.get("roi_at_confidence_pct"),
                    "worst_fall_at_bar_pct": base.get("worst_fall_at_bar_pct")}
        p_after = {"p_goal_pct": pr.get("best_p_goal_pct"), "p_halve_pct": pr.get("best_p_halve_pct"),
                   "amount_at_confidence": best_a, "roi_at_confidence_pct": pr.get("best_roi_at_confidence_pct"),
                   "worst_fall_at_bar_pct": pr.get("best_worst_fall_at_bar_pct")}
        if p_before["p_goal_pct"] is not None and p_after["p_goal_pct"] is not None:
            j = _judge_budget(p_before, p_after, budget, _judge(p_before, p_after, min_step))
        else:
            j = {"tier": 1, "key": (1, (float(best_a) - float(cur_a)) / float(cur_a) * 100.0, 0.0), "goal_pts": None}
        if j["tier"] > 0:
            opts.append({"kind": "protection", "changes": ch, "gain_ils": round(float(best_a) - float(cur_a), 2),
                         "goal_pts": j["goal_pts"], "tier": j["tier"], "key": list(j["key"]), "before": p_before,
                         **p_after})
    opts.sort(key=lambda o: tuple(-float(v) for v in (o.get("key") or (0, 0, 0))))
    # PR 180.3 (D164): what breaking the budget would buy -- never an option, always shown.
    over = sorted((x for x in singles if x.get("over_budget") and x["kind"] != "remove_all"
                   and (x.get("goal_pts") or 0) > 0),
                  key=lambda x: -(x.get("goal_pts") or 0))[:3]
    over_budget = [{"move": x["kind"], "sleeve": x["sleeve"], "book": x["book"], "goal_pts": x.get("goal_pts"),
                    "gain_ils": x.get("gain"), "fall_pts": x.get("fall_pts"), **x["after"]} for x in over]
    all_core = next((x for x in singles if x["kind"] == "remove_all"), None)
    return {"before": {k: base.get(k) for k in _ROW_KEYS}, "benchmark": base.get("benchmark"),
            "options": opts[:5], "measured": len(singles),
            "all_core": ({**all_core["after"], "gain_ils": all_core["gain"], "goal_pts": all_core.get("goal_pts")}
                         if all_core else None),
            "amount_step_pct": _amount_step_pct(), "min_step_pts": min_step,
            "goal_drop_guard_pts": GOAL_DROP_GUARD_PTS,
            # PR 183 (D167): `drawdown_budget_pct` is the hard limit the options were judged by;
            # `tiered` marks a review solved with the two levels (an older one was judged at 20).
            "drawdown_budget_pct": budget, "drawdown_warning_pct": _warn(), "tiered": True,
            "over_budget": over_budget,
            "held_over_budget": bool(budget is not None and _fall(base) is not None and _fall(base) > budget)}


async def load(session, user) -> dict:
    from app.models.tables import KVSetting
    row = await session.get(KVSetting, KV_PREFIX + user.email)
    if row is None:
        return {}
    try:
        return json.loads(row.value or "{}")
    except ValueError:
        return {}


async def refresh(session, user) -> dict:
    from app.models.tables import KVSetting
    out = await optimize(session, user)
    if not out.get("ok"):
        return {**out, "stored": False}
    key = KV_PREFIX + user.email
    row = await session.get(KVSetting, key)
    if row is None:
        session.add(KVSetting(key=key, value=json.dumps(out)))
    else:
        row.value = json.dumps(out)
    await session.commit()
    return {**out, "stored": True}


async def refresh_all(session) -> dict:
    """Nightly: every user with a plan goal. One bad book never stops the rest."""
    from sqlalchemy import select

    from app.models.tables import Plan, User
    users = list((await session.scalars(
        select(User).join(Plan, Plan.user_id == User.id).where(Plan.target_roi_pct.is_not(None)))).all())
    done = failed = 0
    from app.services import thresholds
    from app.services.plan_service import get_plan
    for user in users:
        try:
            # PR 173: the owner's own thresholds (optimizer_min_step_pts ...) -- a request
            # sets them in `acting_user`; the nightly pass used to run on the defaults.
            thresholds.use(await get_plan(session, user))
            r = await refresh(session, user)
            done += 1 if r.get("stored") else 0
            failed += 0 if r.get("stored") else 1
        except Exception:  # noqa: BLE001
            logger.warning("book optimizer failed for a user", exc_info=False)
            failed += 1
    return {"optimizer_stored": done, "optimizer_failed": failed}


async def _job() -> dict:
    # Own NullPool engine in this loop (CLAUDE.md, "Cross-loop sessions").
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from sqlalchemy.pool import NullPool

    from app.core.config import get_settings
    engine = create_async_engine(get_settings().database_url, poolclass=NullPool)
    try:
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            return await refresh_all(session)
    finally:
        await engine.dispose()


def run_book_optimizer_blocking() -> dict:
    """APScheduler entrypoint. RAISES when every user failed, so `_guarded` records it."""
    import asyncio
    res = asyncio.run(_job())
    if res["optimizer_failed"] and not res["optimizer_stored"]:
        raise RuntimeError(f"book optimizer: every user failed ({res['optimizer_failed']})")
    logger.info("book optimizer: %s", res)
    return res


# --------------------------------------------------------------------------- #
# PR 136b: the card
# --------------------------------------------------------------------------- #
def _name(sid: str) -> str:
    return ((_cat().get(sid) or {}).get("name") or sid)


def _p(x) -> str:
    return f"{float(x):g}%" if x is not None else "?"


async def _lever_sentence(session, user, r: dict) -> str:
    """What would close the gap, in numbers, from the stored goal solve (PR 138).

    The ceiling note used to say only that nothing could be accepted. The levers the
    solve measured -- a target the book can reach, a deposit, a later deadline -- were
    on Today only as separate cards, and a card that was ignored left the owner with no
    sign that the lever existed. Words only: this changes no number and no card."""
    try:
        from app.services.frontier_service import latest
        row = await latest(session, user)
        d = (row.detail or {}) if row is not None else {}
    except Exception:  # noqa: BLE001 - a note must not break Today
        return ""
    lv, g = d.get("levers") or {}, d.get("goal") or {}
    if not lv:
        return ""
    bar = _p(r.get("on_track_pct"))
    parts = []
    from app.services.frontier_service import below_benchmark, benchmark_line
    bm = d.get("benchmark")
    # C26 (owner, 2026-10-23): with beat-the-market sleeves the bar is the index; a
    # target below it is not a lever. The note says how the book compares instead.
    bench_txt = benchmark_line(bm, lv, star=float(r.get("on_track_pct") or 70.0),
                               sized_words=" with your protective rules armed")
    if not below_benchmark(bm, lv) and lv.get("roi_at_confidence_pct") is not None and g.get("roi_pct") is not None \
            and float(lv["roi_at_confidence_pct"]) < float(g["roi_pct"]) and lv.get("amount_at_confidence"):
        parts.append(f"lower your target return from {_p(g['roi_pct'])}/yr to {_p(lv['roi_at_confidence_pct'])}/yr "
                     f"(about {float(lv['amount_at_confidence']):,.0f} by {str(g.get('deadline') or '')[:4]}, "
                     f"a {bar} chance)")
    need = ((d.get("tail") or {}).get("before") or {}).get("extra_monthly_needed")
    if lv.get("extra_monthly_ils"):
        parts.append(f"add about {float(lv['extra_monthly_ils']):,.0f} a month")
    elif lv.get("deadline_extra_years"):
        parts.append(f"move the deadline out by about {float(lv['deadline_extra_years']):g} years")
    if not (lv.get("extra_monthly_ils") or lv.get("deadline_extra_years")):
        tail = ("With your protective rules armed the model finds no deposit and no later deadline that reaches "
                "the bar" + (f"; on the plain history basis, which ignores the rules, about {float(need):,.0f} a month "
                             "more would" if need else "") + ".")
    else:
        tail = ""
    out = f" {bench_txt}" if bench_txt else ""
    if parts:
        out += " What would close the gap: " + "; or ".join(parts) + "."
    if tail:
        out += " " + tail
    return out


async def card(session, user) -> list[dict]:
    """"The best book we can measure for your goal", from the stored result.

    * a better book, by `material_odds_pts` or more -> an actionable card; Accept sets the
      sleeves (sells nothing; the trim and "Fund this sleeve" cards carry the trades);
    * an empty book -> the same card as the STARTER book;
    * nothing material, while the goal chance is under the on-track bar -> one plain card
      that says so, with the best measured and the price of the halving limit (the chance
      without the protective rules, and its chance of halving) -- the one lever left.
    Nothing when the result is about a different book than the one held."""
    from app.services import sleeve_service as sv
    from app.services.frontier_service import _material
    from app.services.recommendations import _rid
    from app.services.sleeve_moves import _sizes_line

    r = await load(session, user)
    if not r.get("ok"):
        return []
    held = {s.strategy_id: float(s.sleeve_pct or 0.0) for s in await sv.list_sleeves(session, user)}
    if {k: round(v, 4) for k, v in held.items()} != {k: round(float(v), 4) for k, v in (r.get("held") or {}).items()}:
        return []
    if r.get("rules_fp") and r["rules_fp"] != await rules_fingerprint(session, user):
        return []
    b, a = r.get("before") or {}, r.get("after") or {}
    if b.get("p_goal_pct") is None:
        return []
    if r.get("review") and not r.get("starter") and (r["review"].get("before") or {}).get("amount_at_confidence"):
        return await _review_card(session, user, r, held)
    gain = (float(a["p_goal_pct"]) - float(b["p_goal_pct"])) if a.get("p_goal_pct") is not None else 0.0
    steps = r.get("steps") or []
    step_txt = "; ".join(f"{'add' if st['kind'] == 'add' else 'remove'} {_name(st['sleeve'])} (+{st['goal_pts']:g})"
                         for st in steps)
    price = ""
    if b.get("p_goal_without_rules_pct") is not None and b.get("p_halve_without_rules_pct") is not None:
        price = (f" Without your protective rules the chance is {_p(b['p_goal_without_rules_pct'])}, with a "
                 f"{_p(b['p_halve_without_rules_pct'])} chance of the book halving; your halving limit is "
                 f"{_p(r.get('halve_limit_pct'))}. Changing that limit is the one lever left, and it is yours.")
    extras = []
    pr = r.get("protection") or {}
    if pr.get("material"):
        extras.append(f"On that book, retuning your protection measures {_p(pr.get('best_p_goal_pct'))} "
                      f"(halving {_p(pr.get('best_p_halve_pct'))}) -- its own card follows the next solve.")
    co = r.get("core") or {}
    from app.services.frontier_service import CORE_SWITCH
    if co.get("outcome") == CORE_SWITCH and co.get("best_name"):
        extras.append(f"A different core, {co['best_name']}, measures better on that book -- its own card "
                      f"follows the next solve.")
    starter = bool(r.get("starter"))
    if steps and (starter or gain >= _material()):
        return [{
            "id": _rid("optimizer", *sorted(f"{k}:{v:g}" for k, v in (r.get("best") or {}).items())),
            "dimension": "goal", "severity": "HIGH",
            "title": ((f"Your starter book: goal chance {_p(a['p_goal_pct'])}" if starter else
                       f"The best book we can measure for your goal: {_p(b['p_goal_pct'])} -> "
                       f"{_p(a['p_goal_pct'])}")),
            "why": (f"Measured by your goal model with your rules ({str(r.get('as_of', ''))[:10]}): goal chance "
                    f"{_p(b['p_goal_pct'])} -> {_p(a['p_goal_pct'])}; chance the book halves "
                    f"{_p(b.get('p_halve_pct'))} -> {_p(a.get('p_halve_pct'))} (your limit {_p(r.get('halve_limit_pct'))}). "
                    f"Steps: {step_txt}." + (" " + " ".join(extras) if extras else "")),
            "action": f"Accept changes your plan: {_sizes_line(held, r['best'])}.",
            "impact": ("Nothing is bought or sold by Accepting. A sleeve that shrinks gets its trim card and a new "
                       "one gets \"Fund this sleeve\", each naming every trade and its tax first."),
            "how": ["Accept changes the sleeve sizes on your plan",
                    "The trades come next, on their own cards, each shown before it happens",
                    "No brokerage order is placed"],
            "persistent": True,
            "apply": {"kind": "sleeve_move", "held": held, "book": r["best"]},
            "meta": {"optimizer": True, "starter": starter, "before": b, "after": a, "gain_pts": round(gain, 2),
                     "steps": steps, "as_of": r.get("as_of")},
        }]
    if float(b["p_goal_pct"]) < float(r.get("on_track_pct") or 70.0):
        best = a.get("p_goal_pct") if a.get("p_goal_pct") is not None else b["p_goal_pct"]
        levers_txt = await _lever_sentence(session, user, r)
        # C26: the note can now carry only the index comparison, which names no
        # lever; the halving limit is still the only one then.
        if "What would close the gap" in levers_txt:
            # PR 138c: seen live 2026-10-23 -- "Changing that limit is the one lever left"
            # followed by "What would close the gap: lower your target return ...".
            price = price.replace("Changing that limit is the one lever left, and it is yours.",
                                  "Changing that limit is one lever, and it is yours.")
        return [{
            "id": _rid("optimizer_ceiling", round(float(best))),
            "dimension": "goal", "severity": "LOW",
            "title": f"No sleeve change we can measure lifts your goal chance much above {_p(best)}",
            "why": (f"The optimiser tried {r.get('candidates_tried', 0)} changes -- adding or removing strategies "
                    f"from the catalogue, sized by your goal model, with your rules as armed -- and none raises the "
                    f"chance by {_material():g} points or more within your halving limit. Your goal chance "
                    f"is {_p(b['p_goal_pct'])}; your on-track bar is {_p(r.get('on_track_pct'))}." + price + levers_txt),
            "action": "Nothing to accept here. The target, the deadline, the deposits and the halving limit are yours to set on the Plan tab.",
            "impact": "This is what the measurements say, not a recommendation to trade.",
            "how": ["Plan tab -> your goal and its limits", "Holdings -> Rules for the protective rules"],
            "meta": {"optimizer": True, "ceiling": True, "before": b, "after": a, "as_of": r.get("as_of")},
        }]
    return []


# --------------------------------------------------------------------------- #
# C29: "Your book vs the S&P 500" -- one card, ranked options
# --------------------------------------------------------------------------- #
REVIEW_KIND = "book_review"
REVIEW_MAX = 5


def _rule_words(rv: dict) -> str:
    """PR 173 (D152): what an option must do, in words."""
    step = float(rv.get("min_step_pts") or MIN_STEP_PTS)
    guard = float(rv.get("goal_drop_guard_pts") or GOAL_DROP_GUARD_PTS)
    return (f"{step:g} point{'s' if step != 1 else ''} or more -- or, leaving it within {guard:g} "
            f"point{'s' if guard != 1 else ''} of today's, "
            f"adds {float(rv.get('amount_step_pct', 2.0)):g}% or more at the bar")


def _ils(x) -> str:
    return f"\u20aa{float(x):,.0f}"


def _roi(x) -> str:
    return f"{float(x):.1f}%/yr" if x is not None else "?"


def _option_label(o: dict, held: dict) -> str:
    from app.services.sleeve_moves import _sizes_line
    if o["kind"] == "protection":
        ch = o.get("changes") or {}
        n = len(ch.get("widen") or [])
        parts = []
        if n:
            parts.append(f"widen {n} stop{'s' if n != 1 else ''} (none is removed)")
        if ch.get("pause_rule_ids"):
            k = len(ch["pause_rule_ids"])
            parts.append(f"pause {k} take-profit{'s' if k != 1 else ''}")
        if ch.get("guard") or ch.get("guard_settings"):
            parts.append("re-set the drawdown guard")
        return "Protection: " + ", ".join(parts)
    if o["move"] == "add":
        return f"Add {_name(o['sleeve'])} at {float(o['book'].get(o['sleeve'], 0)):g}%"
    if o["move"] == "remove":
        return f"Remove the {_name(o['sleeve'])} sleeve"
    if o["move"] == "remove_all":
        return "Move everything into the core (no sleeves)"
    return f"All {len(o.get('steps') or [])} changes together: {_sizes_line(held, o['book'])}"


async def _protection_still_measured(session, user, ch: dict) -> bool:
    """The rules the option was measured on are still the user's (else Accept would refuse)."""
    import uuid

    from app.models.tables import TradingRule
    for w in ch.get("widen") or []:
        try:
            r = await session.get(TradingRule, uuid.UUID(str(w["rule_id"])))
        except Exception:  # noqa: BLE001
            r = None
        if r is None or r.subject != user.email or not r.active \
                or abs(float(r.level or 0.0) - float(w["from_level"])) > 1e-6:
            return False
    for rid in ch.get("pause_rule_ids") or []:
        try:
            r = await session.get(TradingRule, uuid.UUID(str(rid)))
        except Exception:  # noqa: BLE001
            r = None
        if r is None or r.subject != user.email or not r.active:
            return False
    return True


async def _review_card(session, user, r: dict, held: dict) -> list[dict]:
    """C29 (owner, 2026-10-24): "the chances to beat the market (SPY) with my current
    portfolio is only 4.2% ... I would expect a recommendation card that reviews my
    portfolio and says what I need to add, remove or edit"; answered "one card, ranked
    options". The book's return at the bar against SPY's on the same paths, then every
    change the reviewer measured that adds `amount_step_pct` or more there within the
    halving limit, best first, each with its own number. Accept runs the chosen one
    through its existing path (`sleeve_move`, `frontier_rules`). Nothing is bought or sold."""
    from app.services.frontier_service import CORE_SWITCH, RULES_CARD_KIND
    from app.services.recommendations import _rid

    rv = r["review"]
    b = rv["before"]
    bm = rv.get("benchmark") or {}
    bar = r.get("on_track_pct")
    bm_roi = bm.get("roi_at_confidence_pct")
    below = bm_roi is not None and b.get("roi_at_confidence_pct") is not None \
        and float(b["roi_at_confidence_pct"]) < float(bm_roi)
    opts = []
    for o in rv.get("options") or []:
        if o["kind"] == "protection" and not await _protection_still_measured(session, user, o.get("changes") or {}):
            continue
        opts.append(o)
    opts = opts[:REVIEW_MAX]
    if rv.get("drawdown_budget_pct") and not rv.get("tiered"):
        # PR 183 (D167): solved when 20% was the hard limit -- its options were ranked "back
        # inside 20 first". Not shown; the next solve (nightly, or a refresh) is judged by the tiers.
        return []
    over_b = bool(rv.get("held_over_budget"))
    if not opts and not below and not over_b and float(r["before"].get("p_goal_pct") or 0.0) >= float(bar or 70.0):
        return []
    when = str(r.get("as_of", ""))[:10]
    bm_label = bm.get("label") or "the S&P 500"
    bm_name = "the S&P 500" if bm.get("ticker") == "SPY" else bm_label
    title = (f"Your book vs {bm_name}: {_roi(b.get('roi_at_confidence_pct'))} vs {_roi(bm_roi)} at your {bar:g}% bar"
             if bm_roi is not None else
             f"Your book reaches {_roi(b.get('roi_at_confidence_pct'))} at your {bar:g}% bar")
    why = (f"Measured by your goal model with your rules as armed ({when}): at your {bar:g}% bar the book "
           f"reaches about {_ils(b['amount_at_confidence'])} ({_roi(b.get('roi_at_confidence_pct'))})")
    if bm.get("amount_at_confidence"):
        why += (f"; {bm_name} ({bm.get('ticker')}) on the same paths, with no rules and no cash, about "
                f"{_ils(bm['amount_at_confidence'])} ({_roi(bm_roi)})")
    why += (f". The review measured {rv.get('measured', 0)} changes -- adding or removing a catalogue strategy, "
            f"sized by your goal model, and your protection retune -- each alone against the book as held.")
    # PR 180.3 (D164) / PR 183 (D167): past the hard limit the limit comes first; between the
    # warning level and the limit the card says so and ranks nothing by it.
    budget = rv.get("drawdown_budget_pct")
    warn = rv.get("drawdown_warning_pct")
    if budget and b.get("worst_fall_at_bar_pct") is not None:
        fall = float(b["worst_fall_at_bar_pct"])
        if over_b:
            title = f"Your book's worst fall ({fall:g}%) is over your {float(budget):g}% drawdown limit"
            why += (f" At your {bar:g}% bar its worst fall from a high is {fall:g}%, over your {float(budget):g}% "
                    f"hard limit, and past the limit it comes first: a change that brings the book within it is "
                    f"listed first, then one that brings it closer, whatever either does to the goal's chance.")
        elif warn and fall > float(warn):
            why += (f" Its worst fall at your bar is {fall:g}%: above your {float(warn):g}% warning level, inside "
                    f"your {float(budget):g}% hard limit. A warning only -- nothing is ranked by it, and no change "
                    f"that would break the limit is offered.")
        else:
            why += (f" Its worst fall at your bar is {fall:g}%, inside your "
                    + (f"{float(warn):g}% warning level" if warn else f"{float(budget):g}% drawdown limit")
                    + "; no change that would break the limit is offered.")
    # PR 186 (C49): a held sleeve chosen past its fund's cap is SCORED at the size chosen, and
    # held at the cap (the rest in the core). Said, because the numbers then overstate it.
    from app.services import leveraged_ceiling as _lc
    for _sid, _pct in sorted((held or {}).items()):
        _cap = _lc.sleeve_cap_pct(_sid)
        if _cap is not None and float(_pct or 0) > _cap + 0.01:
            why += (f" {_name(_sid)} is set to {float(_pct):g}% but its fund is held to {_cap:g}% of the book "
                    f"(the rest in your core): these numbers score it at {float(_pct):g}%, so they overstate "
                    f"what it adds and what it can lose.")
    ob_rows = rv.get("over_budget") or []
    if budget and ob_rows:
        why += " Not offered, because they break the limit: " + "; ".join(
            f"{_option_label({**x, 'kind': 'sleeve', 'move': x['move']}, held)} would add "
            f"{float(x['goal_pts']):g} points of goal chance at a worst fall of {_p(x.get('worst_fall_at_bar_pct'))}"
            for x in ob_rows) + "."
    ranked, options = [], {}
    for i, o in enumerate(opts, start=1):
        oid = f"o{i}"
        beats = bm_roi is not None and o.get("roi_at_confidence_pct") is not None \
            and float(o["roi_at_confidence_pct"]) >= float(bm_roi)
        label = _option_label(o, held)
        ob = o.get("before") or b   # PR 173: the option's own baseline, from the same solve
        detail = ((f"goal chance {_p(ob.get('p_goal_pct'))} -> {_p(o.get('p_goal_pct'))}; "
                   if ob.get("p_goal_pct") is not None and o.get("p_goal_pct") is not None else "")
                  + f"{_ils(ob['amount_at_confidence'])} -> {_ils(o['amount_at_confidence'])} at the bar "
                  f"({_roi(ob.get('roi_at_confidence_pct'))} -> {_roi(o.get('roi_at_confidence_pct'))}); "
                  f"halving {_p(ob.get('p_halve_pct'))} -> {_p(o.get('p_halve_pct'))}"
                  + (f"; beats {bm_name} at your bar" if beats else ""))
        if o["kind"] == "protection":
            ch = o["changes"]
            spec = {"kind": RULES_CARD_KIND, "pause_rule_ids": ch.get("pause_rule_ids") or [],
                    "guard": ch.get("guard"), "guard_settings": ch.get("guard_settings"),
                    "widen": ch.get("widen") or []}
            confirm = "Change your protective rules as measured?\n\nNo stop is removed; nothing is bought or sold."
        else:
            spec = {"kind": "sleeve_move", "held": held, "book": o["book"]}
            confirm = ("Change your plan's sleeve sizes?\n\nNothing is bought or sold now; each trade comes on "
                       "its own card, shown first.")
        options[oid] = spec
        ranked.append({"id": oid, "label": label, "detail": detail, "beats_benchmark": bool(beats),
                       "amount_at_confidence": o.get("amount_at_confidence"),
                       "roi_at_confidence_pct": o.get("roi_at_confidence_pct"),
                       "gain_ils": o.get("gain_ils"), "goal_pts": o.get("goal_pts"), "confirm": confirm,
                       "p_goal_pct": o.get("p_goal_pct"),
                       "worst_fall_at_bar_pct": o.get("worst_fall_at_bar_pct"),
                       "p_beat_benchmark_pct": o.get("p_beat_benchmark_pct")})
    co = r.get("core") or {}
    extra = (f" A different core, {co['best_name']}, also measures better -- its own card follows the next solve."
             if co.get("outcome") == CORE_SWITCH and co.get("best_name") else "")
    if ranked:
        why += ((" Below: the changes that bring the worst fall within the limit or closer to it, then any that "
                 f"raise your goal chance by {_rule_words(rv)}, within your halving limit "
                 f"({_p(r.get('halve_limit_pct'))}).") if over_b else
                (f" Below: every one that raises your goal chance by {_rule_words(rv)} within your halving limit "
                 f"({_p(r.get('halve_limit_pct'))}), best first.")) + (
            " Each is measured alone against the book as held, in one solve, so the numbers do not add up.")
        if below and not any(x["beats_benchmark"] for x in ranked):
            why += f" None of them reaches {bm_name} at your bar."
        why += extra
        return [{
            "id": _rid(REVIEW_KIND, *[x["label"] for x in ranked]),
            "dimension": "goal", "severity": "HIGH" if (below or over_b) else "MEDIUM",
            "title": title, "why": why,
            "action": "Pick one below. Each runs through its own path and names every trade before it happens.",
            "impact": ("Nothing is bought or sold by choosing. A sleeve change sets your plan's sizes (its trades "
                       "come next, on their own cards, each with its tax); a protection change edits rules, never "
                       "removes one."),
            "how": [f"{x['label']}: {x['detail']}" for x in ranked] + [f"Solved {when}", "No brokerage order is placed"],
            "persistent": True,
            "apply": {"kind": REVIEW_KIND, "options": options, "ranked": ranked, "recommended": ranked[0]["id"]},
            "meta": {"optimizer": True, "review": True, "below_benchmark": below, "before": b, "benchmark": bm,
                     "as_of": r.get("as_of")},
        }]
    # Nothing measured adds enough: say so, and what the all-core book measures.
    ac = rv.get("all_core") or {}
    why += (" None of the changes measured brings the worst fall within the limit or 2 points closer to it."
            if over_b else f" None raises your goal chance by {_rule_words(rv)} within your halving limit.")
    if over_b and ac.get("worst_fall_at_bar_pct") is not None:
        why += f" With no sleeves at all the worst fall at your bar would be {_p(ac['worst_fall_at_bar_pct'])}."
    if ac.get("amount_at_confidence"):
        why += (f" With no sleeves at all (all core) the book measures about {_ils(ac['amount_at_confidence'])} "
                f"({_roi(ac.get('roi_at_confidence_pct'))}).")
    if below:
        why += (f" So on these measurements the sleeves do not earn their risk against {bm_name}; the core, "
                f"the sleeves and the goal are yours to change on the Plan tab.")
    why += extra
    return [{
        "id": _rid(REVIEW_KIND + "_none", round(float(b.get("roi_at_confidence_pct") or 0.0), 1)),
        "dimension": "goal", "severity": "LOW",
        "title": title, "why": why,
        "action": "Nothing to accept here. The core, the sleeves and the goal are yours to set on the Plan tab.",
        "impact": "This is what the measurements say, not a recommendation to trade.",
        "how": ["Plan tab -> sleeves and core", "Holdings -> Rules for the protective rules"],
        "meta": {"optimizer": True, "review": True, "ceiling": True, "below_benchmark": below, "before": b,
                 "benchmark": bm, "all_core": ac, "as_of": r.get("as_of")},
    }]
