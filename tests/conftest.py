import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:////tmp/iw_test_app.db")
os.environ.setdefault("AUTO_CREATE_TABLES", "true")
os.environ.setdefault("DEBUG", "false")

# THE SUITE WAS RACING A BACKGROUND THREAD THAT REPRICES THE BOOK FROM THE LIVE
# PROVIDER, and it had been doing so since the scheduler was added.
#
# `enable_scheduler` defaults to True (config.py:130) and nothing here turned it
# off, so every `TestClient(m.app)` ran `start_scheduler()`. One of its jobs is
# not on a timer at all:
#
#     scheduler.py:140  add_job(run_price_refresh_blocking, "interval",
#                               minutes=30, next_run_time=datetime.now(utc))
#
# `next_run_time=now` PRIMES IT IMMEDIATELY. A worker thread then fetches real
# quotes and writes `current_price` into the test database, at whatever moment
# it happens to finish -- including after a test's `finally` has restored the
# provider it thought it had stubbed.
#
# MEASURED, CI runs #187 and #188 plus two local machines. The same assertion
# failed with a different number every time:
#
#     10800.00   10810.00   10830.00   10850.00   10910.00     expected 11030.00
#
# Those are not five bugs. TEVA.TA traded at 10820 agorot that afternoon and the
# figures track it -- the suite was asserting against a live market price.
# `test_preview_is_read_only_and_names_its_anchors` is the same fault wearing a
# different hat: NAV moved between two GETs, so a read-only preview was accused
# of writing.
#
# The repo had already SEEN this and filtered it. STATUS.md records 183 warnings
# from "APScheduler's price job fires during TestClient startup", muted by
# coroutine name in PR 21. The warning was the symptom of this hole; silencing it
# removed the last thing that pointed at it. Same lesson as
# `logging.disable(CRITICAL)` hiding the NAV-conservation diagnostics.
#
# Any test that WANTS the scheduler must start it explicitly. A background thread
# that writes to the database is not test scaffolding, it is a second writer.
os.environ.setdefault("ENABLE_SCHEDULER", "false")
# PR 104d: no war-room reuse in tests -- a book's prices stay put while each test
# feeds the war room different signals (104c.1's cache turned two into skips).
os.environ.setdefault("WAR_ROOM_CACHE_TTL_SEC", "0")

import pytest
import pytest_asyncio


def _drop_stale_sqlite_file() -> None:
    """Delete the sqlite test database before the session starts.

    ``create_all`` creates missing TABLES but never adds a column to a table
    that already exists, so the moment a model gains a field every test that
    touches it dies with "no such column" -- on a schema the code is right about
    and the leftover file is wrong about. It cost a full red suite twice: once
    in the sandbox, then again on the dev machine, because deleting the file
    locally fixed the symptom without fixing the cause.

    The file is a throwaway by design, so the honest fix is to stop carrying it
    between runs. Postgres runs (CI's test-postgres job) are untouched: they set
    DATABASE_URL explicitly and get their schema from migrations.
    """
    url = os.environ.get("DATABASE_URL", "")
    if not url.startswith("sqlite"):
        return
    path = url.split("://", 1)[-1].lstrip("/")
    if not path or path == ":memory:":
        return
    for candidate in (os.path.join(os.sep, path), path):
        try:
            if os.path.isfile(candidate):
                os.remove(candidate)
        except OSError:
            # A locked file is not worth failing collection over; the per-test
            # fixture still truncates, so only a schema change actually breaks.
            pass


_drop_stale_sqlite_file()


