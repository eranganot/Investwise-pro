"""PR 184 (D168): a cap on EACH 2x/3x fund, beside the ceiling on all of them.

Owner, 2026-12-24: 15% of the book for a 3x fund, 22.5% for a 2x fund (the same exposure);
a sleeve larger than its fund's cap keeps its size, and the part above the cap is managed in
the core. Why: 30 Sep - 23 Oct 2026 SOXL stood at up to 36% of the book (TQQQ up to 39%,
54% in 2x/3x at once, under a 70% ceiling) and fell 43%. Replayed on the book's own daily
holdings, the excess in SPY: no cap -12.7%, 20% -8.8%, 15% -6.4%, 10% -3.7%.

Not financial advice.
"""
import asyncio
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.main as m  # noqa: E402
from app.services import leveraged_ceiling as lc  # noqa: E402
from app.services import thresholds  # noqa: E402
from tests.test_a_stop_out_is_not_bought_back import SOXL, _pos  # noqa: E402
from tests.test_pr141_one_bet_one_hold import TQQQ  # noqa: E402


@pytest.fixture
def cap(monkeypatch):
    monkeypatch.setattr(lc, "FUND_CAP_3X_PCT", 15.0)


def _ceiling(pct):
    return thresholds._OVERRIDES.set({"leveraged_ceiling_pct": pct})


def test_a_3x_fund_gets_15_and_a_2x_fund_the_same_exposure(cap):
    assert lc.fund_cap_pct("SOXL") == 15.0 and lc.fund_cap_pct("tqqq") == 15.0
    assert lc.fund_cap_pct("UGL") == 22.5 and lc.fund_cap_pct("QLD") == 22.5
    assert lc.fund_cap_pct("SPY") is None and lc.fund_cap_pct("PSQ") is None     # plain, and -1x
    assert lc.TWO_X <= lc.geared()
    assert thresholds.defaults()["leveraged_fund_cap_pct"] == 15.0


def test_zero_means_no_cap_per_fund(monkeypatch):
    monkeypatch.setattr(lc, "FUND_CAP_3X_PCT", 0.0)
    assert lc.fund_cap_pct("SOXL") is None
    assert lc.fund_room_ils(1000.0, {"SOXL": 900.0}, "SOXL") is None


def test_the_october_book_is_cut_fund_by_fund_before_the_ceiling(cap):
    """SOXL 36%, TQQQ 18%: 54% in 2x/3x, legal under the owner's 70% ceiling."""
    tok = _ceiling(70.0)
    try:
        capped, cut = lc.cap_targets({"SOXL": 0.36, "TQQQ": 0.18, "QQQ": 0.16, "VTI": 0.30})
    finally:
        thresholds._OVERRIDES.reset(tok)
    assert capped == {"SOXL": 0.15, "TQQQ": 0.15, "QQQ": 0.16, "VTI": 0.30}
    assert cut == {"SOXL": pytest.approx(0.21), "TQQQ": pytest.approx(0.03)}


def test_the_owners_gold_sleeve_keeps_35_and_is_managed_to_22_5(cap):
    tok = _ceiling(70.0)
    try:
        capped, cut = lc.cap_targets({"UGL": 0.35, "BIL": 0.24})
        parked, none = lc.cap_targets({"BIL": 0.59})                # the signal off: nothing to cap
    finally:
        thresholds._OVERRIDES.reset(tok)
    assert capped == {"UGL": 0.225, "BIL": 0.24} and cut == {"UGL": pytest.approx(0.125)}
    assert parked == {"BIL": 0.59} and none == {}


def test_the_ceiling_still_binds_after_the_fund_caps(cap):
    tok = _ceiling(30.0)
    try:
        capped, cut = lc.cap_targets({"SOXL": 0.36, "TQQQ": 0.18, "UGL": 0.30})   # caps: 15 + 15 + 22.5 = 52.5
    finally:
        thresholds._OVERRIDES.reset(tok)
    assert capped["SOXL"] + capped["TQQQ"] + capped["UGL"] == pytest.approx(0.30)
    assert capped["SOXL"] == pytest.approx(capped["TQQQ"])
    assert sum(cut.values()) == pytest.approx(0.84 - 0.30, abs=1e-5)


