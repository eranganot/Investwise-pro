# InvestWise Pro — STATUS archive: PR 137 → PR 154

_Moved out of `STATUS.md` on 2026-12-14 (weekly STATUS review): entries shipped 2026-10-22 → 2026-10-26, unchanged. Newest first._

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
