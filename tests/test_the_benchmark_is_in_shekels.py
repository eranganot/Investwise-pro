"""PR 175: the benchmark line is SPY in shekels, because the account line is.

Measured on production, 2026-12-06, window 2026-09-04 -> 12-04:

    account line (ILS NAV)          -13.15%
    SPY line as drawn (USD closes)   -5.47%
    SPY in ILS (close x USD/ILS)     +2.6%     <- USD/ILS rose 8.3%

The chart showed a gap of 7.7 points; the real one was 15.7. A benchmark left in
dollars against a shekel book turns the comparison into a currency bet.
"""
from __future__ import annotations

import pytest

from app.services import nav_history as nh

SPY = {"2026-09-03": 773.17, "2026-09-04": 768.28, "2026-12-03": 731.10, "2026-12-04": 728.08}
FX = {"2026-09-03": 3.0089, "2026-12-03": 3.2600, "2026-12-04": 3.2574}


def test_a_close_is_restated_at_that_days_rate():
    idx = nh.ils_index(SPY, FX)
    assert idx["2026-12-04"] == pytest.approx(728.08 * 3.2574)


def test_a_close_takes_the_nearest_earlier_rate_within_reach():
    # No FX print on 09-04 in the feed: the 09-03 rate, one day back, is used.
    idx = nh.ils_index(SPY, FX)
    assert idx["2026-09-04"] == pytest.approx(768.28 * 3.0089)


def test_a_close_with_no_rate_in_reach_is_dropped_not_guessed():
    idx = nh.ils_index({"2026-10-20": 700.0}, {"2026-10-01": 3.1})
    assert idx == {}


def test_no_fx_means_no_index():
    assert nh.ils_index(SPY, {}) == {}


def test_the_quarter_reads_as_a_gain_in_shekels_and_a_loss_in_dollars():
    dates = ["2026-09-04", "2026-12-04"]
    pct = [0.0, -13.1473]
    usd = nh.benchmark_series(dates, pct, SPY)
    ils = nh.benchmark_series(dates, pct, nh.ils_index(SPY, FX))
    assert usd["total_pct"] == pytest.approx(-5.23, abs=0.05)
    assert ils["total_pct"] == pytest.approx(2.6, abs=0.1)


def test_the_worst_fall_is_measured_from_the_running_high():
    # +12.7 at the high, -13.3 at the low: (0.867 / 1.127) - 1 = -23.07%
    assert nh.max_drawdown_pct([0.0, 5.0, 12.7, None, -2.0, -13.3, -13.1]) == pytest.approx(-23.07, abs=0.01)


def test_a_line_that_only_rises_has_no_drawdown():
    assert nh.max_drawdown_pct([0.0, 1.0, None, 2.5]) == 0.0
    assert nh.max_drawdown_pct([]) == 0.0


def _endpoint_body(own_session, monkeypatch, provider):
    """Through the API, with the history provider stubbed per ticker."""
    import asyncio
    import datetime as _dt
    from decimal import Decimal

    from fastapi.testclient import TestClient

    import app.main as m
    from app.models.tables import NavSnapshot
    from app.services.feed_service import SUPERADMIN_EMAIL

    monkeypatch.setattr("app.providers.registry.guarded_history", provider)
    today = _dt.date.today()
    days = [(today - _dt.timedelta(days=k)).isoformat() for k in (4, 3, 2)]

    async def _seed(add):
        from sqlalchemy import delete
        async with own_session() as s:
            await s.execute(delete(NavSnapshot).where(NavSnapshot.subject == SUPERADMIN_EMAIL,
                                                      NavSnapshot.as_of.in_(days)))
            if add:
                for i, d in enumerate(days):
                    s.add(NavSnapshot(subject=SUPERADMIN_EMAIL, as_of=d,
                                      nav_ils=Decimal(str(20000 - 300 * i)), cash_ils=Decimal("0"),
                                      invested_ils=Decimal("20000"), positions=3))
            await s.commit()
    try:
        with TestClient(m.app) as c:
            asyncio.run(_seed(True))
            return c.get("/api/v1/portfolio/nav-history?range=1M").json(), days
    finally:
        asyncio.run(_seed(False))


def test_the_endpoint_draws_spy_in_shekels(own_session, monkeypatch):
    import datetime as _dt
    today = _dt.date.today()
    span = [(today - _dt.timedelta(days=k)).isoformat() for k in range(10, -1, -1)]
    spy = {d: 700.0 for d in span}
    fx = {d: 3.0 for d in span}
    # SPY flat in dollars; the dollar up 10% against the shekel on the last two days.
    for d in span[-3:]:
        fx[d] = 3.3

    def provider(ticker, days=252):
        src = fx if ticker == "ILS=X" else spy
        return [(d, v) for d, v in sorted(src.items())]

    body, days = _endpoint_body(own_session, monkeypatch, provider)
    assert body.get("ok"), body
    bm = body["benchmark"]
    assert bm and bm["basis"] == "ILS"
    assert bm["total_pct"] == pytest.approx(10.0, abs=0.01), "flat in dollars, +10% in shekels"
    assert body["max_drawdown_pct"] < 0


def test_no_fx_history_withholds_the_line(own_session, monkeypatch):
    import datetime as _dt
    today = _dt.date.today()

    def provider(ticker, days=252):
        if ticker == "ILS=X":
            return []
        return [((today - _dt.timedelta(days=k)).isoformat(), 700.0) for k in range(10, -1, -1)]

    body, _ = _endpoint_body(own_session, monkeypatch, provider)
    assert body.get("ok"), body
    assert body["benchmark"] is None