@pytest.fixture(autouse=True, scope="session")
def _ticket_open_always():
    """PR 177: the weekly ticket would hold every routine card on six days of
    seven, so a generator's test would pass or fail by the day of the week it
    ran. The suite runs with the ticket always open and no cooldown; the gate's
    own tests (`test_pr177_trade_ticket.py`) pass their settings explicitly.

    Set directly, NOT with `monkeypatch`: several tests call `monkeypatch.undo()`
    part-way through (test_a_take_profit_sale_keeps_the_sleeve), which would
    silently re-close the gate for the rest of that test."""
    from app.services import trade_ticket
    names = ("TICKET_OPEN_HOURS", "COOLDOWN_TRADING_DAYS", "TURNOVER_BUDGET_X", "TRACK_RECORD_MIN_SCORED")
    saved = {n: getattr(trade_ticket, n) for n in names}
    # PR 178: no turnover budget and no track-record hold either -- a shared test
    # database accumulates decisions across tests.
    for n, v in zip(names, (168, 0, 0.0, 10**9)):
        setattr(trade_ticket, n, v)
    # PR 179.1: no 30-day minimum between plan changes -- many tests change the
    # plan twice. `test_pr179_1_plan_versions.py` sets it back explicitly.
    from app.services import plan_versions
    saved_days = plan_versions.MIN_DAYS
    plan_versions.MIN_DAYS = 0
    # PR 179.2: realigns in one step and no stop-width cadence -- the realign tests pin
    # the whole move; `test_pr179_2_transition_and_stops.py` turns both back on.
    import app.services.recommendations as _rec
    saved_step, saved_stops = _rec.REALIGN_STEP_PCT, trade_ticket.STOP_RETUNE_DAYS
    _rec.REALIGN_STEP_PCT, trade_ticket.STOP_RETUNE_DAYS = 0.0, 0
    # PR 180.2: no drawdown budget -- it would arm a book guard for every test user and move
    # every guard test's high to "today". `test_pr180_2_drawdown_budget.py` turns it on.
    from app.services import drawdown_budget as _ddb
    saved_budget, saved_limit = _ddb.BUDGET_PCT, _ddb.LIMIT_PCT
    _ddb.BUDGET_PCT, _ddb.LIMIT_PCT = 0.0, 0.0      # PR 183: neither level, for the same reason
    # PR 184: no cap per 2x/3x fund -- the ceiling, sleeve and funding tests size single funds
    # far past 15%. `test_pr184_fund_cap.py` turns it on.
    from app.services import leveraged_ceiling as _lcc
    saved_fund_cap = _lcc.FUND_CAP_3X_PCT
    _lcc.FUND_CAP_3X_PCT = 0.0
    # PR 185: no admission gate -- the suite adds sleeves with no backtest stored, which the
    # gate refuses ("not measured"). `test_pr185_admission_gate.py` turns it on.
    from app.services import admission_gate as _ag
    saved_gate = _ag.ENFORCE
    _ag.ENFORCE = False
    yield
    _ag.ENFORCE = saved_gate
    _lcc.FUND_CAP_3X_PCT = saved_fund_cap
    _ddb.BUDGET_PCT, _ddb.LIMIT_PCT = saved_budget, saved_limit
    _rec.REALIGN_STEP_PCT, trade_ticket.STOP_RETUNE_DAYS = saved_step, saved_stops
    plan_versions.MIN_DAYS = saved_days
    for n, v in saved.items():
        setattr(trade_ticket, n, v)


@pytest_asyncio.fixture(autouse=True)
async def _isolate_db():
    """Clean DB before each test. Uses a throwaway NullPool engine created in the
    current event loop so it never reuses the app engine's pooled connection
    across loops (which asyncpg rejects with 'attached to a different loop')."""
    import app.models  # noqa: F401  register all tables on Base.metadata
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy.pool import NullPool

    from app.core.config import get_settings
    from app.models.base import Base

    eng = create_async_engine(get_settings().database_url, poolclass=NullPool)
    try:
        async with eng.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            for table in reversed(Base.metadata.sorted_tables):
                await conn.execute(table.delete())
    finally:
        await eng.dispose()

    await _drop_app_pool()
    yield
    await _drop_app_pool()


async def _drop_app_pool() -> None:
    """Empty the APP engine's connection pool around every test.

    The cross-loop trap has now cost three red `test-postgres` runs in three
    different files, and the `own_session` fixture below only covers the shape I
    knew about: a test opening `AsyncSessionLocal` beside a client. It does not
    cover this one -- a `TestClient` used WITHOUT `with` runs every request in
    its own anyio portal loop, so request 2 borrows the pooled connection
    request 1 left behind and asyncpg rejects it with "attached to a different
    loop".

    Note who pays. Not the test that did it: whichever LATER test is first to
    touch the app engine. So it reads as an unrelated random failure, in a file
    nobody edited, and only ever on Postgres. That is why writing the rule down
    keeps not working.

    A pool with nothing in it cannot hand a connection across a loop boundary,
    which makes the whole family structurally impossible rather than documented.
    Costs one connect per test; this suite is bound by the provider stubs, not
    by that.
    """
    try:
        from app.core.database import engine
    except Exception:  # noqa: BLE001 -- no app engine configured; nothing to drop
        return
    try:
        await engine.dispose()
    except Exception:  # noqa: BLE001 -- disposal must never fail a test
        pass


