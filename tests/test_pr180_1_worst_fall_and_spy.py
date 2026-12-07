"""PR 180.1 (D162): every option shows its worst fall and its chance to end ahead of SPY.

Owner, 2026-12-06: "what's the chance to beat the SPY?". Until now the book was held
against SPY only in aggregate (the amount each reaches at the goal's bar). The chance is
counted path by path, which is only honest if path i of the book and path i of SPY
replay the same history days with the same deposits. These tests pin that alignment
(the rules simulator with no rules reproduces the plain one exactly), the two numbers,
and where they surface.

Not financial advice.
"""
import numpy as np
import pytest

from app.engines import paths
from app.services import frontier_service as fs


def _series(seed, n=600, mu=0.0004, sd=0.012):
    return np.random.default_rng(seed).normal(mu, sd, n)


def test_the_worst_fall_is_read_at_the_goals_bar():
    worst = np.linspace(0.0, 0.5, 101)               # 0%, 0.5%, ... 50%
    f = paths.falls(worst, p_star=0.70)
    assert f["worst_fall_at_bar_pct"] == pytest.approx(35.0)   # 7 in 10 paths stay within it
    assert f["worst_fall_median_pct"] == pytest.approx(25.0)
    assert paths.falls(np.array([]))["worst_fall_at_bar_pct"] is None


def test_the_rules_run_and_the_plain_run_replay_the_same_days():
    """The claim the whole count rests on: same seed, block, history length and path
    count -> the same block starts. A one-asset book with no rule acting must end
    exactly where the plain simulator says, path by path."""
    r = _series(1)
    plain = paths.simulate(r, years=2.0, n_paths=300)
    ruled = paths.simulate_rules(r[:, None], np.array([1.0]), years=2.0, sleeves=[], rules_on=False,
                                 n_paths=300, nav=1.0)
    assert np.allclose(ruled["final"], plain["growth"], rtol=1e-9)
    assert np.allclose(ruled["worst_drawdown"], plain["worst_drawdown"], atol=1e-9)


def test_the_chance_to_beat_spy_is_counted_path_by_path():
    spy = _series(2)
    bench = paths.simulate(spy, years=3.0, n_paths=400)
    same = paths.vs_benchmark(paths.simulate(spy, years=3.0, n_paths=400), bench, nav=1000.0, monthly=50.0)
    assert same["p_beat_benchmark_pct"] == 0.0 and same["median_lead_ils"] == 0.0    # a tie is not a win
    ahead = paths.vs_benchmark(paths.simulate(spy + 0.0003, years=3.0, n_paths=400), bench, nav=1000.0, monthly=50.0)
    assert ahead["p_beat_benchmark_pct"] == 100.0                # the same days, a little better every day
    noise = _series(3, sd=0.01, mu=0.0)
    noise -= noise.mean()                                         # no drift of its own: a coin flip
    noisy = paths.vs_benchmark(paths.simulate(spy + noise, years=3.0, n_paths=400), bench, nav=1000.0)
    assert 20.0 < noisy["p_beat_benchmark_pct"] < 80.0
    other = paths.simulate(spy, years=3.0, n_paths=200)
    assert paths.vs_benchmark(other, bench, nav=1.0)["p_beat_benchmark_pct"] is None   # not the same paths


def test_deposits_count_on_both_sides():
    spy = _series(4)
    b = paths.simulate(spy, years=1.0, n_paths=100)
    a_final = paths.final_of(b, nav=1000.0, monthly=100.0)
    assert np.allclose(a_final, 1000.0 * b["growth"] + 100.0 * b["deposit_factor"])
    ruled = {"final": a_final + 1.0}
    assert paths.vs_benchmark(ruled, b, nav=1000.0, monthly=100.0)["p_beat_benchmark_pct"] == 100.0


def test_the_stats_carry_the_worst_fall():
    sim = paths.simulate(_series(5), years=1.0, n_paths=200)
    st = paths.goal_stats(sim, nav=1000.0, target=1100.0)
    assert st["worst_fall_at_bar_pct"] == pytest.approx(np.percentile(sim["worst_drawdown"], 70) * 100, abs=0.06)
    rs = paths.rules_stats(paths.simulate_rules(_series(5)[:, None], np.array([1.0]), years=1.0, sleeves=[],
                                                n_paths=200), target=1100.0)
    assert rs["worst_fall_at_bar_pct"] is not None and rs["worst_fall_median_pct"] is not None


def test_an_option_shows_the_rules_run_when_there_is_one():
    on = {"worst_fall_at_bar_pct": 18.0, "worst_fall_median_pct": 12.0, "p_beat_benchmark_pct": 41.0}
    tail = {"worst_fall_at_bar_pct": 30.0, "worst_fall_median_pct": 22.0, "p_beat_benchmark_pct": 55.0}
    assert fs._fall_and_beat(on, tail) == on
    assert fs._fall_and_beat({}, tail) == tail
    assert fs._fall_and_beat({}, {}) == {"worst_fall_at_bar_pct": None, "worst_fall_median_pct": None,
                                         "p_beat_benchmark_pct": None}


def test_the_review_card_and_its_rows_carry_them():
    from app.services import book_optimizer as bo
    for k in ("worst_fall_at_bar_pct", "worst_fall_median_pct", "p_beat_benchmark_pct"):
        assert k in bo._ROW_KEYS
    import inspect
    src = inspect.getsource(bo)
    assert '"p_beat_benchmark_pct": o.get("p_beat_benchmark_pct")' in src


def test_a_goal_solve_with_spy_says_how_often_it_ends_ahead():
    from tests.test_frontier_resize import EST_KW, _prep
    prep = _prep()
    prep["bench_ils"] = np.random.default_rng(11).normal(4e-4, 0.011, prep["ils"].shape[0])
    v = fs.goal_solve(prep, sleeves_pct={"lev": 30.0, "calm": 3.0}, core_basket={"VTI": 0.6, "BND": 0.4},
                      cash_pct=4.0, objective="Grow", est_kw=EST_KW, nav=10_000, target=25_000, years=5.0,
                      draws=0, light=True)
    hl, tb = v["headline"], v["tail"]["before"]
    assert 0.0 <= hl["p_beat_benchmark_pct"] <= 100.0
    assert hl["p_beat_benchmark_pct"] == tb["p_beat_benchmark_pct"]          # no rules here: the tail's count
    assert hl["worst_fall_at_bar_pct"] == tb["worst_fall_at_bar_pct"] > 0
    assert v["benchmark"]["worst_fall_at_bar_pct"] == hl["benchmark_worst_fall_at_bar_pct"] > 0
    del prep["bench_ils"]
    v2 = fs.goal_solve(prep, sleeves_pct={"lev": 30.0, "calm": 3.0}, core_basket={"VTI": 0.6, "BND": 0.4},
                       cash_pct=4.0, objective="Grow", est_kw=EST_KW, nav=10_000, target=25_000, years=5.0,
                       draws=0, light=True)
    assert v2["headline"]["p_beat_benchmark_pct"] is None, "without SPY's own history: no count, not a guess"
