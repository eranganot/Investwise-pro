"""PR 178: what a trade costs, a quarterly turnover budget, and a card type's track record.

Owner, 2026-12-06: the benefit test is the family's TRACK RECORD (decisions of a
type that lost money after tax at +20 trading days, >= 10 scored, hold that
type's cards); every routine card shows its cost -- tax read against this
year's realised losses and gains, plus spread. The quarterly turnover budget
(4x the book) is from the approved plan (D155).

Not financial advice.
"""
import logging
import os
from datetime import datetime, timezone
from types import SimpleNamespace

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import trade_ticket as tt  # noqa: E402
from app.services.tax_account import marginal_tax  # noqa: E402

OPEN = datetime(2026, 12, 6, 18, 30, tzinfo=timezone.utc)      # Sunday 20:30 Israel: the ticket is open
KW = {"weekday": 6, "hour": 20, "open_hours": 28, "cooldown_days": 10}


def card(cid, kind, est=1000.0, meta=None, **apply):
    return {"id": cid, "title": cid, "est_amount": est, "meta": meta or {}, "apply": {"kind": kind, **apply}}


# ---------------------------------------------------------------- tax and cost

def test_a_loss_year_absorbs_a_gains_tax():
    assert marginal_tax(50.0, 0.0, 0.25) == 50.0                 # nothing to offset: 200 gain -> 50
    assert marginal_tax(50.0, -120.0, 0.25) == 20.0              # 120 of loss absorbs most of it
    assert marginal_tax(50.0, -500.0, 0.25) == 0.0               # a net-loss year: no tax
    assert marginal_tax(0.0, 300.0, 0.25) == 0.0


def test_a_cards_own_tax_estimate_is_read_from_its_fields():
    assert tt.card_tax_ils(card("a", "buy_funded", sells=[{"ticker": "V", "tax_ils": 12.5},
                                                         {"ticker": "M", "tax_ils": 7.5}])) == 20.0
    assert tt.card_tax_ils(card("b", "core_to_basket", meta={"plan": {"tax_ils": 33.0}})) == 33.0
    assert tt.card_tax_ils(card("c", "trim", ticker="X")) is None


def test_the_cost_line():
    c = card("a", "buy_funded", est=2000.0, ticker="SCHD", sells=[{"ticker": "V", "tax_ils": 40.0}])
    cost = tt.cost_of(c, year_gain_ils=-80.0, cgt_rate=0.25)
    # 40 of tax = 160 of gain; 80 of the year's loss absorbs half: 20. Spread 0.05% of 2,000 = 1.
    assert cost["tax_ils"] == 20.0 and cost["tax_standalone_ils"] == 40.0
    assert cost["spread_ils"] == 1.0 and cost["total_ils"] == 21.0 and cost["pct_of_trade"] == 1.05


def test_a_funded_buy_says_what_it_sells():
    assert tt.card_sides(card("a", "buy_funded", ticker="SCHD", sells=[{"ticker": "V"}])) == {"SCHD": "Buy", "V": "Sell"}


# ---------------------------------------------------------------- the track record

def _row(fam, eff):
    return SimpleNamespace(family=fam, scores={"h20": {"after_tax_ils": eff}})


def test_family_records_sum_what_is_scored():
    rows = [_row("realign", -50.0), _row("realign", 10.0), _row("exit", 300.0),
            SimpleNamespace(family="realign", scores={"h5": {"after_tax_ils": -999}})]
    assert tt.family_records(rows) == {"realign": {"scored": 2, "after_tax_ils": -40.0},
                                       "exit": {"scored": 1, "after_tax_ils": 300.0}}


def test_a_losing_family_waits_with_its_evidence_and_a_winning_one_does_not():
    realign = card("rec_f6f017", "core_to_basket")
    cash = card("rec_cash", "redeploy_cash", legs=[{"ticker": "BIL"}])
    recs = {"realign": {"scored": 12, "after_tax_ils": -340.0}, "cash": {"scored": 12, "after_tax_ils": 55.0}}
    out = tt.gate([realign, cash], now=OPEN, decisions=[], family_records=recs, min_scored=10, **KW)
    assert [c["id"] for c in out["held"]] == ["rec_f6f017"]
    h = out["held"][0]["ticket_hold"]
    assert h["reason"] == "track_record" and "340" in h["why"] and "12" in h["why"]
    assert [c["id"] for c in out["shown"]] == ["rec_cash"]


