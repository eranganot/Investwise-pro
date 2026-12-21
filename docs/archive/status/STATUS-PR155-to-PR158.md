# InvestWise Pro — STATUS archive: PR 155 → PR 158 (and O6)

_Moved out of `STATUS.md` on 2026-12-21 (weekly STATUS review): entries shipped 2026-11-02 → 2026-11-08, unchanged. Newest first._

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
