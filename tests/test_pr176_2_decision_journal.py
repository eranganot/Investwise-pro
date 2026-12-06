"""PR 176.2: every accepted card is a decision, and later we know whether it worked.

The 2026-12-06 trade review rebuilt 879 ledger legs by hand to learn that the
protective exits earned about +22.9k ILS against holding while the sleeve
re-buys lost 24.5k. Nothing in the app recorded a decision, so nothing could
score one. These tests pin: the family a card belongs to, the legs read from
every handler shape, the scoring against not doing it (in shekels), the
per-family view, the write on Accept, and the nightly job actually running.

Not financial advice.
"""
import logging
import os
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import decision_journal as dj  # noqa: E402


# ---------------------------------------------------------------- families

@pytest.mark.parametrize("kind,rule_type,family", [
    ("trim", "trailing_stop", "exit"), ("trim", "rebalance_band", "band"),
    ("trim", "max_weight", "band"), ("trim", None, "exit"),
    ("sell_position", "stop_loss", "exit"), ("sell_losers", None, "exit"),
    ("core_to_basket", None, "realign"), ("rebalance_to_objective", None, "realign"),
    ("fund_sleeve", None, "sleeve"), ("sleeve_fund", None, "sleeve"),
    ("redeploy_cash", None, "cash"), ("held_cash_redeploy", None, "cash"),
    ("buy_funded", None, "idea"), ("buy_funded", "rebalance_band", "band"),
    ("frontier_resize", None, "plan"), ("something_new", None, "other"),
])
def test_a_card_belongs_to_one_family(kind, rule_type, family):
    assert dj.family_of(kind, rule_type) == family


# ---------------------------------------------------------------- legs

def test_legs_read_every_handler_shape():
    # dict sells + dict buys (rebalance, core_to_basket)
    a = dj.legs_of({"sold": [{"ticker": "VTI", "shares": 1.0, "price": 370.0, "value_ils": 1200.0,
                              "tax_ils": 10.0, "gain_ils": 40.0}],
                    "bought": [{"ticker": "BIL", "shares": 4.0, "price": 91.4, "amount_ils": 1190.0}]})
    assert [(x["side"], x["ticker"], x["value_ils"]) for x in a] == [("Sell", "VTI", 1200.0), ("Buy", "BIL", 1190.0)]
    # a ticker string with the gross beside it (trim, sell_position)
    b = dj.legs_of({"sold": ["SOXL"], "shares": 4.5, "price": 130.0, "gross_ils": 1755.0,
                    "tax_ils": 25.0, "gain_ils": 100.0})
    assert b == [{"ticker": "SOXL", "side": "Sell", "shares": 4.5, "price": 130.0, "value_ils": 1755.0,
                  "tax_ils": 25.0, "gain_ils": 100.0, "market": None}]
    # a single bought ticker (fee_swap) and CASH dropped
    c = dj.legs_of({"sold": ["VOO"], "bought": "VTI", "value_ils": 900.0,
                    "gross_ils": 0.0})
    assert [x["ticker"] for x in c] == ["VTI"], "a zero-value leg is not a trade"
    assert dj.legs_of({"bought": [{"ticker": "CASH", "amount_ils": 50.0}]}) == []


# ---------------------------------------------------------------- scoring

def _days(start: str, n: int) -> list[str]:
    d, out = date.fromisoformat(start), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def test_a_sell_before_a_fall_scores_positive_and_a_buy_before_a_fall_negative():
    cal = _days("2026-10-01", 40)
    # SOXL falls 20% in dollars after day 0; the dollar rises 5% against the shekel.
    soxl = {d: (100.0 if i == 0 else 80.0) for i, d in enumerate(cal)}
    spy = {d: 700.0 for d in cal}
    fx = {d: (3.0 if i == 0 else 3.15) for i, d in enumerate(cal)}
    closes = {"SOXL": soxl, "SPY": spy}
    ccy = {"SOXL": "USD", "SPY": "USD"}
    sell = [{"ticker": "SOXL", "side": "Sell", "value_ils": 1000.0, "tax_ils": 20.0}]
    s = dj.score_one(sell, cal[0], cal, closes, fx, ccy)
    # In shekels SOXL went 300 -> 252: -16%. Selling 1,000 avoided 160; tax 20.
    assert s["h5"]["effect_ils"] == pytest.approx(160.0)
    assert s["h5"]["after_tax_ils"] == pytest.approx(140.0)
    assert s["h5"]["spy_pct"] == pytest.approx(5.0), "SPY flat in dollars is +5% in shekels"
    assert "h60" not in s, "a horizon not reached yet is not scored"
    buy = [{"ticker": "SOXL", "side": "Buy", "value_ils": 1000.0, "tax_ils": 0.0}]
    assert dj.score_one(buy, cal[0], cal, closes, fx, ccy)["h20"]["effect_ils"] == pytest.approx(-160.0)


