"""PR 168 (owner, 2026-11-30, "Rank the rest"): a stock ranking skips names with
no fresh close and ranks the rest; it abstains only past 10% of its universe.

Before: one missing ticker of Quality Momentum 5's 113 abstained the whole
signal, and `align` intersected every stock's calendar, so a single stale or
young name could cut the window or make the feed read as stale.
"""
from datetime import date, timedelta

from app.engines import strategy_backtest as bt
from app.services import strategy_catalog as cat
from app.services import strategy_signal_service as sig

QM = "r2_quality_momentum_5"


def _days(n: int) -> list[str]:
    end = date.today()
    out, d = [], end
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d -= timedelta(days=1)
    return sorted(out)


def _rows(days, start=100.0, drift=0.001, tk=""):
    # A distinct, rising path per ticker so the ranking has something to rank.
    k = (sum(map(ord, tk)) % 17) / 10000.0
    return [(d, start * (1 + drift + k) ** i) for i, d in enumerate(days)]


def _series(skip_missing=(), stale=()):
    spec = cat.backtestable(only=[QM])[0]
    days = _days(320)
    out = {}
    for tk in bt.tickers_needed(spec):
        if tk in skip_missing:
            continue
        rows = _rows(days, tk=tk)
        out[tk] = rows[:-5] if tk in stale else rows
    return spec, out


def _uni(spec):
    return spec["overlay"]["universe"]


def test_a_full_feed_ranks_everything_and_skips_nothing():
    spec, series = _series()
    u = sig.usable(spec, series)
    assert u["ok"] and u["skipped"] == []
    res = sig.evaluate(QM, series)
    assert res["ok"], res
    assert "skipped" not in res


def test_a_few_missing_or_stale_names_are_skipped_and_said():
    spec, _ = _series()
    gone, old = _uni(spec)[:3], _uni(spec)[3:5]
    spec, series = _series(skip_missing=gone, stale=old)
    u = sig.usable(spec, series)
    assert u["ok"]
    assert u["skipped"] == sorted(gone + old)
    assert not set(u["skipped"]) & set(_uni(u["spec"]))
    res = sig.evaluate(QM, series)
    assert res["ok"], res
    assert res["skipped"] == sorted(gone + old)
    n = len(_uni(spec))
    assert res["ranked_of"] == [n - 5, n]
    # A skipped name is never picked on an old price.
    assert not set(res["target"]) & set(gone + old)


def test_more_than_ten_percent_missing_abstains():
    spec, _ = _series()
    n = len(_uni(spec))
    gone = _uni(spec)[: int(n * sig.MAX_SKIPPED_SHARE) + 1]
    _, series = _series(skip_missing=gone)
    res = sig.evaluate(QM, series)
    assert res["ok"] is False and res["reason"] == bt.MISSING_TICKER
    assert f"of {n} names" in res["detail"]


def test_a_missing_anchor_still_abstains():
    """BIL (the base) and SPY (the market gate) are not universe members."""
    for anchor in ("BIL", "SPY"):
        _, series = _series(skip_missing=(anchor,))
        res = sig.evaluate(QM, series)
        assert res["ok"] is False and anchor in res["detail"]


def test_a_five_etf_universe_stays_as_strict_as_before():
    """GTAA-5: 10% of 5 rounds to 0, so one missing ETF still abstains."""
    spec = cat.backtestable(only=["div_gtaa5"])[0]
    days = _days(320)
    series = {tk: _rows(days, tk=tk) for tk in bt.tickers_needed(spec) if tk != "VNQ"}
    u = sig.usable(spec, series)
    assert u["ok"] is False and "VNQ" in u["detail"]


def test_the_on_demand_refresh_picks_the_names_and_records_the_skips(monkeypatch):
    """POST /strategies/signal/refresh runs the nightly evaluation for this book now."""
    import os

    os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    from fastapi.testclient import TestClient

    from app.main import app

    spec, _ = _series()
    gone = _uni(spec)[:2]
    _, series = _series(skip_missing=gone)
    monkeypatch.setattr(sig, "_fetch", lambda tickers, **kw: (
        {tk: series[tk] for tk in tickers if tk in series}, [tk for tk in tickers if tk not in series]))
    with TestClient(app) as c:
        assert c.put("/api/v1/plan", json={"objective": "Grow"}).status_code < 400
        assert c.post(f"/api/v1/strategies/{QM}/apply?sleeve_pct=15").json().get("ok")
        r = c.post("/api/v1/strategies/signal/refresh").json()
        one = r["sleeves"][QM]
        assert one["ok"], one
        assert one["skipped"] == sorted(gone) and one.get("first_run") is True
        assert one["target"] and not set(one["target"]) & set(gone)