def test_too_few_scored_decisions_judge_nothing():
    out = tt.gate([card("rec_f6f017", "core_to_basket")], now=OPEN, decisions=[],
                  family_records={"realign": {"scored": 9, "after_tax_ils": -900.0}}, min_scored=10, **KW)
    assert out["shown"] and not out["held"]


# ---------------------------------------------------------------- the budget

def test_past_the_quarters_budget_routine_waits_and_a_stop_does_not():
    stop = card("rule_aa", "trim", ticker="SMH", shares=1, rule_type="trailing_stop")
    realign = card("rec_f6f017", "core_to_basket")
    out = tt.gate([stop, realign], now=OPEN, decisions=[], nav=19_000.0,
                  quarter_turnover_ils=80_000.0, budget_x=4.0, **KW)
    assert [c["id"] for c in out["shown"]] == ["rule_aa"]
    h = out["held"][0]["ticket_hold"]
    assert h["reason"] == "budget" and h["until"] == "2027-01-01"
    assert out["budget"] == {"quarter_turnover_ils": 80000.0, "budget_ils": 76000.0, "over": True}
    under = tt.gate([realign], now=OPEN, decisions=[], nav=19_000.0, quarter_turnover_ils=70_000.0,
                    budget_x=4.0, **KW)
    assert under["shown"] and not under["budget"]["over"]
    off = tt.gate([realign], now=OPEN, decisions=[], nav=19_000.0, quarter_turnover_ils=10**7,
                  budget_x=0.0, **KW)
    assert off["shown"], "0 = no budget"


# ---------------------------------------------------------------- through Today

def _seed(c):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "SOXL", "market": "TASE", "asset_class": "Equities", "depth": 3,
         "spot_price": 130.0, "listing_price": 130.0, "quantity": 20.0,
         "cost_basis": 110.0, "expected_return_pct": 7, "volatility_pct": 60}]})
    c.post("/api/v1/portfolio/cash", json={"amount_ils": 500.0})


def test_today_shows_a_routine_cards_cost(monkeypatch):
    extra = card("rec_cost_probe", "buy_funded", est=1200.0, ticker="SCHD",
                 sells=[{"ticker": "SOXL", "tax_ils": 30.0}])
    real = tt.apply_gate

    async def _gate(session, user, shown, now=None, nav=0.0):
        return await real(session, user, shown + [dict(extra)], now=now, nav=nav)

    monkeypatch.setattr(tt, "apply_gate", _gate)
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            body = c.get("/api/v1/recommendations").json()
    finally:
        logging.disable(logging.NOTSET)
    allc = body["recommendations"] + body["more_recommendations"] + body["ticket"]["held"]
    probe = next(x for x in allc if x["id"] == "rec_cost_probe")
    assert probe["cost"]["tax_standalone_ils"] == 30.0 and probe["cost"]["spread_ils"] == 0.6
    assert body["ticket"]["budget"] is not None


# --- C45: a band is armed at the width the tuner would choose -------------------

def test_an_armed_band_is_never_retuned_at_once():
    """rec_c2c96f armed QQQ at +-3; rec_63a1fe offered +-5 the same day. One
    function now sizes both, so a band armed at its width gets no tune card."""
    from types import SimpleNamespace

    from app.services.advanced_rules import _tune_card, band_width_for
    for target, vol in [(20.0, 22.0), (35.0, 30.0), (8.0, 60.0), (4.0, 15.0), (40.0, 80.0)]:
        w = band_width_for(target, vol)
        rule = SimpleNamespace(rule_type="rebalance_band", ticker="QQQ", level=w, id="r1")
        pos = {"plan_target_pct": target, "trend": {"metrics": {"vol_20d_pct": vol}}}
        assert _tune_card(rule, pos) is None, (target, vol, w)


def test_the_band_widens_for_a_volatile_holding():
    from app.services.advanced_rules import band_width_for
    assert band_width_for(20.0, 22.0, 3.0) == 3.0       # drift ~1.3 pts: the default stands
    assert band_width_for(35.0, 40.0, 3.0) == 5.0       # drift ~4.0 pts (QQQ's case): +-5
    assert band_width_for(4.0, 15.0, 5.0) == 1.0        # +-5 on a 4% target: a quarter of it
    assert band_width_for(20.0, None, 3.0) == 3.0       # no history: the setting