def test_a_swap_scores_the_difference_between_its_legs():
    cal = _days("2026-10-01", 10)
    closes = {"A": {d: (100.0 if i == 0 else 110.0) for i, d in enumerate(cal)},
              "B": {d: (100.0 if i == 0 else 105.0) for i, d in enumerate(cal)},
              "SPY": {d: 1.0 for d in cal}}
    fx = {d: 3.0 for d in cal}
    legs = [{"ticker": "A", "side": "Sell", "value_ils": 500.0},
            {"ticker": "B", "side": "Buy", "value_ils": 500.0}]
    s = dj.score_one(legs, cal[0], cal, closes, fx, {"A": "USD", "B": "USD", "SPY": "USD"})
    assert s["h5"]["effect_ils"] == pytest.approx(-25.0), "sold the one that rose more"


def test_the_scorecard_sums_by_family_and_names_best_and_worst():
    def row(fam, eff, tax, when="2026-11-02"):
        return SimpleNamespace(id=fam + str(eff), family=fam, kind=fam, title="t",
                               decided_at=datetime.fromisoformat(when + "T10:00:00+00:00"),
                               legs=[{"ticker": "X", "value_ils": 1000.0, "tax_ils": tax}],
                               scores={"h5": {"after_tax_ils": eff - tax, "effect_ils": eff, "to": "2026-11-09"}})
    sc = dj.scorecard([row("exit", 300, 10), row("exit", -50, 0), row("sleeve", -400, 0),
                       row("cash", 5, 0, when="2026-01-01")], since="2026-09-01")
    fam = {f["family"]: f for f in sc["families"]}
    assert set(fam) == {"exit", "sleeve"}, "a decision before the window is left out"
    assert fam["exit"]["count"] == 2 and fam["exit"]["turnover_ils"] == 2000.0
    assert fam["exit"]["h5"]["after_tax_ils"] == pytest.approx(240.0)
    assert fam["exit"]["h20"]["scored"] == 0
    assert sc["worst"][0]["after_tax_ils"] == -400.0 and sc["best"][0]["after_tax_ils"] == 290.0


def test_the_ledger_rebuilds_one_decision_per_card():
    rows = [
        {"at": "2026-10-20T10:00:00+00:00", "side": "Buy", "ticker": "QQQ", "value_ils": 100,
         "source": "core_to_basket", "note": "card rec_old"},           # before the cut
        {"at": "2026-10-31T17:20:48+00:00", "side": "Sell", "ticker": "BND", "value_ils": 2830,
         "source": "core_to_basket", "note": "card rec_f6f017", "quantity": 12.6},
        {"at": "2026-10-31T17:20:48+00:00", "side": "Buy", "ticker": "VTI", "value_ils": 1597,
         "source": "core_to_basket", "note": "card rec_f6f017", "quantity": 1.37},
        {"at": "2026-10-31T17:21:08+00:00", "side": "Buy", "ticker": "BND", "value_ils": 2830,
         "source": "redeploy_cash", "note": "card rec_06541c"},
        {"at": "2026-12-05T08:01:28+00:00", "side": "Buy", "ticker": "BIL", "value_ils": 2683,
         "source": "sleeve_fund", "note": "sleeve funded -- internal reallocation"},
        {"at": "2026-12-05T08:01:30+00:00", "side": "Adjust", "ticker": "CASH", "value_ils": 0,
         "source": "tax_offset", "note": ""},
    ]
    g = dj.group_ledger(rows)
    assert [(x["kind"], x["card_id"], len(x["legs"])) for x in g] == [
        ("core_to_basket", "rec_f6f017", 2), ("redeploy_cash", "rec_06541c", 1), ("sleeve_fund", "", 1)]


# ---------------------------------------------------------------- through Accept