def test_the_plan_moves_what_a_fund_cap_cuts_into_the_core(cap):
    with TestClient(m.app) as c:
        c.post("/api/v1/intake/portfolio", json={"entity_name": "Personal", "positions": [
            _pos("VTI", 60.0), _pos("BND", 40.0, cls="Fixed Income")]})
        c.post("/api/v1/recommendations/restore")
        assert c.put("/api/v1/plan", json={"thresholds": {"leveraged_ceiling_pct": 70}}).status_code == 200
        assert c.post(f"/api/v1/strategies/{TQQQ}/apply?sleeve_pct=40").status_code == 200
        assert c.post(f"/api/v1/strategies/{SOXL}/apply?sleeve_pct=23").status_code == 200
        bt = c.get("/api/v1/recommendations").json()["book_target"]
        lv = c.get("/api/v1/plan/sleeves").json()["leveraged_ceiling"]
    # 40 -> 15 and 23 -> 15: 33 points off the sleeves, managed in the core (63 is under the 70 ceiling).
    assert sum(bt["ceiling_cut"].values()) == pytest.approx(0.33, abs=0.002), bt
    assert bt["core_pct"] >= 0.37 + 0.33 - 0.002
    assert sum(bt["target"].values()) == pytest.approx(1.0, abs=0.005)
    assert lv["chosen_pct"] == pytest.approx(63.0, abs=0.1) and lv["managed_pct"] == pytest.approx(30.0, abs=0.1)
    assert lv["fund_cap_3x_pct"] == 15.0 and set(lv["fund_cap_pct"].values()) == {15.0}


def test_today_drops_a_buy_past_one_funds_cap_and_clips_a_cash_leg(cap):
    tok = _ceiling(70.0)
    try:
        held = {"VTI": 860.0, "SOXL": 140.0}                         # SOXL 14% of 1,000: room 10
        recs = [{"id": "rec_buy_soxl", "title": "Add to SOXL", "est_amount": 100.0,
                 "apply": {"kind": "buy_funded", "ticker": "SOXL"}},
                {"id": "rec_buy_tqqq", "title": "Add to TQQQ", "est_amount": 100.0,
                 "apply": {"kind": "buy_funded", "ticker": "TQQQ"}},
                {"id": "rec_cash", "title": "Invest cash", "est_amount": 300.0,
                 "apply": {"kind": "redeploy_cash", "legs": [{"ticker": "UGL", "amount_ils": 300.0},
                                                              {"ticker": "VTI", "amount_ils": 50.0}]}}]
        out, hidden = lc.filter_cards(recs, 1000.0, held, min_trade=40.0)
    finally:
        thresholds._OVERRIDES.reset(tok)
    assert [h["id"] for h in hidden] == ["rec_buy_soxl"]
    assert "over your 15% cap on one 3x fund" in hidden[0]["reason"]
    assert [r["id"] for r in out] == ["rec_buy_tqqq", "rec_cash"], "another fund under its own cap is still bought"
    legs = {x["ticker"]: x["amount_ils"] for x in out[1]["apply"]["legs"]}
    assert legs == {"UGL": 225.0, "VTI": 50.0}                       # the 2x fund to 22.5% of 1,000


def test_the_book_writer_refuses_an_app_buy_past_one_funds_cap(cap):
    async def go():
        from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
        from sqlalchemy.pool import NullPool

        from app.core.config import get_settings
        from app.services.feed_service import ensure_user
        from app.services.intake_service import buy_into_book, set_cash
        eng = create_async_engine(get_settings().database_url, poolclass=NullPool)
        tok = _ceiling(70.0)
        try:
            async with async_sessionmaker(eng, expire_on_commit=False)() as s:
                u = await ensure_user(s, "pr184-writer@example.com")
                await set_cash(s, u, 10000.0)
                await s.commit()
                # 30% of the book in one 3x fund: inside the 70% ceiling, past the 15% cap.
                with pytest.raises(lc.OverCeiling, match="over your 15% cap on one 3x fund"):
                    await buy_into_book(s, u, ticker="SOXL", market="TASE", shares=30.0, price=100.0)
                await s.rollback()
                u = await ensure_user(s, "pr184-writer@example.com")
                await buy_into_book(s, u, ticker="SOXL", market="TASE", shares=14.0, price=100.0)   # 14%: fits
                await buy_into_book(s, u, ticker="UGL", market="TASE", shares=22.0, price=100.0)    # 2x: 22%
                # you entering a purchase you made is recorded whatever the share
                await buy_into_book(s, u, ticker="TQQQ", market="TASE", shares=40.0, price=100.0, recording=True)
                await s.commit()
        finally:
            thresholds._OVERRIDES.reset(tok)
            await eng.dispose()
    asyncio.run(go())


def test_the_plan_tab_names_both_limits():
    html = open("app/static_app/index.html", encoding="utf-8").read()
    assert "one 3x fund may be at most" in html and "fund_cap_3x_pct" in html
