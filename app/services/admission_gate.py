"""PR 185 (D169) -- the admission gate: a strategy takes NEW money only if it beats SPY.

Owner, 2026-12-24: beating SPY is the first goal (D166); "block new ones only" -- a sleeve
already on the plan is left for him to decide, with this evidence beside it; a strategy
that passes may be added at once, with the warning shown.

Nothing new is measured. Every catalogue strategy's stored backtest already holds both
numbers, after tax and against SPY on the same dates:

  * the whole window (about ten years): `metrics.cagr_pct` vs `metrics.benchmark_cagr_pct`;
  * the part the rule was not tuned on (the engine's split, 2022-01-01 onward):
    `robustness.out_of_sample.out_of_sample.*`.

PASS = above SPY in BOTH. Read 2026-12-23: the six leveraged Nasdaq / semiconductor rules
and plain QQQ pass; every diversifier fails the ten years -- including the two sleeves the
owner holds, 2x Gold Trend (7.7 vs 14.3; since 2022 21.0 vs 10.5) and Quality Momentum 5
(10.2 vs 14.3; 12.3 vs 10.5).

The WARNING is the reading D90 took off the card: measured against SPY, how much of the
edge went after the split (`verdict_vs_benchmark`: "likely overfitted" / "weaker out of
sample"). D90 judges overfitting against holding the strategy's own fund, under which every
3x rule "holds up"; with SPY as the thing to beat, the SPY reading is shown again, beside
it. A warning, not a refusal (owner: "sure").

A strategy with no usable measurement does not pass: it cannot be shown to beat anything.
"""
from __future__ import annotations

ENFORCE = True               # the suite runs with it off (conftest); 0 in settings turns it off
BENCHMARK = "SPY"
_SHRANK = {"likely overfitted": "most of its edge over SPY went after {split}",
           "weaker out of sample": "its edge over SPY shrank after {split}"}


def enforced() -> bool:
    from app.services import thresholds
    try:
        return bool(ENFORCE) and float(thresholds.get("admission_gate_on", 1.0)) > 0
    except Exception:  # noqa: BLE001
        return bool(ENFORCE)


def _pair(row: dict | None) -> dict | None:
    c, b = (row or {}).get("cagr_pct"), (row or {}).get("benchmark_cagr_pct")
    if c is None or b is None:
        return None
    return {"cagr_pct": float(c), "benchmark_cagr_pct": float(b),
            "excess_pts": round(float(c) - float(b), 2), "start": row.get("start"), "end": row.get("end")}


def verdict(backtest: dict | None) -> dict:
    """PURE. One strategy's stored backtest row -> its verdict against SPY.

    {"passes": True | False | None (not measured), "full", "since_split", "split_date",
     "warning", "why"} -- `why` is one sentence a card or a refusal can print as it is."""
    bt = backtest or {}
    full = _pair(bt.get("metrics"))
    oos_block = ((bt.get("robustness") or {}).get("out_of_sample") or {})
    since = _pair(oos_block.get("out_of_sample"))
    split = oos_block.get("split_date")
    out = {"benchmark": BENCHMARK, "full": full, "since_split": since, "split_date": split,
           "warning": None, "passes": None}
    if full is None or since is None:
        out["why"] = "it has no after-tax measurement against SPY in both windows yet"
        return out
    yr = (split or "")[:4] or "the split"
    f = (f"{full['cagr_pct']:g}%/yr after tax against SPY's {full['benchmark_cagr_pct']:g}% over the whole "
         f"backtest, and {since['cagr_pct']:g}% against {since['benchmark_cagr_pct']:g}% since {yr}")
    out["passes"] = full["excess_pts"] > 0 and since["excess_pts"] > 0
    if out["passes"]:
        w = _SHRANK.get(str(oos_block.get("verdict_vs_benchmark") or ""))
        out["warning"] = w.format(split=yr) if w else None
        out["why"] = "it beat SPY in both windows: " + f
    else:
        lost = [n for n, p in (("the whole backtest", full), (f"since {yr}", since)) if p["excess_pts"] <= 0]
        out["why"] = f"it did not beat SPY over {' or '.join(lost)}: " + f
    return out


async def verdicts(session, strategy_ids: list[str] | None = None) -> dict[str, dict]:
    """Every catalogue strategy's verdict (or the ones asked for). Never computes a backtest."""
    from app.services import backtest_service, strategy_catalog
    ids = list(strategy_ids) if strategy_ids is not None else list(strategy_catalog.ids())
    rows = await backtest_service.get_many(session, ids)
    return {sid: verdict(rows.get(sid)) for sid in ids}


async def refusal(session, strategy_id: str) -> str | None:
    """Why this strategy may not be ADDED as a new sleeve, or None if it may.
    Only rule-based catalogue strategies are judged; a re-size of a held sleeve never comes here."""
    if not enforced():
        return None
    from app.services import strategy_catalog
    e = strategy_catalog.get(strategy_id)
    if e is None:
        return None
    v = (await verdicts(session, [strategy_id]))[strategy_id]
    if v["passes"]:
        return None
    name = e.get("name") or strategy_id
    return (f"{name} is not added: {v['why']}. A new sleeve has to beat SPY after tax in both "
            f"(the admission gate; it is on the Card-thresholds sheet).")


async def blocked_ids(session) -> set[str]:
    """Catalogue strategies the reviewer must not propose ADDING."""
    if not enforced():
        return set()
    return {sid for sid, v in (await verdicts(session)).items() if not v["passes"]}