def _seed(c):
    c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
        {"ticker": "SOXL", "market": "TASE", "asset_class": "Equities", "depth": 3,
         "spot_price": 130.0, "listing_price": 130.0, "quantity": 20.0,
         "cost_basis": 110.0, "expected_return_pct": 7, "volatility_pct": 60}]})
    c.post("/api/v1/portfolio/cash", json={"amount_ils": 500.0})


@pytest.mark.asyncio
async def test_an_accept_writes_one_decision(own_session, monkeypatch):
    from sqlalchemy import select

    import app.services.recommendations as rr
    from app.models.tables import Decision, User

    card = {"id": "rec_dj01", "title": "SOXL hit your trailing stop", "dimension": "holding",
            "action": "Sell 4.5 SOXL", "apply": {"kind": "trim", "ticker": "SOXL", "shares": 4.5,
                                                 "rule_type": "trailing_stop"}}

    async def _built(session, user, **kw):
        return {"recommendations": [card]}

    monkeypatch.setattr(rr, "build_recommendations", _built)
    logging.disable(logging.CRITICAL)
    try:
        with TestClient(m.app) as c:
            _seed(c)
            async with own_session() as s:
                user = (await s.execute(select(User))).scalars().first()
                out = await rr.apply_recommendation(s, user, "rec_dj01")
                rows = (await s.execute(select(Decision).where(
                    Decision.card_id == "rec_dj01"))).scalars().all()
            sc = c.get("/api/v1/decisions/scorecard?days=30").json()
            listed = c.get("/api/v1/decisions?limit=5").json()
    finally:
        logging.disable(logging.NOTSET)
    assert out.get("applied") == "trim" and out.get("decision_id"), out
    assert len(rows) == 1
    d = rows[0]
    assert d.family == "exit" and d.kind == "trim" and d.title.startswith("SOXL hit")
    assert [(x["side"], x["ticker"], x["shares"]) for x in d.legs] == [("Sell", "SOXL", 4.5)]
    assert d.legs[0]["value_ils"] == pytest.approx(585.0) and d.legs[0]["gain_ils"] == pytest.approx(90.0)
    assert d.plan_version, "the plan the decision was made under"
    assert any(f["family"] == "exit" for f in sc["families"]), sc
    assert listed["decisions"][0]["card_id"] == "rec_dj01"


# ---------------------------------------------------------------- the job runs

def test_the_nightly_job_backfills_and_scores(monkeypatch):
    """CLAUDE.md: every scheduled job needs one test that actually runs it."""
    import asyncio

    from sqlalchemy import delete, select
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from sqlalchemy.pool import NullPool

    from app.core.config import get_settings
    from app.models.tables import Decision, Transaction

    subj = "dj-job@test.local"
    cal = _days("2026-09-01", 200)

    def history(ticker, days=252):
        # SOXL 1% lower from the day after the sale; everything else flat; USD/ILS 3.0.
        def px(d):
            if ticker == "ILS=X":
                return 3.0
            return 99.0 if (ticker == "SOXL" and d > "2026-10-26") else 100.0
        return [(d, px(d)) for d in cal if d <= date.today().isoformat()]

    monkeypatch.setattr("app.providers.registry.guarded_history", history)

    async def seed(add: bool):
        with TestClient(m.app):
            pass
        eng = create_async_engine(get_settings().database_url, poolclass=NullPool)
        try:
            async with async_sessionmaker(eng, expire_on_commit=False)() as s:
                await s.execute(delete(Decision).where(Decision.subject == subj))
                await s.execute(delete(Transaction).where(Transaction.subject == subj))
                if add:
                    s.add(Transaction(subject=subj, ticker="SOXL", txn_type="Sell", quantity=1,
                                      price=100, value_ils=300, tax_ils=0, source="sell_position",
                                      note="card rule_abcdef12",
                                      executed_at=datetime(2026, 10, 26, 15, tzinfo=timezone.utc)))
                await s.commit()
                return (await s.execute(select(Decision).where(Decision.subject == subj))).scalars().all()
        finally:
            await eng.dispose()

    asyncio.run(seed(True))
    try:
        out = dj.run_decision_scores_blocking()
        eng_rows = asyncio.run(_read(subj))
    finally:
        asyncio.run(seed(False))
    assert out["backfilled"] >= 1 and out["scored"] >= 1, out
    assert len(eng_rows) == 1 and eng_rows[0].family == "exit"
    sc = eng_rows[0].scores
    assert "h5" in sc and "h20" in sc
    assert sc["h5"]["effect_ils"] == pytest.approx(3.0), "sold 300 of something that then fell 1%"


