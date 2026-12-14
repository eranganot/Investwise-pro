# InvestWise Pro — Status

_Last updated: 2026-12-07 by Claude (PR 180.3: the drawdown budget is the optimiser's hard limit, D164 -- the trade-quality plan is complete; PR 180.2: drawdown budget from its start, the guard at 75%, D163; PR 180.1: worst fall and chance to beat SPY on every option, D162; PR 179.2: realign in steps, the switch not budget-blocked, stop widths monthly, D161; PR 179.1: plan versions on every path, one change a month, switching cost, D160; PR 179.0: plan_versions migration alone, D160; PR 178: what a trade costs, a quarterly turnover budget, the family track record, bands at the tuner's width, D159; PR 177b: one Accept for the weekly ticket; PR 177: urgent now, routine on a weekly ticket, D158; PR 176.3: one accept, one rebuilt decision; PR 176.2: the decision journal and "Did it work?", D157; PR 176.1: losses offset gains in the tax year, D156; PR 176.0: migration 0031 alone; PR 175: the account chart's SPY line is in shekels, D154; the trade-quality plan, D155). Last product PR: **177b**. **Active plan:** [`docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md`](docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md) (PR 175-180; next PR 176). How to work: [`docs/plans/EXECUTION_PLAN_2026-10-23_after-review.md`](docs/plans/EXECUTION_PLAN_2026-10-23_after-review.md) §0-§1. Sleeve plan [`docs/plans/SLEEVE_OVERLAP_PLAN_2026-10-14.md`](docs/plans/SLEEVE_OVERLAP_PLAN_2026-10-14.md): **complete** (PR 131-136b); follow-ups in BACKLOG P14-P19, O6, V3, C15-C17. 2026-10-22 review: PR 139-148 plan in the review doc. Gate until GitHub Actions minutes reset on 2026-11-01: full suite on local SQLite and local Postgres (Python 3.12), ruff on app and tests, and the PR's smoke against a locally served build; then the same smoke on production after deploy._

**What this file is:** the changelog. Newest first, one `## PR NN — …` entry per shipped PR, covering what changed, why,
how it was verified (tests, smoke result with SHA, QA), and what is still broken on purpose. Add an entry every time you ship.

**What it is not:**
- The open-work list. That is **[`docs/BACKLOG.md`](docs/BACKLOG.md)**.
- The design. That is **[`docs/`](docs/README.md)**.
- Decisions are D-numbered in [`docs/DECISIONS.md`](docs/DECISIONS.md).
- History before PR 88, plus the old "Where this repo is" spine, backlog and ops tables (with their evidence), is in
  [`docs/archive/status/STATUS-HISTORY-to-PR87.md`](docs/archive/status/STATUS-HISTORY-to-PR87.md).
  Code comments and tests that cite "STATUS.md PR 58", "STATUS.md PR 57" and so on (any PR ≤ 87) mean that file. Their
  `STATUS.md:NNNN` line numbers are from before the split.
- Entries **PR 88 → PR 136b** (shipped up to 2026-10-18) moved on 2026-11-30 to
  [`docs/archive/status/STATUS-PR88-to-PR136b.md`](docs/archive/status/STATUS-PR88-to-PR136b.md); a citation such as
  "STATUS, PR 132" or "STATUS.md PR 105" now means that file.
- Entries **PR 137 → PR 154** (2026-10-22 → 10-26, including C13-C29, A1r-A3r, D122-D134, P1, P17) moved on 2026-12-14 to
  [`docs/archive/status/STATUS-PR137-to-PR154.md`](docs/archive/status/STATUS-PR137-to-PR154.md); a citation such as
  "STATUS, PR 141" now means that file.

## Where things are — 2026-12-14 (weekly STATUS review)

- **Production:** `5c45296` = GitHub `main` (PR 180.3 + its smoke record), schema `0032_plan_versions` — read from
  `/health` on 2026-12-14. CI (test-postgres, lint) green on `5c45296`; PR 180.3 production smoke PASS 11/0/0.
- **Trade-quality plan complete** ([`docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md`](docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md),
  PR 175-180, all shipped 2026-12-06/07). The plan's own next step: revisit the 70% leveraged ceiling with the worst-fall
  numbers, and judge the core-switch card by the budget. No commits on `main` since 2026-12-07.
- **Open work:** [`docs/BACKLOG.md`](docs/BACKLOG.md). Owner-only: **O2, rotate the GitHub PAT and the Railway token** —
  open since 2026-08-03 (19 weeks, BLOCKING by age; BACKLOG still lists it as open, and only the owner can see the tokens).
- Open PR #49 (since 2026-10-22) is superseded and can be closed: its one commit `33f6d92` shipped as PR 138b
  (GitHub #65, `eac1df4`), see [`docs/archive/status/STATUS-PR137-to-PR154.md`](docs/archive/status/STATUS-PR137-to-PR154.md).
- Archived: the 2026-10-08 snapshot and entries PR 88 → PR 136b (to 2026-10-18) in
  [`docs/archive/status/STATUS-PR88-to-PR136b.md`](docs/archive/status/STATUS-PR88-to-PR136b.md); entries PR 137 → PR 154
  (2026-10-22 → 10-26) in [`docs/archive/status/STATUS-PR137-to-PR154.md`](docs/archive/status/STATUS-PR137-to-PR154.md).

---

## PR 180.3 -- The optimiser treats the drawdown budget as a hard limit and shows what breaking it buys (D164)

**Owner, 2026-12-07:** "Hard limit, show the cost" (answered with 180.2's question), then "Continue". Completes PR 180 and
the trade-quality plan (PR 175-180, D155).

**What changes.**
- The book reviewer judges every measured change against the 20% budget too (`_judge_budget`). With the book within
  it, nothing that would break it is recommended. With the book over it -- production on 2026-12-07: worst fall 38.5%
  at the bar -- a change that brings the book back within leads, whatever it costs the goal's chance (the budget wins,
  D155); then one that cuts the worst fall by 2 points or more, smallest fall first; a change that deepens it is not
  offered. "All core" becomes an option when it is a way back inside.
- The review card: when the book is over, its title is "Your book's worst fall (X%) is over your 20% drawdown
  budget", HIGH severity, the why says the budget comes first, and it names up to three changes the budget ruled out
  with the goal chance each would add and its worst fall ("Not offered, because they break the budget: ...").
- The goal model's resize card is not offered when it would leave the book over the budget and deeper than today.
- Not yet: the core-switch card (its scores carry no worst fall) -- in BACKLOG with the 70% ceiling review.

**Tests.** `test_pr180_3_the_budget_is_a_hard_limit.py` (7): inside the budget a breaking change is never offered;
over it, back-inside before closer before goal-only, and deeper never; no budget or no fall leaves `_judge` alone;
the review leads with the way back and lists what breaking it buys; inside, all-core is still only said; the card's
title, severity and sentences; the resize gate. The suite runs with no budget (`conftest`, 180.2).
Gate: full suite on local Postgres 16 (Python 3.13), four shards: 3,251 passed, 1 failed -- the known
Python-3.13-only `test_the_two_cards_are_gone_from_the_source` (CI runs 3.12). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr180-3-budget-is-a-hard-limit.ps1` (read-only). **Production `03951d4`: PASS 11/0/0**
(Mon 2026-12-07 ~23:45 Israel), after one `POST /plan/optimizer/refresh` (stores scores; changes nothing in the book;
121 s). The book as held (2x Gold 35, Quality Momentum 5 24, Semis 10): goal 9.1%, worst fall 34.6%, ahead of SPY in
62.8% of paths, 7.6%/yr at the bar (SPY 6.6%, worst fall 18.5%). Over budget, so the card reads "Your book's worst
fall (34.6%) is over your 20% drawdown budget" and ranks: all core (fall 14.0%, goal 0%, ahead of SPY 27.2%); QM5 24 +
1x Gold Trend 10 (19.7%, 0%, 53.8%, 6.4%/yr); remove Semis (26.0%, 0.2%, 57.5%); remove QM5 (28.1%, 3.4%, 64.2%);
remove 2x Gold (32.1%, 4.9%, 56.6%). Nothing was ruled out as deeper. Accepting none of them changes nothing.

## PR 180.2 -- The drawdown budget beside the goal, from its start; the book's guard at 75% of it (D163)

**Owner, 2026-12-07** (asked before building, because the book was 23.1% below its 2026-09-28 high -- past the whole
20% budget -- so a guard at 15% would have fired an urgent "sell 25% of your most volatile holding" card at once):
"From today's level" for where the budget is measured from; "Hard limit, show the cost" for the optimiser (180.3).

**What ships.**
- Setting `drawdown_budget_pct` (20; 0 = no budget), on the Card thresholds sheet.
- `drawdown_budget.since`: the budget's start, written to `kv_settings` on its first read (Plan or Today), then
  fixed. The book's drawdown guard measures its high only from that day (`drawdown_from(since=)`; the index is still
  chained over the whole history). The rule's status says "the high since the budget began".
- `drawdown_budget.sync_guard` (each Today build): the book's guard is held at 75% of the budget -- 15% -- created if
  missing, moved if not, with a rule event `by: budget` ("Set by your drawdown budget: book guard 15% (was 25%)").
  The protection tuner may not try a guard above it or "no guard"; a retune card measured before cannot lift it
  (`OVER_DRAWDOWN_BUDGET`). When the book falls 15% from its high since the budget began, the existing CRITICAL
  de-risk card fires (urgent: never held by the ticket).
- Plan > goal: "worst fall up to X% (SPY Y%) · budget 20%" (amber when the book's worst fall at the bar is over the
  budget) and "now Z% below the high since <date> · guard at 15%". `GET /plan` serves `drawdown_budget`. `sw.js` iw-v85.

**Not in this PR:** the optimiser's hard limit (180.3); revisiting the 70% leveraged ceiling (after 180.3).

**Tests.** `test_pr180_2_drawdown_budget.py` (8): 75% of the budget; the tuner's levels capped and never "no guard";
the high from the start (21.5% from the old high reads 2.9% from the start's, 0 when nothing came after); the start
written once and a 25% guard moved to 15% with its event, then left alone; a guard armed when there is none; no budget
changes nothing; a retune cannot lift it; `/plan` shows it. The suite runs with no budget (`conftest`). Settings
count 45 -> 46.
Gate: full suite on local Postgres 16 (Python 3.13), four shards: 3,243 passed, 1 failed -- the known
Python-3.13-only `test_the_two_cards_are_gone_from_the_source` (CI runs 3.12). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr180-2-drawdown-budget.ps1`. **Production `a9e39ca`: FAIL 13/2/0** (Mon 2026-12-07
~22:30 Israel): budget 20%, guard level 15% computed, start 2026-12-07, the book 0% below its high since then, no
de-risk card, the guard's status reads the new high -- but the book's guard rule was still at **25%** and no rule
event `by: budget` existed.
**Root cause (proven by reproduction).** `GET /recommendations` commits only when `card_sightings.record` reports a
newly sighted card (C34); otherwise the request ends and every flush made during the build is rolled back.
`sync_guard` flushes. Production had sighted its one card earlier that day, so the smoke's build moved the guard and
then lost the move. Reproduced: the same build with `record` returning 0 leaves the guard at 25.0; returning 7 (new
sightings) moves it to 15.0.
Ruled out: the budget being off (`/plan` served 20% and guard 15 from the same `budget_pct()`); `sync_guard` failing
(it moves the guard whenever the request commits); the guard rule not found (its status already read the high since
the budget began, so `augment` found it in that same request).
**Blast radius:** PR 179.1's `plan_versions.observe` on Today had the same gap -- its safety net worked only through
the Plan routes and `/plan/versions`, which commit (that is where production's baseline came from).
Why silent: both writers never raise and log nothing on success, and the response is built either way.
**Fix (PR 180.2b):** `apply_gate` commits right after `observe` / `sync_guard` when either wrote something (the
session does not expire on commit, so the build reads on). Test: a Today build with no new sightings moves the guard
to 15% and keeps the baseline version. Gate (180.2b): Postgres 16, 3,244 passed, 1 known Python-3.13-only failure.
**Production `3bce976` (180.2b): PASS 15/0/0** -- one book guard, active, 15%, "0.0% below the peak (2026-12-07, the
high since the budget began 2026-12-07)"; recorded "Set by your drawdown budget: book guard 15% (was 25%)"; no
de-risk card; goal chance 9.2%; nothing degraded.

## PR 180.1 -- Every option shows its worst fall and its chance to end ahead of SPY (D162)

**Owner, 2026-12-07:** "you can continue to 180". PR 180 is split: 180.1 measures and shows (this), 180.2 makes the
20% drawdown budget a goal setting, the optimiser's limit and the guard's trigger at 75% of it.

**Found while mapping it (2026-12-07).** The simulator already measured each path's deepest fall
(`paths.simulate` / `simulate_rules` -> `worst_drawdown`) but reported only "chance the book halves". SPY was already
run through `paths.simulate` on its own ILS history with the same seed, but compared in aggregate only (the amount
each reaches at the bar). Nothing counted "ahead of SPY" path by path.

**What ships.**
- `paths.falls`: `worst_fall_at_bar_pct` (the fall 7 in 10 paths stay within, the goal's bar) and
  `worst_fall_median_pct`, in both `goal_stats` and `rules_stats`.
- `paths.vs_benchmark`: `p_beat_benchmark_pct` (share of paths where the book ends with more than SPY) and
  `median_lead_ils`, on aligned paths only -- None when the path counts differ.
- `goal_solve`: SPY's series is built before the tails; the no-rules tail and the rules-on and rules-off runs each
  get the count against SPY simulated with the same path count; the headline carries the worst fall, the count and
  SPY's own worst fall (`benchmark_worst_fall_at_bar_pct`); the benchmark row its worst fall.
- `score_books` rows and the book optimizer's rows (`_ROW_KEYS`) and the book-review card's options carry the three
  numbers. Today: each book-review option shows "goal X% · worst fall up to Y% · ends ahead of SPY in Z% of paths";
  Plan > goal shows two chips, "worst fall up to Y% (SPY W%)" and "ends ahead of SPY in Z% of paths". `sw.js` iw-v84.

**Tests.** `test_pr180_1_worst_fall_and_spy.py` (8): the worst fall at the bar; **the alignment the count rests on**
(a one-asset rules run with no rule acting reproduces the plain run's finals and falls exactly, 300 paths); the count
(a tie is not a win; better every day = 100%; a drift-free coin flip lands between); deposits on both sides; the stats
carry the falls; the rules run is preferred; the optimizer rows; and a real goal solve with SPY's series gives the
headline its count and both falls, and none without SPY's series. Changed on purpose: the headline test compares
its three keys rather than the whole dict.
Gate: full suite on local Postgres 16 (Python 3.13), four shards: 3,235 passed, 1 failed -- the known
Python-3.13-only `test_the_two_cards_are_gone_from_the_source` (CI runs 3.12). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr180-1-worst-fall-and-spy.ps1` (read-only). **Production `b577056`: PASS 9/0/1**
(Mon 2026-12-07 ~21:30 Israel). The stored verdict predated the build (it was current, so no automatic re-solve), so
one `POST /plan/frontier/refresh` was run -- the "Re-solve now" action; it reads the book and stores a verdict,
trades nothing. Then: goal chance 9.2% (rules as armed; 10.4% without), unchanged; **worst fall at the bar 38.5%
(typical path 35.9%) against SPY's 18.7%; the book ends ahead of SPY in 61.1% of paths**; SPY at the bar 6.2%/yr.
SKIP: the book review's options are solved nightly (04:10 UTC); tomorrow's run carries the numbers.
**Read for PR 180.2:** at the bar the book's worst fall is about twice the 20% budget the owner approved.

## PR 179.2 -- A big move in steps, the switch not budget-blocked, stop widths with the plan or monthly (D161)

**Owner, 2026-12-07:** "continue to 179.2". Completes PR 179 of the trade-quality plan.

**Realign in steps.** A core realign card moves at most 20% of the book per ticket (setting `realign_step_pct`; 0 = all
at once). `core_realign.cap_step` scales every leg by the same fraction -- same direction, part of the distance -- and
a full exit becomes a partial sale; the card's headline amount is the step and its impact line says "part of a X
move, capped at Y a ticket; the rest comes in a later ticket" (`meta.plan.step`). The card and its Accept both run
`_core_plan(step=True)`, so the screen and the trade agree; `plan_health` still measures the whole gap. The same
card rests 10 trading days after an Accept (PR 177), which is what spreads a switch over tickets.

**The switch is not budget-blocked.** For 30 days after a real plan version (the reshape window, PR 179.1), realign
and sleeve-funding cards (core_to_basket, rebalance_to_objective, set_objective_and_rebalance, fund_sleeve,
fund_plan, sleeve_fund) are exempt from the quarterly turnover budget -- they are the trades the change mandates.
Today the quarter is over budget and no version is newer than the baseline, so nothing changes yet.

**Stop widths change with the plan or monthly.** "One exit per holding" (protection_plan) and "Retune your
protection" (frontier_rules) cards that edit, pause or remove stops wait `stop_retune_days` (30) after a card last
changed a stop's width -- read from the rule history, events marked `by: card` (`trade_ticket.stop_changes`) --
unless a plan version came after it. A card that adds a missing stop is never held (protection first); a width you
set yourself does not count. Production 2026-12-07: 59 card-made width changes in 90 days, the last 2026-12-05, so the
"One exit per holding" card now on Today (SMH 27.5% -> 55.6%, a paused rule) will wait until about 2027-01-04.

**Tests.** `test_pr179_2_transition_and_stops.py` (8): a 1,000 move capped at 400 (every leg x0.4, the full exit
partial, totals scaled); a small move untouched and 0 = off; end to end, the realign card and its Accept move the
same capped 20% and the off-basket names are only part-sold; after a plan change the realign is not budget-held,
without one it is; a re-set-only card waits with its date, a card that adds a stop does not; a plan change, a month,
no history or 0 days each let it run; the last width change is read from the card's own events (a pause by you is
not one) and a later version lifts it. Changed on purpose: the settings count (43 -> 45); the source guard in
`test_the_core_card_acts.py` now reads `step=True` on both calls. The suite runs with the step and the stop cadence
off (`conftest`).
Gate: full suite on local Postgres 16 (Python 3.13), four shards: 3,227 passed, 1 failed -- the known
Python-3.13-only `test_the_two_cards_are_gone_from_the_source` (CI runs 3.12). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr179-2-transition-and-stops.ps1` (read-only). **Production `dcabd8c`: PASS 10/0/2**
(Mon 2026-12-07 evening, Israel): settings 20 / 30 on the sheet; 59 card-made stop-width changes in the history, last
2026-12-05, and `rec_protection_one_exit` (SMH 27.5% -> 55.6%) now waits until 2027-01-04 with reason stop_cadence;
nothing degraded, 1 plan version, ticket and budget, scorecard 192, SPY in shekels. SKIP x2: no realign card on
Today, and no plan change in 30 days for the transition rule to act on.

## PR 179.1 -- Every version of the plan, one change a month, and what a switch costs (D160)

**What a version is** (D160): a change to the plan's intent -- objective, core, sleeves and their sizes, cash target,
leveraged ceiling, commodities carve-out (`plan_versions.intent_of`, fingerprinted). Not a version: a sleeve's own
signal moving its target, stop widths (179.2), goal fields (target return, date) and card thresholds.

**Recorded from every path that changes it** (the inventory, 2026-12-07: only the target solver kept any history):
`PUT /plan` (when it names an intent field that differs), sleeve delete and swap, core set and clear, target apply and
undo, `/strategies/{id}/apply`, and the plan cards (frontier_core, frontier_resize, sleeve_move,
set_objective_and_rebalance, book_review, set_plan when it sets an intent field). A safety net, `observe`, runs on
every Today build and on each plan route before it writes: a change no path reported is recorded as `observed`, and
the first row of a book is the `baseline` (the plan as it was; it does not start the 30 days).
`decisions.plan_version` now carries the same fingerprint, so a decision belongs to the version it was made under.

**One change every 30 days** (setting `reshape_min_days`, 0 = off). The Plan routes answer 409 `RESHAPE_COOLDOWN`
inside it; the app explains why and asks, and "Change anyway" sends `override=true`. A plan card waits on Today
(reason `reshape`, with the date it is free); accepting it there is the override. Either way the version row says
`override`. Plan cards are exempt from the turnover budget -- their limit is this one.

**Before you accept a plan card** it shows the switching cost -- the trades from today's holdings to the new target:
tax after this year's losses + 0.05% spread, the turnover as a share of the book, and how much the current plan
would cost anyway -- and the current version's record: since when, the book against SPY in shekels, and the
decisions made under it with their +20-day result. The what-if is computed, not written: a core switch keeps the
core's share and changes its basket; a sleeve move scales or removes sleeves and the core takes up the difference
(an estimate: holds and the leveraged ceiling are not re-applied).
**Plan > Did it work? > Plan versions** lists every version with its record. `GET /api/v1/plan/versions`.

**Not in this PR:** a switch spread over two tickets past 20% turnover, transition legs exempt from the budget, and
stop widths only with a plan change or a monthly retune -- PR 179.2. Manual changes on the Plan tab are gated and
recorded but show no switching cost before the tap (the realign card that follows carries PR 178's cost line).

**Tests.** `test_pr179_1_plan_versions.py` (12): the fingerprint is the intent; a goal field is not a plan change;
the 30 days (the baseline does not count, `observed` does); the record between two dates; the switching cost (tax
inside this year's losses is 0); a core switch and a sleeve move as targets; a plan card waits and a routine card
does not; the budget never holds a plan card; a second change via the route is 409 and the override is recorded
(three rows: baseline, change, override); a change through the bare primitive is caught as `observed`; accepting a
waiting plan card records the override. The suite runs with the minimum off (`conftest`). Changed on purpose: the
settings count (42 -> 43). `sw.js` iw-v83.
Gate: full suite on local Postgres 16 (Python 3.13), four shards: 3,220 passed, 1 failed -- the known
Python-3.13-only `test_the_two_cards_are_gone_from_the_source` (CI runs 3.12). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr179-1-plan-versions.ps1` (GETs; the first read records the baseline).
**Production `c4fc711`: PASS 13/0/1** (Mon 2026-12-07 ~17:50 Israel): the baseline version was recorded at 15:41 UTC by
the first Today build after the deploy -- Grow, the three sleeves (div_2x_gold_trend 35, r2_quality_momentum_5 24,
btm_trend_soxl 10) matching /plan/sleeves -- so the first change is free and the 30 days start with it; the setting
reads 30; nothing degraded, ticket and budget, scorecard 192, SPY in shekels. SKIP: no plan card on Today right now.

## PR 179.0 -- Migration 0032: plan_versions, alone (D160)

**Owner, 2026-12-07:** "if 177B and 178 are live in prod -> you can continue to the next item." Also answered the two
questions PR 178's smoke raised: the SMH trailing stop was paused **by him, on purpose** ("I put it on hold and it's
ok" -- not a fault; it stays off), and the turnover budget **keeps counting the whole quarter** (routine cards wait
until 2027-01-01).

**Why a table.** PR 179 records every version of the plan. What exists today records almost none of it, measured on
production 2026-12-07: `plan_applications` holds the target solver's apply/undo only (21 rows, newest 2026-10-07),
and `target_apply.last_accepted` reads its newest row *whatever the action*, so a version row there would break the
target card's Undo. `decisions.plan_version` (PR 176.2) is a fingerprint of objective + sleeves, written only by an
Accept that traded -- no decision since has one, and it cannot see the core. The ~7 reshapes of Oct 23..Dec 1 went
through paths that write no history: `PUT /plan`, sleeve delete/swap, core set/clear, `/strategies/{id}/apply`, and
the frontier_core / frontier_resize / sleeve_move / set_objective_and_rebalance / set_plan cards.

**What ships.** `alembic/versions/0032_plan_versions.py` (guarded, add-only, like 0031) and the `PlanVersion` model:
subject, fingerprint, source, intent (JSON), book (JSON), override, note. Read and written by nothing yet (D17).

**Gate.** Full suite on local Postgres 16, four shards: 3,208 passed, 1 failed -- the known Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (CI runs 3.12). ruff clean. **Smoke** `scripts/smoke/smoke-pr179-0-migration-0032.ps1`
(read-only): schema 0032; NOT CHANGED: the plan, sleeves, Today (no degraded), the ticket block, the scorecard, the
SPY line in shekels. **Production `3958d56`: PASS 8/0/0** (Mon 2026-12-07 ~15:45 Israel): schema
0032_plan_versions; the plan (Grow), sleeves, Today (no degraded), ticket (open, budget over), scorecard (192), SPY in ILS.

## PR 178 -- What a trade costs, a quarterly turnover budget, and a card type's track record (D159)

**Owner, 2026-12-06:** "contniue"; for this PR, the benefit test is the **family track record** and every routine
card gets a **cost line** (both recommended). The turnover budget (4x the book a quarter) is the approved plan's.

**What it does** (`trade_ticket.gate`, run on Today after the heads-up split, as in PR 177):
- **Cost line.** Every routine card that trades an amount carries `cost = {tax_ils, tax_standalone_ils, spread_ils,
  total_ils, pct_of_trade, basis}`. Tax is the card's own estimate read against this year's net realised gain
  (`tax_account.year_net_gain` + `marginal_tax`: a gain that this year's losses absorb costs nothing); spread is 0.05%
  of the trade. Today shows "Costs about X: tax Y (Z before this year's losses), spread W, n% of the trade".
- **Track record.** A routine card whose family has >= 10 decisions scored at +20 trading days, and lost money after
  tax against not making them (`decision_journal` scores, PR 176.2), is held with that record as its reason. It is
  still listed under "Waiting" and still acceptable: the owner decides, with the record in front of him.
- **Turnover budget.** Routine (non-exit) decisions since the quarter began are summed; at 4x the book, routine cards
  wait for the next quarter (`until` = its first day). Protective exits never count and never wait.
  `/recommendations` serves `ticket.budget = {quarter_turnover_ils, budget_ils, over}`.
- **C45 closed.** A rebalance band is offered at the width the tuner would pick (`advanced_rules.band_width_for`, one
  function for both), so arming QQQ at +-3 is no longer followed by "tune it to +-5".
- Settings: `turnover_budget_x` (0 = off), `track_record_min_scored` (42 settings). `sw.js` iw-v82.

**Not in this PR, said plainly.** The plan's "drop a leg under 2x its cost" became the track record (owner's choice):
there is no per-card benefit forecast to compare against, because that forecast is the number the cards already
overstate. Plan-mandated legs are not exempted from the budget (no card says it is plan-mandated except the
plan-change cards, PR 179's subject).

**Tests.** `test_pr178_cost_and_budget.py` (11): tax after this year's losses (a gain inside them costs 0), the cost
total, a losing family held only past 10 scored, a winning one passing, the budget holding routine and never a
stop, the quarter boundary, the payload, and C45 (a band armed at `band_width_for` gets no tune card on five
target/vol pairs; the width widens for a volatile holding and narrows for a small target). The suite runs with the
budget off and the track record out of reach (`conftest._ticket_open_always`). Changed on purpose: the settings count
(40 -> 42); `test_pr177b` gate stubs take `nav`.
Gate: full suite on local Postgres 16 (Python 3.13) in four shards: 3,208 passed, 1 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too; CI runs 3.12). ruff 0.15.22 (the pinned one) clean.

**Smoke.** `scripts/smoke/smoke-pr178-cost-and-budget.ps1`. **Production `db15a35`: PASS 9/0/3** (Mon 2026-12-07 08:30
Israel; CI green): build and schema; `ticket.budget` serves -- routine turnover this quarter 641,723 ILS against a
75,997 ILS budget (4x the book), so **over: every routine card waits until 2027-01-01**; settings defaults 4 / 10 on
/plan; no tune card for an offered band; nothing degraded, scorecard 192 decisions, SPY in shekels. SKIP x3: the ticket
is open (closes Tue 00:00) but Today has no routine trading card, so there is no cost line or held card to read, and
no band is being offered. The budget counts the quarter's trades from before this PR existed (owner to decide).
**Found by the smoke run, not caused by this PR:** the SMH 27.5% trailing stop is switched off again -- "Paused by you"
at 2026-12-06 18:25 UTC through `/rules/{id}/toggle` (its 10th such pause since 11-11); caller not provable from here.

## PR 177b -- The open weekly ticket is accepted in one action

**Owner, 2026-12-06:** "continue to 177B" (the plan: net the week's cards into one set of trades, one Accept, a skip
per leg).

**What it does.** `POST /api/v1/trade-ticket/accept {skip: [...]}` (`trade_ticket.accept_ticket`): while the ticket is
open, runs Today's routine cards, highest priority first, each through the SAME Accept as a single card (ledger, tax
account, conservation check, decision). Today is rebuilt between cards, so each is sized on the book the previous ones
left, and a card an earlier trade on the ticket put to rest (it would now reverse it, D158) is skipped -- the single
Accept route still finds held cards, the ticket run passes `include_held=False`. At most 8 cards per run. Every
decision carries the ticket's id (`benchmark.ticket`). Closed ticket -> 409; a single card's Accept still works.
Today, while the ticket is open, shows "This week's trade ticket" above the cards: each routine trade with a tick box,
one "Accept the ticket" button, and the result line by line. `sw.js` iw-v81.

**What it is not -- said plainly.** Sequencing with a stop, not arithmetic netting: two cards that sell different
things to buy different things both run, and are not merged into one set of legs. Merging would need each handler to
run on a scratch copy of the book (they commit part-way, `_conservation_report`), a larger change. The rest rule is
what keeps them from undoing each other; the decision journal will show whether the remaining overlap costs anything
before that change is worth making (BACKLOG TQ).

**Tests.** `test_pr177b_one_ticket.py` (2): through the API on a seeded book, one Accept runs the ticket -- a band trim
of SOXL runs, a buy of SOXL after it is skipped ("an earlier trade on this ticket"), an unticked card is skipped,
one decision per accepted card, all with the ticket's id; a closed ticket is refused with 409.
Gate: full suite on local Postgres 16 (Python 3.13) in four shards: 3,196 passed, 2 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too) and `test_pr145_the_smokes_are_read_only` on this
PR's first smoke draft (fixed, 3 passed). ruff clean.

**Smoke.** `scripts/smoke/smoke-pr177b-one-ticket.ps1` (read-only: a GET to the POST route -- 405 means it exists,
404 that it does not; nothing is POSTed, since an open ticket would trade. `test_pr145_the_smokes_are_read_only` caught
the first draft, which POSTed without a key). **Production `34d3922`: PASS 7/0/0**
(Sunday 19:17 Israel: the route answers 405 to a GET; the ticket closed, nothing routine on Today; the single-card
Accept route unchanged; nothing degraded; scorecard 192 decisions).

## PR 177 -- Urgent trades now, routine ones on one weekly ticket (D158)

**Why (trade review 2026-12-06).** 924 legs, ~54x NAV in a quarter; 143 ticker-days with the same ticker bought and
sold (27% of volume); "Bring your core back" (`rec_f6f017`) accepted 24 times since 10-23 (the decision journal,
PR 176.3). Every generator was right about its own target and nothing stood between the cards and the button -- the
C30-C47 family, fixed one pair at a time.

**What it does.** `trade_ticket.gate` runs on Today after the heads-up split:
- **Urgent** (protective exits, the drawdown guard, `sell_position`, `rule_vs_sleeve`): shown at once, never held.
- **Routine** (every other card that changes a holding): held until the weekly ticket -- Sunday 20:00 Israel time,
  open 28 hours -- so the week's trades are decided together.
- **Rest**: in the window too, a routine card waits if the same card was accepted, or it would trade a ticker the
  other way from a routine decision, in the last 10 trading days (read from the decision journal; protective exits
  never cause a rest).
- Cards that change no holding (rules, plan settings, standing orders) pass untouched.
- A held card is not hidden: `/recommendations` serves `ticket = {window, held}`, each with `ticket_hold = {reason,
  why, until}`; Today shows them under "Waiting for the trade ticket", and Accept still works on them.
- Settings: `ticket_weekday`, `ticket_hour`, `ticket_open_hours` (168 = no ticket), `cooldown_trading_days`. The
  card minimum moves to the approved 300 ILS / 1.5% of the book (`headsup`; was 100 / 0.5%). `sw.js` iw-v80.
- Held cards are not in `recommendations`, so they are not pushed until the ticket opens.

**Not in this PR (BACKLOG TQ, 177b).** Netting the open ticket's cards into ONE set of trades with one Accept. Today
they are held and grouped, then accepted one by one; the rest rule stops them undoing each other.

**Tests.** `test_pr177_trade_ticket.py` (16): tiers, a card's declared sides, the window in Israel time (Sunday 19:00
closed, 20:30 open, Monday 23:59 open, Tuesday closed, 168 h = always), urgent never held, the same card resting
after an accept (rec_f6f017's case), a routine sell of a ticker just bought held while a same-way buy passes, a stop
never held by the rest, and through Today + Accept: a held card listed under `ticket.held` and still acceptable. The
suite runs with the ticket always open and no rest (`conftest._ticket_open_always`), so a generator's test does not
pass or fail by the day of the week.
Changed on purpose: five tests pinned the old card minimum (100 ILS / 0.5%) or the settings count (36 -> 40);
`test_a_take_profit_sale_keeps_the_sleeve` caught the first conftest fixture (it used `monkeypatch`, which that test
`undo()`es part-way, re-closing the gate) -- now set directly at session scope.
Gate: full suite on local Postgres 16 (Python 3.13) in four shards: 3,195 passed, 1 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too). ruff clean.

**Owner action, same day (not code).** At the owner's request the SMH trailing stop was set from 55.6% (4x its
13.9% monthly volatility, "One exit per holding") to 27.5% (2x) and switched back on (sells at ~340 USD from a ~469
high). Done through the API with the agent key; the rule history shows "Paused by you" at 16:34 and "Resumed by you"
at 16:34:42 UTC -- both were this session: the edit itself re-arms a rule (`update_rule`), so the first toggle paused
it and a second one resumed it.

**Smoke.** `scripts/smoke/smoke-pr177-trade-ticket.ps1`. **Production `ef1505d`: PASS 9/0/1** (Sunday 18:40 Israel): the
ticket block serves (closed; next opens 2026-12-06 20:00); nothing held (SKIP -- Today had no trading card); closed
means no routine card shown; the settings and the 300 ILS / 1.5% minimum read on /plan; nothing degraded; the
scorecard (192 decisions) and the SPY line in shekels unchanged.

## PR 176.3 -- The ledger rebuild makes one decision per accept, not per card id

**Found by PR 176.2's own production read (2026-12-06, `878ed52`).** The scorecard showed realign as 6 decisions for
290,914 ILS traded. `/decisions` showed why: `rec_f6f017` (the core realign) was ONE decision of 99 legs and 120,617
ILS, dated 10-23 -- but the same card was accepted on 10-23 and again on 10-31 (the review's five BND trades in three
hours). A card's id is stable across days, and `group_ledger` keyed a rebuilt decision by source + card alone.
Ruled out: the live writer (it records per Accept, one row per call); the ledger (legs are per accept, seconds apart).
Silent because every total still summed correctly -- only the count and the scoring unit were wrong.

**Fix.** `group_ledger` keys by source + card + minute (one accept writes its legs within a minute). The rebuild is
versioned (`BACKFILL_VERSION = 2` in `benchmark.backfilled`): rows of an older rebuild are deleted and rebuilt once,
and the ledger fills in only before the first live decision, so an accept since PR 176.2 is never counted twice.

**Tests.** Two new in `test_pr176_2_decision_journal.py` (both fail on HEAD): the same card on two days is two
decisions; a v1 rebuild is replaced (one merged row -> two) and a live decision is kept and not rebuilt.
Gate: full suite on local Postgres 16 (Python 3.13) in four shards: 3,179 passed, 1 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too). ruff clean.

**Smoke.** `scripts/smoke/smoke-pr176-3-one-accept-one-decision.ps1`. **Production `782bddc`: PASS 6/0/0**: rec_f6f017 is
24 decisions (it was accepted 24 times since 10-23, 1-9 legs each), turnover unchanged at 665,598 ILS; 192 decisions
(realign 65, band 54, sleeve 33, cash 20, exit 13, idea 6, plan 1); oldest 2026-10-23; Today not degraded.
Scores arrive with the first `decision_scores` run (22:40 UTC).

## PR 176.2 -- The decision journal and "Did it work?" (D157)

**Why (trade review 2026-12-06).** Rebuilding 879 ledger legs by hand found that the protective exits earned about
+22.9k ILS against holding while sleeve re-buys lost 24.5k. The app recorded legs, never decisions, so it could not
tell which kind of card earns its keep -- and every plan change was judged on simulations alone.

**What it does.**
- `decision_journal.record`: every Accept that traded writes one `decisions` row (0031) at the boundary, beside the
  ledger write and the conservation check (both boundaries in `apply_recommendation`, the held-cash one too): card,
  kind, family, title, reason, a plan fingerprint (objective + sleeves), and its legs (`legs_of` reads every handler
  shape: dict legs, ticker strings with the gross beside them, a single bought ticker). Never raises.
- `score_one` / nightly `decision_scores` job (22:40 UTC): each decision at +5/+20/+60 trading days against not making
  it, in shekels (close x USD/ILS for a dollar fund), after its tax, with SPY in shekels over the same days.
- Backfill from the ledger from 2026-10-23 (`group_ledger`: one decision per card note, else per source and minute; a
  rule card's family from its rule type), run once on the first scorecard read and by the job.
- `GET /api/v1/decisions/scorecard?days=90` (per family: decisions, traded, tax, value added at each horizon and how
  many are scored; the best and worst five) and `GET /api/v1/decisions`. Plan > **Did it work?** shows the table.
  `sw.js` iw-v79.

**Tests.** `test_pr176_2_decision_journal.py` (23): families, the three leg shapes, scoring (a sell before a fall
scores +, a buy -, a swap the difference; SPY flat in dollars reads +5% in shekels), the per-family view, the ledger
rebuild, an Accept writing one decision visible through both endpoints, and the nightly job actually run (backfill +
scores). `test_every_job_says_when_it_fails` covers the new job.
Gate: full suite on local Postgres 16 (Python 3.13) in four shards: 3,176 passed, 2 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too) and `test_plan_tab_layout::test_three_sub_tabs`, which
pinned three Plan sub-tabs: changed on purpose to `test_four_sub_tabs` (5 passed). ruff clean.

**Smoke.** `scripts/smoke/smoke-pr176-2-decision-journal.ps1`. **Production `878ed52`: PASS 6/0/1** after a smoke fix (its first
run FAILed "a decision before 2026-10-23": PowerShell parsed `decided_at` into a [datetime] and compared it as
"10/23/2026" -- the oldest decision WAS 2026-10-23; the script now compares yyyy-MM-dd). 89 decisions rebuilt, 7
families; scores SKIP until the first 22:40 UTC run. The same read exposed the merged rebuild fixed in PR 176.3.

## PR 176.1 -- A loss offsets gains in the same tax year (D156, BACKLOG T1)

**Owner, 2026-12-06:** "Yes, the model should offset gains and losses" (asked after the PR 175 review found it did not).

**What was there (code, confirmed with a reproducing test).** `_sale_value_ils` charged `max(0, gain) x cgt_rate`
per sale: a loss owed nothing but offset nothing, and the ledger kept only the tax, so a loss left no number behind.
The test `test_a_losing_trim_refunds_the_tax_a_winning_trim_paid` reproduces it on HEAD: a 200 gain then a 200 loss
paid 50 of tax and got none of it back.

**Change.** Every Sell leg carries its signed realised gain (`transactions.gain_ils`, 0031): `_sale_gain_ils`, and the
gain is threaded through all twelve sell paths (trim, sell_position, sell_losers, the rebalance plan, buy_funded,
core_to_basket, fee_swap, sleeve funding, the frontier resize, and the plan legs of funding and the frontier). After
any accept that sells, `ledger_service.record_legs` calls `tax_account.settle`: net gain G of the calendar year, owed =
cgt x max(0, G), and the difference from what the year was charged (sell taxes + earlier settlements) is refunded to
cash (or charged, never below zero) as one `tax_offset` CASH Adjust leg of value 0 -- so `net_flows_ils` never reads a
refund as a deposit. The accept's reply carries `tax_offset`, and the NAV conservation check counts the settlement as
tax. `/portfolio/ledger` returns `gain_ils`. Legs from before this PR read their gain back from their tax (exact for a
gain, zero for a loss): 2026's earlier losses cannot be recovered. Card estimates still quote the per-sale tax (a
known overstatement when the year holds losses; the cost-aware legs of PR 178 will read the year's account).

**Tests.** `test_pr176_1_losses_offset_gains.py` (6: the arithmetic, and through Accept a winning then a losing trim:
cash, the two signed gains, one zero-value settlement of -50, no NAV breach); `test_every_sale_keeps_its_gain.py`
(an AST guard: every sell-leg dict literal in `app/services` carries `gain_ils`; it found three plan-leg builders).
Gate: full suite on local Postgres 16 (Python 3.13) in four shards: 3,152 passed, 1 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too). ruff clean.

**Smoke.** `scripts/smoke/smoke-pr176-1-losses-offset-gains.ps1`. **Production `50e4928`: PASS 5/0/2** -- legs carry
`gain_ils`; the two SKIPs are by design (no Sell and so no settlement since the deploy yet); Today not degraded; SPY in shekels.

## PR 176.0 -- Migration 0031 alone: `transactions.gain_ils` and `decisions`

The storage for the next two PRs, shipped alone (D17). `transactions.gain_ils` (nullable NUMERIC): a Sell leg's signed
realised gain, so a losing sale can offset gains in the same tax year (BACKLOG T1; owner 2026-12-06: "the model
should offset gains and losses" -> PR 176.1). `decisions`: one row per accepted card -- family, plan version, legs,
the benchmark at that moment, and later its +5/+20/+60 trading-day scores (PR 176.2, the decision journal). Add-only,
guarded, mirrored into `main.py`'s ADD COLUMN list. Nothing reads or writes either yet.

**Verified.** On Postgres 16: `alembic upgrade head` from nothing; then, on a database at 0030 without the column or
the table (production's shape), `upgrade head` adds both, `downgrade 0030` removes both, and `upgrade head` again
re-adds them. Migration tests (startup DDL, chain from nothing, deploy runs migrations): 19 passed.
Gate: full suite on local Postgres 16 (Python 3.13) in four shards: 3,144 passed, 1 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too). ruff clean on `app`, `tests` and `alembic`.

**Smoke.** `scripts/smoke/smoke-pr176-0-migration-0031.ps1`: schema 0031; NOT CHANGED: the ledger reads with its old
shape, Today builds with nothing degraded, PR 175's SPY line is still in shekels. **Production `3b4bd2d`: PASS 6/0/0**
(schema 0031 serving; 20 ledger legs read, old shape; Today 0 cards, degraded none; SPY line basis ILS).

## PR 175 -- The account chart's SPY line is SPY in shekels (D154)

**Owner, 2026-12-06:** "review all my trades ... in the last 3 months" -> the trade review and the trade-quality plan
(`docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md`, D155), approved with its defaults. PR 175 is its first item.

**Root cause -- PROVEN (production `/portfolio/nav-history?range=1Q`, Yahoo closes, code).** Over 2026-09-04 -> 12-04
the account line read -13.15% and the SPY line -5.47%. SPY's dollar closes went 768.28 -> 728.08 (-5.2%; the chart
chains them over the measured steps), while USD/ILS went 3.009 -> 3.257 (+8.3%): SPY in shekels made **+2.6%**. The
account line is the ILS NAV (`/portfolio` nav_ils 18,999 vs nav_native 5,887), and `nav_history` built the
benchmark from `guarded_history(SPY)` with no conversion. The chart showed a 7.7-point gap; the real one was 15.7.
Ruled out: the account line being in dollars (`nav_ils` is ILS-normalized); the window (both lines share dates and
breaks, `test_the_benchmark_line_answers_the_same_question`); the SPY feed (Yahoo's closes match the line to 0.3 pt).
Silent because each line was true on its own; `performance_service` even carries a comment that a dollar benchmark
"would turn the excess into a currency bet" once FX history exists, and the nav chart never converted. Blast radius:
the Today chart's SPY line and every comparison read off it since the line was added (2026-09-14); no card reads it.

**Fix.** `nav_history.ils_index`: SPY's close x the USD/ILS close (`ILS=X`) on that day or the nearest earlier one
within 3 days; a close with no rate in reach is dropped, not guessed. The benchmark carries `basis: "ILS"`; with no FX
history it is withheld (logged), never drawn in dollars. Both lines carry `max_drawdown_pct` (worst fall from a high,
over the measured steps). The chart labels the line "SPY in ₪" and the caption adds SPY's return and both worst
falls. `sw.js` iw-v78.

**Not in this PR (BACKLOG T1).** The tax review found the model book charges CGT per winning sell with no offset from
losing sells in the year (`_sale_value_ils`). INFERRED from code only (the ledger carries no basis per leg, so the
size is not measured); stopped for an owner decision, per the investigation rule.

**Tests.** `test_the_benchmark_is_in_shekels.py` (9; all 9 fail on HEAD): the rate on the day, the nearest earlier
rate, no rate -> dropped, the live quarter (-5.2% in dollars, +2.6% in shekels), the worst fall, and through the API:
a flat dollar SPY reads +10% when the dollar rises 10%, and no FX history withholds the line.
Gate: full suite on local Postgres 16 (Python 3.13) in four shards: 3,141 passed, 2 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too) and `test_the_snapshot_job_does_not_borrow_the_app_engine`,
which reads source by line number and ran while `nav_history.py` was being edited (passes on rerun with the nav-history
files, 53 passed). ruff clean on `app` and `tests`.

**Smoke.** `scripts/smoke/smoke-pr175-benchmark-in-shekels.ps1`. Against `e777bc3` (before the fix) it FAILs the two
claims (basis empty; the line still -5.47%) and PASSes the rest, so the fields it reads exist. **Production `5f3939f`: PASS 6/0/0** (2026-12-06 14:39 UTC):
basis ILS, 69 points on 69 dates; account -13.15%, SPY in ₪ +2.34%, gap 15.49 pts (the dollar line read -5.47%);
worst fall: account -23.46%, SPY -6.17%; the account line unchanged; `sw.js` iw-v78 served. CI on `5f3939f`: lint + test-postgres green.

## PR 174 -- An unbought sleeve is bought with its own stocks (D153)

**Owner, 2026-12-03 11:40:** "why this is the recommendation I'm getting? what about funding the sleeves?" (cards:
Buy Equities ~2,300 e.g. VTI; JEPI, SCHD and SMH above their bands). Then "yes! do it now".

**Root cause -- PROVEN (ledger, `/recommendations`, `/plan/sleeves`, `/mix` and a fund dry run read live 09:40 UTC).**
Quality Momentum 5's signal delivered five picks (COP, CVX, KO, MU, XOM; 24% of the book) and the book held none.
06:27 UTC a BIL trim (its old parking) moved 4,136 to cash. The book target counts the sleeve's 24% as Equities, so:
- *The class rebalance filled the sleeve's gap with core funds.* Equities read 43% vs 55% (`/mix` drift -12.1).
  The "rebalance the whole book" Accept at 08:14 UTC sold BIL 1,525 and HYG 419 and bought JEPI 767, SCHD 575 and
  SMH 601; sleeve funding bought the BIL back at 08:15. That put JEPI 17.0% (plan 12.1), SCHD 12.7% (9.1) and SMH
  13.3% (10) over plan -- three "sell" band cards -- while "Buy Equities ~2,300, e.g. VTI" still asked for more.
- *Funding sold by class only.* No class was over its target (the unbought sleeve made Equities read under), so
  `plan_funding`'s fallback ranked by tax: the dry run planned cash 2,611 + **all of HYG** 1,407 (under its plan
  weight) + JEPI 536. PR 164's per-name plan weights were passed by the band card only.
Ruled out: a stale target (`/mix` read live, 55.15% = 34 sleeves + 21.15 core); the signal (stored picks, pending
owner ack, `/strategies/signal`); the 06:27 trim as the cause of the core buys (the core buys came at 08:14, from the
class card). Silent because each card's arithmetic was true for its own target; nothing compared the class card
with the per-name plan. Blast radius: every day a sleeve's new picks sit unbought -- QM5 re-picks monthly.
Between the report and the fix the owner made the trims and the funding himself: the book is on plan (BIL 35.0,
QM5 5 x 4.8, SMH 10.0, JEPI 12.1, SCHD 9.1, HYG 7.4, cash 2.4).

**Fix.** `book_target.park_unfunded_sleeves`: for the class rebalance card and its Accept (`_rebalance_to`) only,
an unbought sleeve ticker's gap moves from its class to Cash, and the card says that share is left for Plan -> Fund
sleeves. `strategy_service._funding_name_plan`: sleeve funding passes the plan's weight for every name as
`name_targets` and as floors; a sleeve ticker above its own target may give up the excess. `plan_funding` counts a
name's excess over plan (net of shares other cards already claim) as budget and may sell up to it.

**Tests.** `test_pr174_an_unbought_sleeve_is_bought_by_its_own_stocks.py` (4; the live book; three fail on HEAD --
the card test is a guard only: in the test book the cash card outranks the class card on HEAD too, so the
reproduction is the rebalance plan on the target both card and Accept read). Changed on purpose: three
`test_c3_funding.py` books and one in `test_the_card_finishes_the_move_it_recommended.py` held a sleeve far above its
own target as "money no other sleeve may touch"; that excess now funds, so the books get a 10x gain (tax keeps them
short) and two turn the 2x/3x ceiling off (it lowers SOXL's plan weight, making it sellable). Gate: full suite on
local Postgres 16 in four shards: 3,135 passed, 1 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too; CI runs 3.12). Ruff 0.15.22 clean.
**Smoke.** `scripts/smoke/smoke-pr174-unbought-sleeve-funding.ps1` (read-only + one dry run), production `df1a8e2` (same code as `fd66194` + STATUS),
2026-12-03 ~14:40 UTC, run from the owner's machine through the device link: **PASS 5 / FAIL 0 / SKIP 1**. The SKIP
is check 2 -- every sleeve is bought now (the owner funded QM5 before the fix shipped), so there is no unbought share
to leave aside; Today had 0 action cards (`/recommendations` HTTP 200, checked separately). Funding dry run: nothing
to do, no sale. `/mix` still reports the plan's target (Equities 55.1% = sleeves + core).

---

## PR 173 -- The book optimiser ranks by goal chance again (D152)

**Owner, 2026-12-02 07:30:** a new "Your book vs the S&P 500" card proposed going back to a leveraged-Nasdaq book the
morning after he set 2x Gold 35 / Quality Momentum 5 24 / Semis 10. "Should I? Investigate why it happened." Then, on
the proposed fix: "ok, fix it".

**Root cause -- PROVEN (stored run 2026-12-02 05:11 read live; `/plan/optimizer/compare` re-measured in four windows).**
1. *The ranking.* D130 (C29) ranks every change by the amount at the 65% bar, because in October every book read
   0.1-1.2% goal chance. Step 1 of the 05:11 run removed the Semis sleeve: goal chance 2.9% -> **0.0%**, +1,014 at the
   bar (+3.7%, over the 2% bar), so it was kept; step 2 added TQQQ 20%. The goal chance never entered the choice.
2. *The arrows (C43).* The card drew every option from the final solve's baseline (28,452) while each option was
   measured against its own (27,502): the "set" option read +1,849.
3. *Stale rules.* The 05:11 run measured the book with the SMH trailing stop armed (goal chance 3.0%, 11.3% without
   rules). The owner paused that stop at 05:46 ("Paused by you", rule events); the same book then measured 10.5%
   (compare, 08:40), and Today kept showing the 05:11 numbers. The card checked only that the sleeves were unchanged.
4. *Thresholds.* The nightly pass never called `thresholds.use(plan)`; it ran on the defaults, not the owner's settings.
Ruled out: window noise as the cause of the flip -- the same pair (held vs proposed) scored in four windows moved
only 0.3 points of goal chance and ~160 at the bar (2.2-2.7%), so the proposal is consistently ~6.3 points worse;
the 2% amount bar -- above the paired noise once both books come from one solve (kept). Silent because every number on
the card was a true measurement of something; nothing compared the step's goal chance before accepting it.
Blast radius: every optimiser run since D130 (2026-10-24) once the sleeves made goal chances differ; the review card
on Today for this user.

**Fix.** `book_optimizer._judge`: a change counts when it raises the goal chance by `optimizer_min_step_pts`
(default 1.0, was 0.5 -- under the 0.3-0.8 point paired noise) and ranks by those points; with the chance flat (under
the step up, under 1 point down) the amount at the bar breaks the tie at 2%; a change costing 1 point or more is
never a step or an option. The resize check compares baselines from the same solve. Each option carries its own
`before`; the card's detail starts with "goal chance X% -> Y%". The stored result carries `rules_fp` (the armed
rules); a card measured on other rules is not shown. `refresh_all` applies each owner's thresholds. Not done (the
owner's optional item): remembering recent owner choices -- with goal chance first, the flip-flop no longer happens.

**Tests.** `test_pr173_the_optimizer_ranks_by_goal_chance.py` (7; the live step, the ranking tiers, a search shaped
like the live book, own-baseline arrows, the rules fingerprint, the nightly thresholds). C29 test fixtures now carry
`_judge`'s verdict; the default-step test reads 1.0. Gate: full suite on local Postgres 16 in four shards: 3,131
passed, 1 failed -- the Python-3.13-only `test_the_two_cards_are_gone_from_the_source` (fails on HEAD too; CI runs
3.12). Ruff 0.15.22 clean.
**Smoke.** `scripts/smoke/smoke-pr173-optimizer-ranks-by-goal-chance.ps1` (read-only), production `f934ab5`, 2026-12-02, after one
on-demand optimiser run on the new code (07:08 UTC): **PASS 9 / FAIL 0 / SKIP 0**. The first pass read FAIL 1 -- a
smoke bug, not the app: the no-option card has no ranked list and `@($null).Count` is 1 in PowerShell; fixed in the
follow-up. The run: no step and no option (the held book is the best measured, goal chance 9.2%, 8 changes measured);
the card says none raises the goal chance enough and gives the all-core number. `optimizer_min_step_pts` read 1.0
(the owner has no stored override). Follow-up also fixes "1 points" in the card text.

---

## PR 172 -- "On plan" follows the owner's own concentration and exit rules

**Owner, 2026-12-01 11:42:** "why the 'on plan' is only 69 and not higher?" -- right after the book was brought to plan
(2x Gold 35 / Quality Momentum 5 24 / Semis 10 / core 31).

**Root causes -- PROVEN (live `/health-check`, then reproduced).** Two of the five parts scored the book down for
following decisions the owner made:
- *Concentration 0*, "BIL 57.0% vs your 35% limit". The plan asks for BIL at 59% (two sleeves parked in T-bills).
  D150 ("plan wins", PR 167) lets a planned name be held up to its planned weight; the trim card and funding apply it
  via `planned_weight`, `plan_health` compared the top holding with the bare `concentration_cap`.
- *Rules 20*, "1 of 5 holdings have a stop". D132 gives an exit only to a sleeve or 2x/3x holding; D141 gives none to
  a T-bill fund. `plan_health` divided by every held ticker. The one holding due a stop (SMH) had its 27.4% trailing
  stop.
Ruled out: a stale score (the detail strings were computed live); the mix and sleeve parts (100); the protection
manager's roles (`role_of` already encodes D132/D141 -- the score simply did not ask it). Silent because both details
were literally true sentences about the wrong rule. Blast radius: every book with a planned name above the plan-wide
cap, or with core funds or T-bills -- i.e. every book on the current plan design; the score fed the headline "At risk".

**Fix.** `plan_health`: concentration judges each name against max(plan-wide cap, its planned weight)
(`recommendations.plan_ticker_targets`), and says which limit it used; rules counts only holdings whose
`protection_manager.role_of` is "sleeve". A sleeve holding without its stop still scores 0 for that holding (test).

**Tests.** `test_pr172_the_health_score_follows_the_owners_rules.py` (3; all fail on HEAD with the live strings).
Gate: full suite on local Postgres 16 in four shards: 3,124 passed, 1 failed -- the Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` (fails on HEAD too; CI runs 3.12). Ruff clean.
**Smoke.** `scripts/smoke/smoke-pr172-health-follows-owner-rules.ps1` (read-only), production `6ec17d8`, 2026-12-01: **PASS 8 / FAIL 0 / SKIP 0** --
concentration 100 "BIL 57.0% vs its planned weight 59%"; rules 100 "1 of 1 holding that take a stop have one";
on_plan 100 (was 69).

---

## PR 171 -- two sleeves parked in one ticker are funded to their summed target

**Seen live (2026-12-01, adding Quality Momentum 5 at 20% for the owner).** 2x Gold Trend (35%) and Quality Momentum 5
(20%) both park in BIL while their signals are off. The book held BIL 6,706 against 55% wanted. Today: "BIL has drifted
to 35% of a 55% sleeve -- add about 3,890 of BIL" (`apply.kind: fund_plan`, est_amount 3,889.51). Its action's dry run
(`POST /plan/sleeves/fund?dry_run=true`): **"Nothing to fund"** -- gold "37 under its target", Quality Momentum 5
"already held at roughly its target". "Fund this sleeve" (`load-basket`, mode fund) answered "Your book already holds
the sleeve at roughly its BIL 20% target -- nothing to buy." A card claiming a change its action does not produce.

**Root cause -- PROVEN (live dry runs, then reproduced).** `fund_plan` and `_fund_sleeve` size each sleeve with
`_legs_for(targets, nav, held)`, and `held` is the WHOLE position per ticker: each sleeve sharing BIL was credited all
6,706. D95 (PR 131) split a shared position pro-rata to target weight -- but only in `sleeve_occupancy` (the Plan tab
and the drift card); funding never took it. Ruled out: the leveraged ceiling (`clipped_by_ceiling_ils` 0); stop or
buy-back holds (none on BIL); the minimum trade (the gap is 3,890). Silent because both halves were "right": the card's
summed gap and each sleeve's own (wrong) view. Blast radius: any two sleeves on one ticker -- two Nasdaq sleeves on QQQ
or TQQQ before D97, every parked pair on BIL -- funded short, or not at all, with the card still offering it.

**Fix.** `strategy_service._sleeve_held`: a sleeve counts only its D95 share of a ticker another sleeve targets
(the whole position when it alone targets it), used by both funding paths and by the "as close as a lot allows" gap.

**Tests.** `test_pr171_two_sleeves_one_ticker_are_funded.py` (3; all fail on HEAD: whole-plan buys 0 of 3,806); the
312 funding and sleeve tests pass. Gate: full suite on local Postgres 16 in four shards: 3,121 passed, 1 failed -- the
Python-3.13-only `test_the_two_cards_are_gone_from_the_source` (fails on HEAD too; CI runs 3.12). Ruff clean.
**Smoke.** `scripts/smoke/smoke-pr171-shared-ticker-funding.ps1` (one dry-run POST, records nothing). Pre-deploy on
`679e88b`: section 1 FAIL ("claims 3,890 but its action buys 0") -- it sees the defect. After deploy (`80d6218`): reported PASS 5/0/0 -- **a false pass**: the script summed every sleeve's
amount including gold's SKIPPED 2,475. Fixed in the script (only `status: funded` counts). The truth on 80d6218: the
card claimed 3,890 and its action bought 1,414 (Quality Momentum 5's share) -- the double count is fixed, the card
claim is not: funding's class budget (stocks were 2,738 over; bonds+T-bills under, so HYG may not be sold for BIL)
could not pay gold's 2,475 and skips a sleeve whole. Opened as C46. The owner's book was then brought to plan through
his own band rules: trim SCHD 9.72085 and HYG 4.52607 to cash, then 'Put cash back to work' -> BIL 2,281. Goal
re-solved: **8.2%** (2x Gold 35 + Lev. Nasdaq 35 + Quality Momentum 5 20 + core 10).

---

## PR 170 -- a sleeve added after the goal solve marks the goal chance stale

**Owner, 2026-12-01 00:46:** "why does it still look like I have less than 1%?" -- the Plan tab read **0.1%** a day
after Trend-Filtered Leveraged Nasdaq 35% was added and funded beside 2x Gold 35%.

**Root cause -- PROVEN (live, then reproduced).** `/plan/frontier` was the scheduled solve of 2026-11-30 04:10 UTC
(`sleeves: [div_2x_gold_trend 35]`, core 64%); `/plan` quoted it with `goal_chance.current: true`, 18.6 h old.
`goal_stale_reason` loops over the VERDICT's sleeves comparing each with its live size: resized and removed sleeves are
caught, an ADDED one is never visited. `test_pr170_...` fails on `8988bd7` with exactly that. Ruled out: the rules
fingerprint (the QQQ band and cap added that day are not in `FP_RULE_TYPES` -- correctly: caps and bands are not in the
goal simulation); age (18.6 h is under `MAX_AGE_H`); a failed nightly solve (it ran, before the change). Silent because
the number was real and labelled current -- only of a book that no longer existed. Blast radius: every goal chance quoted
on Plan, Today and the digest between adding a sleeve and the next solve. Nothing re-solves on a sleeve change (only on
Save dials and nightly); the stale label is what tells the owner, and the screens ask for a re-solve when it shows.

**Fix.** A live sleeve in neither the solve's `sleeves` nor its `excluded` (a sleeve the solve could not model) makes
the verdict `SLEEVES_CHANGED`; the text is now "your sleeves changed since" (was "your sleeve sizes"). Production was
re-solved by hand first (`POST /plan/frontier/refresh`, 2026-12-01 ~00:50 local): **3.0%** for the book as held -- the
calm Gold + Nasdaq book the owner chose (measured 4.3% / 1.1% halving on 2026-11-30 with the core kept; the 7.3-9.5%
he remembered was the QQQ-for-core version the same-bet rule blocks).

**Tests.** `test_pr170_a_new_sleeve_makes_the_goal_chance_stale.py` (3; 1 fails on HEAD); `test_pr131_...` text
assertion updated. Gate: full suite on local Postgres 16 in four shards: 3,118 passed, 1 failed -- the
Python-3.13-only `test_the_two_cards_are_gone_from_the_source` (fails on HEAD too; CI runs 3.12). Ruff clean.
**Smoke.** `scripts/smoke/smoke-pr170-new-sleeve-goal-chance-stale.ps1` (read-only), production `e7b7fce`, 2026-12-01 ~01:15 Asia/Jerusalem: **PASS 5 / FAIL 0 / SKIP 0** -- the
re-solve covers both live sleeves (2x Gold, Lev. Nasdaq), so current=true is now true; quoted 3.0%; Today builds.

---

## PR 169 -- the rules check no longer deletes the cap of a sleeve not yet funded

**Seen live (2026-11-30, while setting up the owner's new book).** `POST /strategies/btm_trend_tqqq/apply?sleeve_pct=35`
answered `sleeve_caps: QQQ 35.0 armed` (the sleeve is parked in QQQ; none held). About 15 minutes later the sleeve was
funded (`load-basket`, sell JEPI/SCHD, buy QQQ 6,736.60). `/rules` then listed no QQQ `max_weight` at all -- not
inactive, absent -- and re-applying answered `previous_level: None, action: armed`.

**Root cause -- PROVEN (reproduced).** `purge_orphan_rules`, run by the 30-minute evaluator, DELETES every exit rule on a
ticker the book does not hold, and `max_weight` counts as one. A sleeve arms its cap at Apply, before "Fund this sleeve"
buys the ticker, so any evaluator run in that window deletes it. `tests/test_pr169_an_unfunded_sleeve_keeps_its_cap.py`
fails on `3003725` with exactly that delete. Ruled out, each by reading every other `TradingRule` delete: `delete_rule`
(the owner's Delete button -- not used), `advanced_rules` cap->band conversion (only on accepting that card, not
offered), `buyback_hold._save` (buy-back rules only). The read path hid it the same way (`list_rules` drops orphan
exits), so the Rules screen never showed the cap either. **Silent** because a cap has no card while it exists, so
nothing announces its absence. **Blast radius:** every sleeve applied before it is funded, and every signal move to a
ticker not yet bought (QQQ -> TQQQ), lost its ceiling until the next Apply; hand-set caps and stops were not affected.

**Fix.** `_is_orphan_exit(rule, held, sleeve_wanted)`: a sleeve-owned `max_weight` on a ticker a sleeve targets now
(`sleeve_service.all_sleeve_targets`, live signal applied) is not an orphan, in the purge and in the list. A
sleeve-owned cap on a ticker no sleeve wants and nothing holds is still deleted, as is any real orphan (tests).
Production was repaired by hand first: re-applying the sleeve at 35% re-armed QQQ 35.0 (2026-11-30 ~12:05).

**Tests.** `test_pr169_an_unfunded_sleeve_keeps_its_cap.py` (3; 1 fails on HEAD). Gate: full suite on local Postgres 16 in four shards: 3,115 passed, 1 failed -- the same Python-3.13-only
`test_the_two_cards_are_gone_from_the_source` as PR 168 (fails on HEAD too; CI runs 3.12). Ruff clean.
**Smoke.** `scripts/smoke/smoke-pr169-unfunded-sleeve-keeps-its-cap.ps1` (read-only), production `0a88a29`, 2026-11-30 12:23 Asia/Jerusalem: **PASS 5 / FAIL 0 / SKIP 0** -- BIL
and QQQ each carry one sleeve-owned 35.0% cap; Today builds, no degraded agent. The purge claim is held at the next
30-minute evaluator runs: the QQQ cap must still be listed.

**Opened.** C45: the "arm protective rules" card offers a QQQ rebalance band at a fixed +-3, and the moment it is armed
the band tuner offers +-5 ("QQQ drifts ~4.0 points in a normal month"). Two generators, two answers, two taps.

---

## PR 168 -- Quality Momentum 5 is a live sleeve; 2x Gold is a gold bet; a sleeve keeps the flavor (D151)

**Asks (owner, 2026-11-30).** "Make [Quality Momentum 5] choosable and live"; on the same-bet clash, "fix the measure"; on
missing prices, "rank the rest"; and "Investment flavor is not changing whatever I'm doing".

**Why Quality Momentum 5 now.** Measured on production with the optimiser's own solve (`POST /plan/optimizer/compare`,
read-only, 105 + 180 books): the book as held (2x Gold 35% + core) has a 0.1% goal chance; Trend-Filtered Leveraged
Nasdaq 35% + Quality Momentum 5 35% (+ a gold leg) measured 12-16% with a 28-33% chance of halving -- the best inside the
30% halving limit. It trails SPY alone (D133's reason to park it), and he chose it knowing that (D151).

**1. Same bet -- root cause, PROVEN.** `/plan/sleeves` listed Quality Momentum 5 as the same bet as the held 2x Gold
sleeve: "both are bets on US large-cap stocks (99.1%)", and 2x Trend Risk Parity at 66.7%. Reproduced with
`sleeve_diversity.profile`: 2x Gold's profile was `{"US large-cap stocks": 1.0}`. `market_of` reads any unlisted 1-5
letter ticker as a single US stock, and **UGL** (and **UBT**, 2x Treasuries) were not in `MARKET`. Ruled out: the shared
core (the profiles hold no core tickers -- my first explanation to the owner said the core, and was wrong); correlation
(stored QM5 vs 2x Gold 0.117, under the 0.80 limit). Silent because a fund falling through to "US stock" raises no error
and the clash reads as a plausible sentence. Blast radius: every pair with 2x Gold or 2x Trend Risk Parity on one side
and a stock-picking or UGL/UBT sleeve on the other; the optimiser never tried those adds (`candidates` skips look-alikes).
Fix: UGL -> Gold, UBT -> US Treasuries, SPXL/TNA/UDOW/IWM/DIA named; a class share (BRK-B) is a stock. Guard test: no
catalogue fund and no 2x/3x fund the app knows may read as a single stock.

**2. Quality Momentum 5 is selectable.** `explore_only` dropped (the mechanism stays, tested on another id); badges say
it picks 5 US stocks monthly and trails the S&P alone. It runs through the existing signal path, as GTAA-5 does:
`apply` puts the sleeve in BIL, the signal picks the five names, the sleeve follows the signal, and the owner trades.

**3. The live signal ranks the rest.** Before: one missing ticker of 113 abstained the whole signal, and `evaluate`
aligned every stock on one intersected calendar (no `late=`, unlike the backtest), so one gapped or stale name could cut
the window or make the feed read as stale. Now `strategy_signal_service.usable`: anchors (BIL, the SPY gate) must be
priced; a universe name with no close or an older one than the anchors' is skipped, up to 10% of the universe
(`int()`: a 5-ETF universe like GTAA-5 stays exactly as strict); the evaluation aligns with `late=` as the backtest
does. The skipped names are kept in `kv_settings` (`sigskip:`) and the flip card says "Ranked N of M names: no fresh
price for ...". New `POST /strategies/signal/refresh` (ANALYST) runs the 06:15 evaluation for this book now, so a sleeve
just added does not sit in BIL until the next morning. Places no order.

**4. Applying a sleeve kept writing Depth 3 -- PROVEN, fixed.** `as_legacy_strategy` hard-codes `preferred_depth: 3`
and `apply_strategy` wrote it on every apply. Reproduced in a test (set 1, apply a sleeve, read 3). Now only a whole-book
static family brings a flavor. **This was not the owner's report:** live, his saved Depth 1 was on the server (read back)
and the same save/reopen flow in the desktop browser showed the new value; no apply happened in between. Open as C44,
with one candidate not ruled out: Claude's own restore to Depth 3 during that session's earlier (approved) test.

**Tests.** `test_pr168_every_fund_has_a_market.py` (5; 4 fail on HEAD), `test_pr168_signal_ranks_the_rest.py` (6),
`test_pr168_applying_a_sleeve_keeps_the_flavor.py` (2; 1 fails on HEAD); `test_pr134d_more_hedges.py` and
`test_pr136a_book_optimizer.py` updated (Quality Momentum 5 is addable; Explore-only still refused, on a patched id).
Gate: full suite on local Postgres 16, four shards (the sandbox suspends long background runs): 3,112 passed, 1 failed --
`test_no_card_rewrites_the_target.py::test_the_two_cards_are_gone_from_the_source`, which fails identically on HEAD
`0b469bc` under the sandbox's Python 3.13 (3.13 strips docstring indentation, so `getsource().replace(__doc__, '')`
no longer matches; shown with a 4-line probe on 3.12 vs 3.13). CI runs 3.12. Ruff clean on app and tests.

**Smoke.** `scripts/smoke/smoke-pr168-quality-momentum-live.ps1` (read-only), production `f7d8c45`, 2026-11-30 10:5x
Asia/Jerusalem: **PASS 12 / FAIL 0 / SKIP 0**. Quality Momentum 5 `explore_only=false` with the new badges; it is a
different bet from the held 2x Gold; 2x Trend Risk Parity is now flagged as a GOLD bet (100%, it holds UGL as a leg) --
correct, where before it was a false US-stock clash; the refresh route answers GET with 405; Gold Trend (1x) is still the
same bet as 2x Gold; plan flavor reads 1; Today builds with no degraded agent. Pre-deploy run against `0b469bc` failed
sections 1 and 3 as expected, which validated the field names.

**Opened.** C43 (the goal solve's window moves with the sleeves in the call; the review card's arrows share one baseline
while each option had its own -- INFERRED), C44 (the flavor report, not reproduced).

---

## PR 167 -- C39: a name the plan asks for may be held up to its plan weight (D150)

**Report (owner, 2026-11-16).** Today: "Put 1,299 of cash back to work" into VTI / VXUS / XLE, tagged Core, while Plan >
My mix showed Trend-Filtered Leveraged Nasdaq 29.0% / 35.0%. "Why are you telling me to fix my core if the sleeves are
not full at targets? and obviously if I buy VTI and VXUS you will raise another card to trim them." Investigated before
any fix; he was right on both counts.

**Evidence (production `877d39f`, read-only).** `/plan/sleeves`: the Nasdaq sleeve is parked in QQQ (signal 11-06) and
the core basket holds 25% QQQ, so `/rules` shows the QQQ band at "35.0% vs plan 42.3% +-5" (35 sleeve + 7.3 core). Two
limits said 35: `thresholds.concentration_cap_pct` (his override) and the sleeve-armed `max_weight` on QQQ. Ledger:
18:27:47 the core realign (`rec_f6f017`) bought 1,317.18 of QQQ; 18:27:59 `rec_449403` = `_rid("trim", "QQQ")`, the
plan-cap card, sold 1,299.59 of it -- exactly the cash card's spendable. The cash card (`rec_d5eb9d`): QQQ had 7 ILS of
room, so VTI 678.15 ("11.7% vs 15.3% of the book"; plan 11.7%), VXUS 360.78 ("6.2% vs 8.2%"; plan 5.8%, already over),
and SMH 253.22 swapped by research for XLE. VTI after: 15.2%, band trims above 14.7% -- the VTI band had sold 838.54 at
17:31 the same day. Also on Today: "Consider CVX -- 463", a name outside the basket.

**Reproduced.** Tonight's book through the deployed functions (`tests/test_a_sleeve_cap_follows_the_plan.py` on
`origin/main`): cash card VTI 678.88 / VXUS 361.17 / SMH 253.49, "Trim QQQ" present as `rec_449403`, cap armed at 35.0,
"Consider CVX -- 464". By hand from `_redeploy_name_targets`: 678.15 / 360.78 / 253.22, the live legs to the agora.

**Root cause (four, one family: a part of the app that does not read the plan per name).**
1. *The limit.* `effective_name_cap` = min(plan-wide cap, own cap), and `_arm_sleeve_caps` levelled the sleeve's cap at
   the SLEEVE's size. PR 165 split a shared ticker's HOLDING between sleeve and core; neither limit was told.
2. *The cash card's targets.* `_redeploy_name_targets` gave a sleeve name the sleeve's target (QQQ 35%, so "full") and
   split the core's whole class remainder over the non-sleeve names by CURRENT value -- never the basket.
3. *Research.* `redeploy_research` could swap a core top-up for any screener name; C30's basket filter was applied to
   the empty-class pick only.
4. *The idea cards.* C30's filter in `_buy_idea_recs` read `core_strategy_id` off `book_target` -- but the caller passes
   `btgt["target"]`, the class mix, which has no such key. The filter has never run in production. C30's test passed a
   dict shaped like the whole book target.

**Ruled out.** (1) A stop or buy-back hold on the sleeve: `on_stop_hold: []`, `held_back: {}`. (2) Cash kept back for an
unfunded sleeve (PR 155): `sleeve_slot_kept_ils: 0`. (3) A wrong class target: Equities 57.2% vs 64.2% is right, and
`/mix` agrees with Today. (4) The sleeve's cap rule as the seller at 18:27: the id is the plan-cap card's.

**Why silent.** Every card was true on its own terms, and each measured one name against a different number (35 / 42.3
/ 15.3 / 11.7). The cash card dropped the capped QQQ leg without a line (7 ILS is under a trade). Its "Another card
sells Equities" note pointed at a tax card `headsup.split` had already dropped. C30's test and its caller disagreed
about a dict's shape, and nothing ran the caller.

**Decision (owner, 2026-11-16, D150).** "Plan wins": a name the plan asks for may be held up to its plan weight; the
35% cap keeps applying to everything else; a cap set by hand on a name is not touched.

**What.**
- `funding_service.NameCaps` (a dict of per-name caps carrying `plan`, ticker -> planned share) and
  `effective_name_cap`: the plan-wide cap is never below the planned weight; an own cap still binds. All 9 call sites
  already pass the caps; `rules_service.name_caps` builds it. No signature changed.
- `_arm_sleeve_caps` levels a cap at sleeve + core share and says so in the note. `relevel_sleeve_caps_to_plan` RAISES
  a stale sleeve-armed cap from the rules check (`evaluate_user`; never from a read; never touches `triggered`, never
  adopts or retires). `name_caps` reads a stale sleeve cap at the plan weight meanwhile. The `cap_below_sleeve` card
  compares with sleeve + core.
- Card 1 ("Trim X") measures each name against max(cap, its planned weight).
- `_redeploy_name_targets(core_targets=)`: with a core basket a name's target is sleeve share + basket share; a held
  name outside the plan gets none. Without a basket: unchanged. The leg's reason names both parts.
- `_core_basket_only`: the cash card's research may only swap to a basket name.
- A name a full trade short that a limit keeps out gets a line on the card.
- `_buy_idea_recs(core_id=, core_pct=)`, passed by the caller.
- `contradictions.drop_notes_about`: a take-them-together note about a card dropped from Today comes off.

**Blast radius.** Every reader of `effective_name_cap` (funding sizing, trim ranking, the cash card, research room) and
of `name_caps`. A book with no sleeve + core overlap and no planned name above the cap computes exactly what it did
(`NameCaps.plan` only ever raises). Not changed: class targets, the band rules, hand-set caps, `near_cap` (it reads the
rule's stored level, which the rules check now raises).

**Known remaining.** C40: a war-room buy can still open a name outside the basket (not live today). C41: when a
HAND-SET cap keeps the short name out, the cash card's plan-weight pass spreads the money over the other planned names
without looking at their bands.

**Verified.** `tests/test_a_planned_name_may_reach_its_plan_weight.py` (14: the limit; the live card reproduced without
the plan; QQQ-only with it; every name inside its band after the accept; research; the dropped-note; an AST walk over
every `effective_name_cap` call) and `tests/test_a_sleeve_cap_follows_the_plan.py` (11, on a database: cap armed at
42.3; the rules check raises a stale one and nothing else; no "Trim QQQ" between cap and plan; an off-plan name still
trimmed at 35; no idea card off the basket; and tonight's book accepted from each of the three cards first -- it settles
in <= 2 accepts with nothing sold). On `origin/main`: 10 of those 11 fail.
Gate: full suite on local Postgres 16, Python 3.12 (as CI): **3099 passed**; ruff on `app` and `tests` clean. (On Python
3.13 `test_the_two_cards_are_gone_from_the_source` fails on `main` too: 3.13 dedents `__doc__`, so the test's replace
misses. Environment, not this PR.)

**Smoke.** `scripts/smoke/smoke-pr167-planned-name-ceiling.ps1`. Local builds seeded with tonight's book: `877d39f`
**PASS 10 FAIL 5** (cap 35 < plan 42.3; the near-cap heads-up; VTI and SMH legs past their bands; an off-basket idea
card); this branch **PASS 12 FAIL 0** before the first rules check (`-AllowStaleCap`: cash card = QQQ 1,291) and
**PASS 12 FAIL 0 SKIP 1** after it (cap 42.3). Production before the deploy (`877d39f`, 2026-11-17): **PASS 10 FAIL 5**,
the same five. Production after (`381d1d3`, 2026-11-17): **PASS 13 FAIL 0 SKIP 0**, strict (no `-AllowStaleCap`): the QQQ cap
already read 42.3 ("Trend-Filtered Leveraged Nasdaq + your core both hold QQQ: capped at 42.3% (35% sleeve + 7.3% core)"),
and the cash card reads "1,292 into QQQ -- QQQ is 35.0% of the book vs your 42.3% plan (35.0% sleeve + 7.3% core)".
CVX is gone; its slot was taken by C42 (the geo card, VXUS 459.53 from cash), which is older behaviour, not this PR.

## PR 166 -- V4: each plan row lists the holdings that make it up (D149)

**Ask (owner, 2026-11-11).** "Each plan (sleeves, core) will show what they are made of -- the holdings that build this
plan." Decided with him: expand on tap; per holding, held vs target as % of the whole book and the amount; at most ONE
tag, only when something is unusual.

**What.** `/plan/sleeves`: each sleeve gains `holdings` -- one row per ticker, its PR 165 share (`held_ils`, `held_pct`,
`target_pct`), `shared_with`, and `parked` + `instead_of` when the ticker is the strategy's off-signal leg (in the
catalogue's `base`, not its `weights`). New `core_holdings`: every held name's part no sleeve counts plus every basket
name, `in_plan` false for a name in no plan (it was already inside `core_held_pct`). Plan > My mix: sleeve and core rows
expand on tap (`MIXOPEN`, `mixToggle`, keyboard-operable, Remove no longer toggles); one line per holding; tags "not in
your plan", "shared with ...", "signal off - instead of SOXL".

**Verified.** `tests/test_plan_rows_list_their_holdings.py` (3): a sleeve's lines equal its row and carry the off-leg;
core lines cover basket + off-plan names, every shekel counted once, and add up to the core row; the panel source is
tap-to-expand with a one-tag chain. `test_pr131...mix_chip` read 4,000 characters of `mixPanel` and now reads the whole
function. Rendered at phone width on a local copy of the 11-11 book (no console errors). Gate: full suite on local Postgres **3,073 passed, 1 failed** -- the same Python 3.13-only `test_the_two_cards_are_gone_from_the_source`. Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr166-plan-rows-list-their-holdings.ps1`. Before, on `9296873`: **PASS 5 FAIL 5 SKIP 1**
(no `holdings`, no `core_holdings`, page without the panel). After, on `2ec513a` (2026-11-12): **PASS 12 FAIL 0
SKIP 0** -- every position = its sleeve lines + its core line; BIL "instead of UGL", SMH "instead of SOXL"; XLF (2 ILS left)
marked not in plan. First run read section 5 as FAIL: `/app` 307s to `http://.../app/` and PowerShell refuses an
HTTPS->HTTP redirect; the page was right (curl -L found `mixToggle`). The script now asks for `/app/`.

---

## PR 165 -- C38: a ticker a sleeve and the core both want is split between them (D148)

**Report (owner, 2026-11-11).** Plan > My mix: "Trend-Filtered Semiconductors 19.0% / 10.0%", "Core 46.2% / 54.2%",
"9.0 pts over" -- "why are the plans not meeting their goals?" Investigated before any fix.

**Evidence (production, read-only).** `/plan/sleeves`: the Semis sleeve's `tickers` is `["SMH"]` (live signal, 11-10),
`held_ils` 3,753.82 -- every shekel of SMH -- and `shared_with: {}`. `/rules`: the SMH band's target is 18.136% =
sleeve 10% + 15% of the 54.24% Diversified Global Growth core (8.136%). The book holds 19.1% of SMH: 1 point over its
combined plan, displayed as 9 over and 8 under. Trade ledger, 11-10: 13:01 the core realign bought 1,585 of SMH; 14:30
"SMH has drifted to 19% of a 10% sleeve" (`rec_71675a`) trimmed 1,543 of it; 17:11 the SMH band bought 1,612 back by
selling VXUS -- the trade that put VXUS under its band and started the loop PR 164 fixed.

**Root cause.** PR 131 (D95) split a ticker between the SLEEVES that want it; the core was never a claimant. So
`sleeve_occupancy` credited all of SMH to the sleeve (and `core_held_pct = 1 - sleeves` lost it), and the sleeve-drift
card measured SMH's whole weight against the sleeve's 10% while the band rule measured it against 18.1%.

**Ruled out.** (1) A real SMH overweight: 19.1% vs 18.1% combined, inside its +-3 band. (2) An under-funded core: with
its SMH share the core holds ~54.8% vs 54.2%. (3) A stale sleeve target: the signal is 11-10 and points at SMH at 10%.
(4) Cash: 0.8% vs 0.8%. The real drift inside the core (VXUS short, XLE/XLF off-plan) is what PR 164's VXUS card fixes.

**Why silent.** Both numbers were true of the question each code path asked; no test had a sleeve ticker inside the
core basket, and PR 131's own fixture had `shared_with == {}` for SMH as the expected answer.

**What.** `sleeve_service.core_ticker_targets` (core basket x the core's managed share, the arithmetic
`plan_ticker_targets` uses). `sleeve_occupancy` adds the core as a claimant: shared tickers split pro-rata to target,
`shared_with` names `"core"`, `allocated_held_ils` sums the split rows, `core_shared_ils` reports the core's part.
The sleeve-drift card measures sleeve + core and says so: "SMH has drifted to X% of your 18% plan (10% sleeve + 8% core)".

**Blast radius.** Every reader of `sleeve_occupancy`: the Plan tab, the core realign's sleeve-overshoot trim (now only
what is really over), `measured_assumptions` sleeve weights, `sleeve_moves`, `plan_health`. With no core basket the split
is exactly PR 131's. Not changed: the band rules (already combined), the book target.

**Verified.** `tests/test_a_ticker_the_core_shares_is_split.py` (5): the sleeve holds its share; sleeve + core shares add
up to the holding; no core -> PR 131 unchanged; no drift card on the combined plan; a real overweight still is one and
names both parts. With the core's claim switched off, 3 of 5 fail. Gate: full suite on local Postgres **3,070 passed, 1 failed** -- the same Python 3.13-only `test_the_two_cards_are_gone_from_the_source` as PR 164 (fails on unchanged `main` here; CI runs 3.12). Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr165-a-ticker-the-core-shares-is-split.ps1`. Before, on `50ded46`: **PASS 7 FAIL 3** --
SMH not shared with the core; the sleeve "holds 19.0% against 10.0%"; "SMH has drifted to 19% of a 10% sleeve".
After, on `9296873` (2026-11-12): **PASS 10 FAIL 0 SKIP 0** -- Semis holds 10.4% against 10.0%, SMH shared with core,
no drift card. Merged without waiting for CI on the owner's word ("skip the CI"): the PR's run sat queued 10 hours on
GitHub's side and could be neither cancelled nor re-run; the local Postgres gate above was green.

---

## PR 164 -- C37: accepting one band card may never fire another (D147)

**Report (owner, 2026-11-11).** "I'm in a loop": accepting "VXUS is 4.1% -- below your 10.8% +-3 band" (sell VTI, buy
VXUS) brought back a card selling VXUS to buy VTI, and so on. Investigated before any fix.

**Evidence (production, read-only).** `/portfolio/ledger`: from 11-10 17:27 to 11-11 17:40 `rule_c4c331da` (VXUS band)
and `rule_41053012` (VTI band) alternated, 8 accepts, **16 legs, 10,407 ILS sold, 11.67 ILS estimated tax**, book back
where it started. `/rules`: VXUS 10.848 +-3, VTI 21.696 +-3 (core 54.24% x 20% / 40%). Live book: VTI 21.8, VXUS 4.1,
XLE 3.9, XLF 2.4 (neither in any part of the plan), QQQ 13.6, SMH 19.2, BIL 33.9. The live card sold 1.1272 VTI
(~1,342), taking VTI to ~15%, under its 18.7% floor.

**Reproduced.** The live book through the deployed `propose_funded_buy`: with the ignored geo card
(`rec_54cf60`, "Diversify across regions") built first it reserves XLE + XLF in the shared `FundingLedger`, and the
VXUS band card then sells 1.13 VTI -- the production card to price drift. Replayed accept-by-accept, the pair never
settles: each card sells the other banded name, the least-taxed equity (VTI +0.8%, VXUS +0.3%), below its floor.

**Root cause.** `rank_trim_candidates` knew classes, name caps and tax -- never a NAME's own plan weight. Inside one
class a band top-up sold whatever was cheapest, which was the other banded core name, and nothing bounded the sale at
that name's band. Compounded by the ledger: a muted card is still built and still reserved its sales, so the one
right source (XLE + XLF) was spoken for by a card nobody could see.

**Ruled out.** (1) Duplicate or overlapping rules: one band per ticker. (2) Wrong targets: the four equity name
targets sum to the 64.24% Equities target exactly. (3) Price moves: VTI/VXUS moved <1% across the loop; the
alternation is in the card ids. (4) PR 163's sleeve exclusion: it held (no sleeve sold); its own STATUS note -- "the
card now sells 916 of VTI" -- is the seed of this loop.

**Why silent.** Every card was true on its own terms ("does not move your Equities weight, swaps which equities you
hold"). `test_card_claims` measures the class mix after an accept; nothing measured what an accept did to the other
rules.

**What.** `advanced_rules.name_plan` -> per-name plan targets and floors (bottom of the band; a planned name with no
band: its target). `_band_buy_card` passes them to `propose_funded_buy` -> `plan_funding` -> `rank_trim_candidates`:
a name over its own target by a minimum trade -- an off-plan name is fully over -- ranks above every fit-and-tax term
(tiered: +1000), and no sale takes a name below its floor. Only the band card passes them; every other producer is
unchanged. `FundingLedger.skip` = the ids you muted (Ignore/Done), minus `rule_*` (a rule comes back on its next
firing); `propose_funded_buy(owner=)` (id or callable) on the war-room, geo, buy-idea, commodity and band producers.

**Blast radius.** Band buys on core names (VTI, QQQ, VXUS, and any banded non-sleeve name). The 11-10 17:11 SMH band
card selling 1,612 of VXUS is what first put VXUS under its band. Not changed: sleeve exclusion (PR 163), class
budgets, every non-band producer's funding order.

**Verified.** `tests/test_band_cards_never_ping_pong.py` (9): the live 11-11 book; the VXUS card sells XLE + XLF; accept
-> rebuild -> repeat reaches a fixed point with no band newly breached and nothing reversed (fails without the name
plan: "accepting it puts VTI below its band"); with XLE/XLF claimed it sells VTI/QQQ only down to their floors; the
skip set. GATE_RESULT

**Smoke.** `scripts/smoke/smoke-pr164-band-cards-never-ping-pong.ps1`. Before, on `ee5d113`: **PASS 7 FAIL 2** -- both
FAILs the loop ("rule_c4c331da: accepting it puts VTI below its band"; "sells VTI while XLF,XLE sits unsold").
After, on `50ded46` (2026-11-11): **PASS 9 FAIL 0 SKIP 0** -- `rule_c4c331da` now buys 1,335 of VXUS selling XLE 773
+ XLF 468 (rest from cash), and no other band is breached after the accept.

**Owner.** The 16 legs were recorded in the app's book. If any were mirrored at the broker, reconcile before the next
accept.

---

## PR 163 -- C36: a band top-up never funds itself by selling a sleeve (D146)

**Why.** Owner, 2026-11-09: investigate C36 (inferred in PR 159). Investigated before any fix.

**Reproduced.** The book rebuilt from the trade ledger at 2026-11-06 06:32:27 (current holdings, every later trade
undone, valued at the 06:3x trade prices, FX 3.1717): BIL 6,725 / VTI 3,696 / DBMF 2,858 / QQQ 2,345 / VXUS 544 / SMH 405,
cash 2,483 ILS; NAV 19,057. It matches the rule events of that morning (VTI 19.4%, QQQ 12.3%). Fed to the QQQ band card
with the book target of that morning (QQQ 35 / BIL 35 / DBMF 15 sleeves, core 14.23%): **with the cash already
committed by an earlier card in the build, it sells 916 ILS of BIL and buys 916 of QQQ** -- production sold 912.19 BIL
and bought 912.11 QQQ (`rule_dfe351f1`). 15 minutes later the BIL band bought 433 + 81 back from cash, and the
double-bought QQQ was trimmed 750 at 16:02.

**Root cause.** Nothing was over target by a minimum trade (Fixed Income 35.3% vs 35%: a 57 ILS budget), so
`plan_funding` fell back to "fund from wherever" -- and `_band_buy_card` (via `advanced_rules.extra_cards`) was the one
funded producer on Today built with no `exclude`. Every other one gets `_funding_exclusions` (fixed 2026-09-03 for the
same fallback selling BND). So a sleeve sitting at its own target was the first thing sold.

**Ruled out.** (1) BIL over its name cap: 35.3% vs a 35% concentration cap licenses 57 ILS, not 916. (2) The Fixed Income
overweight budget: also 57 ILS. (3) A card sized at 06:17 and executed stale: on the 06:17 book (before the SMH/VXUS trims,
cash at the floor, Equities at target) there is no card at all -- it was sized at the 06:32 build. (4) The cash itself:
with the cash free the same card pays 916 from cash and sells nothing; the sale needs the cash already spoken for.

**What.** `extra_cards(..., exclude=)` -> `_band_buy_card` -> `propose_funded_buy(exclude=)`, and the build passes the
book's sleeve tickers (`planned_sleeve_targets` + `managed_sleeve_targets`). NOT the whole `_funding_exclusions`: that
also holds the core basket, and a band is the per-name rebalance INSIDE the core -- the first version excluded it and
`test_a_band_breached_below_becomes_a_funded_buy_on_today` (BND funds VTI on a 60/40 core) went red, rightly. On the 11-06
book the card now sells 916 of VTI (19.4% vs a 5.7% band) instead of BIL -- the oversized core, the same money the sleeve
funding moved 30 seconds later.

**Blast radius.** Band buys only, and only when nothing is over target by a minimum trade and the cash is committed.
Silent because every leg was correct on its own terms: each card was "toward target" for its own class.

**Verified.** `tests/test_a_band_buy_never_sells_a_sleeve.py` (3; 2 fail on main). Advanced rules, card claims,
funding and PR 159's tests on Postgres: 123 passed. CI on the PR: the full suite + ruff.

**Smoke.** `scripts/smoke/smoke-pr163-band-buy-never-sells-a-sleeve.ps1`. Before, on `12dbed7`: PASS 5 FAIL 0 SKIP 1
(no band breached below today: the band check is a SKIP until one is). After: PROD_RESULT.

**Also.** A2 closed: owner confirmed 2026-11-09 that the agent key was rotated (Mac `scripts/.agent-key` rewritten
2026-10-26, two days after the 10-24 exposure). L2's follow-up was done by the owner in #103.

---

## PR 162 -- C34b: Today stamps its cards; /cards/sightings counts the ones no push named

**Why.** BACKLOG C34's open edge (PR 160 added the table). A card that lived under the 30-minute push check could be
missed, and nothing could count how often.

**What.** `services/card_sightings.py`. Every Today build stamps its cards: `GET /recommendations` (not a
`?simulate_cash=` preview) and the push job's own build. Same list the push judges (`recommendations`, not the
collapsed overflow). In a SAVEPOINT that never raises: bookkeeping must not cost the user Today. Rows unseen for 60 days
are dropped. `GET /api/v1/cards/sightings?days=14` lists each card's first/last seen, how long it lived, whether a push
named it (`notified_events`), and counts `never_pushed` and `never_pushed_short_lived` (under 30 min, never pushed --
the C34 case). It is also the first record of which cards stood on Today together, which the 11-09 churn review had to
rebuild from the ledger.

**Next.** After two weeks, read `never_pushed_short_lived`. Only if it is not zero: push from the build itself.

**Verified.** `tests/test_c34_card_sightings.py` (5: first/last seen and count, retention, pushed vs never pushed and
short-lived, no raise, a Today request stamps and a simulation does not). CI on the PR: the full suite + ruff.

**Smoke.** `scripts/smoke/smoke-pr162-card-sightings.ps1`. After: (`a2fcb4f`, 2026-11-09): PASS 7 FAIL 0 SKIP 0 -- the three cards on Today stamped; a simulation stamped nothing; 0 never pushed.
## PR 160 -- C34a: the card_sightings table, alone (migration 0030)

**Why.** BACKLOG C34's open edge: a card that lives under the 30-minute push check can be missed, and production
keeps no record of which cards appeared, so misses cannot be counted. Owner, 2026-11-09: start C34.

**What.** Migration `0030_card_sightings` and the `CardSighting` model: one row per (subject, card id) with
first_seen, last_seen and seen_count; no card body, no amounts. ADD-ONLY and GUARDED like 0017. Ships ALONE (D17):
nothing reads or writes it until PR 162.

**Verified.** The migration tests on Postgres 16 (chain from nothing, migrations-only schema, startup DDL, deploy runs
the migrations: 16 passed). CI on the PR: the first run was red on one test -- `test_the_legacy_tables_are_dropped` stepped DOWN "-1" from head, which undid 0029 only while 0029 was head; with 0030 it undid 0030 and the legacy tables never came back. It now steps down to `0028_plan_thresholds` by name. 3035 other tests passed.

**Smoke.** `scripts/smoke/smoke-pr160-card-sightings-migration.ps1`: schema `0030_card_sightings`; /plan and
/recommendations answer as before. After: (`8a55cfb`, 2026-11-09): PASS 4 FAIL 0 SKIP 0 -- schema `0030_card_sightings`.
## PR 161 -- P9: which holdings moved the book, on the session each one actually had (D145)

**Why.** BACKLOG P9 (owner, 2026-10-24), started 2026-11-09. The Today chart says how much the book moved, not
which holdings moved it. The intraday "today" point P9 also asked for already exists (PR 138's provisional point), so
this PR is the attribution.

**What.** `services/day_attribution.py` and `GET /api/v1/portfolio/day-movers`: per holding, shares held now x the
price move on its latest session x today's FX, largest first; the rows add up to the total. Each row says which
session: "today so far" only when the quote is newer than the last daily close, otherwise "last session" with its
date. On 2026-11-05 the chart's "Today so far" read -1.12% before the US market opened (the week to date); this list
cannot do that. Cash and stale or unpriced holdings are skipped and named; a holding traded today is flagged. Tel
Aviv closes in agorot are scaled with `position_history._agorot_scale`. Today shows it as "What moved -- <session>"
under the chart (checked at 390 px: no sideways scroll).

**Not done.** The chart's own "Today so far" label (PR 138) still compares live prices with the last snapshot, which
can be several sessions old; that relabel is a separate small fix if wanted.

**Verified.** `tests/test_p9_day_movers.py` (5: open market, closed market named by date, agorot, too few closes,
parts add up with cash/stale skipped). CI on the PR: the full suite + ruff.

**Smoke.** `scripts/smoke/smoke-pr161-day-movers.ps1`. After: (`e73260c`, 2026-11-09, Monday before the US open): PASS 8 FAIL 0 SKIP 0 -- 7 holdings, +151.36 ILS, every row "last session 2026-11-06".

---

## PR 159 -- no card buys what the core realign sells; leftover cash never buys an over-target class (D144)

**Why.** Owner, 2026-11-09: start C30, C33. Investigated on production first (read-only: rules, rule events, the
trade ledger, a `?simulate_cash=2000` preview).

**What production showed.** From 10-21 to 11-06 the ledger often traded 1.5-2.3x the book in a day, and up to
19,907 ILS a day was the same ticker bought and sold again (10-24 16,738; 10-25 11,605; 10-31 19,907 with BND 9,651
bought and sold; 11-06 5,053). Part of it follows the owner's plan changes. Part of it is cards undoing each other.

**Root cause (proven).** 2026-11-06 06:32:46 `Buy 1.65 CVX 1,114 ILS buy_funded card rec_f23044`; 06:32:53 `Sell 1.65
CVX core_to_basket card rec_f6f017`. `rec_f23044` is `_rid("buy_idea", "CVX", 1000)`: a screener buy idea. The core runs
Diversified Global Growth (VTI/QQQ/VXUS/SMH) and `plan_realign` sells every core-region holding its basket does not
name, whatever its class. `_buy_idea_recs` and the cash card's pick for a class the book holds none of
(`_redeploy_cash_recs`, "you hold no X") both read the screener and never asked the basket. The 10-31 BND round trips
(2,830 and 6,821 ILS bought by the cash card, sold by the realign within 40 s) are the same shape; they predate PR 155,
but PR 155 did not touch this path. Reproduced: `test_a_buy_idea_off_the_core_basket_gets_no_card` and
`test_the_cash_card_opens_no_position_the_realign_sells` fail on `99f73b0`.

**C33 (proven by reproduction, not observed on production).** `_plan_weight_pass` step 1 tops up every name below
its NAME target, whatever its class. Equities 67.5% vs 62%, BIL capped so Fixed Income could take only 400 of 2,100:
the leftover bought 900 of VTI and Equities went to 72%. Production does not show it today: no class is over target
and the 2,000 ILS preview only tops up the three sleeves.

**Ruled out.** (1) Duplicate executions: the rule events on 10-31 17:36 and 20:36 list identical trims, but the ledger
holds one trade each at 18:08. (2) C30 as written (band trims selling to cash while the core is oversized): not live
today, the book is at target and every sleeve is funded. On 11-06 the VTI band trim (2,613 ILS) did sell to cash 16
minutes before the QQQ sleeve was funded, and that cash funded it -- not a round trip.

**Inferred, not fixed (C36).** 11-06 06:32:28 the QQQ band bought 912 ILS of QQQ by selling BIL while BIL was about at
its 35% target (30.5% after the sale), then the sleeve funding bought QQQ again and 750 was trimmed at 16:02. It looks
like a breach of "funding sells only what is over target"; the book at that minute cannot be rebuilt from the API.

**What.** `recommendations.realign_keeps(core_id, core_pct)`: the names the realign will not sell (the basket, from the
same `core_weights` the realign reads), or None without a basketed core. A buy idea outside it gets no card; the cash
card's new-position pick must be in it. `_plan_weight_pass(over_classes=...)` skips names in a class over target; what no
under-target class can take stays in cash.

**Verified.** `tests/test_no_card_buys_what_the_realign_sells.py` (8 tests; 3 fail on `99f73b0`). CI on the PR: the
full suite on Postgres 16 + ruff, on the exact merged tree.

**Smoke.** `scripts/smoke/smoke-pr159-no-card-buys-what-the-realign-sells.ps1`. Before, on `99f73b0`: PASS 7 FAIL 0
SKIP 0 (no buy idea on Today, nothing over target, so the before-run proves the field names, not the fix). After (`953d8b4`, 2026-11-09): PASS 7 FAIL 0 SKIP 0.

---

## O6 -- CI is test-postgres + lint only; the SQLite job is gone (D143)

**Why.** Owner, 2026-11-08, from the backlog ranking (#3). GitHub Actions came back on 2026-11-02 (every run on `main`
green since; the last red was PR 154b on 10-26), but CI still ran the SQLite `test` job that PR 145 retired as a gate
(owner, 2026-10-23: "focus mainly on Postgres").

**Measured (run for `901aabf`, 2026-11-07).** `test` (SQLite) 9m20s, `test-postgres` 14m52s, `lint` 22s: about 24
runner-minutes per run, two runs per merged PR (the PR and the push to `main`).

**What.** `.github/workflows/ci.yml` keeps `test-postgres` and `lint`, on pushes to `main` and on PRs; the `test` job is
removed. The job name `test-postgres` is kept because tests and docs cite it. No app code changed. Docs: CLAUDE.md and
README no longer describe a SQLite CI job or the minutes outage; plan v4 §1.2 and §4.8; D143. BACKLOG: O6 closed; C26
closed (it shipped as D126 on 10-23 but the row still read open); C23 part 3 marked done (the scheduled daily smoke runs);
the "Revisit the goal (D122)" text that had been pasted into the O6 row is its own row, P21.

**Verified.** The PR's own CI run is the suite on Postgres 16 / Python 3.12 plus ruff, on the exact tree that merges;
no code changed, so no separate local run. The YAML parses to `['test-postgres', 'lint']`.

**Smoke.** `scripts/smoke/smoke-o6-ci-postgres-only.ps1` (reads the public GitHub API: this repo is public).
Production before (`901aabf`): PASS 4 FAIL 2 SKIP 0 -- the run for that commit still had `test`; the smoke sees it.
After (`99f73b0`, 2026-11-08): PASS 6 FAIL 0 SKIP 0 -- exactly `test-postgres` and `lint` ran, both green.

---

## PR 158 -- the cash rule is a Plan-page setting; the daily smoke respects the redeploy trigger (D142)

**Report.** The 2026-11-07 daily smoke FAILed "no redeploy card despite 728 spendable above the floor". Owner: fix the
smoke, and "add this parameter to the configuration pages in Plan".

**Evidence (live, `116d7b0`).** Cash 1,309.26 (6.8% of NAV), plan `cash_redeploy_at_ils` 1500, `cash_target_ils` 150. The app
is right: `_redeploy_cash_recs` returns nothing at or below the trigger (owner, 2026-09-21: "more than 1500, not by % of my
portfolio"). The smoke compared only spendable cash to the floor.

**Fix.** `smoke-all.ps1` section 8 reads the plan's trigger and passes when cash is at or under it. The Plan tab's
configuration list is now three rows (owner: merge the two that open the same sheet): **Goal** (target + monthly deposit),
**Risk dials**, and **Cards & cash**, whose sheet gains a Cash rule section (trigger, cash kept) that saves `cash_redeploy_at_ils` and
`cash_target_ils` through the same `PUT /api/v1/plan` and the same checks (keep >= 150, trigger above keep) as the Cash
overlay, which stays. No backend change, no migration.

**Owner QA on the Plan tab (2026-11-07).** (1) Target and Monthly deposit both opened "Edit your goal": merged into one Goal row. (2) Risk dials > Investment flavor: "No preference" could not be saved (the sheet skipped an empty value
and the API could not tell "clear" from "not sent"), and a flavor-only save still waited ~20 s on a goal re-solve that the
flavor does not feed, then showed nothing changed. Now `preferred_depth` 0 clears it (API bounds 0-3), the sheet sends 0 for
"No preference", skips the re-solve when only the flavor changed, and the Risk dials row shows the flavor. (3) The cash fields are not visible until this PR is merged and deployed.

**Tests.** `tests/test_plan_page_has_cash_rule.py` (1), `tests/test_plan_flavor_can_be_set_and_cleared.py` (2). Full suite on Postgres 16 / Python 3.12: 3028 passed (21 min). ruff clean.

**Smoke.** `smoke-pr158-cash-rule-on-the-plan-page.ps1`. Before the merge (`116d7b0`): PASS 6 FAIL 2 (the Cash row and its
save handler are not served yet). After the merge: recorded after the deploy. `smoke-all.ps1` on `116d7b0` with the fix: 24 passed, 0 failed, 1 skipped.

## PR 157 — the protection card says only what Accept does; cash-like funds get no stop (D141)

**Report.** Owner, 2026-11-03 07:45 (Israel), screenshot: "One exit per holding: remove 0 rules, set 1 trailing stop" --
"What does it mean to remove 0 rules?"

**Evidence (live, `ffb6d3d`/`f926449`, 2026-11-03 ~05:50 UTC).** The card's `apply`: delete [], edit [], create [BIL
trailing stop 5%, vol 0.3%, k 2]. Rules: rebalance bands on BIL/SMH/VXUS/VTI/QQQ, SOXL buy-back, QQQ max-weight (off),
book drawdown guard -- no exit rule at all. Smoke before the merge: PASS 4 FAIL 4.

**Root causes (all in `protection_manager`).**
- Title: printed `remove {n_del}` and `set {n_set}` unconditionally.
- First sentence: "Today {n} exit rules sit on your holdings, several on one fund, armed by different parts of the
  app" was fixed text from the 10-24 clean-up (39 rules); only the number was computed.
- "5% (2x its monthly volatility, 0.3%)": `trail_for` clamps to `MIN_TRAIL_PCT` (5); 2 x 0.3 = 0.6. The text named the
  multiple, not the bound.
- The stop itself: BIL is the 2x gold sleeve's leg while gold's signal is out (PR 155), so `role_of` gave it "sleeve"
  and one trailing stop. Faithful to D132, useless on a T-bill fund that moves ~0.3%/month.
- Silent because the card was LOW ("Minor") and nothing checked its prose against its spec.

**Fix (owner: fix the wording; "BIL don't need to get stop").** `is_cash_like` (strategy_profile's "cash": BIL, SGOV,
SHV) -> role `cash`: no exit, any exit on one removed. Title from `_title_parts` (no zero part). First sentence from
`_today` (counted; names stacked tickers only when there are any). `_sized` says "the 5% minimum; 2x ... is 0.6%" when a
bound set the width. A plan stored before the deploy (BIL as "sleeve") shows no card; the 05:40 refresh replaces it.
On today's book the card disappears: there is nothing left to change.

**Tests.** `tests/test_pr157_the_protection_card_says_what_it_does.py` (7, all fail on main);
`test_a3r_one_exit_per_holding` now expects BIL as "cash". Full suite on Postgres 16: 3024 passed (19 min). ruff clean.

**Smoke.** `smoke-pr157-the-protection-card-says-what-it-does.ps1`. Before the merge (`f926449`): PASS 4 FAIL 4 (the
four faults). After (`ca58918`, 06:16 UTC): **PASS 5 FAIL 0 SKIP 1**. The card is gone from Today (nothing left to change); the SKIP is section 2, no card to read. Bands and the drawdown guard unchanged.

## PR 156.1 — the switch-over push leaves a ledger row

**Found by PR 156's production smoke.** Section 2 looks for `rec:baseline` in `/push/status`, but the switch-over push
used that only as its tag and never wrote a ledger row, so "sent exactly once" could not be seen (SKIP, would have been
a false FAIL with fewer than 50 rows). Production evidence that it did run once: the first run at 17:26 UTC reported
`sent=1` with one card marked and no card push.

**Fix.** `_mark(session, subject, "rec:baseline")` after the switch-over push. The owner's device switched over before
this, so it never gets the row; the smoke says so as a SKIP and FAILs only on two rows.

**Tests.** The first-run test asserts the row (fails without the fix). Full suite on Postgres 16: 3017 passed (22 min). ruff clean.
**Smoke.** `smoke-pr156-every-new-card-pushes.ps1` (sections 1-4 unchanged in what they check). Production (`ffb6d3d`, 17:55 UTC; run 18:06): **PASS 8 FAIL 0 SKIP 2**. Both SKIPs are expected: the owner's device switched over before the row existed, and Today had no card.

## PR 156 — every new recommendation card is pushed (D140)

**Report.** Owner, 2026-11-02: "make sure that I'm getting notification every time that a new recommendation card
appears". Asked what "new" means (a stable topic, a MEDIUM bar, or literally every card), he chose literally every card.

**What was happening (reproduced on `5672fc4`).** `tests/test_pr156_every_new_card_pushes.py` drives
`evaluate_and_notify` with the sender and ledger replaced: on main a LOW or MEDIUM card and a "ready to arm" card sent
nothing, HIGH/CRITICAL sent one (9 of 11 failed). By design (P4.2), not a fault: cards below `push_notify_severities`
(CRITICAL,HIGH) were skipped, "ready to arm" was digest-only, drift / cold-start keyed on the sleeve for 24 h, a re-fired
rule on the rule for 12 h, the 6th card on was left for the next hourly run, and a card living under an hour was never
seen.

**Production, read-only, 2026-11-02 ~16:55 UTC.** One subscription; `push_evaluate` 228 runs, 0 failures, last
`sent=0`. The 10 newest ledger rows hold no ordinary card push at all: 3 digests, 6 rule firings, 1 risk alert. Today
had 0 cards. Rule events since 10-19: 74 rows, 51 `notified: false`, but 43 of those are edits / creations / deletions
(31 from the 10-24 14:58 clean-up), not firings. The 8 real unpushed firings are rebalance-band / max-weight cards (QQQ,
VTI, VXUS, SMH) inside the 12 h limit of the same rule's last push. **Ruled out:** no stop-loss or trailing stop that
fired went unpushed; the 06:15 signal job's `notify=False` path produced none in the window; no failed fan-out (0
failures). **Not measurable:** production keeps no history of which cards appeared, so past silent cards cannot be
counted; the smoke counts from the deploy on.

**Fix.**
- `push_service.evaluate_and_notify`: a card is pushed when `rec:<id>` is not in the ledger within `push_dedupe_days`.
  No severity filter, no never-live, no per-trigger windows for cards. Past `MAX_CARD_PUSHES_PER_RUN` (5), one
  "N more new cards" push names the rest; all are marked. Cards no longer use up the 5-push budget of app-health
  heads-ups, risk alerts and price moves, and a card failure no longer takes the app-health push down with it (one
  `try` covered both before; caught by PR 144's test).
- First run per subscriber: cards already on Today are marked, not pushed, and one "You'll now get a push for every
  new card" is sent (`push_cards_baseline:{subject}` in kv_settings).
- `rules_service.evaluate_user`: a firing it pushes also marks its card (`rec:rule_<id[:8]>`), so the card loop does not
  push it a second time.
- `push_evaluate` every 30 min, first run 5 min after boot (behind the 30-min price refresh); was hourly.
- `/push/status` lists the 50 newest ledger rows (was 10), for the smoke.
- Unchanged: the 07:00 digest, risk alerts (`push_notify_severities`), price moves, app-health heads-ups, the rule
  path's own 12 h limit.

**Known edge.** A card that appears and goes inside 30 minutes can still be missed. A card that returns with the same
id inside 7 days is not re-pushed.

**Tests.** `tests/test_pr156_every_new_card_pushes.py` (14): every severity, ready-to-arm, once per id, a changed id
pushes again, a re-fired rule's new card, 8 at once (5 + a summary, none re-pushed), an old card not in the summary, the
first-run baseline, the app-health budget, the rule-path mark, the 30-min schedule. `test_p42_notifications` loop test
rewritten for D140. Full suite on Postgres 16: 3017 passed (22 min). ruff clean.

**Smoke.** `scripts/smoke/smoke-pr156-every-new-card-pushes.ps1` (read-only; run 10+ min after the deploy). On
production before the merge (`5672fc4`): PASS 7 FAIL 2 SKIP 1. The 2 FAILs are the bug: the job ran 60 min apart, and
there was no baseline. Production after the merge (`7b7ca98`, 17:21 UTC; run 17:32): **PASS 9 FAIL 0 SKIP 1**. The first run (17:26 UTC) sent 1 push, the switch-over, and marked the one card on Today (a LOW "2x gold" rules card the old rules never pushed). The SKIP was the smoke's own blind spot: the switch-over wrote no ledger row. Fixed in PR 156.1.

## PR 155 — the cash card leaves an unfunded sleeve's slot to the sleeve; core cards quote the managed core (D139)

**Report.** Owner, 2026-11-02: a "Put ₪5,008 of cash back to work" card bought BND ("you hold no Fixed Income; the plan
targets 35%"), scoped "Core · Diversified Global Growth · 30% of book", while the 2x Gold Trend sleeve sat unfunded.

**Evidence (live, 2026-11-02 ~14:50 UTC, `0a71df4`).** `/plan/sleeves`: `div_2x_gold_trend` 35%, held 0, leg **BIL**
(gold's signal out); `btm_trend_tqqq` 35% on stop hold; `core_pct` 30.0, `core_target_pct` 0.6423. `/mix`:
`target_from_sleeves` = {Fixed Income: 0.35} -- BIL is Fixed Income. Book: VTI 5,768, QQQ 3,606, VXUS 2,886, SMH 2,161,
cash 5,158; NAV 19,579. Reproduced offline on those numbers: `_redeploy_cash_recs` returned the identical card (₪5,008.45
BND, same reason text).

**Root cause.** The class-gap pass sees "Fixed Income short 35%, held by nothing" and takes the no-holding branch, which
buys the screener's top name in the class. Nothing told it the gap was a sleeve's slot: `sleeve_targets` only reached
`_redeploy_name_targets`, which covers held names. Silent because the heads-up for the same sleeve ("hold none of it --
Fund this sleeve") is a separate card and the cash card's claim was internally true. The label: `card_scope.annotate`
used `remainder_pct` (planned 30%) while the core is managed to 64% with TQQQ's share in it (D127).

**Ruled out.** The leveraged ceiling (chosen 35 ≤ 44, `cut_pct` {}); a stop hold on gold (`on_stop_hold` []; PR 154
already freed UGL); TQQQ's slot (its share is the core's -- the first draft of this fix used the planned targets and
parked a real core gap for TQQQ; caught on a 12k-cash case, now `managed_sleeve_targets`).

**Fix.** `book_target` exposes `managed_sleeve_targets` (holds applied). `_redeploy_cash_recs(sleeve_slots=)` takes
the part of each class gap that belongs to a sleeve leg nothing holds out of the gap, keeps that cash back (bounded by the
actual gap), and adds a line: "₪X more stays in cash for your BIL sleeve ... Fund this sleeve on Plan spends it"
(`meta.sleeve_slot_kept_ils` / `sleeve_slot_tickers`). `card_scope.annotate(core_pct_managed=)` gets book_target's
`core_pct`. Blast radius: the cash card and every core-scoped label; nothing else reads the new keys.

**Tests.** `test_redeploy_leaves_an_empty_sleeve_slot.py` (5): the live book gets no card; the control reproduces
the old BND card; 12k cash fills only core names and keeps 35% of NAV back; a stop-held leg keeps nothing; the core label
quotes 64.2%. Redeploy / card-claims suites pass. Full Postgres suite on Python 3.12: 3,003 passed. (On 3.13
`test_the_two_cards_are_gone_from_the_source` fails on main too -- 3.13 dedents `__doc__`.) Ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr155-an-empty-sleeve-slot-is-the-sleeves.ps1`. Before the deploy (`0a71df4`):
§3 FAIL ×4 (Hold: VTI / SMH / QQQ / VXUS read "30% of book" against a 64.2% core); §1-2 SKIP -- the owner funded the
gold sleeve (BIL 35%) during the investigation, so the live book no longer has an empty slot; the unit tests carry that
proof. After the deploy (`75696bf`): **PASS 6 FAIL 0 SKIP 4** -- §0 build, §3 all four core cards read "64.2% of book"; §1, §2, §4 SKIP (no unfunded sleeve). Also read live: `?simulate_cash=12000` builds a card that tops up the now-held BIL leg and keeps nothing back (`sleeve_slot_kept_ils` 0); Today `degraded: []`.

---

_Entries PR 137 → PR 154 (2026-10-22 → 10-26) moved on 2026-12-14 to [`docs/archive/status/STATUS-PR137-to-PR154.md`](docs/archive/status/STATUS-PR137-to-PR154.md)._
