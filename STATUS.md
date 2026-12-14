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

## Where things are — 2026-12-07 (weekly STATUS review)

- **Production:** `780f8bf` = GitHub `main` (PR 178 + its smoke doc), schema `0031_decisions_and_gain` — read from
  `/health` on 2026-12-07. CI green on `780f8bf`; PR 178 production smoke PASS 9/0/3.
- **Active plan:** [`docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md`](docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md)
  (PR 175-180): PR 175-178 shipped, PR 179-180 remain.
- **Open work:** [`docs/BACKLOG.md`](docs/BACKLOG.md). Owner-only: **O2, rotate the GitHub PAT and the Railway token** —
  open since 2026-08-03 (18 weeks, BLOCKING by age; BACKLOG still lists it as open, and only the owner can see the tokens).
- Open PR #49 (since 2026-10-22) is superseded and can be closed: its one commit `33f6d92` shipped as PR 138b
  (GitHub #65, `eac1df4`), see the PR 138b entry below.
- The 2026-10-08 snapshot that stood here, and the changelog entries PR 88 → PR 136b (shipped up to 2026-10-18), are in
  [`docs/archive/status/STATUS-PR88-to-PR136b.md`](docs/archive/status/STATUS-PR88-to-PR136b.md).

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

## PR 154 — a SOXL stop no longer holds 2x gold or the Treasury funds (D138; D137 keeps the SOXL hold)

**Report.** Owner, 2026-10-26: "review again the SOXL stop hold rule against the current price".

**Review (live, 2026-10-26 ~15:20 UTC, `f610693`).** The hold: `buy_back` kind `stop`, level 82.11 (sold 10-23
05:45), `strategy_id` btm_trend_soxl, `signal_out: false`. SOXL 92.09 (+12.2% over the sale). The SMH gate: 544 vs a
200-day average of 516 (+5.4%), signal SOXL 100% (`/strategies/signal`, as of 10-26). So the hold waits for SMH to
close under its average for 3 days and come back, possibly weeks; the rebound missed so far is about $157 (~₪485) on
15.78 shares. Working as D114 says; the owner kept it (D137).

**Found on the way: the hold blocked 2x gold.** `with_group` holds every fund in `GEARED`, which carries UGL, TMF and
UBT. Proven by calling `stop_held({"SOXL": stop})` on main: the result includes UGL `via SOXL`. The 2x Gold Trend sleeve
(10%, added 10-25) owns UGL; it held BIL on 10-26 (gold's signal out), so nothing was refused yet. The day gold's signal
turned in, the funder, the cards and the Plan buttons would all have refused UGL "because SOXL was stopped out".
Silent because the sleeve came after PR 141 and has not been "in" since.

**Root cause.** PR 141 used one set for two jobs: what the ceiling counts (every geared fund) and what a stop holds
(the same bet). D116's evidence was SOXL / TQQQ only.

**Fix.** `strategy_profile.STOP_GROUP` = GEARED without UGL, TMF, UBT; `buyback_hold.with_group` reads it. The ceiling
still reads GEARED. The refusal sentence says "2x/3x equity fund". The PR 141 smoke's list now matches STOP_GROUP (it
would have reported a UGL buy as a FAIL).

**Tests.** `test_pr154_a_stop_holds_its_own_bet_not_gold_or_bonds.py` (4): failed on main (4/4), pass. PR 141's 8 and
PR 148's tests pass. Full Postgres suite: 2,989 passed before the rebase onto PR 153, 2,998 after.

**Smoke.** `scripts/smoke/smoke-pr154-stop-holds-its-own-bet.ps1`: 1-2 SKIP while gold's signal is out; 3 (NOT
CHANGED) checks the SOXL sleeve is still on hold and no card buys a geared equity fund. PROD_RESULT

**Also in this PR (smokes only).** The smokes accept the read-only key `IW_SMOKE_KEY` (D131), so a scheduled run
needs no one's computer; `Api` keeps the last HTTP status and the PR 141 / 154 dry-run sections SKIP on its 403.
`smoke-all` section 7 no longer reads a created / edited / deleted rule record as a firing (10-26: a false FAIL). `smoke-all` takes `-Sha` / `-BaseUrl` (it was hardwired to production,
so a local build could not be smoked). Checked against a local build (Postgres, `REQUIRE_AUTH=true`, only
`IW_SMOKE_KEY` set): the key resolves as read-only, every GET answers, the dry-run POST is 403 and SKIPs; smoke-all's
FAILs there were the empty local book, no scheduler and no Gemini, none from the key.

**Daily production smoke (plan D-1).** A cloud scheduled task, 08:09 Israel time, runs `smoke-all` and the newest PR
smoke with the read-only key and pushes the owner only on a FAIL. No computer needed.
## PR 153 — "Some checks didn't run: history_stale" means something failed in the last 30 minutes (D136)

**Report.** Owner, 2026-10-26 17:04: a Today banner "Some checks didn't run. Couldn't evaluate: history_stale."

**Evidence (live, `f610693`, ~15:15 UTC).** Today `degraded: ["history_stale"]`. `providers/health` history: circuit
CLOSED, `opened_count` 0, last success 351 s before, one `TimeoutError` on `histtr:SPY:2600` 31,420 s (8.7 h) before,
`stale_served: 3`. Every other tier 0.

**Root cause.** `recommendations` added `history_stale` whenever `stale_served > 0`. That counter only grows and only a
restart resets it, so one stale read after a deploy kept the banner up until the next deploy. And it counts reads the
rate limit served from stock with no failure at all. Reproduced with the real `ResilienceTier`: a 25-key burst on the
20/s bucket with a healthy provider serves 5 stale reads, and the counter is still 5 hours later with every key fresh.

**Ruled out.** Gemini credits (another path). A Yahoo outage (circuit closed, success minutes before). A broken build
(`/health` ok). The other tiers (0 stale reads). A new UI change (banner and counter both date from PR 29). The advice
itself was not affected: the 3 stale reads were the same daily bars.

**Fix.** The tier counts `stale_served_on_failure` and `last_stale_on_failure_at` (failed fetch, open circuit, a
follower inheriting a failure); a rate-limit stale read is counted in `stale_served` only. `provider_health` adds
`stale_warning` (a forced stale read within `provider_stale_warning_window_sec`, 1800). Today reads `stale_warning`
through `recommendations._provider_degraded`, which also keeps the OPEN-circuit naming.

**Tests.** `test_pr153_stale_warning_is_recent_and_real.py` (9): all failed on main, pass. Full Postgres suite: 2,994
passed.

