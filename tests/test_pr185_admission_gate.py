"""PR 185 (D169): the admission gate -- a strategy takes NEW money only if it beats SPY.

Owner, 2026-12-24: beating SPY is goal #1 (D166); the gate blocks NEW sleeves only -- the two
he holds are decided at the end, with the evidence; a strategy that passes may be added at
once, its warning shown.

The numbers below are production's stored backtests, read 2026-12-23 (engine a7, split
2022-01-01): after tax, against SPY on the same dates.

Not financial advice.
"""
import logging
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import admission_gate as ag  # noqa: E402
from app.services import book_optimizer as bo  # noqa: E402

TQQQ, GOLD, QM5 = "btm_trend_tqqq", "div_2x_gold_trend", "r2_quality_momentum_5"


def _bt(full, spy, since, spy_since, vs_bench="holds up"):
    return {"ok": True, "metrics": {"cagr_pct": full, "benchmark_cagr_pct": spy, "start": "2016-12-23",
                                    "end": "2026-12-21"},
            "robustness": {"out_of_sample": {
                "split_date": "2022-01-01", "verdict": "holds up", "verdict_vs_benchmark": vs_bench,
                "out_of_sample": {"cagr_pct": since, "benchmark_cagr_pct": spy_since}}}}


LIVE = {TQQQ: _bt(29.37, 14.3, 18.45, 10.48, "likely overfitted"),
        "btm_tqqq_trend_vol_brake": _bt(22.57, 14.3, 20.24, 10.48, "weaker out of sample"),
        GOLD: _bt(7.69, 14.3, 21.04, 10.48),
        QM5: _bt(10.22, 14.3, 12.28, 10.48),
        "btm_swing_breakout": _bt(18.83, 14.3, 7.49, 10.48, "likely overfitted"),
        "div_treasury_trend": _bt(0.91, 14.3, -0.32, 10.48)}


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.setattr(ag, "ENFORCE", True)

    async def _rows(session, ids):
        return {i: LIVE[i] for i in ids if i in LIVE}
    from app.services import backtest_service
    monkeypatch.setattr(backtest_service, "get_many", _rows)


# ---------------------------------------------------------------- the verdict

def test_a_leveraged_rule_passes_both_windows_and_says_its_edge_went():
    v = ag.verdict(LIVE[TQQQ])
    assert v["passes"] is True
    assert v["full"]["excess_pts"] == 15.07 and v["since_split"]["excess_pts"] == 7.97
    assert v["warning"] == "most of its edge over SPY went after 2022"
    assert "29.37%/yr after tax against SPY's 14.3%" in v["why"] and "since 2022" in v["why"]
    assert ag.verdict(LIVE["btm_tqqq_trend_vol_brake"])["warning"] == "its edge over SPY shrank after 2022"


def test_the_owners_two_sleeves_fail_the_ten_years_and_only_the_ten_years():
    for sid in (GOLD, QM5):
        v = ag.verdict(LIVE[sid])
        assert v["passes"] is False and v["warning"] is None
        assert v["full"]["excess_pts"] < 0 < v["since_split"]["excess_pts"]
        assert "did not beat SPY over the whole backtest:" in v["why"]


def test_failing_the_recent_window_alone_fails_too():
    v = ag.verdict(LIVE["btm_swing_breakout"])                   # 18.8 vs 14.3, then 7.5 vs 10.5
    assert v["passes"] is False and "did not beat SPY over since 2022" in v["why"]
    both = ag.verdict(LIVE["div_treasury_trend"])
    assert "the whole backtest or since 2022" in both["why"]


def test_no_measurement_is_not_a_pass():
    for row in (None, {}, {"ok": False, "metrics": {}}, {"metrics": {"cagr_pct": 20.0, "benchmark_cagr_pct": 14.0}}):
        v = ag.verdict(row)
        assert v["passes"] is None and "no after-tax measurement" in v["why"]