@pytest.fixture
def own_session():
    """A session on a throwaway NullPool engine created in the TEST's own loop.

    Reaching for `AsyncSessionLocal` beside a `TestClient` passes on SQLite and
    fails on Postgres: the client has already driven the app's shared pooled
    engine in its own loop, so asyncpg rejects the connection with "attached to
    a different loop". This has now caused a red `test-postgres` twice, in two
    different test files, after the rule was written down in CLAUDE.md -- which
    is the evidence that a documented rule is not enough and it has to be the
    path of least resistance instead.

    Usage:

        async with own_session() as s:
            ...
    """
    from contextlib import asynccontextmanager

    from sqlalchemy.ext.asyncio import (
        AsyncSession, async_sessionmaker, create_async_engine,
    )
    from sqlalchemy.pool import NullPool

    from app.core.config import get_settings

    @asynccontextmanager
    async def _factory():
        eng = create_async_engine(get_settings().database_url, poolclass=NullPool)
        try:
            maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
            async with maker() as session:
                yield session
        finally:
            await eng.dispose()

    return _factory


# --------------------------------------------------------------------------- #
# A SKIP IS NEVER A PASS -- enforced, not written down
# --------------------------------------------------------------------------- #
# The smoke scripts have said this for months and the suite did not. On
# 2026-08-30 the SQLite run reported "4 skipped" and the Postgres run "12", and
# nobody had read either number in a long time. What they were:
#
#   * 8 (Postgres only) -- test_backtest_store_unavailable.py reached for
#     `sqlite3.connect()` and skipped on anything else, so four tests protecting
#     a real PRODUCTION incident (migration 0011 shipping behind its deploy and
#     taking out /strategies) never ran on the backend production uses.
#   * 4 (both) -- a sleeve test parametrised over five books, four of which have
#     no sleeves. Correct behaviour, reported as four skips every run.
#
# Neither was a decision anyone made; both were invisible because "N skipped"
# scrolls past. A count that is allowed to drift is not a signal, so this makes
# it fail instead: any skip with a reason not registered below fails the run.
#
# TO ADD ONE: put a distinctive fragment of the reason in `_ALLOWED_SKIPS` with
# a comment saying why the test cannot run and what would let it. An entry here
# is a decision, which is the whole difference from the number nobody read.
_ALLOWED_SKIPS: tuple[str, ...] = ()

_OBSERVED_SKIPS: list[tuple[str, str]] = []


def pytest_runtest_logreport(report):
    if not report.skipped:
        return
    reason = ""
    longrepr = getattr(report, "longrepr", None)
    if isinstance(longrepr, tuple) and len(longrepr) == 3:
        reason = str(longrepr[2])
    elif longrepr is not None:
        reason = str(longrepr)
    _OBSERVED_SKIPS.append((report.nodeid, reason))


def pytest_sessionfinish(session, exitstatus):
    unexpected = [(nodeid, reason) for nodeid, reason in _OBSERVED_SKIPS
                  if not any(allowed and allowed in reason for allowed in _ALLOWED_SKIPS)]
    if not unexpected:
        return
    print("\n" + "=" * 70)
    print(f"UNREGISTERED SKIP{'S' if len(unexpected) > 1 else ''}: "
          f"{len(unexpected)} test(s) did not run, and nothing decided that.")
    for nodeid, reason in unexpected:
        print(f"  {nodeid}\n      {reason}")
    print("")
    print("  A skip is never a pass. Either make the test run, or register the")
    print("  reason in tests/conftest.py::_ALLOWED_SKIPS with why it cannot.")
    print("=" * 70)
    session.exitstatus = 1


@pytest.fixture
def look_alikes_allowed(monkeypatch):
    """PR 132 (D97): lets a test build a book that runs two sleeves on one market.

    The app refuses to ADD a sleeve that is the same bet as one held, but books
    that already hold look-alikes exist (the owner's did, with two TQQQ sleeves),
    and the shared-ticker arithmetic -- one cap at the sum, one drift card -- must
    keep working for them. Tests of that arithmetic build such a book through the
    normal apply path with the refusal switched off; nothing else changes.
    """
    from app.services import sleeve_diversity
    monkeypatch.setattr(sleeve_diversity, "same_bets_for", lambda *a, **k: [])