**Smoke.** `scripts/smoke/smoke-pr153-stale-warning-is-recent-and-real.ps1`. Before the merge, on `f610693`:
PASS 2 FAIL 3 SKIP 2 (FAIL: no `stale_warning` on history and fundamentals; `history_stale` on Today 33,544 s after the last error). After, on `bc97e0e` (2026-10-26 ~15:55 UTC): PASS 5 FAIL 0 SKIP 2 (no warning, Today's `degraded` empty; skips: nothing failed in the window, no circuit open). `smoke-all`: 24 passed, 1 failed (section 7 read a "created" rule record as a firing: a smoke fault, fixed in PR 154); the three Gemini FAILs are gone (credits topped up).

## PR 152 — score sleeve sets of your choosing on the optimiser's goal solve

**Why.** Owner, 2026-10-25: "which sleeve is better for me? which one will increase my chances to meet my goals?" --
the held Trend-Filtered Semiconductors (23%) or Trend-Filtered Leveraged Nasdaq. The nightly optimiser never scores
that swap: the two are one bet (0.83), so neither is a candidate while the other is held (15 candidates on 10-25, none
of them TQQQ). No endpoint scored a book you name.

**What.** `POST /plan/optimizer/compare {books: [{strategy_id: sleeve_pct}, ...]}` (1-4 books): every book scored
together by `frontier_service.score_books`, the optimiser's own light goal solve, so the numbers compare with each other
and with the optimiser's. Read-only (COMPUTE_ONLY in the doors test; allowed in smokes). Unknown strategies and books
over 100% are refused.

**Tests.** `test_pr152_compare_books.py` (2). First gate: 1 failed -- `test_every_write_route_is_analyst_or_above`:
the new POST had to be listed as compute-only; listed. Full Postgres suite: 2,984 passed, then the 3 guard files 16/16.

**Smoke.** `scripts/smoke/smoke-pr152-compare-books.ps1`. PROD_RESULT

## PR 151 — My mix shows the core target the cards use; a stop-held sleeve reads "on hold"

**Report.** Owner, 2026-10-25 09:43 (screenshot of My mix after funding DBMF): core "49.2% / 26.2%" in warning colour,
"23.0 pts to fund".

**Root cause (seen on production, 5e23da8).** `book_target.core_pct` = 0.4924: since PR 149 SOXL's 23% stop-held share
is managed in the core (D127). `mixPanel` computed its own core target in the page as 100 - every sleeve target -
cash, which knows nothing of holds, and counted the held sleeve as money to fund. Display only: no card acts on it
(Today had no cards). Ruled out: a wrong book target -- the cards and the funder both read 0.4924.

**Fix.** `/plan/sleeves` adds `core_target_pct` (the book target's) and per-sleeve `on_stop_hold`. My mix uses the
server's core target, notes "26.2% + 23.0% while SOXL is on hold", marks the SOXL row "on hold" and leaves it out of
"pts to fund". Shell cache iw-v77.

**Tests.** `test_pr151_my_mix_shows_the_stop_hold.py` (3; the first fails on main: no `core_target_pct`). Rendered
`mixPanel` with the live numbers: core 49.2% / 49.2%, SOXL "on hold", "on plan". Full Postgres suite: 2,983 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-pr151-my-mix-shows-the-stop-hold.ps1`. Local build (a fired and accepted SOXL stop):
PASS 7 FAIL 0 SKIP 0. Production after (3246027, 08:11 UTC, read in the signed-in app): PASS 6 FAIL 0 SKIP 0 --
core_target_pct 0.4924 = book_target.core_pct, SOXL marked on hold on btm_trend_soxl, core_pct 27 the planned
remainder, sw iw-v77.

## PR 150 — the core realign keeps the core's size while a sleeve is unfunded (C30, D135)

**Report.** Found 2026-10-25 answering "why so much cash": "Bring your core back to Diversified Global Growth"
(`rec_f6f017`) accepted seven times 10-23..10-25.

**Root cause (seen on production).** The live card trimmed QQQ, SMH, VTI and VXUS (₪3,153) and left ALL of it in
cash ("the basket does not need it"): `plan_realign` sized the basket to the core TARGET (26%) while the core held
~76%, money waiting for the unfunded 40% DBMF sleeve. PR 60 kept the off-basket names (XLE, XLF, COMT, UGA, USO) "for
the sleeves". The cash card then bought the core back, XLE and XLF included: ledger 10-25 06:07 UTC, ₪1,197 sold by
the realign, ₪1,758 bought by `rec_41ac4b` the same minute. Each round moved money out of the basket into the names
the card wanted gone, so the card never went away. Reproduced: `test_pr150_the_core_realign_keeps_its_size.py`
(3 of 4 fail on main; end to end, XLE and XLF survive the accept).

**Ruled out.** (1) A stale card spec: `_apply_core_to_basket` re-plans from live rows at Accept. (2) The stop hold
(C27): the blocked part is already excluded from the shortfall (`sleeve_short_blocked_ils` 4,549 of 14,396).

**Fix (owner's choice, "Swap contents, keep size").** `plan_realign(keep_size=True)` sizes the basket to
max(target, what the core region holds). `_core_plan` passes it while a sleeve the app may buy is unfunded and no
longer defers off-basket names. The card says the core keeps its size and that "Fund all sleeves" moves money into
the sleeves. A core under its target is unchanged.

**Tests.** `test_pr150_the_core_realign_keeps_its_size.py` (4). `test_c27_...::test_a_sleeve_the_app_can_buy_still_has_first_claim`
encoded PR 60's deferral; rewritten to D135. Full Postgres suite: 2,980 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-pr150-core-realign-keeps-size.ps1` (`-Since` for the ledger loop check). Local build
(Postgres, `REQUIRE_AUTH=true`, VTI/QQQ/XLE/XLF, a 30% QQQ sleeve short, core Diversified Global Growth): PASS 5 FAIL 0
SKIP 1 (no accept yet); after Accept, XLE and XLF swapped into the basket and cash unchanged (0 -> 0). Seen on the
same run, and the same on main: a ticker both a sleeve and the basket hold (QQQ) is bought into the core leg, so the
sleeve then reads over -- pre-existing, not this PR; the owner's sleeves share no ticker with his basket. Production
before the merge: no core card on Today since PR 149 (the core grew to 49%), so section 1 SKIPs. Production after (5e23da8, 07:01 UTC, read in the signed-in app): PASS 5 FAIL 0 SKIP 1 --
the card swaps COMT, UGA, USO, XLE, XLF (₪6,694) into the basket, ₪14 tax, no step to cash, "keeps its size" on the
card. Owner accepted at 07:41; DBMF funded 07:42; by 07:44 no cash-card buy of anything the realign sold.

## PR 149 — a stop-held sleeve's share goes to the core, not to cash (D127 made true)

**Report.** Owner, 2026-10-25 08:11 (screenshot of My mix: Cash 23.8% / 0.8%, both sleeves 0%): "Why do I have so
much cash and none in my sleeves?"

**Root cause (seen on production, 31a2d00).** `/recommendations.book_target`: `held_back = {"SOXL": 0.23}`, target
Cash 0.2376 against a deliberate reserve of 0.0076; cash held ₪4,699 of ₪19,778 (23.8%). The SOXL sleeve is on a
stop hold since the 10-23 05:45 stop-out. `book_target.compose` parks every hold's cut in Cash -- PR 75's design for
a take-profit hold, which waits for a lower price to buy the same ticker back. A stop hold has no price that ends it,
so the cash waited on a signal with no date. PR 86 caps the reserve at the cash that exists, and the cash existed
because the reserve kept it: a loop that looks right from inside. D127 (10-23, owner: "Into the core") said
`book_target` "already gives that share to the core"; it did not. Reproduced:
`test_pr149_a_stop_held_share_goes_to_the_core.py` fails on main (`held_back` SOXL 0.2026).

**Ruled out.** (1) The cash being unspent proceeds of an unexecuted Accept: the ledger shows every redeploy and
realign leg recorded, and target Cash equals held Cash. (2) The leveraged ceiling (C24): `ceiling_cut` is empty,
2x/3x chosen 23% < 44%. (3) The DBMF sleeve: it is a separate cause -- a cold-start sleeve is funded only from
"Fund this sleeve" by design (heads-up `rec_5aa348`), so its 40% sits in the oversized core, not in cash.

**Fix.** `book_target`: a STOP hold still cuts its ticker's target (no buyer may buy it), but its share is no longer
returned as `held_back`, so the core takes it. Take-profit holds still park cash. `compose` is unchanged.

**Blast radius.** Every reader of `held_back`: the shared funding ledger's reserve, the cash card's reserve and the
held-cash card. With no take-profit hold, they reserve nothing; cash above the trigger is offered to the core like
any other cash. The held-cash card for a stop no longer appears (it offered "keep / buy back / redeploy" for money
D127 says is not the sleeve's).

**Tests.** `test_pr149_a_stop_held_share_goes_to_the_core.py` (3: the stop gives its share to the core; NOT CHANGED,
a take-profit hold keeps its cash; `compose` unchanged). On main: 1 failed (`held_back` SOXL 0.2026). Full Postgres suite: 2,976 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-pr149-stop-held-share-to-core.ps1`. Local build (Postgres, `REQUIRE_AUTH=true`, a fired
and accepted SOXL stop): PASS 6 FAIL 0 SKIP 0. Production before the merge (read in the signed-in app; no agent key on
this machine, A2): section 1 would FAIL, `held_back` SOXL 0.23. Production after (b47ae10, 06:40 UTC, read in the signed-in app): PASS 6 FAIL 0 SKIP 0 -- SOXL parks nothing, target Cash
0.76% = the reserve, core_pct 49.2%, the plan still shows SOXL 23%, no card buys SOXL.

**Also found (not fixed here, BACKLOG C30).** The core realign and the cash redeploy undo each other while sleeves
are unfunded: `rec_f6f017` was accepted 7 times 10-23..10-25.

## D134 — commodities live inside the core; the 10% carve-out is a setting, default 0

**Why.** Owner, 2026-10-24 (screenshot of My mix: a "Commodities 10.8% / 10.0%" row beside the core): "I want to
remove the commodities from my mix, it should be considered as part of the sleeves/core and not as stand alone";
chose "Inside the core". PR 71 (2026-09-22, "10% carved from core") carved the objective table's Commodities weight
out of any core that names none.

**What.** `commodities_carve_out_pct` (Card thresholds, 0-50, default 0; 10 restores PR 71). `book_target.compose`
and the core-basket check (`measured_assumptions`) read it. My mix folds commodity holdings into the core row unless
something is carved out (sw iw-v76). On the owner's book (core Diversified Global Growth, Equities only), UGA, COMT
and USO become off-basket: the core card offers to move them; nothing sells by itself.

**Verified.** `test_d134_commodities_live_inside_the_core.py` (3). First gate: 3 failed -- PR 71 tests asserting the
10% carve-out (two rewritten to the new default; the "a held commodity is never sold back" test now runs with the
setting at 10). Full Postgres suite: 2,973 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-d134-commodities-inside-the-core.ps1`. Measured after deploy below.

## PR 146c — the goal projection is kept for the same inputs (146b's smoke FAILED)

**Incident.** 146b deployed (b951765); its smoke: PASS 4 FAIL 1 -- `goal_projection` median still 250 ms. Root cause
(observed live): the goal verdict was goal-mode but NOT current -- solved (06:21 / 09:21 UTC) for the sleeves
`btm_vol_target_tqqq` 40% + `btm_trend_soxl` 23%, while the plan now holds `btm_trend_soxl` 23% + `div_dbmf` 40%
(the owner swapped the TQQQ sleeve for DBMF that day). `goal_story_active` therefore returned False, and Today showed
the older "You're behind -- add a monthly contribution" card, which needs the projection. 146b changed nothing on
this book; its smoke tested "verdict mode is goal", which is not "the verdict is current". No behaviour regressed
(146b only skips work the card does not read).

**What.** `_goal_levers` keeps its answer for exactly the same inputs (no rounding: the card and /plan/projection
still quote one median), a 32-entry bounded cache, copies out. Inputs move only on a price refresh or a deposit, so a
warm Today skips the search. The 146b smoke now SKIPs when the behind card is on Today.

**Verified.** `test_pr146c_the_projection_is_kept_for_the_same_inputs.py` (2): same inputs -> identical numbers to the
uncached search, second call >10x faster; any input change searches again; callers cannot edit the kept answer; the
cache stays bounded. Full Postgres suite: 2,970 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-pr146c-projection-kept.ps1` on 19cfbda: PASS 4 FAIL 0 SKIP 0 -- `goal_projection` median 15 ms (was 250; the behind card is on Today, so this is the kept answer); Today server time median 254 ms (was ~505).

## PR 146b — Today skips the behind-your-goal projection while the goal story owns the goal

**Root cause (measured).** PR 146a on production (6b56882), five warm reads: `goal_projection` median 250 ms of a
~0.5 s Today. `_goal_levers` (a Monte-Carlo bisection) measured 220-325 ms locally on the same inputs: it is the
whole stage. Its only reader is the behind-your-goal card, which stands down while a fresh goal-mode verdict owns the
goal (PR 92). *Corrected by 146c:* the claim that production's goal story owned the goal was inferred from a
goal-mode verdict and was wrong -- see 146c. Ruled out:
`compute_goal` / `portfolio_stats` (DB reads, a few ms in the local run) and `goal_story_active` (one row). Silent
because the result was simply unused; nothing measured the stage until 146a split it.

**What.** `goal_story_active` is asked first; the standing order, the goal, the stats and the levers are computed only
when the older card speaks. No card changes.

**Verified.** `test_pr146b_the_unused_projection_is_not_computed.py` (2): owned -> `_goal_levers` never runs;
not owned -> it runs once. Full Postgres suite: 2,962 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-pr146b-today-skips-the-unused-projection.ps1` on b951765: PASS 4 FAIL 1 (goal_projection 250 ms) -- the incident 146c records and fixes.

## P17 measured: no stock ranking beats SPY; rotation is not built (D133)

Production a456a2c, `GET /strategies/round2/stocks/{key}/measure?sleeve_pct=15`, 10 years to 2026-10-23, SPY 15.35%/yr
and QQQ 20.28%/yr on the same engine: S2 Quality Momentum 5 13.75 (selection edge -4.64, worst drop 36.8%, book at
15%: 24.7 -> 24.3%/yr); R1 30-day momentum 9.58 (book at 25%: 21.9); R2 12-month + 30-day filter 10.96 (-7.43; 23.7);
R3 Quality Momentum + 30-day filter 9.33 (-9.06; 23.8); S1 9.24 (-9.15; 23.6); S3 8.54 (-9.85; 22.8). None passes
the gate or beats SPY; every one lowers the book. By D133's pre-registered rule live rotation is not built; P17 is
parked. P17a smoke: PASS 5, FAIL 0, SKIP 0.

## P17a — three more stock rankings, held against SPY, sized 15/25/30 (D133); P20 parked

**Why.** Owner, 2026-10-24, on P17: "Test other rankings first". Measured on production before building rotation
(10 years to 2026-10-23, `GET /strategies/round2/stocks/S2/measure`): Quality Momentum 5 13.75%/yr vs QQQ 20.28%,
selection edge -4.64%/yr, worst drop 36.8%; at 15% of the book 24.7 -> 24.3%/yr, worst drop -3.0 points.

**What.** Pre-registered R1 (30-day momentum, top 10), R2 (12-month momentum + 30-day filter, top 10), R3 (Quality
Momentum + 30-day filter, top 5); engine option `recent_filter_days`. Every round-2 stock measurement carries
`tests.vs_spy` (SPY held on the same engine; not part of the gate's pass) and takes `sleeve_pct` 15/25/30 for the book
effect. P20 parked with P6 (no TASE price source; no dual-listed name held).

**Verified.** `test_p17a_more_rankings_vs_spy.py` (6). Full Postgres suite: 2,960 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-p17a-more-rankings-vs-spy.ps1`. The measurements follow below.

## PR 146a — Today's first stage timed in four parts (measure before changing anything)

**Why.** Production, 2026-10-24, five warm reads of Today: ~0.5 s of server time (curl ~0.9 s with ~0.25 s round
trip; one cold read 2.1 s). `holding_verdicts` was 268-323 ms, but that mark timed everything from the first query to
the verdicts, so the cost could not be attributed.

**What.** The stopwatch now marks `load`, `book_target`, `allocation_cards`, `goal_projection`, then
`holding_verdicts`. No behaviour change; the fix (PR 146b) follows the measurement.

**Verified.** `test_pr146_today_is_timed_in_parts.py`. Full Postgres suite: 2,955 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-pr146a-today-timed-in-parts.ps1` on 6b56882: PASS 4 FAIL 0 SKIP 0 -- medians: goal_projection 250 ms, strategy_signals 80, reconcile_and_filter 45, war_room 38.

## C13, C17, C28 — small fixes

**C28 (proven live, 2026-10-24 `GET /rules`).** Every rebalance band's note was the suggestion's sentence stored at arm
time while its status measured the live plan target: QQQ "7.2%" vs live 12.3%, VTI 26.6% vs 19.7%, VXUS 8.9% vs 9.8%,
SMH 3.9% vs 7.4%. Silent because a note is free text nothing re-checks. Now `band_note_now` re-words the generated
sentence from the live target whenever the rules list is read (no target -> says so); a hand-written note is kept.
**C17 (reproduced in tests).** A refused Accept answered 400 with `result["error"]` only, dropping the refusal's
`reason` (the sleeve size that would work), its funding sentence and its legs; every Today alert shows `detail`.
`refusal_text` puts all four in the detail. **C13.** The funded-sleeve executor's unspent-leg refund now has a test
(an unpriceable leg is skipped and credited back; cash conserved).

**Verified.** `test_c13_c17_c28_small_fixes.py` (5). Full Postgres suite: 2,959 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-c28-band-notes-and-refusals.ps1` on 33a7122: PASS 6 FAIL 0 SKIP 1 -- SMH 7.4, VXUS 9.8, VTI 19.7, QQQ 12.3: every note = the live target; the SKIP is C17/C13 (tests only).

## A3r — one exit per holding: the protection manager (D132)

**Why.** Live 2026-10-24 (`GET /rules`): 43 rules, 39 active. VTI, VXUS, QQQ, SMH, XLE, COMT, USO, UGA, UGL and BIL each
carried a fixed stop ~8% below the price when armed, a 10-17% trailing stop and a take-profit; TQQQ a fixed stop, a 20%
trail and a +50% take-profit. Their notes show five generators arming independently (rule suggestions "Caps downside",
"Locks in gains", "Takes some off the table"; holding review; uptrend alert). The A1 replay put the remaining drag on
these trails. Owner, 2026-10-24: core funds "Bands + book guard only"; sleeve / 2x-3x holdings one exit "From measured
volatility"; take-profits "Drop them".

**What.** `protection_manager`: roles (core = held, in no sleeve, not 2x/3x; sleeve = a sleeve's tickers or a 2x/3x
fund); `plan_changes` (pure): core -> every exit deleted (switched-off ones too: the 3-day re-arm would return them);
sleeve -> one trailing stop at k x monthly volatility (250 sessions of log returns x sqrt 21; clamped 5-60%), the rest
deleted; no history -> left as is. Measured on the goal preview (now returning the amount at the bar) at k = 2, 3, 4;
the most at the bar inside the halving limit wins. Nightly job `protection_manager` 05:40 UTC, `GET/POST
/plan/protection[/refresh]`. One Today card `rec_protection_one_exit` (apply `protection_plan`): Accept deletes,
re-levels and adds, writes a rule event each, refuses whole if any rule moved; shown only while the rules are the ones
measured; the retune card is hidden beside it. Generated cards and rule suggestions no longer arm an exit
(`filter_generated`, `filter_suggestions`).

**Verified.** `test_a3r_one_exit_per_holding.py` (8): the plan per role; clamping and nothing-to-change; the volatility
measure; the generator and suggestion filters; refresh -> card -> Accept end to end (k=3 chosen over k=4, which breaks
the halving limit; one TQQQ trail left; 5 deleted + 1 edited events; the card goes); a moved rule refuses whole; a real
measurement on the goal model. Four older tests asserted that generated cards arm stops (holding review, trend card,
suggestions) and were rewritten to the new rule. First gate: 5 failed -- those four, and the event-loop guard catching
the volatility fetch nested in an async function (moved to module level, offloaded). Full Postgres suite: 2,954
passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-a3r-one-exit-per-holding.ps1` on 0cdcc54: PASS 4 FAIL 0 SKIP 1 before the first measurement; after `POST /plan/protection/refresh` (15:10 local, owner: "run it now"): PASS 9 FAIL 0 SKIP 0. Measured: 9 core, 2 sleeve/2x-3x (TQQQ 17.2%, UGL 16.8% monthly vol); 2x chosen: at the bar 24,159 -> 24,788 (3.6 -> 4.0%/yr), median 27,224 -> 32,427, goal chance 0.1 -> 9.9%, halving 0.0 -> 8.6% (limit 30%), worst-5% 15,218 -> 11,895; 3x and 4x measured lower at the bar with more halving. Card: remove 31 rules, set 2 trailing stops (TQQQ 20 -> 34.5%, UGL 12 -> 33.5%). Owner's decision pending.

## D-1 — a read-only key for the scheduled production smoke (D131)

**Why.** Owner, 2026-10-24 (D-1): a daily production smoke at 08:30 Israel time, message on FAIL only. Its key runs
unattended every day; the only key was the agent key, which acts as the owner and can accept cards and change rules.

**What.** `SMOKE_API_KEY` (config `smoke_api_key`), sent as `X-Agent-Key`: GET/HEAD act as the owner, anything else
is refused 403 "the smoke key is read-only" (`require_role`, before the agent-key check; constant-time compare). The
principal keeps the owner's role because `acting_user` writes the principal's role onto the user row. Equal to the
agent key, it is ignored. The scheduled task's cloud environment holds it as `IW_SMOKE_KEY`.

**Verified.** `test_d1_the_smoke_key_only_reads.py` (4): it reads Today, the optimiser, rules and the portfolio; a POST,
PUT and DELETE (accept, evaluate, plan, position, optimiser refresh) are refused 403; the agent key still writes; a
wrong key is 401; set equal to the agent key it does not make the agent key read-only. Full Postgres suite: 2,944
passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-d1-read-only-smoke-key.ps1` on 265b4c6: PASS 3 FAIL 0 SKIP 1 (IW_SMOKE_KEY lives on the cloud environment). Scheduled task "Daily production smoke" created: 08:07 Israel time daily, read-only, messages on FAIL only; first test run fired 2026-10-24.

## C29 — "Your book vs the S&P 500": one card, the measured changes ranked by the amount at the bar (D130)

**Why.** Owner, 2026-10-24: the book beats SPY at the bar in only "4.2%" of cases; "I would expect a recommendation
card that reviews my portfolio and says what I need to add/remove/edit"; chose "One card, ranked options". Root cause
of "no card" (live, 808b000): `book_optimizer.optimize` and its card ranked by goal odds, which read 0.1-1.2% for every
book on this goal, so no step passed `optimizer_min_step_pts` and Today said only "No sleeve change we can measure
lifts your goal chance much above 0.3%" (12 candidates). Ruled out: no candidates (12 were scored), a halving breach
(none was rejected for it).

**What.** `score_books` rows carry `amount_at_confidence` (rules as armed), `roi_at_confidence_pct` and SPY's
`benchmark`. The optimiser ranks each step by the amount added at the bar (+2% of today's, A2r's bar), falls back to goal
odds only for a row without an amount, measures the all-core book, and stores a `review`: every single change from the
book as held that adds 2% within the halving limit, the combined set, and the protection retune on the held book, best
first (top 5). The card "Your book vs the S&P 500: X%/yr vs Y%/yr at your 65% bar" lists them with each one's amount,
return and halving; Accept takes `?choice=oN` and runs the option through `sleeve_move` (sells nothing) or
`frontier_rules` (refuses if a rule moved; an option whose rule moved since is dropped from the card). Nothing to offer
-> a note with the all-core number and, below the index, that the sleeves do not earn their risk. A result stored
before C29 keeps the old card. UI: ranked tiles, one button each; sw iw-v75.

**Verified.** `test_c29_the_book_vs_spy_review.py` (9): the review ranks and filters; the optimiser ranks by amount with
goal odds flat (as live); the card's title, lines and Accept (needs a choice; o1 sets the sizes, sells nothing); the
nothing-to-offer note; no card above the index and on track; a moved rule drops the protection option; an old result
keeps the old card; the route accepts o1-o9; a real run stores the amount and the review. Full Postgres suite: 2,940
passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-c29-book-vs-spy-review.ps1` on 8f76be5: PASS 2 FAIL 0 SKIP 1 (the stored optimiser result predates the build; the review fills on the 05:10 UTC run).

**Also.** O4: the pre-push hook is installed on the owner's Mac (`/Users/eranganot/Dev/Investwise-pro`, self-test:
a rewrite of main is refused, 2026-10-24). P20 opened (relative value across two prices of one exposure, P3).

## A2r — the protection retune tries wider stops and ranks by the amount at the bar (D129)

**Why.** The 10-24 solve's retune tried 28 setups (the 15-25% book guard, its sell size and re-arm gap, pausing
take-profits); every one read 0.1% goal odds, which is what it ranked on, and none moved the amount at the 65% bar by
more than ₪300. It never tried how far the stops sit, the lever the rules review found (A1). Owner, 2026-10-24: "Widen
up to x3"; "Rank by confident amount".

**What.** `_tune_protection` adds, for every replay column with an exit (`trail` or `stop_ratio`), the setups "every
exit at x1.5 / x2 / x3" and, with more than one column, each column alone at each width (`EXIT_WIDEN_FACTORS`).
`_setup_specs` applies them (`_widen`: a trail times f, capped at 90%; a fixed stop's distance from today times f).
Never off (D115). Ranking: amount at the bar, then goal odds, then halving. Material: +2% at the bar
(`RETUNE_MATERIAL_AMOUNT_PCT`), the usual goal-odds points, or a halving breach. `changes.widen` lists each rule's new
level (`widened_levels`: a trailing percent times f; a price stop at today's price less f times its distance). The
card lists "Widen: TQQQ trailing stop 20% -> 40%", says "widen N stops (none is removed)", and quotes the amount at the
bar before and after; Accept (`apply_rules_tuning`) checks each stop is still on at the measured level, sets it, and
writes an "edited" rule event; a moved stop refuses the whole card untouched.

**Verified.** `test_a2r_the_retune_tries_stop_widths.py` (4): widening a trail and a fixed stop; the retune tries 1.5,
2 and 3, retires nothing, and its best has the most at the bar; Accept widens the measured stop and refuses one that
moved; the card lists the widened stop, quotes the amount, and its Accept sets the level (end to end). Goal/rules subset
652 passed. Full Postgres suite: 2,931 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-a2r-retune-tries-stop-widths.ps1`. Production before (`7292092`): PASS 2 SKIP 1 (the
stored solve predates the build). After deploy (`808b000`): PASS 2 SKIP 1 (the solve stored at 06:21 UTC ran on A1's build); measured after the next solve.

## A1 — the goal model replays a fixed stop as a one-time sale; the goal is held against SPY (D128)

**Root cause (observed, 2026-10-24 on `2e86e36`).** The stored solve's rules replay showed the TQQQ vol-target sleeve
out of the market 95.6% of the time (3.65 exits a year) and the SOXL trend sleeve 88.3% (6.28), with its rule list
reading "stop_loss TQQQ (1% below the peak)". `rules_spec` turned a price-mode stop into a trail of `1 - level/price`:
TQQQ's stop at 65.73 with the price at 66.29 became a 0.84% trailing stop applied for five years (the sleeve's
`trail` = 0.0084; SMH's 502.65 stop at 527.20 a 4.7% trail). A fixed stop sells once and does not move up.
**Ruled out:** a stale price (66.29 was the live quote); the trailing stops (TQQQ 20%, QQQ 10%, SMH 11% -- all wider).

**Fix.** `rules_spec` emits a price stop as `stop_ratio` (level over today's price, the highest wins);
`paths.simulate_rules` sells the column once when its path crosses it and marks it spent. Every place that copies a
sleeve's exit spec carries `stop_ratio` (the retune, the per-rule comparison, its "covered" check).

**SPY (owner, 2026-10-24).** `load_context` fetches SPY; `prepare` returns its ILS daily returns on the solve's
calendar (`bench_ils`); `_benchmark_tail` re-centres them on the US-equity drift and labels it "the S&P 500 (SPY)".
VTI's column stays the fallback when SPY has no history.

**Verified.** `test_a1_a_fixed_stop_sells_once.py` (3): a price stop is a level, not a trail; on the same paths a
fixed stop exits at most once while a trail at the same distance exits again and again; the benchmark is SPY when the
solve has it. Goal/rules subset 649 passed. Full Postgres suite: 2,927 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-a1-fixed-stops-and-spy.ps1`. Production before (`aa575b0`): PASS 2 SKIP 1 (the stored
solve predates the build). After deploy (`7292092`): PASS 2 SKIP 1 (the solve stored at 07:12 predates the build). **Measured on the solve of 06:21 UTC
(`808b000`, triggered when the owner deleted the TQQQ 65.73 stop): PASS 6 FAIL 0 SKIP 0.** Price stops read "sells once at"; the
TQQQ sleeve out of the market 68.5% of the time (was 95.6%), 2.7 exits a year; SOXL 80.2% (was 88.3%), 5.0. At the 65%
bar: the book 4.2%/yr with rules (₪25,025, halving 0.8%), SPY 8.0%/yr (₪30,313, halving 0.1%), the book without rules
11.0%/yr (₪32,576, halving 58.8%). The TQQQ sleeve's tightest exit is now QQQ's 10% trailing stop; held tickers with a 10%
trail sit out 27-52% of the time. A2r's search runs on the next solve. Opened: A2r (the retune tries stop widths), A3r (one
exit per holding, a deterministic protection manager).

## C16 — a top-up routed to the whole-plan funder asks it first (a guard)

**What.** PR 137 made the sleeve-drift top-up preview the funder before offering Accept, but only for `fund_sleeve`
(one sleeve wants the ticker). When two sleeves want it, `_fund_action` routes Accept to `fund_plan`, and that card
offered Accept without asking -- the same shape as PR 137. It now previews `fund_plan(dry_run=True,
honour_holds=True)`, the call Accept makes; a refusal turns the card into the same held-back heads-up.

**Inferred, not observed** (owner, 2026-10-24: "ship it as a guard"). The live book has no ticker two sleeves want, and
in tests a sleeve shares a ticker only when it follows a live signal, so the route and the funder's answer are forced
in the test, as PR 137's does. `test_c16_the_whole_plan_top_up_asks_first.py`: the refused case fails on `2e86e36`
(1 failed, 1 passed) and passes with the guard; PR 137's four tests unchanged. Full Postgres suite: 2,924 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-c16-whole-plan-top-up-asks-first.ps1`. Production before (`2e86e36`): PASS 2 FAIL 0
SKIP 2 (no top-up card of either kind today). After deploy (`aa575b0`): PASS 2 FAIL 0 SKIP 2 (no top-up card of either kind today). Also: P19 parked (owner, 2026-10-24).

## PR 145 — hygiene: smoke-all is read-only, the gate is Postgres, the hook ships with an installer

**What.**
- **`smoke-all.ps1` no longer writes.** Section 5 POSTed `/rules/evaluate`, so every run fired rules and un-latched them
  (its own section 6 comment records a "deadlock" that was the script's write). It now reads the rule check the
  30-minute price job records (`push/status` -> `scheduler.history.price_refresh.last_result.rules`, PR 143).
  `test_pr145_the_smokes_are_read_only.py` fails any smoke that POSTs/PUTs/DELETEs, except dry runs and compute-only
  endpoints (ask, whatif, risk, performance, frontier preview / rule-impact, m2m); the smokes from before PR 139 that
  refresh a cache or act on the book are listed as frozen legacy, and smoke-all gets no exception.
- **V3:** `test_dismissed_recommendations_are_counted_and_restorable` dismissed the first card, which could come from
  live market data (rate-limited, so the second build did not rebuild it), and returned early on an empty Today -- a
  silent pass. It now dismisses the concentration trim the one-holding book always gets, and asserts it exists.
  Three runs: 4/4 each.
- **The gate is Postgres** in DEVELOPMENT.md, CLAUDE.md and BACKLOG O6 (they said "full local SQLite + Postgres").
- **The pre-push hook** (`scripts/ops/pre-push`, already checked in) gets `scripts/ops/install-pre-push.sh`, which
  installs it and self-tests that a rewrite of main is refused (run on a throwaway clone: refused). BACKLOG O4.
- OPERATIONS.md records the owner's 2026-10-23 backup confirmation (A3) and the redis-volume deletion (A5); a restore
  test is still to do. **V1 / V2** voided (the screens were rebuilt since); the QA files stay in `qa/`.

**Not done (from plan §4.7):** making the tests themselves default to Postgres when a URL is set -- they already
use `DATABASE_URL` when it is set, and the gate scripts set it, so nothing changes in practice.

**Verified.** 3 new tests; the read-only guard fails on `dc4aa1d`'s `smoke-all.ps1` (it POSTs `/rules/evaluate`).
`smoke-all` with the change against production: 22 passed, 3 failed (Gemini credits), section 5 "rule check ran
(newly triggered: 0)". Full Postgres suite: 2,922 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-pr145-hygiene.ps1`. Production before (`dc4aa1d`): PASS 4 FAIL 0 SKIP 0 (it checks the
recorded rule check smoke-all now reads, and that Today still builds; this PR changes no app code). After deploy (`2e86e36`):
**PASS 4 FAIL 0 SKIP 0**; `smoke-all` (now read-only) 22/3 (Gemini credits).

## C27 — money a stop-held sleeve cannot use is no longer frozen out of the core (D127)

**Reported** (owner, 2026-10-23 23:50): "Currently I have two triggered rules but no recommendation on how to act."

**Root cause (observed on `332deff`).** The two rules are rebalance bands on QQQ and SMH, both shown as heads-ups with
`apply: none` ("the plan has nothing over target to fund it and no cash above the floor").
- The SOXL stop (10-23 05:45) left a stop hold that, since PR 141, blocks every 2x/3x fund. `book_target` gives the
  share the blocked sleeves cannot use to the core: core 37% -> 58% of the book (`core_pct` 0.5793; planned sleeve
  targets TQQQ 28.4 / SOXL 23 / QQQ 11.6, of which only QQQ and TQQQ's held 17.4% remain as sleeve targets).
- The core (Diversified Global Growth) is 25% QQQ and 15% SMH, so their plan targets rose from 7.2% / 3.9% (the values
  in the rules' notes) to 26.1% / 8.7%; QQQ (11.6%) and SMH (4.3%) fell below the bands without moving.
- `_core_plan`'s PR 60 deferral reserved every off-basket holding (GOOGL ₪1,752, XOM ₪922, XLE ₪475, BND ₪314, BIL ₪41,
  UGL ₪6) because "your sleeves are about ₪6,728 short". That ₪6,728 is the SOXL sleeve (23 points, ~₪4,550) plus the
  TQQQ part of the vol-target sleeve (~₪2,180): exactly the purchases the stop hold refuses. So the core card could
  only spend ₪455 of cash on QQQ, and the bands, measuring cash above the floor, had nothing.
- **Ruled out:** a price move (QQQ and SMH unchanged; the targets moved); a failed job (`degraded` empty); the PR 148
  ceiling (2x/3x at 17.4%, under 44%); muted cards (the hidden list holds neither band).
- **Why silent:** each card was right by its own inputs; the two disagreed about where the blocked money belongs.

**Fix.** The deferral subtracts the part of each sleeve's gap that sits on a stop-held ticker
(`sleeve_occupancy` now emits `target_by_ticker`); the core card reports `sleeve_short_ils` and
`sleeve_short_blocked_ils`. Owner decision (D127): "Into the core". With the live book that lets the core card sell the
off-basket names and buy the basket (QQQ, SMH, ...), each leg and its tax shown before Accept.

**Verified.** `test_c27_a_blocked_sleeve_does_not_freeze_the_core.py`: the live shape (a fired SOXL stop on two 2x/3x
sleeves, GOOGL off-basket, Diversified Global Growth core) reserves GOOGL on `332deff` and sells it with the fix; with
no hold an unfunded sleeve keeps first claim. Core/card/sleeve subset 438 passed. Full Postgres suite: 2,919 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-c27-blocked-sleeve-frees-the-core.ps1`. Production before (`332deff`): **PASS 3 FAIL 3**,
the gap itself (no blocked figure; holdings reserved with nothing buyable; QQQ and SMH bands with nothing to execute).
After deploy (`dc4aa1d`): **PASS 6 FAIL 0 SKIP 0**: sleeves short ₪6,728, of which a stop hold blocks ₪6,724; nothing
reserved; the core card now sells GOOGL ₪1,752, XOM ₪922, XLE ₪475, BND ₪314 and buys QQQ ₪2,866 and SMH ₪875 (tax ~₪9),
so the QQQ and SMH bands have a trade; SOXL on hold, no 2x/3x buy. Re-run 2026-10-24 04:36 UTC: 6/0/0. Left: C28, the
band notes still quote the target from when they were armed.
## C24 — the target mix manages the 2x/3x sleeves to the ceiling; the excess is in the core (D125)

**Why.** PR 148 stops every buy at `leveraged_ceiling_pct` (44), but the target mix still summed the sleeves as chosen.
Live 10-23 (`df23a17`): planned sleeve targets TQQQ 28.4% + SOXL 23% (+ QQQ 11.6% from the vol-target sleeve's live
split) = 51.4% in 2x/3x funds, so drift, the Plan tab and the `max_weight` caps measured against a share no buyer
would reach.

**What.** `leveraged_ceiling.cap_targets` scales the 2x/3x tickers' summed targets pro rata to the ceiling;
`sleeve_service.all_sleeve_targets` applies it by default (`capped=False` is what you chose). Every reader sees the
capped weights: the book target (the core is the remainder, so it gets the excess by construction), sleeve drift,
the `max_weight` caps armed on the next sleeve change, contradictions. `book_target` reports `ceiling_cut`;
`/plan/sleeves` reports `leveraged_ceiling` {ceiling, chosen, managed, cut}; the Plan tab sleeve card says "set to X%;
your ceiling is 44%, so they are managed to 44% and the other N points are managed in the core", and its "not holding
it yet" shortfall no longer counts the capped part. Shell `iw-v74`.

**Verified.** 4 tests (`test_c24_the_target_mix_respects_the_ceiling.py`). Sleeve/mix/drift subset: 663 passed, 4 failed, every one a
test whose sleeve put more than 44% in TQQQ (two `max_weight` re-level tests, a two-sizes test, a monkeypatched
`all_sleeve_targets` without the new keyword); they now run their mechanics with the ceiling off and pass. Note: the
`max_weight` caps armed on the next sleeve change follow the capped targets. Full
Postgres suite: 2,911 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-c24-target-mix-ceiling.ps1`. Production before (`df23a17`): PASS 2 FAIL 1 (no
`leveraged_ceiling`: the build before). After deploy (`1f2c790`): **PASS 8 FAIL 0 SKIP 0**: 2x/3x managed at the ceiling; `ceiling_cut` 0.074
(TQQQ 0.041, SOXL 0.033) = chosen - managed; target sums to 1.0; shell iw-v74; only 2x/3x cut. PR 148's smoke 8/0/0.

## C26 — the goal is held against a US stock index fund (D126)

**Why.** Owner, 2026-10-23, reading PR 138b's live note ("lower your target return from 30%/yr to 3.7%/yr"): with
beat-the-market sleeves the bar is the S&P, so a 3.7%/yr target is no answer and the card gets ignored. The same 3.7%
was on the actionable "Set a target this book can reach" card, whose Accept would have set the target to it.

**What.** `frontier_service.goal_solve` measures `_benchmark_tail`: a 100% VTI book (`us_equity`) on the solve's own
history paths (same re-centred drift, seed and blocks, deposits, deadline, bar; no cash, no rules). Stored as
`benchmark` {amount, return at the bar, median, odds, halving, and the book's own history-basis amount beside it}.
`below_benchmark` / `benchmark_line` are the one test and the one sentence: below the index, no target card and no
"aim for N%/yr" in the goal cards' why, and the optimiser note says the book is not beating the index instead of
offering a lower target; at or above it, the target lever stands and says the book is ahead. A solve stored before
this build has no `benchmark`, and nothing changes until the next one. Merged with PR 138c: its "one lever" wording now
switches only when the note names a lever ("What would close the gap"), not on the index sentence alone.

**Verified.** 5 tests (`test_c26_the_goal_is_held_against_the_index.py`): the solve's benchmark, seeded and paired;
no comparison without an index column; the sentence both ways; Today's target card suppressed below the index and
offered above it (end to end through `/recommendations`); the note. Goal/frontier/optimiser subset: 180 passed. Full
Postgres suite: 2,900 passed, 0 failed.

**Smoke.** `scripts/smoke/smoke-c26-goal-vs-the-index.ps1`. Production before (`eac1df4`): PASS 2 FAIL 0 SKIP 1 (no
benchmark on the stored solve: the build before). After deploy (`332deff`): **PASS 2 FAIL 0 SKIP 1** -- the stored solve (13:43 UTC)
predates the build. PR 138b's smoke on the same build 7/0/0. **Measured after the 04:10 UTC solve (2026-10-24, `dc4aa1d`):
PASS 5 FAIL 0 SKIP 1.** At the 65% bar: the book 4.5%/yr with the rules armed (₪25,343 by 2031); VTI on the same paths
7.9%/yr (₪30,104; halving 0.1%); the book on plain history, rules off, 11.0%/yr (₪35,144; halving 54.9%). No target
card below the index; the note says the book is not beating it. SKIP: the solve found no deposit or deadline lever.
## PR 138c — the goal note no longer calls the halving limit "the one lever left" beside another lever

**Observed** on production `eac1df4`, the first read of PR 138b's note: "... Changing that limit is the one lever left,
and it is yours. What would close the gap: lower your target return from 30%/yr to 3.7%/yr ...". The first sentence was
written when the halving limit WAS the only lever shown (PR 136b); PR 138b added a second without touching it. Now, when
the note names a lever, the sentence reads "Changing that limit is one lever, and it is yours."; with no lever measured
it is unchanged. Words only.

**Verified.** `test_the_note_does_not_call_the_halving_limit_the_only_lever_when_it_names_another` builds the card end to
end from a stored result: fails on `eac1df4` (1 failed, 3 passed), passes with the fix. Full Postgres suite: 2,896 passed, 0 failed.

**Smoke.** `smoke-pr138b-goal-note-names-levers.ps1` section 1 now fails a note that does both. Production before
(`eac1df4`): **PASS 6 FAIL 1**, the new check (the observation). After deploy (`e2e0ea5`): **PASS 7 FAIL 0 SKIP 0**; the live note now reads "... Changing that limit is
one lever, and it is yours. What would close the gap: lower your target return from 30%/yr to 3.7%/yr ..." (C26
replaces that lever with the index comparison once a solve runs on its build).
## PR 148 — no app buy takes the 2x/3x funds past 44% of the book (D125)

**What.** `leveraged_ceiling_pct` (Card-thresholds sheet, default 44, 0 = none; owner 2026-10-23 "44% (Recommended)")
caps the share of the book in 2x/3x funds (`strategy_profile.GEARED`, without the -1x PSQ/SH). New module
`app/services/leveraged_ceiling.py` holds the one arithmetic (headroom = ceiling x NAV - 2x/3x held):
- **Planners clip.** `_fund_sleeve` and `fund_plan` (one headroom shared by every sleeve, spent down in order) scale
  their 2x/3x legs to the headroom; a sleeve with nothing left is `held_back` with `refused: LEVERAGED_CEILING`; the
  preview's message names what the ceiling left unbought. Replacing the book with a basket over the ceiling is refused.
- **Executors refuse before the first sale** (`assert_within`, netting 2x/3x sold in the same trade): funded sleeve,
  buy_funded, fee swap; the cash card skips a leg that does not fit (like a stop hold).
- **The writer backstops.** `buy_into_book` refuses an app buy that crosses the ceiling; `recording=True` (your
  Holdings > Add) never is. An executor that checked passes `ceiling_checked=True`: mid-trade its sales are off the book
  and their proceeds not yet in cash, so NAV measured in the writer is low by the sale (found by
  `test_fund_my_sleeves_stops_the_2x_3x_part_at_the_ceiling`: the backstop refused a clipped plan at "67.8%").
- **Today.** A 2x/3x buy that does not fit is dropped and listed under hidden cards as `blocked` with the reason; a
  cash card's 2x/3x legs are clipped; your own rule's card stays and says it is over. Over the ceiling, one HIGH card
  trims the largest 2x/3x holding by the excess (`apply: trim`). `OverCeiling` is a `HeldBack`, so Accept returns a 400.
- `GET /plan` lists `leveraged_funds` (what the ceiling counts).

**Not done (C24).** The book target still sizes the sleeves at 40% + 23%; the Plan tab and drift measure against a share
no buyer will reach.

**Live state before the merge:** 2x/3x funds are 17.5% of the book (TQQQ ₪3,467 of ₪19,820), so nothing changes on
Today today; the ceiling bites when the TQQQ/SOXL sleeves are funded again.

**Verified.** 11 tests in `test_pr148_leveraged_ceiling.py` (arithmetic, Today filter, trim card, writer, sleeve funding
end to end, an AST guard that every app `buy_into_book` caller checks the ceiling). Two existing funding tests had
geared books: they now run with the ceiling off for the mechanics they test, and the 64% test also asserts the default
stops at 44.0%. Settings count 34 -> 35. Sleeve/funding subset 605 passed before those two were updated. Full Postgres
suite: 2,902 passed, 1 failed: `test_p0_safety::test_an_unfundable_sleeve_abstains_with_a_reason` read
`chosen_sleeve_pct` 44 for a 90% sleeve -- the funder measured "what you chose" after the ceiling clipped it, so the
refusal said "You asked for a 44% sleeve". Fixed: chosen is before the clip, the shortfall is judged against the
clipped plan (`ceiling_capped_pct`), and the reason names the ceiling. After the fix: that test and the sleeve/funding
subset 622 passed.

**Smoke.** `scripts/smoke/smoke-pr148-leveraged-ceiling.ps1`. Production before (`302e279`): PASS 2 FAIL 1 (no setting:
the build before). After deploy (`09976c4`): **PASS 8 FAIL 0 SKIP 0**: the setting reads 44 and counts 18 funds (the
2x/3x set, including the -3x SQQQ; PSQ/SH excluded); 2x/3x funds under the ceiling, no trim card; Fund my sleeves
(dry run) buys 0 ILS of 2x/3x against a ₪5,257 headroom (SOXL's stop hold blocks the group, PR 141); no Today buy
past the headroom; PR 141's smoke 6/0/1. `smoke-all` 22/3 (Gemini credits).

## C18.1 — an automatic re-arm records the price it re-armed at

**Root cause (observed).** After C18 deployed, `smoke-all` section 7 failed "no trigger_price": it reads the newest rule
event, and the newest was C18's UGA re-arm (`rules_service.auto_rearm`, written with `trigger_price=None`). Ruled out: a
firing without a quote (the newest *firing*, SMH, carries 523.35); a provider fault (every firing since has a price). Two
faults: the event dropped a price it had in hand (the trail's new start), and the smoke treated a switch on/off as a firing,
so a manual pause or resume would have failed it the same way.

**Fix.** The re-arm event carries today's price. `smoke-all` checks the newest event that is a firing (not paused/resumed).
Test: `test_c18_...::test_a_stop_off_for_longer_than_the_setting_comes_back_on` asserts the price. Full Postgres suite:
2,892 passed, 0 failed. Ruff clean.

**Smoke.** `smoke-c18-switched-off-protection-comes-back.ps1` section 3 now requires a price on re-arms after
`-C181Since` (a NOTE before it). `smoke-all` against production with the fixed check: 22 passed, 3 failed (Gemini credits).
After deploy (`df23a17`): **PASS 5 FAIL 0 SKIP 1** (UGA's re-arm predates C18.1, so its missing price is a NOTE);
`smoke-all` **22 passed, 3 failed** (Gemini credits only; "no trigger_price" gone).

## PR 138b — the goal "nothing to accept" heads-up names what would close the gap

**What.** When the optimiser finds no sleeve change that lifts the goal chance, Today's heads-up said "Nothing to accept
here. The goal and the halving limit are yours to set." The levers the nightly solve had measured (a target return the
book can reach, a monthly deposit, a later deadline) appeared only as their own cards, and once one was ignored nothing on
Today said the lever existed. The heads-up now appends them in numbers from the stored solve, or says plainly that with
the rules armed no deposit and no later deadline reaches the bar. Words only: no number, card or trade changes.

**Why it was late.** Written and tested 2026-10-22 (commit `33f6d92`, branch `pr138-goal-ceiling-names-the-levers`) but
never opened as a PR; found on 2026-10-23 when every branch was checked against main. `book_optimizer.py` had not changed on
main since, so the file was taken as it was.

**Verified.** 3 tests (`test_the_goal_ceiling_names_the_levers.py`); related tests 244 passed; full Postgres suite:
2,895 passed, 0 failed. Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr138b-goal-note-names-levers.ps1`. Production before (`d9c18a5`): **PASS 4 FAIL 2 SKIP 0**,
the gap itself: the solve measured levers (target 3.7%/yr, ₪24,316) and the note names none; the action is the old text.
After deploy (`eac1df4`): **PASS 6 FAIL 0 SKIP 0**. The live heads-up now ends "What would close the gap: lower your target
return from 30%/yr to 3.7%/yr (about 24,316 by 2031, a 65% chance). With your protective rules armed the model finds no
deposit and no later deadline that reaches the bar; on the plain history basis ... about 591 a month more would." Read
live, it contradicts the sentence before it ("Changing that limit is the one lever left"): fixed in PR 138c.

## C18 — switched-off protection comes back on by itself after 3 days (D124)

**Why (owner, 2026-10-23: heads-up first, auto re-arm later; "3 days").** On 10-22 about twenty stops were found off
only when one that should have fired stayed silent. PR 140 lists switched-off protection on one heads-up; nothing brought
back a stop the owner forgot.

**What it does.** `rules_service.auto_rearm`, run by every 30-minute rule check (`evaluate_user`, after the heal):
- **Which rules.** Every stop-loss, trailing stop, profit-protect, trend break and drawdown guard that is OFF on a held
  position.
- **How long it has been off.** From its newest `paused` event (PR 140 onward), else its last update.
- **When it comes back.** Once off longer than `rearm_after_days` (Card-thresholds sheet, default 3; 0 = never), it is
  switched back on. It writes a `resumed` event by `auto` (with `off_since`, `after_days`) and a note.
- **Never one already crossed.** Its condition true now stays off: PR 138's card, never an instant sale. A trailing stop
  restarts its trail from today's price before that test (D117's rule).

**Live effect on the first check after deploy.** The one switched-off rule on the book, the UGA 17% trailing stop
(`c2abb90a`; no pause event since PR 140, so its last update decides), re-arms with its trail from today's price
(144.89 on 10-23, so a stop near 120.3).

**Tests.** `tests/test_c18_switched_off_protection_comes_back.py` (5):
- off 4 days re-arms (event by `auto`); off 1 day does not;
- a crossed stop stays off;
- a trailing stop paused after a fall re-arms with its trail from today;
- 0 = never;
- the setting is on the sheet.

Full Postgres suite: 2,890 passed, 2 failed -- both the settings-count assertion in `test_every_decision_is_a_setting.py` (33 -> 34: this PR adds `rearm_after_days`); bumped, both pass. Ruff clean.

**Smoke.** `scripts/smoke/smoke-c18-switched-off-protection-comes-back.ps1`. Production before (`d9c18a5`): FAIL 1 (no
`rearm_after_days`: the build before). After deploy (`302e279`): **PASS 5 FAIL 0 SKIP 1**: the UGA trailing stop, off since 10-20 14:21 UTC, re-armed at the 18:20 UTC check (trail restarts from today); no downside rule off past 3 days; the SKIP is honest (no switched-off rule is crossed). `smoke-all` 21/4: the Gemini 3, plus "no trigger_price" -- the newest event was this re-arm, written with no price. Fixed in C18.1.

**Also today (owner items, plan §3).**
- **PR 147.1 repair applied by the owner** (20:45 Israel time): 87 measured rows repriced, 27 estimates left as chosen.
  Production after: 27 of 400 trade rows lack a price or value (was 114). XOM's "last buy" shows (177.89, 10-21). The
  10-23 SOXL stop reads 82.11 / ₪4,027.63 with its provenance in the note.
- **A3:** backups confirmed. **A5:** the orphan redis volume deleted.
- **A6:** the pre-push hook is installed in the cloud sandbox clone (self-test refuses a rewrite of main). The owner's Mac
  installer was given.

---

## P1 — compare goals: the chance of other goals with your rules as they are (D122)

**Why (owner decision D122, 2026-10-23).** Keep the 30% halving limit and revisit the goal. Production's model: 30%/yr
(₪82,692 by end-2031) is 0.2% likely with the protective rules, 18.5% without them (halving 53.9%). The solve already
offered three levers (extra deposit, extra years, the %/yr reachable at the on-track bar); on this book with the rules
none was found and the confident %/yr was 3.7%, which says what is out of reach but not what is in reach.

**What it does.**
- **The grid.** `frontier_service._goal_grid`, inside the nightly goal solve's rules replay, prices 20 goals:
  %/yr 30/25/20/15/10 x the deadline as set or +2 years x no extra deposit or +₪1,000 a month. A "ROI on every shekel"
  target is rebuilt from the money put in (`target / (1+roi)^years`) plus what the deposits grow to at that cell's ROI.
  Each cell is replayed with the rules as they are and without them, on the same 500 paths, with its halving risk.
  Fixed-amount goals get no grid.
- **Time budget.** 120 s (`GRID_BUDGET_SEC`): cells past it are "not computed tonight", so the 600 s job limit is never
  at risk. It took 20 s on the test book.
- **On the page.** The Plan tab's goal panel gains a collapsible "Compare goals" table. Cells at or over the on-track bar
  are green; hovering shows the amount and halving risk with and without the rules. Shell `iw-v73`.

**Tests.** `tests/test_d122_the_goal_comparison.py` (4):
- each target rebuilt from the money put in;
- 40 replays on the same paths, standing orders kept;
- end to end on the PR 99 fixture: the grid is present, the own-goal cell matches the headline, and an easier goal is
  never less likely; none for a fixed amount;
- the time budget.

Full Postgres suite: **2,887 passed, 0 failed, 0 skipped**. Ruff clean.

**Smoke.** `scripts/smoke/smoke-p1-goal-comparison.ps1`. Production before (`47e9ebe`): PASS 3 FAIL 1 SKIP 3 (no grid;
shell `iw-v72`). After the deploy AND the 04:10 UTC solve (2026-10-24 04:36 UTC, `dc4aa1d`): **PASS 7 FAIL 0 SKIP 0**:
20 cells on 500 paths in 50.2 s, none skipped; own goal 0.2% vs headline 0.1%; odds rise as the goal eases in every column.

**Next (owner).** Read the table on the Plan tab and choose a goal; changing it is the Plan settings' existing goal edit.

---

## D122 / D123 — keep the halving limit; same bet measured on what sleeves hold (P16, P14)

**P16 decided (D122).** Production's model, 10-23 (`/plan/frontier`): goal 30%/yr (₪82,692 by end-2031 from ₪19,670)
**0.2%** with the protective rules (halving 0%), **18.5%** without them (halving 53.9%); required 31.9%/yr against the
book's expected 15.6%/yr at 43% volatility; outcome OUT_OF_REACH. Owner: keep the 30% halving limit and revisit the goal
(P1, next).

**P14: same bet on what the sleeves hold (D123).**

*Root cause (PROVEN: production matrix and PR 141's measurement).* `same_bet` had two tests: shared market (SOXL maps to
"US semiconductors", TQQQ to "Nasdaq-100", so 0% overlap) and the correlation of the strategies' own daily returns
(0.7804 for SOXL-trend vs TQQQ vol-target, under the 0.80 limit). The trend sleeve's time in cash dilutes the second,
while SOXL and TQQQ moved 0.95.

*Fix.*
- `sleeve_diversity.invested_returns` gives each sleeve's risk-on basket (cash legs excluded) as a daily return series,
  rebalanced daily. `measure_blocking` stores `invested_pairs` beside `pairs`.
- `same_bet` gets test 3 ("what they hold when invested moves together"), against the same limit.
- `/strategies/correlations` shows `invested_correlation`.
- A matrix stored before this (no `invested_pairs`) behaves exactly as before, until the 03:50 UTC job re-measures.
- *Effect on the live book once measured:* the Plan tab marks the two sleeves as one bet; adding a same-bet sleeve is
  refused; sleeve moves and the optimiser stop pairing them. Nothing is removed.

*Tests.* `tests/test_d123_same_bet_on_what_they_hold.py` (4). All 81 same-bet / diversity tests pass. Full Postgres
suite: **2,883 passed, 0 failed, 0 skipped**. Ruff clean.

*Smoke.* `scripts/smoke/smoke-d123-same-bet-on-what-they-hold.ps1`. Production before (`47e9ebe`): PASS 4 FAIL 0 SKIP 2
(no invested correlations measured yet; every existing same-bet pair still marked). After deploy AND the next 03:50 UTC
run: on `793dbe9` before the 03:50 UTC run: PASS 4 FAIL 0 SKIP 2 (not measured yet; every existing same-bet pair still marked); PR 144's smoke on the same build 6/0/0; smoke-all 22/3 (Gemini credits). The measured result is owed after the 03:50 UTC run. **Measured after the 03:50 UTC run (2026-10-24, `dc4aa1d`): PASS 6 FAIL 0 SKIP 0**: 120 of 153 pairs carry an invested correlation; SOXL-trend vs TQQQ vol-target: strategies 0.78, invested 0.87, a same bet; 48 same-bet pairs, each with a reason; every earlier pair still marked. PR 144's smoke: boot_check ok, 13 jobs each with a run, all healthy (6/0/0). `smoke-all` 22/3 (Gemini credits).

**P14's other half: the sleeve-plan smokes on `47e9ebe`.** 134d 17/0/0, 135a 8/0/0, 135b 5/0/1, 135c 4/1/1 → 5/0/1 after
fixing its pinned `iw-v69` check (PR 139 moved the shell to `iw-v72`; the check is now "not older than v69"), 136a 7/0/0,
136b 6/0/0. (`smoke-sleeve-plan-all.ps1` calls Windows `powershell`; on the Mac run each with `pwsh`.)

---

## PR 144 — a broken build or background job says so, on Today and on the phone (D121)

**Report (2026-10-22 review; plan §4.2; BACKLOG C23).** Nothing watched production. CI is off until 11-01 and never gated
a deploy (Railway deploys every push); a failing job was one line on `/push/status`.

**Root cause (PROVEN: live read and reproduction).**
- **9 of 13 jobs unwatched.** Production `97ac021`, 2026-10-23 15:25 UTC: the 9 nightly jobs (`nav_snapshot`,
  `strategy_signals`, `push_digest`, ...) have no history at all, and nothing would notice if they never ran.
- **Buried imports are invisible until the job runs.** The `nav_snapshot` failure class (an import inside the function,
  7 nights of 7) is invisible to import time, ruff and the suite. Reproduced by `test_a_lazy_import_that_cannot_resolve_is_found`.
- **No heads-up was ever pushed.** `evaluate_and_notify` reads `built["recommendations"]` only, so PR 143's "rules not
  checked" heads-up never reached the phone.

**Ruled out.** A broken job today (the 4 frequent jobs: `failures: 0`); a missing package on production (the self-check
found `pywebpush` missing only in the local venv; it is pinned in `requirements.txt` and production's push library reports OK).

**Fix.**
- **Boot check.** `app/worker/self_check.py` resolves every `from X import Y` inside a function of each job's module.
  `scheduler.run_boot_check()` (just before the scheduler starts) records it as the job `boot_check` (persisted, PR 143)
  and marks each job with no history `registered_at` now.
- **Heads-up on Today.** `_job_health_headsup` puts ONE HIGH heads-up on Today naming every job that is failing, has not
  succeeded in 26 h (or never, since registration), or a failed `boot_check`. `price_refresh` stays with PR 143's rule-check
  heads-up.
- **Pushes.** `evaluate_and_notify` now pushes the `rule_check` and `job_health` heads-ups, once per heads-up id per 12 h.

**Tests.** `tests/test_pr144_production_says_when_it_is_broken.py` (8):
- the buried-import reproduction;
- a guard that runs `start_scheduler` against a recording scheduler and checks the imports of all 13 real jobs;
- the boot-check record;
- the heads-up's failing, stale, never-ran and broken-build cases, and its silences;
- one push per id, with other heads-ups not pushed.

Full Postgres suite: **2,879 passed, 0 failed, 0 skipped**. Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr144-production-says-when-broken.ps1`. Production before the merge (`97ac021`): PASS 4
FAIL 2, the gap itself ("no boot_check"; "no history at all for" the 9 nightly jobs). Production after deploy (`47e9ebe`): **PASS 6 FAIL 0 SKIP 0**: boot_check ok, 13 jobs resolve; every job has a run or a registered_at; no job-health heads-up with every job healthy; the rule-check heads-up unchanged. `smoke-all`: 22 passed, 3 failed (Gemini credits).

**Still open.** Plan §4.2 part 3 (a daily production smoke as a scheduled task) waits on the owner (plan D-1).
## PR 147.1 — the ledger repair fills the old unpriced trades from what was measured

**Report.** PR 147 stopped new rows being written at price 0 / ₪0; the older ones (114 of 400 trade rows on `3b782d8`)
stayed. Owner, 2026-10-23: repair them if recommended (BACKLOG C22).

**What it does.** `ledger_repair.preview` gains `unpriced_trades`: every Buy/Sell with a quantity and price 0 and/or
value 0 that is not voided or already repriced. Each row's VALUE comes from the row itself, else from the rule event that
executed it (`cash_added_ils + tax_ils`, paired by ticker, +/-3 minutes and share count, each event used once), else
shares x the price that half hour x today's FX. Its PRICE comes from the market that half hour (`_price_at`: the 30-min
bar, else the day's close), in the ticker's own currency. MEASURED when the value came from the row or a rule event AND
the price agrees with it within 5%; otherwise ESTIMATE; no price that half hour = UNRESOLVED (listed, never written).
`apply(confirm=True)` writes MEASURED rows (`include_estimates` adds ESTIMATE), fills only the missing field, appends
`repriced 2026-10-23: <confidence> via <method>; was price X / value Y` to the note, and is idempotent. Skips are reported
in `reprice_skipped`, so the older sections' contract is unchanged. Nothing is written by the preview; the owner applies.

**Tests.** `tests/test_pr147_1_reprice_old_ledger_rows.py` (2): the 10-23 SOXL stop (rule event -> measured), the 10-21
XOM buy (own value -> measured), a drift trim (estimate), an unpriceable ticker (unresolved), a clean row untouched;
apply writes measured only, then estimates on request, and a second apply changes nothing. The 17 existing repair tests
pass. Full Postgres suite: **2,871 passed, 0 failed, 0 skipped**. Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr147-1-reprice-preview.ps1` (read-only, never POSTs the repair). Production before the
merge (`97ac021`): PASS 3 FAIL 1, "no unpriced_trades section" (the build before this one). Production after deploy (`9d20605`): **PASS 11 FAIL 0 SKIP 0**. The preview lists 114 unpriced trades: 87 measured (71 from the row's own value, 16 from a rule event; ₪142,563) and 27 estimate (no record of the cash; ₪52,256: core_to_basket 9, trim 8, sell_position 6, buy_funded 4). Examples: SOXL stop 10-23 15.7829 @ 82.11 = ₪4,027.63 (measured), XOM buy 10-21 @ 177.89 = ₪890.91 (measured). **Owner, 2026-10-23: apply the measured rows only** (`POST .../ledger/repair {"confirm": true}`, run by the owner; record the result here).

---

## PR 147 — every trade the ledger records carries its price and value (D120)

**Report (2026-10-22 review).** Ledger rows written at price 0.00.

**Root cause (PROVEN: production ledger and rule events; all five new tests fail on `99258a9`).** 140 of 440 production
ledger rows (08-29 .. 10-23) have price 0 and/or value 0: `buy_funded` 42, `sleeve_fund` 32, `trim` 27, `core_to_basket`
18 (all before 10-14), `sell_position` 10 and a few others -- today's SOXL stop (15.78 shares) reads "₪0". The generic
recorder (`_record_apply` -> `ledger.record_legs`) reads `price` and `value_ils` from each handler's result, and:
`trim` and `sell_position` report the sale as a bare ticker with `shares` and `cash_added_ils` only; `buy_funded` reports
`bought` as a ticker with `value_ils` and no price; the sleeve funder's sell legs carry `value_ils` and no price.

**Blast radius.** The money was right: each handler credits cash and reports `cash_added_ils` (SOXL stop 10-16 +4,932.96,
VXUS trim 10-20 +630.66, and the ₪4,026 now reserved for SOXL). What was wrong is the record: the ledger cannot say what a
sale raised; Holdings' "vs your last buy" skips price-0 buys, so XOM shows none (its only buy, 10-21, ₪891, has price 0);
`net_flows_ils` reads only Adjust rows and is unaffected; the per-holding chart uses quantities, which the recent rows have.

**Fix.** `trim` / `sell_position` details carry `price` and `gross_ils`; `buy_funded` carries `price`; the recorder's
single-ticker paths use them; the sleeve funder records the sold price; `record_leg` logs an ERROR for any Buy/Sell with
a quantity and no price or value.

**Not done here: the 140 older rows.** Rewriting them is a production data repair. It is possible for most (value from
`cash_added_ils + tax_ils`, price from value / quantity / FX), not for the August trims recorded with quantity 0.
Owner's call; BACKLOG C22.

**Tests.** `tests/test_pr147_the_ledger_says_what_it_sold.py` (5): a stop sale, a cap trim, sleeve funding and a funded buy
reported as one ticker each record a price and value; a leg without them is logged. Full Postgres suite: **2,869 passed, 0 failed, 0 skipped**. Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr147-the-ledger-says-what-it-sold.ps1`. Production before the merge (`99258a9`, `-Since`
10-20): **FAIL 20**, every trim, stop, funded buy and sleeve-funding sale since 10-20 (the bug). Production after deploy (`3b782d8`): **PASS 3 FAIL 0 SKIP 2**: no trade yet since the deploy (section 1 waits for one); 114 of 400 older trade rows still lack a price or value (PR 147.1 repairs them); smoke-all 22/3 (Gemini credits).

---

## C15 — the core realign trims only sleeves that are over, and never a basket ticker (D119)

**Report (BACKLOG C15).** The core realign (`core_to_basket`, rec_2d1727 / rec_f6f017) kept selling TQQQ right after sleeve
top-ups bought it.

**Root cause (PROVEN: production ledger and reproduction; two of the new tests fail on `abd4d39`).** `_core_plan` sizes
the "trim sleeves" leg from `sleeve_occupancy`, adding up only the sleeves ABOVE their size; `_apply_core_to_basket` then
sold that amount "pro-rata across the sleeve holdings" -- every sleeve, including those under their size. "Fund my
sleeves" then refilled them. The ledger, 10-19 .. 10-21: 17 core sales bought back by `sleeve_fund` within minutes (TQQQ
10-19 21:11 sold 8.44 -> 21:14 bought 9.68; 10-20 03:59 sold 5.60 + 2.56 + 4.80 + 2.38 -> 04:01 bought 6.48; 10-21 05:12
sold 1.37 -> 05:15 bought 6.54; SOXL, UGL, QQQ and BIL the same way), and five accepts that sold and bought QQQ in the same
moment (QQQ is both a sleeve holding and in the Diversified Global Growth basket; 10-20 03:59 sold 1,358, bought 2,311).
On 10-20 04:00-04:01 the card was accepted four times, churning each time. Reproduced: SOXL 60 shares against a 20% sleeve,
TQQQ 10 against 25%; one accept sold 5.71 TQQQ.

**Ruled out.** The drift trims (`trim`, rec_2e52d5: their zero-price rows are PR 147); `rebalance_to_objective` (its own
card, which bought TQQQ); a hold (none existed on TQQQ before 10-23). **Today:** the card trims no sleeve (they are
₪6,672 short), and PR 141 blocks TQQQ buys while the SOXL hold lasts, so the churn could not repeat this week.

**Fix.** `sleeve_occupancy` reports each sleeve's `held_by_ticker_ils`. `_core_plan` splits each over-size sleeve's
overshoot across its own holdings into `sleeve_trim_from_ils`, leaving out every ticker the core basket holds; the trim
leg is sized from that; the executor sells exactly that split; the card names it ("... (from SOXL, UGL, the sleeves that
are over)") and carries it in `meta.plan`.

**Tests.** `tests/test_c15_the_core_trims_only_what_is_over.py` (4): a short sleeve is not sold, the over one is; a basket
ticker is not sold to be bought back; the trim never takes a sleeve below its size; the card names the sources. The 124
core / occupancy / realign tests pass. Full Postgres suite: **2,864 passed, 0 failed, 0 skipped**. Ruff clean.

**Smoke.** `scripts/smoke/smoke-c15-core-trims-only-what-is-over.ps1`. Production before the merge (`abd4d39`, no
`-Since`): the whole visible ledger shows the bug as NOTEs, 17 bought-back core sales and 5 same-ticker accepts. Production
after deploy (`99258a9`, `-Since` 12:13 UTC): **PASS 3 FAIL 0 SKIP 3**. The SKIPs are honest: the core card trims no sleeve today (they are ₪6,672 short) and nothing has been accepted since the deploy; the card still offers its buy (QQQ). `smoke-all`: 22 passed, 3 failed (Gemini credits).

---

## PR 143 — a rule check that fails says so; job history survives a deploy (D118)

**Report (2026-10-22 review; BACKLOG C21).** Rule-evaluation failures were silent, and the scheduler's record of each job
was lost on every restart.

**Root cause (PROVEN: live read and reproduction; all four new tests fail on `1984d6f`).**
- The rules are checked in ONE place, inside the 30-minute `price_refresh` job (`pricing_service._refresh_all`), behind
  `except Exception: logger.warning("rule evaluation failed", exc_info=False)`. A failing check left the job `last_ok:
  true` with no `rules` key and a log line without the error. Reproduced: the job did not raise and was recorded green.
- `rules_service.evaluate_all` looped over books with no guard: the first exception ended the loop, leaving every later
  book unchecked (reproduced).
- `scheduler.JOB_STATE` is memory only. Read on production at 11:05 UTC, four minutes after the PR 142 deploy: every job
  `runs: 1`, the nightly jobs (`nav_snapshot`, `strategy_signals`, `push_digest`, ...) no history at all. The app deploys
  several times a day, so "did the 06:15 signal job run?" could not be answered from the app.
- Nothing user-facing read job state: only `/push/status`.

**Ruled out.** A broken check on production today (the 11:01 run carries `rules: {subjects: 1, triggered: 0}`); another
caller of the rule check (`push_evaluate` sends notifications only; `strategy_signals` steps holds and targets).

**Fix.**
- `_refresh_all` re-raises as `RuntimeError("rule check failed after N price(s) were refreshed: ...")`, logged with the
  traceback; prices are already written. `_guarded` records the failure with its reason.
- `evaluate_all` guards each book, rolls back, carries on, and raises at the end naming how many failed.
- `scheduler._record` also writes `kv_settings job_state:<id>` (a throwaway NullPool engine on its own thread; a write
  failure is logged and never fails the job), keeps `previous_run`, and `start_scheduler` reloads them first.
- `_rule_check_headsup`: a HIGH heads-up on Today, "Your trading rules have not been checked since ...", when the last
  check failed (with its error) or none has succeeded for 75 minutes, while the scheduler runs and a rule is armed.

**Tests.** `tests/test_pr143_a_failed_rule_check_is_loud.py` (6): the job fails; the failure is recorded with its reason;
one bad book does not skip the next; history reloads after a simulated restart and the next run continues it; the
heads-up's three states and its silences; Today carries it. Full Postgres suite: **2,859 passed, 1 failed, 0 skipped**. The failure was an artefact of editing `scheduler.py` (adding `previous_run`) while the run had it loaded: `test_the_scheduler_primes_the_price_refresh_through_the_guarded_path` reads `start_scheduler`'s source by line number and got the neighbouring function. Every test that touches the scheduler, the price job or the rule check (115, the PR 143 file included) re-run on the final code: all pass. Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr143-rule-check-is-loud.ps1`. Production before the merge (`1984d6f`, `-Since` 11:00):
PASS 4 FAIL 0 SKIP 2 (the history skip is the bug: nothing from before 11:01 survived). Local build with the scheduler on
migrated Postgres, restarted twice: PASS 5 FAIL 0 SKIP 1 ("3 job(s) remember a run from before" the restart; `runs: 2`).
Production after deploy (`abd4d39`, 11:37 UTC): **PASS 4 FAIL 0 SKIP 2**: the 11:37 rule check ran and is recorded (1 book, 0 triggered); no 'not checked' heads-up; nothing failing. The history SKIP is expected on this deploy (nothing was persisted before it) and must PASS on the next one. **It did:** on the C15 deploy (`99258a9`), PASS 5 FAIL 0 SKIP 1, "3 job(s) remember a run from before 12:13 UTC: standing_orders, futures_warm, price_refresh". `smoke-all`: 22 passed, 3 failed (Gemini credits).

---

## PR 142 — Ignoring a fired stop keeps the stop on, re-armed below today (D117)

**Report (2026-10-22 review; BACKLOG C20).** Tapping Ignore on a fired stop card left the position in the book and switched
its stop off.

**Root cause (PROVEN by reproduction: `test_ignoring_a_fired_stop_leaves_it_armed` fails on `0a9d570` with `active: False`,
`breached_now: True`).** Ignore (`dismiss_recommendation`) calls `resolve_rule(..., "dismissed")` for a `rule_*` card, and the
30-minute evaluation's `heal_dismissed_rules` does the same as "acknowledged". `resolve_rule` sets `active = False` on every
`_ONE_SHOT` type, which includes stop-loss, trailing stop and profit-protect. The only thing left on Today was PR 138's
"Your SOXL stop is switched off and the price is below it" card; ignoring that too left nothing.

**Ruled out.** Keep (`keep_and_relevel` re-arms at a new level and stays on); Accept (the stop sold the position, so there is
nothing to protect); the protection retune (PR 140 forbids it). **Not seen on production yet:** the visible rule-event log
(200 events, back to 08-23) has no ignored stop.

**Fix (owner, 2026-10-23: "Re-arm below today").** `_re_arm_ignored`, called from `resolve_rule` for `dismissed` and from the
heal for Ignore marks only: a stop-loss moves to `keep_level` (10% under today's price, never a level already crossed); a
trailing stop or profit-protect restarts its peak at today's price. The event is `kept` with `by: ignore`; the rule's note
says what moved. The card's "how" now says so. A position that is gone falls through to the old resolve. Done is unchanged.

**Tests.** `tests/test_pr142_ignore_keeps_the_stop.py` (3): stop-loss re-armed at 90 from 110 with the event, the note, the
card text and no "switched off" card; a trailing stop's trail restarted from today; a later fall through the new level fires
again and un-mutes the card. All 3 fail on `0a9d570`. Full Postgres suite: **2,853 passed, 1 failed, 0 skipped**. The one failure was PR 109's `test_a_dismissed_rule_is_resolved_by_the_evaluator`, whose last line asserted the old behaviour (a dismissed stop ends up off); it now asserts D117 (on, re-armed at 90), and the file passes 5/5. The app code was unchanged between the run and the fix, so the suite was not re-run.

**Smoke.** `scripts/smoke/smoke-pr142-ignore-keeps-the-stop.ps1`. Production before the merge (`0a9d570`): PASS 4 FAIL 0
SKIP 2 (no stop has fired since PR 139's SOXL exit; nothing ignored). Local branch build on migrated Postgres, a SOXL stop
fired, then Ignored: before PASS on the card text; after PASS 5 FAIL 0 SKIP 1 ("SOXL stop_loss on at 90: Ignored
2026-10-23: kept SOXL; stop moved from 110 to 90"). Production after deploy (`1984d6f`): **PASS 4 FAIL 0 SKIP 2**. The two SKIPs are honest: no stop has fired since the deploy, so there is no card to read and nothing ignored yet; the SOXL stop hold and the one switched-off rule (on the heads-up) are as before. `smoke-all`: 22 passed, 3 failed (the Gemini credits only; the banner check now counts heads-ups).

---

## PR 141 — a stop on one 2x/3x fund holds every 2x/3x fund (D116)

**Report (2026-10-22 review, gaps G3 and G6; BACKLOG C19).** On 10-23, after the owner accepted the SOXL stop-loss (sold at
82.11; PR 139 recorded the stop hold), the production Fund-my-sleeves dry run showed SOXL `held_back` and funded the
`btm_vol_target_tqqq` sleeve with the same money. The held-cash card ("₪4,028 of your cash is waiting for SOXL") listed
TQQQ first among the places to invest it. The daily drift / cold-start card kept asking to top up the bet the stop had closed.

**Root cause (PROVEN: live payloads above, and four of the new tests fail on `9d5a9f7`: load-basket bought 38.59 TQQQ; the
card offered TQQQ and UPRO; the cold-start card asked to fund the TQQQ sleeve).** A stop hold covered exactly one ticker.
Nothing treated SOXL and TQQQ as one bet: the same-bet test compares the strategies' signals (0.78, under the 0.80 limit),
while their daily returns over the month before correlated 0.95 and fell together on 8 of the 8 sessions SOXL dropped
more than 3%.

**Ruled out.** A buyer ignoring the PR 139 hold (every buyer honoured it for SOXL itself; the dry run said so); a
correlation-limit bug (0.78 is what the signals measure; the limit is doing what it was built for, which is not this).

**Fix (owner, 2026-10-23: "any 2x/3x fund"; "elsewhere, non-blocked only").**
- `strategy_profile.GEARED` = the leveraged set without the -1x PSQ and SH.
- `buyback_hold.with_group`: a stop hold on a geared fund adds every other geared fund, with `via` (the stopped ticker) and
  the same hold rule id. Derived on every read, never stored; ending the SOXL hold ends the block. `stop_held` and `active`
  both return the group, so every buyer that already honoured holds (card executors, the `buy_into_book` backstop, sleeve
  funding, load-basket, replace-book, the cash redeploy, the core realign, the book target) now honours it with no new call
  site. Refusals say "TQQQ is a 2x/3x fund, and your trailing stop sold SOXL (also 2x/3x) at 82.11 ...".
- `_held_cash_card`: still waits for SOXL only ("Buy back" buys only SOXL); offers no blocked fund as a place; says the other
  2x/3x funds wait too. Still recommends investing part of it when that is the better pick.
- A blocked sleeve gets no top-up or cold-start card, so no daily drift push (G6).

**Not changed.** A stop on a plain fund (VTI) holds only that fund; a take-profit (price) hold on a geared fund holds only it;
your own Holdings > Add (`recording=True`) still records a 2x/3x purchase.

**Tests.** `tests/test_pr141_one_bet_one_hold.py` (8): the group and what is outside it; the refusal text; load-basket and
Fund-my-sleeves on the TQQQ sleeve after a SOXL stop; a card buy and the writer backstop refused, a manual entry recorded,
the block gone once the SOXL hold ends; the held-cash card's places; no top-up card. Ruff clean. Full Postgres suite: **2,851 passed, 0 skipped, 0 failed**.

**Smoke.** `scripts/smoke/smoke-pr141-one-bet-one-hold.ps1`. Against production BEFORE the merge (`9d5a9f7`): **PASS 6 FAIL 3**,
the bug itself (TQQQ funded in the preview; TQQQ offered; nothing said about the other funds). Against the locally served
branch on migrated Postgres with a fired SOXL stop: **PASS 10 FAIL 0 SKIP 0**. Production after deploy (`0a9d570`, serving 09:47 UTC): **PASS 9 FAIL 0 SKIP 0**. The TQQQ sleeve is no longer funded
in the preview; the held-cash card offers VTI, QQQ, GOOGL, VXUS, BND, AGG, USO, COMT, VCIT and no 2x/3x fund.
`smoke-all` on the same build: 21 passed, 4 failed. Three are the Gemini credits. The fourth, "banner 2 vs 0 cards", was the
smoke's own miscount (fixed in the next PR): the VTI and QQQ band rules fired at 09:47 (the new build's start-up evaluation;
they have fired five times since 10-08) and, with nothing to fund a buy, sit on Today as `rule_*` heads-ups, which the server's
banner lists as carded and the check did not count. Ruled out as PR 141's doing: the held-back cash is unchanged (₪4,026 vs
₪4,028 before; it is capped at spendable cash, which the SOXL reserve already filled), so the core share and the band targets
it feeds did not move.

**Also fixed: a test that stopped running on a date.** `test_the_endpoint_always_says_whether_it_has_a_provisional_point`
(PR 138) never seeded history; it ran only while snapshots another test left behind (dated up to 2026-09-18) were inside
the 1M window. On 2026-10-23 they fell out, it skipped, and the suite's skip guard failed the gate (also on `main`: the
same skip run alone on `9d5a9f7`). It now seeds three recent days of its own and removes them after.

**Also verified.** PR 139.1 (`9d5a9f7`) on production: `smoke-all` 22 passed, 3 failed; section 8 now passes; the 3 failures
are the Gemini credit balance (billing, owner).

**Still open.** C15 (the core realign selling TQQQ after sleeve top-ups) is next, separately: with TQQQ blocked while the
SOXL hold lasts, it cannot be reproduced on the live book today.

---

## PR 139.1 — the held-cash card says what a stop hold waits for

**Report (2026-10-23, found by the production smoke after PR 140 deployed).** After the SOXL stop-out (05:45 UTC) Today showed
"₪4,028 of your cash is waiting for SOXL" with the reason "the app agreed not to buy back SOXL until your drawdown guard
re-arms". SOXL waits for its sleeve's re-entry; no guard was involved. A card may not claim what is not true.

**Root cause (PROVEN: production payload, and the new test fails on `9a8e85b` with that exact sentence).**
`_held_cash_card` chose its wording from the price only: a hold with a level AND a current price "waits until it trades
below"; anything else "waits until your drawdown guard re-arms". A stop sells the whole position, so the ticker has no price
row (`price_now = None`) and every stop hold read as a guard hold.

**Ruled out.** A hold of the wrong kind (the stored row is `kind: stop`, `strategy_id: btm_trend_soxl`, level 82.11); the
"Buy back" option silently buying nothing under PR 139's check (it releases the hold before it buys).

**Fix.** Stop holds first: "until its sleeve's signal (btm_trend_soxl) is out and back in (your stop loss sold it at
82.11)", or "until you end the hold" when no sleeve owns the ticker. The other two sentences are unchanged.

**Also: `smoke-all.ps1` section 8.** It reported "no redeploy card despite 3,588 spendable above the floor". The ~₪4,028 is
reserved for SOXL and has its own card; the redeploy card rightly leaves it alone. The check now subtracts held cash.

**Tests.** `test_the_held_cash_card_says_what_a_stop_hold_waits_for` (stop with and without a sleeve; the guard sentence
unchanged). Every test that touches held cash, plus `test_every_card_can_be_acted_on`, on Postgres: 64 passed. Full Postgres suite: **2,842 passed, 1 skipped, 0 failed**.

**Still open, for PR 141 (G3).** The same card RECOMMENDS investing the SOXL stop-out money elsewhere, TQQQ first (another 3x
fund, correlation 0.83 with SOXL's sleeve).

---

## PR 140 — the protection card never switches off a stop; paused protection is on Today (D115)

**Report (2026-10-22 review, gap G1; BACKLOG C16b).** "Retune your protection" was accepted on 10-06, 10-10, 10-11 and 10-20.
Three times a paused stop was re-armed and fired within minutes, already breached (SOXL 10-12 13:40 -> 13:42, 10-16 19:42 ->
19:46, 10-22 20:08 -> 20:22). On 10-22 the owner re-armed about twenty rules by hand across SOXL, TQQQ, QQQ, VTI, VXUS, XLE,
COMT, UGA and USO.

**Root cause (PROVEN: reproduced on HEAD `606ebec` by the first two tests of `tests/test_pr140_protection_stays_on.py`,
before they were inverted).**
1. `_tune_protection` had ONE exit switch, `retire_sleeve_exits`, applied to every replay column -- the sleeves and, since
   PR 123, every held ticker with a rule. With a goal far above what the book can earn, the model scores every exit as
   pure cost: on 10-23 production read 0.3% goal chance with the rules, 21% without (55.7% chance of halving without).
   Whenever retiring was inside the halving limit, the card paused every stop on the book at once. This was the design
   (D60, PR 96/121), not a slip: `test_the_best_goal_odds_under_the_halving_floor_wins` asserted it.
2. `apply_rules_tuning` set `active = False` and wrote no rule event and no note. The list of what it paused existed only
   in the Accept's HTTP response (`_record_apply` writes trades only; the done mark keeps the amount), so "who switched my
   stops off?" had no answer in the database.

**Ruled out.** The other writers of `active = False` for the 10-22 SOXL stop `c89d8251`: the orphan retire (SOXL held
throughout), the sleeve-cap retire (touches `max_weight` only), the sleeve-removal retire (the rule carries no strategy
stamp, and no sleeve was removed after it was made); a toggle (the audit log has none for it before 10-22 20:08).

**Fix (owner decisions, 2026-10-23).**
- The retune never proposes switching off a stop-loss, trailing stop, profit-protect, trend break or the guard
  (`DOWNSIDE_RULE_TYPES`). It still moves the guard's level, sell size and re-arm gap, and may pause take-profits.
- `apply_rules_tuning` refuses a spec that names one (`STOPS_STAY_ON`) before anything moves; a verdict solved before this
  PR that still proposes it shows no card (the next solve replaces it).
- Every pause writes a `paused` rule event and a note ("Paused by 'Retune your protection' on <date>"); `toggle_rule`
  writes `paused` / `resumed` events too (`action.by` = card or you). History labels: Paused, Re-armed, Kept. `sw.js` iw-v72.
- One heads-up lists every downside rule that is off and not already crossed (a crossed one has PR 138's HIGH card), with
  one act, "Re-arm all" (`rearm_rules`, each re-arm through `toggle_rule`). Its id is the paused set, so Ignore never hides a
  later pause. Auto re-arm: BACKLOG C18.
- The card's title gives goal odds and halving side by side.

**Tests.** `tests/test_pr140_protection_stays_on.py` (7): the retune never proposes pausing a stop even at +20 points; Accept
refuses a stop and moves nothing (not the guard either); a take-profit pause leaves an event naming the card and a note;
your own pause and re-arm leave events; a stale verdict shows no card; one heads-up with Re-arm all, keyed by the paused set;
Re-arm all through Today switches them back on. Updated for D115 (each says so): `test_protection_tuning` (3),
`test_the_retune_searches_properly` (2), `test_every_limit_is_a_setting` (1), `test_a_stop_that_is_off_is_a_card` (1).
Full Postgres suite on `0f83cba` (the gate): 2,840 passed, 1 skipped, 1 failed -- `test_cards_are_short` still built its card from a verdict that paused two trailing stops, which the card now (correctly) hides. Updated for D115, and the action line no longer says "one tap re-arms them" when nothing is paused. The 64 tests that build or read goal and protection cards then passed on Postgres; ruff clean.

**Smoke.** `scripts/smoke/smoke-pr140-protection-stays-on.ps1 -Sha <sha> -Since <deploy time>` (read-only). Against production
on `606ebec` (field check): PASS 1, FAIL 1, SKIP 4 -- the FAIL is real and is what this PR fixes: the UGA trailing stop is off
and nothing on Today says so. Against this build served locally on a migrated Postgres, after pausing a VTI stop, an XLE
trailing stop and a SOXL take-profit by hand: **PASS 7, FAIL 0, SKIP 2** (no protection card: that needs a goal solve on live
history). Beyond the smoke, Re-arm all on that heads-up switched the two downside rules on, left the take-profit off, wrote
two `resumed` events, and the heads-up cleared.

**Verified live (2026-10-23).** Merged as #52 (`9a8e85b`), live 06:33 UTC. Smoke with `-Sha 9a8e85b -Since 06:33Z`: **PASS 4,
FAIL 0, SKIP 3** -- the UGA trailing stop that was off is now on the "1 protective rule is switched off" heads-up with Re-arm
all; no protection card on Today; no pause since the deploy. `smoke-all.ps1`: PASS 21, FAIL 4 -- three Gemini credit failures
(billing) and one false FAIL from the script's cash check, fixed in PR 139.1.

---

## PR 139 — a stop-out is not bought back by the app (D114)

**Report (2026-10-22 review, gap G2).** SOXL was stopped out twice and re-bought by the app both times. Production ledger and rule
events: 10-12 trailing stop sold 19.68 at 130.43; 10-14 "Fund this sleeve" bought 8.75 at 127.57; 10-15 sleeve funding bought 8.46
at 110.54; 10-16 trailing stop sold 16.97 at 93.96; 10-19 sleeve funding bought 6.81 at 98.65 (above that sale); 10-22 SOXL 82.11.

**Root causes (PROVEN: reproduced on HEAD `156e29c` by `tests/test_a_stop_out_is_not_bought_back.py`, and seen live).**
1. A stop-loss / trailing-stop exit is a `sell_position` with no hold flag (`rules_service.execution_plan`), so the sale recorded
   nothing. Live: the 10-12 and 10-16 exits' executed detail has no `buyback_hold`; no `buy_back` rule existed after either.
2. The only hold (PR 75, take-profits) ends the moment the price is below the sale price: in a falling market, at once.
3. The Plan buttons (`load-basket`, `/plan/sleeves/fund`) run the funder with `honour_holds=False` by design (PR 75), and those
   are the buys that happened (audit: `/strategies/btm_trend_soxl/load-basket` and `/plan/sleeves/fund` before each re-buy).
4. Found while fixing: a `buy_back` row on a ticker you no longer hold was an "orphaned exit" to the evaluator, so it was
   deleted by `purge_orphan_rules` and hidden by the list. Any hold after a FULL exit vanished on the next evaluation.

**Ruled out.** A hold that existed and was released early (no `buy_back` row and no `buyback_hold` in either exit's detail);
a Today card as the buyer on 10-14 / 10-19 (the audit shows the Plan-screen routes at those minutes); a price-feed fault
(the fills match the day's closes).

**Fix.**
- `buyback_hold`: a STOP kind. No price ends it. `record_stop` names the owning sleeve (from its catalogue weights, so a sleeve
  that is out still owns its ticker); the 06:15 signal job (`step_signal`) marks it out when the sleeve's target for the ticker
  is zero and ends it at the next "in". No signal reading yet counts as NOT out. A later take-profit never downgrades it.
- Protective exits (stop-loss, trailing stop, profit-protect, trend break) record one on Accept.
- Every buyer honours it: `_fund_sleeve` / `fund_plan` drop the ticker and say why (status `held_back`, `refused: STOP_HOLD`);
  each card executor calls `assert_buyable` BEFORE its first write (position writers commit as they go, so a later refusal
  would leave half a trade); redeploy-cash skips the leg; replace-book refuses; `buy_into_book` refuses as a backstop unless
  `recording=True` (your own Holdings > Add, a record of a broker trade). The Accept route turns a refusal into 400, card not done (the wrapper lives in the route so `apply_recommendation` keeps its source, which two tests read).
- `buy_back` is an ENTRY type (cause 4). A stop hold is never quoted (no price matters).
- Holdings > Rules: "Stop hold · until the sleeve re-enters"; ending one asks a confirm that names the stop and its price. `sw.js` iw-v71.

**Tests.** `tests/test_a_stop_out_is_not_bought_back.py` (9): the three reproductions (no hold, Plan re-buys, a lower price ends
it); the hold names its sleeve and ends only on out-then-in, unknown is not out; a funded-buy card refuses with nothing sold;
your own add is exempt; ending the hold lets the Plan fund it; a later take-profit keeps the stop hold; an AST guard that every
`buy_into_book` caller in app/ checks the hold (mutation-tested: removing the fee-swap check fails it). Full suite on `f769e40`, Python 3.12: **Postgres 2,834 passed, 1 skipped, 0 failed** (the gate); SQLite 2,832 passed, 1 skipped, 2 failed, both `test_the_pins_are_installable_and_installed` from the sandbox's newer pywebpush / py-vapid (22 / 22 pass with the pinned versions). Ruff clean on app and tests. The first full run found two things, both fixed here: a regression of mine (two tests read `apply_recommendation`'s source; the HeldBack wrapper now lives in the Accept route), and a pre-existing Postgres crash in PR 137's `test_an_ignore_is_not_overruled_by_an_old_done` (the shared session borrowed inside `asyncio.run()`; it failed the same way on `156e29c`), now a NullPool engine in its own loop.

**Smoke.** `scripts/smoke/smoke-pr139-stop-out-hold.ps1 -Sha <sha> -Since <deploy time>` (read-only). Production can't serve it yet
(Railway outage), so it was run twice: against production on `ae46931` to prove every field it reads exists (PASS 1, FAIL 0,
SKIP 3: no hold on the book yet; it lists the 10-12, 10-16 and 09-14 SOXL exits as "no hold (expected before PR 139)"); and
against this build served locally on a migrated database, after a SOXL stop fired and was accepted: **PASS 6, FAIL 0, SKIP 0**.
On that local book, beyond the smoke: the SOXL top-up card left Today, "Fund this sleeve" and "Fund my sleeves" refused with
the stop named, SOXL stayed at 0; after ending the hold, the sleeve funded (7.99 SOXL). Smoke fix found on the way: PowerShell
reads an ISO `Z` time as local (+03:00 on the owner's Mac), which silently dropped the newest exits; times are now compared in UTC.

**C16b narrowed, not closed.** Why the stops were OFF: SOXL stop `c89d8251` (made ~10-19, unstamped, SOXL held throughout) had
one pausing writer in its life per the audit log, the protection card Accept at 10-20 14:21:50. Strong by elimination only:
`apply_rules_tuning` writes `active=False` and no event, so nothing records what it paused. PR 140.

**Verified live (2026-10-23).** Merged as #51 (`606ebec`), Railway deployed 05:26 UTC. Smokes on production with
`-Sha 606ebec`: PR 137 PASS 5 / SKIP 1 (no sleeve top-up on Today), PR 138 PASS 6, PR 139 PASS 2 / SKIP 3 until a stop
exited. The owner accepted the open SOXL stop card (`c89d8251`) at 05:45 UTC: its executed detail carries a stop hold
(82.11, `btm_trend_soxl`, signal not out), and the PR 139 smoke with `-Since 2026-10-23T05:26:00Z` then read **PASS 6,
FAIL 0, SKIP 0**. A dry run of "Fund my sleeves" on production marks `btm_trend_soxl` `held_back` with the stop named; SOXL
stays at 0. `smoke-all.ps1`: PASS 22, FAIL 3 -- all three are Gemini "AI credits are exhausted" (billing, not code). That
script calls `POST /rules/evaluate` despite its read-only header (it triggered nothing); fix in PR 145.

---

## PR 138 — Ignore always works, a sleeve that cannot be funded says so loudly, the chart shows today, a stop that is off is a card (D110-D113)

**Report (2026-10-22).** (1) The account chart trended up while the portfolio value fell. (2) Ignore did nothing on a sleeve-move card. (3) Wanted a bold
notice when a sleeve cannot be funded, with the option to drop it. (4) No card appeared while SOXL fell 20% in a session.

**Root causes (all PROVEN on production reads / reproduced).**
- Chart: the series ends at the last daily snapshot (10-21, 21,122.55 ILS); the live total on the same screen includes today's SOXL -20%. Both were
  correct; nothing said they covered different days. Fix: `provisional_point` adds ONE dashed "Today so far" point, only when the comparison is honest
  (same holding count, no trade or money moved since the snapshot); otherwise a reason and no point.
- Ignore: `rec_0164ed` is `persistent`. `persistent` was subtracted from the IGNORED set as well as from DONE, so every Ignore was written and then
  discarded on the next read. Fix: `settle_mutes` — persistent only protects against Done.
- Unfundable sleeve: PR 137 made it a quiet heads-up. Now `payload.blockers` carries a red banner built from the funder's own refusal, with two
  choices: open the plan, or drop the sleeve (`DELETE /plan/sleeves/{id}`, sells nothing). Swiping the heads-up does not silence it.
- No card in the drop (PROVEN from live rules): SOXL stop-loss 83.85 and TQQQ stop 65.73 were switched OFF with price below/near them, and an inactive rule
  raises nothing; the drawdown guard (25%) was not reached (book -20.2%); no card read a one-day move. Why the stops were OFF is NOT proven (the audit
  log holds no toggle for 5 of the 6 rules). Fix: a HIGH card "Your X stop is switched off and the price is below it", Accept = `edit_rule` re-arming
  it (nothing is sold); and a non-actionable heads-up for a one-day move of 10% or more (setting `big_day_move_pct`). Facts only, never "sell".

**Ruled out.** A stale chart cache; wrong NAV maths (the 21,122.55 figure matches the snapshot); a client bug in the Ignore button (the POST returned 200).

**Not fixed / open.** Why the stops were switched off. Railway deployments failed on 2026-10-22 during a Railway builds outage ("failed to fetch snapshot"):
platform side, not code; redeploy once Railway says builds are back.

**Tests.** `test_an_ignore_works_on_a_persistent_card`, `test_a_sleeve_the_app_cannot_fund_is_a_banner`, `test_the_chart_says_where_it_stops`,
`test_a_stop_that_is_off_is_a_card`. Smoke: `scripts/smoke/smoke-pr138-ignore-blocker-chart-stops.ps1`.

## PR 137 — the sleeve-drift card that kept coming back (D107, D108)

**Report (2026-10-22).** "It doesn't matter if I click Accept or Ignore, this card is always coming back to Today" (TQQQ sleeve drift,
`rec_2e52d5`, banner "it asked for about 1,423 ILS when you filed it and asks for about 2,261 ILS now"). Two separate bugs, both proven.

**Root cause 1 — Ignore lost to an old Accept (PROVEN, reproduced end to end on HEAD).**
- The card had a DONE mark from 10-20 (1,423 ILS) and a newer IGNORE mark from 10-21 (2,261 ILS).
- The two maps were merged with `{**dis_map, **done_map}`, so the done mark always won, however old.
- `moved_on` compared today's number with the stale 1,423, saw a move over 25%, and un-muted the card. Pressing Ignore again re-filed
  the ignore mark, which lost again.
- Fix: `resolve_marks` keeps ONE mark per card id, the newest of its ignore and done marks (a tie goes to done). The PR 38 "done, but the
  book contradicts it" branch is now chosen by which mark won, not by membership of the done map.

**Root cause 2 — Accept did nothing (PROVEN by a live read-only dry-run of the funder).**
- The top-up the card offered is always refused by the funder's `_drift_gate` (it would move the book away from the plan). The card never
  asked the funder first, so Accept returned HTTP 400, no trade was made and no done mark was written. Hence the card came straight back.
- Fix: the sleeve-drift card now previews with `load_basket(mode="fund", dry_run=True, honour_holds=True)` before it offers Accept. A
  refusal turns the card into a Heads-up (`apply.kind` none, `meta.held_back` carries the funder's reason). A preview that errors leaves
  the card as it was; a preview must never kill Today.

**Ruled out.**
- Card id churn: the id is sha1(category|ticker), without the amount, so it is stable.
- The client sending the wrong state: `RECMAP` sends the card's amount and severity, as designed.
- TTL expiry: the ignore (7 days) and done (14 days) marks were both live.
- Core realign selling TQQQ (an early hypothesis): retracted. See BACKLOG C15, which is still open.

**Tests.** `tests/test_an_ignore_is_not_overruled_by_an_old_done.py` (8, including the end-to-end reproduction);
`tests/test_a_topup_the_funder_refuses_is_not_a_card.py` (4); `tests/test_a_done_the_book_contradicts.py` updated (source-grep string).
Full local SQLite suite: 2,793 passed, 1 environmental failure that also fails on a clean HEAD export. Ruff clean.

**Added to this PR (2026-10-22, same day): why the sleeve could not be funded at all (D109).**
- Symptom: Plan > My mix showed the TQQQ sleeve 7.3 pts short and the core 6.7 pts over, and nothing could fix it.
- Root cause (PROVEN: live dry-run of the funder + the ranking code). `rank_trim_candidates` orders sales by plan fit and tax only. On a book
  sitting on its class targets every class is "at target", so tax alone decides, and a loss-making Commodities holding (UGA) ranks level with a
  loss-making Equities one (GOOGL). The funder sold GOOGL 1,310 and UGA 951 to fund an Equities sleeve; its own drift gate (off target 1.2 -> 9.6 pts)
  then refused the whole plan. XOM and the other core strays, which are Equities and would have been a neutral swap, were never reached.
- Fix: `plan_funding(..., swap_first=True)`, used by `_fund_sleeve` and `fund_plan`: sales inside the class being bought go first, order inside
  each group unchanged. Other funding callers (cards, target solver) are untouched.
- Tests: `tests/test_a_sleeve_is_funded_by_swaps_before_rebalances.py` (4; the first reproduces the bug without the flag). Full suite 2,797 passed,
  1 environmental failure (same as before).
- Ruled out: the plan targets (Equities held 88.98% vs 89.29% target: not the cause), the core-realign card (it is a Heads-up for a different
  reason: the strays are "not sold here" by design), the PR 137 mute logic.
- Not verified live: the fixed plan has only been run against a fixture shaped like the live book. After deploy, Plan > "Fund this sleeve" should
  preview GOOGL + XOM (+ XLE) instead of GOOGL + UGA.

**Not run, on purpose.** The local Postgres job (no Postgres on this Mac; nothing here touches SQL). GitHub Actions (billing-blocked, BACKLOG O6).
The smoke script `scripts/smoke/smoke-pr137-held-back-topup.ps1` was written without PowerShell on this Mac, so it was neither parse-checked nor run:
run it after the merge.

**Still open.** BACKLOG C15 (core realign keeps selling TQQQ right after top-ups, net -991 since 10-14: unexplained), C16 (the `fund_plan` card
has no funder preview), C17 (the refusal alert shows only the short error).

---
