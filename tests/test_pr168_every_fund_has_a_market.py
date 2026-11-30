"""PR 168: a fund missing from the market map reads as a single US stock.

`market_of` treats any unlisted 1-6 letter ticker as an individual US stock.
UGL (2x gold) and UBT (2x Treasuries) were unlisted, so 2x Gold Trend looked
like a "US large-cap stocks" bet: it clashed 99.1% with Quality Momentum 5
(113 stocks) and 66.7% with 2x Trend Risk Parity, and both were refused as
sleeves beside it. Measured on production 2026-11-30 (`GET /plan/sleeves`).
"""
from app.services import sleeve_diversity as d
from app.services import strategy_catalog as cat
from app.services.round2 import US115


def _fund_tickers() -> set[str]:
    """Every ticker a catalogue sleeve can hold that is not a stock it ranks."""
    out: set[str] = set()
    for sid in cat.active_ids():
        s = d._spec_of(sid) or {}
        o = s.get("overlay") or {}
        for k in ("weights", "base"):
            out |= set(s.get(k) or {})
        if s.get("risk_off"):
            out.add(s["risk_off"])
        for k in ("gate_ticker", "risk_off"):
            if o.get(k):
                out.add(o[k])
        out |= set(o.get("fallback") or [])
        if isinstance(o.get("legs"), dict):
            out |= set(o["legs"]) | set(o["legs"].values())
        out |= set((o.get("hold_map") or {}).values())
        uni = set(o.get("universe") or [])
        out |= {t for t in uni if t not in US115}
    return out


def test_no_catalogue_fund_is_read_as_a_single_stock():
    wrong = sorted(t for t in _fund_tickers() if d.market_of(t) == d.US_STOCKS)
    assert wrong == [], f"funds read as single US stocks: {wrong} -- add them to MARKET"


def test_every_leveraged_fund_the_app_knows_has_a_market():
    from app.services.leveraged_ceiling import geared
    lev = geared()
    assert lev, "the leveraged-fund list is empty"
    wrong = sorted(t for t in lev if d.market_of(t) == d.US_STOCKS)
    assert wrong == [], f"2x/3x funds read as single US stocks: {wrong}"


def test_a_class_share_is_a_stock():
    assert d.market_of("BRK-B") == d.US_STOCKS
    assert d.market_of("BRK.B") == d.US_STOCKS


def test_2x_gold_is_gold_and_not_the_same_bet_as_quality_momentum():
    assert d.market_of("UGL") == "Gold"
    assert d.market_of("UBT") == "US Treasuries"
    q, g = d._spec_of("r2_quality_momentum_5"), d._spec_of("div_2x_gold_trend")
    ov, markets = d.overlap_pct(q, g)
    assert ov == 0.0 and markets == []
    # Correlation measured 0.117 on production: different bets by both tests.
    corr = {"pairs": {d.pair_key("r2_quality_momentum_5", "div_2x_gold_trend"): 0.117}}
    assert d.same_bet("r2_quality_momentum_5", "div_2x_gold_trend", corr) is None


def test_quality_momentum_is_still_the_same_bet_as_another_stock_picker():
    """The fix narrows the false clash; a real one still trips."""
    q = d._spec_of("r2_quality_momentum_5")
    other = {"weights": {}, "base": {"BIL": 1.0},
             "overlay": {"kind": "rank_select", "universe": ["AAPL", "MSFT", "NVDA", "JPM"]}}
    ov, markets = d.overlap_pct(q, other)
    assert ov >= 40.0 and markets == [d.US_STOCKS]
