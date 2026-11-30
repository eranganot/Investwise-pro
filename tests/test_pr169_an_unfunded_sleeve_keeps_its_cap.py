"""PR 169: the rules check deleted the cap a sleeve armed on a ticker not yet held.

Live, 2026-11-30: applying Trend-Filtered Leveraged Nasdaq at 35% (parked in QQQ,
none held) answered `sleeve_caps: QQQ 35.0 armed`. The sleeve was funded about
15 minutes later; `/rules` then had no QQQ max_weight at all -- not inactive,
gone -- and re-applying answered `previous_level: None, action: armed`.

`purge_orphan_rules` (the evaluator, every 30 min) deletes every EXIT rule on a
ticker the book does not hold, and `max_weight` counts as one. A sleeve cap is
armed at apply, before funding, so the window between "Apply" and "Fund this
sleeve" -- and every later signal move to a ticker not yet bought (QQQ -> TQQQ)
-- could cost the sleeve its ceiling, silently: the cap has no card while it
exists, so nothing says when it disappears.

A cap the sleeve owns (`strategy_id == "sleeve"`) on a ticker a held sleeve
targets is the plan, not an orphan. Not financial advice.
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

import pytest  # noqa: E402
from sqlalchemy import select  # noqa: E402

from app.models.tables import TradingRule  # noqa: E402
from app.services import rules_service as rs  # noqa: E402
from app.services import sleeve_service as sv  # noqa: E402
from app.services import strategy_service as ss  # noqa: E402
from app.services.feed_service import ensure_user  # noqa: E402
from app.services.intake_service import ensure_account, ensure_entity, upsert_positions  # noqa: E402
from app.services.plan_service import upsert_plan  # noqa: E402
from tests.test_a_sleeve_cap_follows_the_plan import _offline, _pos, _session  # noqa: E402,F401

NASDAQ, GOLD = "btm_trend_tqqq", "div_2x_gold_trend"


async def _book(s, email):
    """The live book after Apply, before Fund: BIL held for gold, no QQQ yet."""
    user = await ensure_user(s, email)
    ent = await ensure_entity(s, user, "Personal", "Personal")
    acc = await ensure_account(s, ent, "Main")
    await upsert_positions(s, acc, [_pos("BIL", 6703.0, "Fixed Income"), _pos("JEPI", 4976.0),
                                    _pos("SCHD", 3728.0), _pos("HYG", 3687.0, "Fixed Income")])
    await s.commit()
    await upsert_plan(s, user, objective="Grow", risk_tolerance="High", horizon_years=6,
                      target_amount=100000, cash_target_ils=150)
    for sid in (GOLD, NASDAQ):
        assert (await sv.add_or_resize(s, user, sid, 35.0))["ok"]
    await s.commit()
    return user


async def _caps(s, user) -> dict[str, TradingRule]:
    rows = (await s.scalars(select(TradingRule).where(
        TradingRule.subject == user.email, TradingRule.rule_type == "max_weight"))).all()
    return {r.ticker.upper(): r for r in rows}


@pytest.mark.asyncio
async def test_the_rules_check_keeps_the_cap_of_a_sleeve_not_yet_funded():
    eng, S = _session()
    try:
        async with S() as s:
            user = await _book(s, "pr169a@example.com")
            await ss._arm_sleeve_caps(s, user)
            await s.commit()
            assert set(await _caps(s, user)) >= {"QQQ", "BIL"}   # armed at apply, as live
            removed = await rs.purge_orphan_rules(s, user)
            assert not [r for r in removed if r["ticker"] == "QQQ"], removed
            caps = await _caps(s, user)
            assert "QQQ" in caps and caps["QQQ"].strategy_id == ss.SLEEVE_OWNED
            assert float(caps["QQQ"].level) == 35.0
            # ...and the Rules screen lists it (the read hid it the same way).
            listed = {(r["ticker"], r["rule_type"]) for r in await rs.list_rules(s, user)}
            assert ("QQQ", "max_weight") in listed
    finally:
        await eng.dispose()


@pytest.mark.asyncio
async def test_a_real_orphan_is_still_deleted():
    """A stop on a ticker nothing holds and no sleeve wants still goes (the AMZN case)."""
    eng, S = _session()
    try:
        async with S() as s:
            user = await _book(s, "pr169b@example.com")
            await rs.create_rule(s, user, ticker="AMZN", rule_type="stop_loss", mode="pct", level=10.0)
            await rs.create_rule(s, user, ticker="AMZN", rule_type="max_weight", mode="pct", level=10.0)
            await s.commit()
            removed = await rs.purge_orphan_rules(s, user)
            assert {(r["ticker"], r["rule_type"]) for r in removed} >= {("AMZN", "stop_loss"),
                                                                       ("AMZN", "max_weight")}
    finally:
        await eng.dispose()


@pytest.mark.asyncio
async def test_a_sleeve_cap_on_a_ticker_no_sleeve_wants_any_more_is_still_an_orphan():
    """Ownership alone is not enough: a cap left by a sleeve whose signal moved on
    (and is not held) is cleared -- `_arm_sleeve_caps` re-arms what is wanted."""
    eng, S = _session()
    try:
        async with S() as s:
            user = await _book(s, "pr169c@example.com")
            await rs.create_rule(s, user, ticker="SOXL", rule_type="max_weight", mode="pct", level=10.0,
                                 strategy_id=ss.SLEEVE_OWNED)
            await s.commit()
            removed = await rs.purge_orphan_rules(s, user)
            assert ("SOXL", "max_weight") in {(r["ticker"], r["rule_type"]) for r in removed}
    finally:
        await eng.dispose()
