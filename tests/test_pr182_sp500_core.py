"""PR 182 (D166): the S&P 500 as a core -- the benchmark itself, held.

Owner, 2026-12-24: "beat SPY" is goal #1 and SPY becomes the core. The core was
High-Yield Income (JEPI / SCHD / HYG), which trails the index by design; a book
whose core IS the index trails it only by what its sleeves do.

The risk in a one-fund core is the single-name cap: 41% of the book in SPY under
a 35% cap is the 2026-11-16 QQQ sequence again (the realign buys, the cap card
sells 12 seconds later). "Plan wins" (PR 167, D150) already lets a planned name
reach its plan weight; this replays the owner's book of 2026-12-24 through the
switch to prove it holds for a name only the core asks for.

Not financial advice.
"""
import os
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from app.core.config import get_settings
from app.schemas.intake import IntakePosition
from app.schemas.state_machine import Market
from app.services import recommendations as rr, sleeve_service as sv, strategy_service as ss
from app.services.feed_service import ensure_user
from app.services.intake_service import ensure_account, ensure_entity, set_cash, upsert_positions, list_positions
from app.services.plan_service import upsert_plan
GOLD, QM = "div_2x_gold_trend", "r2_quality_momentum_5"

@pytest.fixture(autouse=True)
def _offline(monkeypatch):
    """ILS quotes at 100, both sleeves parked in BIL (as live), no screener network."""
    from types import SimpleNamespace as NS

    from app.providers import live, registry
    from app.services import frontier_service, intake_service, pricing_service, rules_service
    from app.services import redeploy_research as research

    def _q(tk):
        return NS(ticker=(tk or "").upper(), price=100.0, currency="ILS", market="TASE")
    for mod in (registry, pricing_service, ss, rr, intake_service, frontier_service, rules_service, live):
        monkeypatch.setattr(mod, "guarded_quote", _q, raising=False)

    async def _live(session, user):
        return {GOLD: {"target": {"BIL": 1.0}, "as_of": "2026-12-21"},
                QM: {"target": {"BIL": 1.0}, "as_of": "2026-12-21"}}
    monkeypatch.setattr(sv, "live_sleeve_targets", _live)
    monkeypatch.setattr(rr, "_buy_ideas", lambda *a, **k: [])
    monkeypatch.setattr(research, "live_scores", lambda *a, **k: {})
    monkeypatch.setattr(research, "live_trend", lambda tk: {"state": "mixed"})


def _pos(tk, ils, cls="Equities"):
    return IntakePosition(ticker=tk, market=Market.TASE, depth=1, spot_price=100.0, listing_price=100.0,
                          quantity=ils / 100.0, cost_basis=100.0, asset_class=cls)

async def _today(s, user):
    b = await rr.build_recommendations(s, user)
    return (b["recommendations"] + b.get("more_recommendations", [])
            + list((b.get("ticket") or {}).get("held") or []))


_MOVES = ("core_to_basket", "redeploy_cash", "fund_sleeve", "trim", "sell_position",
          "rebalance_to_objective", "buy_funded")


def test_the_index_is_a_core_and_only_a_core():
    from app.services import strategies
    assert strategies.core_weights("grow_sp500") == {"SPY": 1.0}
    assert sv.validate_core("grow_sp500") is None
    c = next(x for x in strategies.core_candidates() if x["id"] == "grow_sp500")
    assert c["target_allocation"] == {"Equities": 1.0} and c["goal"] == "Grow"
    # A rule-based sleeve is still refused as a core.
    assert sv.validate_core(GOLD) is not None


@pytest.mark.asyncio
async def test_the_owners_book_switches_to_the_index_in_one_accept_and_nothing_fights_it():
    """Book of 2026-12-24 (after the PR 181 refund): BIL 56% for two parked sleeves
    (35 + 24), the old core in JEPI / SCHD / HYG, cash 1,248.55, 35% single-name cap."""
    eng = create_async_engine(get_settings().database_url, poolclass=NullPool)
    S = async_sessionmaker(eng, expire_on_commit=False)
    try:
        async with S() as s:
            user = await ensure_user(s, "pr182@example.com")
            ent = await ensure_entity(s, user, "Personal", "Personal")
            acc = await ensure_account(s, ent, "Main")
            await upsert_positions(s, acc, [
                _pos("BIL", 11270.29, "Fixed Income"), _pos("JEPI", 3076.9), _pos("SCHD", 2249.86),
                _pos("HYG", 2286.44, "Fixed Income"), _pos("SPY", 1.0)])
            await s.commit()
            await set_cash(s, user, 1248.55)
            plan = await upsert_plan(s, user, objective="Grow", risk_tolerance="High", horizon_years=6,
                                     target_amount=82692, cash_target_ils=150, cash_redeploy_at_ils=1000)
            plan.thresholds = {"concentration_cap_pct": 35.0, "leveraged_ceiling_pct": 70.0}
            for sid, pct in ((GOLD, 35.0), (QM, 24.0)):
                assert (await sv.add_or_resize(s, user, sid, pct))["ok"]
            await sv.set_core(s, user, "inc_high_yield")
            await s.commit()
            await ss._arm_sleeve_caps(s, user)
            await s.commit()
            nav0 = sum(float(r.quantity) * float(r.current_price or 0) for r in await list_positions(s, user))

            assert (await sv.set_core(s, user, "grow_sp500"))["action"] == "changed"
            await s.commit()
            want = (await rr.plan_ticker_targets(s, user))["SPY"]
            assert want > 0.40, want                         # over the 35% cap: the whole point

            cards = await _today(s, user)
            realign = [c for c in cards if (c.get("apply") or {}).get("kind") == "core_to_basket"]
            assert len(realign) == 1 and "S&P 500 Index" in realign[0]["title"], [c["title"] for c in cards]
            assert await rr.apply_recommendation(s, user, realign[0]["id"]) is not None
            await s.commit()

            rows = await list_positions(s, user)
            val = {r.ticker: float(r.quantity) * float(r.current_price or 0) for r in rows}
            nav = sum(val.values())
            assert nav == pytest.approx(nav0, abs=1.0), "the switch created or destroyed money"
            assert val["SPY"] / nav == pytest.approx(want, abs=0.015), (val["SPY"] / nav, want)
            assert all(val.get(t, 0.0) < 0.5 for t in ("JEPI", "SCHD", "HYG")), val
            assert val["BIL"] == pytest.approx(11270.29, abs=0.01), "the sleeves' parking was touched"

            after = await _today(s, user)
            movers = [(c["apply"]["kind"], c["title"]) for c in after
                      if (c.get("apply") or {}).get("kind") in _MOVES]
            assert movers == [], movers                      # no trim of SPY, no second realign
    finally:
        await eng.dispose()