def test_it_is_a_setting_and_the_suite_runs_without_it(monkeypatch):
    from app.services import thresholds
    assert ag.ENFORCE is False and not ag.enforced()                # conftest
    assert thresholds.defaults()["admission_gate_on"] == 1
    monkeypatch.setattr(ag, "ENFORCE", True)
    assert ag.enforced()
    tok = thresholds._OVERRIDES.set({"admission_gate_on": 0})
    try:
        assert not ag.enforced()
    finally:
        thresholds._OVERRIDES.reset(tok)


# ---------------------------------------------------------------- the reviewer

def test_the_reviewer_never_proposes_adding_a_blocked_strategy():
    free = {c["sleeve"] for c in bo.candidates({}, None) if c["kind"] == "add"}
    assert {GOLD, TQQQ} <= free
    held = bo.candidates({QM5: 24.0}, None, blocked={GOLD, QM5})
    adds = {c["sleeve"] for c in held if c["kind"] == "add"}
    assert GOLD not in adds and TQQQ in adds
    assert [c for c in held if c["kind"] == "remove" and c["sleeve"] == QM5], "a held sleeve can still be removed"


# ---------------------------------------------------------------- the plan

def _seed(c):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "SPY", "market": "TASE", "asset_class": "Equities", "depth": 1, "spot_price": 100.0,
         "listing_price": 100.0, "quantity": 100.0, "cost_basis": 100.0, "expected_return_pct": 7,
         "volatility_pct": 15}]})


@pytest.mark.asyncio
async def test_a_new_sleeve_that_fails_is_refused_a_held_one_is_resized_a_passing_one_is_added(own_session, gate):
    from sqlalchemy import select

    from app.models.tables import PlanSleeve, User
    from app.services import sleeve_service as sv
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
    finally:
        logging.disable(logging.NOTSET)
    async with own_session() as s:
        user = (await s.execute(select(User))).scalars().first()
        # Held before the gate existed (the owner's 2x Gold Trend at 35%).
        s.add(PlanSleeve(subject=user.email, strategy_id=GOLD, sleeve_pct=35.0, is_core=False))
        await s.commit()

        no = await sv.add_or_resize(s, user, QM5, 24.0)
        assert no["ok"] is False and no["refused"] == "ADMISSION_GATE"
        assert "Quality Momentum 5 is not added" in no["reason"] and "10.22%/yr after tax against SPY's 14.3%" in no["reason"]
        unmeasured = await sv.add_or_resize(s, user, "btm_qld_trend", 10.0)
        assert unmeasured["ok"] is False and "no after-tax measurement" in unmeasured["reason"]

        resized = await sv.add_or_resize(s, user, GOLD, 20.0)          # held: not judged
        assert resized["ok"] and resized["action"] == "resized" and resized["previous_pct"] == 35.0
        added = await sv.add_or_resize(s, user, TQQQ, 10.0)            # passes: added at once
        assert added["ok"] and added["action"] == "added"
        await s.commit()
        rows = {r.strategy_id: float(r.sleeve_pct) for r in (await s.execute(select(PlanSleeve).where(
            PlanSleeve.subject == user.email, PlanSleeve.is_core.is_(False)))).scalars().all()}
        assert rows == {GOLD: 20.0, TQQQ: 10.0}, "a refusal wrote nothing"
        assert await ag.blocked_ids(s) >= {GOLD, QM5, "btm_qld_trend"}
        assert TQQQ not in await ag.blocked_ids(s)


def test_the_strategy_list_carries_each_verdict(gate):
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            j = c.get("/api/v1/strategies/backtests").json()
    finally:
        logging.disable(logging.NOTSET)
    by = {x["id"]: x["vs_spy"] for x in j["strategies"]}
    assert j["admission_gate_on"] is True
    assert by[TQQQ]["passes"] is True and by[GOLD]["passes"] is False and by["btm_qld_trend"]["passes"] is None
    assert set(by) == {x["id"] for x in j["strategies"]}, "every strategy carries one"


def test_the_card_shows_the_verdict_and_the_warning():
    html = open("app/static_app/index.html", encoding="utf-8").read()
    assert "Fails the SPY gate" in html and "Beats SPY after tax in both windows" in html and "vs.warning" in html