async def _read(subj):
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from sqlalchemy.pool import NullPool

    from app.core.config import get_settings
    from app.models.tables import Decision
    eng = create_async_engine(get_settings().database_url, poolclass=NullPool)
    try:
        async with async_sessionmaker(eng, expire_on_commit=False)() as s:
            return (await s.execute(select(Decision).where(Decision.subject == subj))).scalars().all()
    finally:
        await eng.dispose()


# ---------------------------------------------------------------- PR 176.3

def test_a_card_accepted_on_two_days_is_two_decisions():
    """Production 2026-12-06: `rec_f6f017` (the core realign) was accepted on 10-23
    and again on 10-31; grouping by the card alone made one decision of 99 legs."""
    rows = [
        {"at": "2026-10-23T10:29:29+00:00", "side": "Sell", "ticker": "BND", "value_ils": 1000,
         "source": "core_to_basket", "note": "card rec_f6f017"},
        {"at": "2026-10-23T10:29:30+00:00", "side": "Buy", "ticker": "VTI", "value_ils": 990,
         "source": "core_to_basket", "note": "card rec_f6f017"},
        {"at": "2026-10-31T17:22:03+00:00", "side": "Sell", "ticker": "BND", "value_ils": 2830,
         "source": "core_to_basket", "note": "card rec_f6f017"},
    ]
    g = dj.group_ledger(rows)
    assert [(x["card_id"], x["decided_at"][:10], len(x["legs"])) for x in g] == [
        ("rec_f6f017", "2026-10-23", 2), ("rec_f6f017", "2026-10-31", 1)]


def test_an_older_rebuild_is_replaced_and_live_decisions_are_kept():
    import asyncio

    from sqlalchemy import delete, select
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from sqlalchemy.pool import NullPool

    from app.core.config import get_settings
    from app.models.tables import Decision, Transaction

    subj = "dj-rebuild@test.local"

    async def go():
        with TestClient(m.app):
            pass
        eng = create_async_engine(get_settings().database_url, poolclass=NullPool)
        try:
            async with async_sessionmaker(eng, expire_on_commit=False)() as s:
                await s.execute(delete(Decision).where(Decision.subject == subj))
                await s.execute(delete(Transaction).where(Transaction.subject == subj))
                for day, tk in ((23, "BND"), (31, "BND"), (5, "VTI")):
                    mon = 12 if day == 5 else 10
                    s.add(Transaction(subject=subj, ticker=tk, txn_type="Sell", quantity=1, price=10,
                                      value_ils=500, tax_ils=0, source="core_to_basket",
                                      note="card rec_f6f017",
                                      executed_at=datetime(2026, mon, day, 12, tzinfo=timezone.utc)))
                # A v1 rebuild (the merged one) and a live decision from 12-05.
                s.add(Decision(subject=subj, card_id="rec_f6f017", kind="core_to_basket", family="realign",
                               decided_at=datetime(2026, 10, 23, 12, tzinfo=timezone.utc),
                               legs=[{"ticker": "BND", "side": "Sell", "value_ils": 1000.0}],
                               benchmark={"backfilled": True}))
                s.add(Decision(subject=subj, card_id="rec_f6f017", kind="core_to_basket", family="realign",
                               decided_at=datetime(2026, 12, 5, 12, tzinfo=timezone.utc),
                               legs=[{"ticker": "VTI", "side": "Sell", "value_ils": 500.0}],
                               benchmark={"ticker": "SPY"}))
                await s.commit()
                user = SimpleNamespace(email=subj)
                n = await dj.backfill(s, user)
                await s.commit()
                again = await dj.backfill(s, user)
                rows = (await s.execute(select(Decision).where(Decision.subject == subj)
                                        .order_by(Decision.decided_at))).scalars().all()
                await s.execute(delete(Decision).where(Decision.subject == subj))
                await s.execute(delete(Transaction).where(Transaction.subject == subj))
                await s.commit()
                return n, again, rows
        finally:
            await eng.dispose()

    n, again, rows = asyncio.run(go())
    assert n == 2 and again == 0, (n, again)
    assert [(r.decided_at.date().isoformat(), bool((r.benchmark or {}).get("backfilled"))) for r in rows] == [
        ("2026-10-23", True), ("2026-10-31", True), ("2026-12-05", False)], \
        "the v1 row is replaced by two, and the live decision is not rebuilt twice"
