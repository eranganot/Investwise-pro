# InvestWise Pro — Status

_Last updated: 2026-12-25 by Claude (PR 186: the reviewer sizes inside the fund cap, C49; PR 185: the admission gate against SPY, D169; PR 184: a cap on each 2x/3x fund, D168; PR 183: drawdown warning from 20%, hard limit above 35%, D167; PR 182: the S&P 500 as a core, D166; PR 181: the losses 2026's earlier sells never recorded, D165; PR 180.3: the drawdown budget is the optimiser's hard limit, D164 -- the trade-quality plan is complete; PR 180.2: drawdown budget from its start, the guard at 75%, D163; PR 180.1: worst fall and chance to beat SPY on every option, D162; PR 179.2: realign in steps, the switch not budget-blocked, stop widths monthly, D161; PR 179.1: plan versions on every path, one change a month, switching cost, D160; PR 179.0: plan_versions migration alone, D160; PR 178: what a trade costs, a quarterly turnover budget, the family track record, bands at the tuner's width, D159; PR 177b: one Accept for the weekly ticket; PR 177: urgent now, routine on a weekly ticket, D158; PR 176.3: one accept, one rebuilt decision; PR 176.2: the decision journal and "Did it work?", D157; PR 176.1: losses offset gains in the tax year, D156; PR 176.0: migration 0031 alone; PR 175: the account chart's SPY line is in shekels, D154; the trade-quality plan, D155). Last product PR: **177b**. **Active plan:** [`docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md`](docs/plans/TRADE_QUALITY_PLAN_2026-12-06.md) (PR 175-180; next PR 176). How to work: [`docs/plans/EXECUTION_PLAN_2026-10-23_after-review.md`](docs/plans/EXECUTION_PLAN_2026-10-23_after-review.md) §0-§1. Sleeve plan [`docs/plans/SLEEVE_OVERLAP_PLAN_2026-10-14.md`](docs/plans/SLEEVE_OVERLAP_PLAN_2026-10-14.md): **complete** (PR 131-136b); follow-ups in BACKLOG P14-P19, O6, V3, C15-C17. 2026-10-22 review: PR 139-148 plan in the review doc. Gate until GitHub Actions minutes reset on 2026-11-01: full suite on local SQLite and local Postgres (Python 3.12), ruff on app and tests, and the PR's smoke against a locally served build; then the same smoke on production after deploy._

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

## Where things are — 2026-10-08

- **Production:** `88bb5d4` (PR #1 docs merge on top of PR 104d.1), schema `0028_plan_thresholds`, `sw.js` `iw-v51`.
  Read live on 2026-10-07 at 22:00 UTC:
  - Today: 0 actionable cards, 1 heads-up.
  - Jobs: all `failures: 0`.
  - VAPID: pinned (`vapid_pinned_by_env: true`, `vapid_env_matches_db: true`).
  - Data: live Yahoo + Frankfurter.
- **Active plan:** [`docs/plans/EXECUTION_PLAN_2026-10-08_hardening.md`](docs/plans/EXECUTION_PLAN_2026-10-08_hardening.md),
  PR 105–119. **Approved 2026-10-08; execute wave by wave.** Decided: D-e, D-a, D-b (DECISIONS D69–D72). Next: **Wave A (PR 105, 106)**.
  New session? Start from [`docs/plans/HANDOFF_2026-10-11.md`](docs/plans/HANDOFF_2026-10-11.md).
- **Critical, latent: fixed in PR 105 (2026-10-11).** The sleeve-drift trim oversell and the "Replace book" NAV
  multiplication; plus `/portfolio/add` replacing a held position (now pays from cash). PR 106 (sleeve funding
  obeys the book target) followed the same day. PR 120 (one goal chance on Today and Plan) closed Wave A. Wave B (PR 107-109) shipped the same day. Wave C started the same day (D73, D74). PR 111 closed Wave C. Wave D started the same day (D76). Wave D (PR 112-114b) complete. Wave E started the same day (D77-D81). Next: **PR 121** (the protection retune searches properly).
- **Done (PR 119):** the deploy is defined in `.railway/railway.ts`; `railway.json` (retired by Railway on 2026-12-01) is gone.
- **Owner ops (plan Wave 0)** — first flagged 2026-10-08, age 4 days on 2026-10-12; the Postgres backup schedule is already set and `redis-volume` deleted (see PR 119 Ops note), so only the token rotation is genuinely open:
  - Check Railway Postgres backups.
  - Delete the orphan `redis-volume`.
  - ~~Delete the untracked `candidate_search.py` draft~~ and ~~commit the v8 / v2.2 plans + Plan-tab design~~: done by
    Claude 2026-10-11 (PR #3).
  - Rotate the GitHub PAT and the Railway token.

---

## PR 187 -- The daily production smoke runs as a scheduled GitHub Actions workflow

**Why.** Owner decision D-1 (2026-10-24) is a read-only production smoke every morning. Both Claude scheduled tasks that
ran it were switched off (2026-11-02 and 2026-11-16), so since then the smoke ran only per PR. Owner, 2026-12-27:
keep the routines on Claude, move the smoke to GitHub Actions, where it needs no model.

**What changes.**
- `.github/workflows/smoke.yml`: daily at 06:07 UTC, plus `workflow_dispatch`, plus a run on any PR that touches the
  workflow or `scripts/smoke/smoke_all.py`. It reads the commit production serves from `/health`, then runs
  `scripts/smoke/smoke_all.py --sha <that commit>` with the read-only key (`IW_SMOKE_KEY` repository secret = Railway's
  `SMOKE_API_KEY`, D131). Nothing in `app/` or `tests/` changes.
- A red run = production is serving a build that fails its smoke (CI does not gate the deploy). Owner, 2026-12-27: no
  email. A failed scheduled or manual run posts to his Telegram bot when `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`
  are repository secrets (without them the step does nothing). GitHub's own failure email is switched off in his
  GitHub notification settings, not here.
- Owner item A1 stays as it was in the scheduled task: "Gemini failing" and an AI summary that failed on exhausted
  credits are printed but do not turn the run red. Any other FAIL does, and so does a run that ends before its tally.

**Verification (2026-12-27, run 52087720875 on this PR, production `acdd2a3`).** `27 passed, 0 failed, 1 skipped`: the
secret resolved, a wrong key was refused (401), and the one SKIP is the `/ask` probe the read-only key is refused by
design (HTTP 403, D131). The schedule itself starts once this is on `main`; `workflow_dispatch` runs it on demand.

## PR 186 -- The reviewer never sizes a sleeve past what its 2x/3x fund may be held at (BACKLOG C49)

**Seen live 2026-12-24 19:42 UTC** (the review re-solved for PR 185's smoke): the best option read "Add 3x Nasdaq Trend
to Cash at 35%", a few hours after PR 184 capped one 3x fund at 15% of the book. Owner, 2026-12-25: "do it".

**Root cause -- PROVEN (read in the solver, reproduced in `test_pr186_...` on the bound the solver builds).**
- `frontier_service.goal_solve` let every sleeve grow to `max(today's size, the plan's concentration cap)` -- 35% on the
  owner's plan. `book_optimizer` re-sizes its winning set "the way the goal model would" and kept that 35.
- `book_optimizer.candidates` sized a new sleeve at the catalogue's default (volatility-targeted leverage: 25%).
- Neither read `leveraged_ceiling`: PR 184 put the cap in the plan's targets, the book writer and Today's buy cards, and
  not in the two places that PROPOSE a sleeve's size. My omission in PR 184.
- *Ruled out: a review solved before PR 184.* It was solved at 19:42 UTC, PR 184 was live from 18:27.
- *Why silent.* Accepting would have worked: a 35% sleeve, managed to 15% TQQQ with 20 points in the core. The card's
  goal chance, worst fall and "ahead of SPY" described the 35% book, which the app would never hold. No error anywhere.
- *Blast radius.* Every leveraged add or re-size the reviewer and the goal's own resize card offered since PR 184; and,
  since C24 (2026-10-23), any book whose 2x/3x total passed the ceiling -- the same gap for the total, not fixed here
  (BACKLOG C50).

**What changes.**
- `leveraged_ceiling.sleeve_cap_pct(strategy, others)`: the largest size at which a sleeve's 2x/3x funds stay inside
  their caps (fund cap / the fund's weight in the sleeve), less what the sleeves beside it already ask of the same fund.
  3x Nasdaq rules 15, 2x Gold Trend 22.5, 2x risk parity 67.5; a second TQQQ sleeve beside one at 10% gets 5.
- `goal_solve`: a sleeve's ceiling is the smaller of the concentration cap and that; today's size stays reachable.
- `candidates`: an add is sized at no more than it, and not proposed when under 1%.
- The review card says when a HELD sleeve is chosen past its fund's cap: "2x Gold Trend is set to 35% but its fund is
  held to 22.5% of the book (the rest in your core): these numbers score it at 35%, so they overstate what it adds and
  what it can lose." Scoring it exactly needs a sleeve series that knows the cap (BACKLOG C50); shrinking the sleeve to
  22.5% makes the numbers exact and is the owner's call.
- With no cap per fund (the suite's default) nothing changes.

**Tests.** `test_pr186_the_reviewer_sizes_inside_the_fund_cap.py` (7): the sizes above; two sleeves in one fund share
its cap; no cap, no change; the reviewer adds a leveraged sleeve at 15, not its catalogue 25, and not at all beside one
already at the cap; the solver's bound for a new 3x sleeve is 15 while a held 35% gold keeps 35; the card says when a
held sleeve is scored past its cap and not otherwise. Gate: full suite on local Postgres 16 (Python 3.13), two shards:
3,286 passed, 7 failed, none from this change (the same seven as PR 182-185). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr186-reviewer-inside-the-fund-cap.ps1` (read-only). **Production `66dad6b`: PASS 9/0/0** after
one `POST /plan/optimizer/refresh` (Fri 2026-12-25 ~09:15 Israel; the same checks run from Python against production,
the .ps1 itself not executed). The review re-solved at 07:08 UTC offers "Add 3x Nasdaq Trend to Cash at 15%" and "Add
Trend-Filtered Leveraged Nasdaq at 15%" (goal chance 1.7% / 1.6%, worst fall 32.7% / 33.0%) -- was 35% the evening
before; the why names 2x Gold Trend as scored at its chosen 35%. Caps 15 / 70, sleeves 35 / 24, gate on, not degraded.

## PR 185 -- The admission gate: a strategy takes NEW money only if it beats SPY after tax (D169)

**Owner, 2026-12-24:** beat SPY is goal #1 (D166); "block new ones only" (the two sleeves he holds are decided at the
end, with the evidence); asked whether a strategy that beats SPY in both windows but carries the shrinking-edge
warning may be added before any shadow period: "sure".

**Found before building -- PROVEN (production's stored backtests, read 2026-12-23, engine a7).** The plan was two PRs
(an after-tax "vs SPY" test, then an out-of-sample test). Both already exist: every stored backtest holds the strategy
and SPY after tax over the whole window, and again over the part the rule was not tuned on (split 2022-01-01).
- Above SPY in BOTH: the six leveraged Nasdaq / semiconductor rules and plain QQQ (3x semis 32.2 / 25.7, 3x Nasdaq trend
  29.4 / 18.5, ... QQQ 19.7 / 12.1, against SPY 14.3 / 10.5).
- Every diversifier fails the ten years. The owner's two: 2x Gold Trend 7.7 (since 2022: 21.0), Quality Momentum 5
  10.2 (12.3) -- both above SPY since 2022, both below it over the window; gold lost money before 2022.
- So the two backtest tests do NOT separate the leveraged rules -- including the one behind October's loss. Said to
  the owner as a correction: the out-of-sample check is not the test of "one lucky decade" it was described as.
- D90 (2026-10-13) had moved the overfitting verdict from "against SPY" to "against holding the strategy's own fund",
  under which every 3x rule reads "holds up". Against SPY five of the six read "likely overfitted" (3x Nasdaq trend:
  55.3%/yr before the split, 18.5% after); `verdict_vs_benchmark` kept that reading, shown nowhere.

**What changes.** `admission_gate` (new, measures nothing):
- `verdict(backtest)`: PASS = above SPY after tax over the whole window AND since the split; no measurement in both
  = not a pass. On a pass, the WARNING is the SPY reading D90 took off the card ("most of its edge over SPY went after
  2022" / "its edge over SPY shrank after 2022"). A warning, not a refusal.
- `sleeve_service.add_or_resize`: a NEW sleeve that does not pass is refused (`ADMISSION_GATE`, the two numbers in the
  reason), before anything is written. Re-sizing or removing a held sleeve is not judged. Every adder goes through it
  (apply a strategy, swap, the goal's resize, the target solver, the book review's move).
- `book_optimizer.candidates(blocked=)`: the reviewer never proposes ADDING a strategy the gate would refuse.
- `/strategies/backtests`: `vs_spy` on every strategy, `admission_gate_on`; the strategy card shows "Beats SPY after tax
  in both windows" / "Fails the SPY gate" and the warning. Setting `admission_gate_on` (1). `sw.js` iw-v88.
- The suite runs with the gate off (conftest): it adds sleeves with no backtest stored.

**Not in this PR.** Shadow books (each strategy scored nightly against SPY in ILS with no money) -- now the only part
of the gate that could stop a leveraged rule, and by the owner's answer not a precondition for one that passes here.
The verdict on the two held sleeves (owner, at the end). BACKLOG SP.

**Tests.** `test_pr185_admission_gate.py` (10), on production's own numbers: a leveraged rule passes and says its edge
went; the owner's two fail the ten years and only the ten years; failing the recent window alone fails; no measurement
is not a pass; it is a setting and the suite runs without it; the reviewer never proposes a blocked add and can still
remove a held sleeve; a failing or unmeasured NEW sleeve is refused with nothing written, a held one is re-sized, a
passing one is added; the list carries every verdict; the card shows it. Gate: full suite on local Postgres 16 (Python
3.13), two shards: 3,279 passed, 7 failed, none from this change (the same seven as PR 182-184). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr185-admission-gate.ps1` (read-only). **Production `1460124`: PASS 12/0/0** after one
`POST /plan/optimizer/refresh` (Thu 2026-12-24 ~21:45 Israel; the same checks run from Python against production, the
.ps1 itself not executed). Read live: 21 strategies, 7 pass (the six leveraged rules and QQQ, every one with the
shrinking-edge warning), 14 fail, none unmeasured; the owner's sleeves 35 / 24 untouched. The re-solved review (19:42
UTC) offers "Add 3x Nasdaq Trend to Cash at 35%", "Add 3x Nasdaq Trend with a Volatility Brake at 15%" and "Remove
the Quality Momentum 5 sleeve" -- no blocked add.
**Seen, not explained (BACKLOG C49):** that first option sizes a single-TQQQ sleeve at 35% while PR 184 manages one 3x
fund to 15%. Whether the reviewer's scores use the capped weight or the chosen one is not checked.

## PR 184 -- A cap on each 2x/3x fund: 15% for a 3x fund, 22.5% for a 2x fund (D168)

**Owner, 2026-12-24:** "continue with your pick (15%)"; "yes to 22.5" for 2x funds; a sleeve larger than its fund's
cap keeps its size and the part above the cap is not bought.

**Why -- PROVEN (the book's daily holdings rebuilt from the production ledger, read 2026-12-23; they reconcile to the
recorded NAV within about 1% from 30 Sep).** 30 Sep - 23 Oct SOXL was up to 36% of the book and TQQQ up to 39%, 54% in
2x/3x funds at once -- all legal under the 70% ceiling -- and SOXL fell 43% (68% by 22 Dec). The ceiling on the total
never bound; one fund did the damage. The same holdings with each 2x/3x fund capped and the excess in SPY:

| cap per fund | 30 Sep - 23 Oct | 30 Sep - 22 Dec | worst fall |
| --- | --- | --- | --- |
| none (as held) | -12.7% | -13.5% | -19.7% |
| 20% | -8.8% | -9.7% | -15.2% |
| 15% | -6.4% | -7.3% | -12.5% |
| 10% | -3.7% | -4.8% | -9.7% |

(The method misses intraday trades and tax -- the real book did -16.6% to 23 Oct -- so the rows compare with each other,
not with the account chart. The September upside could not be replayed: the ledger cannot rebuild the book before
30 Sep.)

**What changes.** One setting, `leveraged_fund_cap_pct` (15: a 3x fund; a 2x fund -- QLD, SSO, UBT, UGL, ERX -- gets
1.5 times it, the same exposure; 0 = none), enforced where the ceiling already is (`leveraged_ceiling`):
- the plan: `cap_targets` clips each 2x/3x target to its own cap, THEN scales to the ceiling. The sleeve keeps its
  chosen size; what is cut is managed in the core (C24's mechanism, D125) -- so drift, the book target and the
  max-weight caps all read the capped weight;
- the book writer refuses an app buy that would take one fund past its cap (`assert_within`, and the writer's own
  backstop in `buy_into_book`); your own Holdings > Add is still recorded;
- Today drops a sized buy that would, and clips a cash card's leg to the fund's room (`filter_cards`);
- `/plan/sleeves` `leveraged_ceiling`: `fund_cap_3x_pct` and `fund_cap_pct` per fund; My mix names both limits.
  `sw.js` iw-v87.
- **Said to the owner, differs from his wording:** the part of a sleeve above the cap goes to the CORE (the S&P 500
  now), not to T-bills -- the existing mechanism, and what the replay above assumed.
- Not in this PR: a trim card of its own for a fund that rallies past its cap (its sleeve's 3-point drift band brings
  it back to the capped target; a 2x/3x fund held outside any sleeve has only the ceiling's card). The suite runs with
  no cap per fund (conftest), like the drawdown levels; `test_pr184_fund_cap.py` turns it on.

**The owner's book today.** Nothing to cut: both sleeves are parked in BIL. When 2x Gold Trend's signal turns on, its
35% sleeve will be managed to 22.5% UGL and the other 12.5 points in the core.

**Tests.** `test_pr184_fund_cap.py` (9): 15 / 22.5 / none; 0 = no cap; the October book cut fund by fund under a 70%
ceiling; the gold sleeve 35 -> 22.5 and untouched while parked; the ceiling still binds after the caps; the plan
moves the cut into the core; Today drops and clips; the writer refuses past one fund's cap and records the owner's
own entry; My mix names both limits. Gate: full suite on local Postgres 16 (Python 3.13),
two shards: 3,270 passed, 7 failed, none from this change (the same seven as PR 182-183). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr184-fund-cap.ps1` (read-only). **Production `df93235`: PASS 10/0/1** (Thu 2026-12-24 ~20:30
Israel; the same checks run from Python against production, the .ps1 itself not executed). Read live: 3x fund 15%, ceiling
70%, chosen 0 / managed 0 (both sleeves parked in BIL, so no 2x/3x fund is asked for or held -- the SKIP); sleeves
35 / 24 and the S&P 500 core unchanged; Today not degraded. The cap has not yet bound on a live book.

## PR 183 -- A drawdown warning from 20% and a hard limit above 35% (D167)

**Owner, 2026-12-24:** "do both: more than 35% --> hard limit; between 20%-35% --> warning", after ranking beat-SPY
first and the drawdown limit third (D166). Live the same afternoon (`rec_4d1d04`): "Your book's worst fall (25.6%) is
over your 20% drawdown budget", four options, each cutting the sleeves to get back under 20, the "best measured" one
taking the goal chance to 0%.

**Why the hard 20% had to go -- PROVEN (the app's own backtests, read 2026-12-23).** SPY's worst fall over the ten
years is 33.72%. A hard limit at 20 ranks "back inside 20" above everything (D164), so with the index as the core
(PR 182) the reviewer's first advice is to hold less of the index.

**What changes.**
- Two levels. `drawdown_budget_pct` (20) is the WARNING level: screens say so, nothing is ranked, refused or sold by
  it. `drawdown_limit_pct` (35, new setting) is the HARD limit: `_judge_budget`, `breaks_budget` and the retune's
  refusal all judge against it. A limit under the warning is read as the warning; 0 = none.
- **The book's guard fires AT the limit (35%), not at 75% of the budget (15%).** It is the one card here that sells;
  firing it inside the band the owner asked to be a warning would be a hard action in a warning zone. `sync_guard`
  moves the rule on the next Today load and records it in the rule history. *This is the one judgement call in the
  PR -- flagged to the owner.*
- The review card: past the limit the title is "... is over your 35% drawdown limit" (HIGH); in the band the title is
  the ordinary one and the why says "above your 20% warning level, inside your 35% hard limit. A warning only".
- A review stored before this build was ranked under the hard 20 and is NOT shown; the next solve (04:10 UTC, or a
  refresh) is judged by the tiers (`review.tiered`).
- `/plan` `drawdown_budget`: `limit_pct` and `zone` (inside / warning / over) beside `pct`; the Plan chips say
  "warning 20% - limit 35%" and "above your 20% warning" when the book is. `sw.js` iw-v86.
- Not in this PR (BACKLOG SP): a Today heads-up the day the book's ACTUAL fall enters the warning band (the Plan chip
  says it; no card does yet).

**Tests.** `test_pr183_drawdown_tiers.py` (8): the three zones; a limit under the warning; both are settings; inside
the band the reviewer ranks by the goal (the live 25.6% book: the sleeve-cutting option is not offered, a deeper one
inside 35 is, one past 35 never); a resize is refused only past the limit; the card's words in the band and past the
limit; an old review is not shown. `test_pr180_2` / `test_pr180_3` re-pinned to the limit (guard 35, the words).
Gate: full suite on local Postgres 16 (Python 3.13), two shards: 3,261 passed, 7 failed, none from this change (the same
seven as PR 182); the two settings-count checks re-pinned to 47 and re-run green. ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr183-drawdown-tiers.ps1` (read-only). **Production `cd0974c`: PASS 11/0/2 on the build
(the stored review predated it and was not shown), PASS 15/0/0 after one `POST /plan/optimizer/refresh`** (Thu
2026-12-24 ~20:00 Israel; the same checks run from Python against production, the .ps1 itself not executed). Read live:
warning 20, limit 35, zone inside (0.0% below the high since 2026-12-07); the book guard rule moved to 35% by
`sync_guard`. The re-solved review (17:58 UTC): the book as held, worst fall 26.7% -- "above your 20% warning level,
inside your 35% hard limit. A warning only"; title "Your book vs the S&P 500: 6.2%/yr vs 5.7%/yr at your 65% bar";
four options, none past 35; two named as not offered because they break the limit (semiconductors 39.3%, leveraged
Nasdaq 35.4%). Pushed from the cloud session (the owner asked: "I want you to merge it").

## PR 182 -- The S&P 500 as a core: the benchmark itself, held (D166)

**Owner, 2026-12-23/24:** the book is -9.1% since 16 Aug against SPY +5.6% in ILS; "beat SPY" is goal #1, 30%/yr #2, the
drawdown limit #3; "make SPY the core: ok", sleeves that fail against SPY wait for the admission gate.

**Why (the review, production GETs 2026-12-23).** 30 Sep -> 22 Dec the book lost 4,484: SOXL -2,745, SMH -810, TQQQ -389,
everything else about +900. Holding the 30 Sep book untouched: -19.9% (actual -18.9%) -- the trades did not cause it, the
3x semiconductor position did. Afterwards the plan moved to parts that trail the index in the app's own 10-year
backtests (2x Gold Trend 7.7%/yr, Quality Momentum 5 10.2%/yr, SPY 14.3%/yr) around a High-Yield Income core.

**What changes.** One catalogue family, `grow_sp500` "S&P 500 Index" (SPY 100%), eligible as a core like the other
fourteen. Nothing else: choosing it is `POST /plan/core` (the existing door, the 30-day gate and its override
included), and the realign is the existing "Bring your core back" card.

**Replayed before production (the owner's book of 2026-12-24, offline, 35% single-name cap).** After `set_core`:
one realign card. Accepted: JEPI, SCHD and HYG sold, SPY at 40.3% of the book against a plan of 40.2%, BIL untouched,
NAV conserved, and NO card moves money afterwards -- "plan wins" (D150) holds for a name only the core asks for, so the
41% is not trimmed back to 35%.
- *Ruled out in the replay: a trim of SPY and a 9,460 jump in NAV.* Both appeared in the first run and were the
  harness: SPY was not in the seeded book, so the realign opened it in USD while the stub quoted ILS (x3.71). With SPY
  seeded they do not occur. Production quotes and holds SPY in USD.
- *Seen and NOT fixed (BACKLOG C48):* while the new core's ticker is not held at all, the cash card puts idle cash
  into an old-core holding and says "at plan weight (0.0% of the book)". Accepting the realign first makes it moot.

**Known, on purpose.** The 20% drawdown budget is still the optimiser's hard limit (D164) and SPY's own worst fall in
the 10-year backtest is 33.7%, so the book review will say the book is over budget until the tiers land (next PR:
warning 20-35%, hard limit above 35%, owner 2026-12-24).

**Tests.** `test_pr182_sp500_core.py` (2): the family is a core and only a core; the owner's book switches in one
accept and nothing fights it. `test_core_choice` / `test_the_solver_varies_the_core`: 15 families. Gate: full suite on
local Postgres 16 (Python 3.13), two shards: 3,253 passed, 7 failed, none from this change -- the same seven as PR 181
less the two pin checks (BACKLOG V5 x5, the Python-3.13-only test, the sandbox's missing `http-ece`). ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr182-sp500-core.ps1` (read-only). **Production `f3d2a39`: PASS 9/0/1 before the switch,
PASS 11/0/0 after** (Thu 2026-12-24 ~16:50 Israel; the same checks run from Python against production, the .ps1 itself
not executed). **Switched on the owner's word**: `POST /plan/core?override=true {grow_sp500}` -> changed from
`inc_high_yield` (inside the 30-day gate, override recorded). Nothing traded: 5 positions, NAV 20,154.66, cash 1,248.55.
Today then showed what the offline replay predicted: `rec_095ddd` "Bring your core back to S&P 500 Index" (held for the
ticket; cost 1.64 = tax 0.60 + spread 1.04), the plan asking for SPY at 40.3%, no card trimming SPY -- and BACKLOG C48
live (`rec_ce5822` sends the idle cash to JEPI, "at plan weight (0.0% of the book)") plus a VXUS idea funded from HYG.
Owner advised to accept the realign only.

## PR 181 -- The losses 2026's earlier sells never recorded, and the tax they refund (D165)

**Owner, 2026-12-23:** "all of your recommendations ... put me in a worse position than the money I put and much worse
than putting everything in the SPY ... investigate". One of the findings; approved 2026-12-24 ("Tax refund method: ok").

**Root cause -- PROVEN (production ledger and `/portfolio`, read 2026-12-23 at `5c45296`).** The model book had paid
1,168.61 ILS of tax in a year it lost money. All 463 sells of 2026-08 .. 11 carry no `gain_ils` (the column arrived
with PR 176.0), and `tax_account.settle_amount` reads such a leg's gain back from its tax: exact for a gain, ZERO for
a loss. The 2026 account read "net gain 4,674.43" = 1,168.61 / 25% -- the winners alone -- while cost basis
(19,128.52) sat 871.48 below the 20,000 put in.
- *Ruled out: the offset (PR 176.1) not running.* It ran on 12-10 (three `tax_offset` legs); it had only December's
  -62.53 of recorded losses to work with.
- *Ruled out: deposits or FX in the chart.* No flows; the SPY line is in ILS on the same steps (PR 175).
- *Why silent.* PR 176.1's own docstring said 2026's earlier losses "cannot be recovered" -- written as a limit, never
  sized, never a BACKLOG row. Every figure on screen was plausible.
- *Blast radius.* NAV (about 5.5% of the money put in), the "after tax" scores in "Did it work?", goal progress, and
  the tax line on every new card (`year_net_gain` read a 4,674 gain year, so every sale looked dearer than it is).

**What changes.**
- `tax_account.unrecorded_losses` (pure): realised gain after tax = cost basis - money put in (- accepted baseline);
  before tax = that + tax charged net of settlements; unrecorded losses = min(0, that - the account's net gain).
  Never positive: no gain is invented.
- `tax_account.loss_baseline`: writes it ONCE a year as an `Adjust` leg on CASH (`tax_loss_baseline`, value 0, tax 0,
  the loss in `gain_ils`), then the ordinary `settle` refunds the difference as a `tax_offset` leg. Loss first, refund
  second. Dry run unless `confirm`; refuses a second run, a year with no gain-less sells, an unpriced book.
- The account (`settle`, `year_net_gain`) counts the baseline like a losing sale, through one reader (`_year_legs`).
- `GET /portfolio/tax/loss-baseline` (read-only preview) and `POST` with `confirm: true` (analyst).
- Not changed: how a sale is taxed, the per-sale gain convention (USD gain at the sale's FX), any holding.

**Known, on purpose.** The sum is measured with cost basis at today's FX, so currency moves on what was held count as
gain: the refund errs small (by at most the 74 still owed), never large. The account chart will show the refund day
as a one-day step up -- it is the tax of Aug-Nov coming back on one date, not a market move; history is not restated.

**Tests.** `test_pr181_tax_loss_baseline.py` (6): production's own numbers give a 4,377.30 loss and a 1,094.33 refund;
a net-losing year gets back what was charged and no more; a gain is never invented; the account counts the baseline;
through the endpoint a preview and an unconfirmed POST write nothing, the confirmed one refunds once, the second is
refused, and `year_net_gain` reads the corrected year; a year whose sells all kept their gain has nothing to record.
Gate: full suite on local Postgres 16 (Python 3.13), two shards: 3,249 passed, 9 failed, none from this change --
the known Python-3.13-only `test_the_two_cards_are_gone_from_the_source`; three from the sandbox (`http-ece` has no
wheel: the two pin checks pass once the pins are installed, the push job's import check cannot); and five in
`test_a_sleeve_cap_follows_the_plan.py` that fail the same way on `5c45296` in this shard order and pass alone (41 of
42 with the change and without) -- an order dependence, BACKLOG V5. ruff 0.15.22 clean.

**Smoke.** `scripts/smoke/smoke-pr181-tax-loss-baseline.ps1` (read-only). **Production `0c93036`: PASS 12/0/1 before the
correction, PASS 11/0/0 after** (Thu 2026-12-24 ~14:30 Israel; the same checks run from Python against production --
no PowerShell where the session runs; the .ps1 itself has not been executed). Preview on the live build: 482 sells
without a gain; account 4,674.43, true 297.13, unrecorded loss 4,377.30; charged 1,168.61, owed 74.28, refund 1,094.33.
**Applied 2026-12-24 12:29:57 UTC on the owner's approval** (`POST ... {confirm: true}`): one `tax_loss_baseline` leg
(-4,377.30, value 0, tax 0) and one `tax_offset` leg (-1,094.33). Cash 154.22 -> 1,248.55, NAV 19,036.50 -> 20,130.83,
5 positions unchanged, flows 0, Today not degraded; a second POST is refused (already recorded).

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

## PR 136b — wave 5, part 2: the optimiser's card (D106)

**What.**
- `book_optimizer.card`, from the stored result and only while it is about the sleeves held:
  - a better book by `material_odds_pts` (5) or more -> "The best book we can measure for your goal: X% -> Y%" (HIGH):
    goal chance and chance of halving before -> after (with the halving limit), the steps, what step B found on
    protection and core; Accept sets the sleeves (`sleeve_move`; sells nothing);
  - an empty book -> "Your starter book: goal chance X%"; it reaches Today even with no holdings (the empty-book
    early return now carries it), and Accept sets up the plan;
  - nothing material while under the on-track bar -> a heads-up saying how many changes were measured, that none
    clears the bar, and the price of the halving limit: the chance without the protective rules and its chance of
    halving. The limit is the owner's to change.
- `score_books` also returns the chance of halving with no rule acting; the optimiser stores both "without rules"
  figures and the on-track bar.

**Tests.** `tests/test_pr136b_optimizer_card.py` (7): a better book is actionable and Accept sets the sizes without a
trade; nothing material under the bar -> the heads-up with the price of the limit; a small gain is not a card to act
on; no card about another book; on track with nothing to gain -> no card; the starter card reaches Today for an empty
book; the starter card's Accept sets up the plan. Local SQLite: 2,781 passed, 1 failed (the pre-existing `dismissed_count` test). Local Postgres (full): 2,781 passed, 1 failed (the same). CI blocked (billing); merged on local results (owner-authorised). Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr136b-optimizer-card.ps1` (read-only); all six unrun smokes (134d-136b) in one run: `scripts/smoke/smoke-sleeve-plan-all.ps1`. Result: SMOKE136B. `run-optimizer.ps1` now says "keep" for the core plainly instead of naming a best core that is not worth switching to.

---

## PR 136a — wave 5, part 1: the goal optimiser (D105)

**Owner, 2026-10-18:** "ok, continue" into wave 5; for a new user with an empty book, include a starter book; the core
"a variable and not hard coded". PR 135c live as `2de5e54` (wave 4 complete).

**What.**
- `app/services/book_optimizer.py`. Step A: up to 3 greedy steps -- add a catalogue strategy (never a same-bet
  look-alike of what is held, never Explore-only; at its suggested size within the room) or remove a sleeve; every
  candidate scored beside the current book in ONE solve (one window); the step's winner re-sized by the goal model's
  own proposal and re-checked; kept only when it gains `optimizer_min_step_pts` (new setting, 0.5) and the chance of
  halving stays within `halve_limit_pct` (or no higher than today's when today's is already over). Step B: the whole
  change in one full solve -- the protection retune against the halving limit and the core choice on that book.
- `frontier_service.score_books(nominal_nav=..., full=...)`: an empty book is scored on a nominal amount (a %/yr goal
  is scale-free: target = amount x (1 + ROI)^years); each score carries the model's `proposed` sizes; `full` adds the
  protection retune and core choice. `_goal_context(nominal_nav=...)`.
- The core comes from `_core_basket` on every solve: the user's chosen core, else the objective's mix -- pinned by a
  test that switches cores. **The goal model supports only %/yr goals**: a plan without a yearly ROI target gets
  `NO_GOAL` (so the "how much will you start with?" question for fixed-amount goals has no model to feed yet).
- Job `book_optimizer` 05:10; `GET /plan/optimizer`, `POST /plan/optimizer/refresh`; `scripts/run-optimizer.ps1`
  prints today vs the best book, the steps, and step B. No card yet (PR 136b). Nothing traded. 33 settings.

**Tests.** `tests/test_pr136a_book_optimizer.py` (11): candidates never add a look-alike or an Explore-only, remove
each; an empty book only adds; no room, no add; steps best first and only above the minimum; a step that breaks the
halving limit is not taken; the minimum is a setting; a real run on a book with a goal is stored and served; an empty
book gets a starter book; no goal, no optimiser; the core is read at run time. Local SQLite: 2,774 passed, 1 failed (the pre-existing `dismissed_count` test). Local
Postgres (full): 2,774 passed, 1 failed (the same). CI blocked (billing); merged on local results (owner-authorised). Ruff clean.

**First production run (owner, 2026-10-18, `scripts/run-optimizer.ps1` on `28c9187`):** 10 candidates measured, halving limit 30%, minimum step 0.5 -- **no change qualifies**: today and best both 8.9% goal chance, 2.9% chance of halving; the protection retune on that book reaches 10.0% (halving 4.3%), not material; the core stays (Classic 60/40). The goal (~29%/yr) is out of reach of every sleeve, size, protection and core change the app can measure within a 30% halving limit; the lever left is the limit itself (~26% without the rules, ~67% halving).

**Smoke.** `scripts/smoke/smoke-pr136a-optimizer.ps1` (read-only); in `smoke-sleeve-plan-all.ps1`. Result: SMOKE136A.

---

## PR 135c — wave 4, part 3: an overweight sleeve is a choice -- trim, or raise the size (D104)

**Owner, 2026-10-14** (plan v1, item 4): overweight must get a card too, "option 3 (trim or raise the size) with a
recommendation that is based on the agents analysis". PR 135b live as `44c1b71`.

**What.**
- `sleeve_moves`: the nightly scoring adds a "raise" move for each sleeve held above its size by more than
  `sleeve_drift_band_pts` (the plan's size set to what is held); it is never a card of its own.
- `raise_recommendation` (pure; the rule fixed before any card showed it): RAISE only when the goal chance does not
  fall and the chance of halving does not rise by `material_odds_pts` (5) or more; otherwise TRIM, also when unmeasured.
- The per-ticker overweight card (`sleeve_drift`) becomes `overweight_choice` when a scored raise exists for the
  sleeve behind it: options `trim` (the existing trim) and `raise` (a `sleeve_move`, sells nothing), the recommended
  one marked with its reason. One card per position, as before. Accept needs `choice=trim|raise`.
- Today: two tiles, "Trim <ticker> back to N%" and "Raise the sleeve to M%". `sw.js` iw-v69.
- **Fix -- one window per strategy.** The owner's first production scoring (2026-10-18) read the book at 7.7% while the
  goal card said 9.0% and the light preview 8.5%: every hedge was loaded into ONE solve, and the youngest fund (KMLM,
  2020) shortened the price window for all of them. Each added strategy is now scored in its own group beside the book
  on that group's window; every move carries its own `before`; the headline is the plain solve (= the preview).
  **Measured on that run (owner's book, before the fix): no move clears the 5-point bar** -- the best, "remove
  Volatility-Targeted Leverage", +1.2 points -- so no card showed, as designed. The comparison also showed where the
  goal chance goes: 25.8% without the ~30 armed rules, 9.0% with them; the chance of halving 66.7% -> 0.5%.

**Tests.** `tests/test_pr135c_overweight_choice.py` (9): the rule's cases; an overweight sleeve gets a raise move that
never becomes its own card; each added strategy is scored on its own window (regression for the fix); on a book with SOXL over its 10% sleeve: both options offered with RAISE recommended when
it helps and TRIM when it costs goal chance; Raise sets the size and trades nothing; Trim sells the excess; Accept
without an answer is refused; no scored raise -> the plain trim card. Local SQLite (full, after the window fix): 2,761 passed, 1 failed (the pre-existing `dismissed_count` test). Local Postgres (full): 2,761 passed, 1 failed (the same). CI blocked (billing); merged on local results (owner-authorised).
Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr135c-overweight-choice.ps1` (read-only). Result: SMOKE135C.

---

## PR 135b — wave 4, part 2: the sleeve cards (D103)

**What.**
- `sleeve_moves.select` (pure): the best replacement for each side of a same-bet pair (HIGH); up to two moves that
  raise the goal chance by `material_odds_pts` (5) or more; one "safer, lower chance" move that cuts the chance of
  halving by that much (owner decision 4: both ways).
- `sleeve_moves.cards`: Today's cards from the stored scores, only while they are about the sleeves held. Each says
  goal chance before -> after and chance the book halves before -> after, names every size that changes, and that
  Accept buys and sells nothing.
- Accept (`sleeve_move`, `apply_move`): sets every sleeve to the card's sizes -- removals and shrinks first -- re-arms
  the caps, refuses untouched if the book moved since scoring. The trim card and "Fund this sleeve" carry the trades.
- Recommendations: the cards join the Today build beside the goal cards (degrades alone as `sleeve_moves`).

**Tests.** `tests/test_pr135b_sleeve_cards.py` (8): raises capped and best first; one safer card only when material;
nothing material -> no card; the best replacement for a look-alike always shows; a card quotes both numbers and says
Accept sells nothing; no card when the scores are about a different book; Accept refuses when the book moved;
**card claims** -- applying a scored move produces its sizes, and re-scoring gives the goal chance the card quoted.
Local SQLite: 2,752 passed, 1 failed (the pre-existing `dismissed_count` test). Local Postgres (full): 2,752 passed, 1 failed (the same). CI blocked (billing); merged on local results (owner-authorised). Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr135b-sleeve-cards.ps1` (read-only; never accepts). Result: SMOKE135B.

---

## PR 135a — wave 4, part 1: every sleeve move scored by the goal model (D102)

**Owner, 2026-10-18:** "ok, continue" (wave 4 of the sleeve plan: actionable sleeve cards, each showing what its move
does to the goal's chance and to the chance the book halves, both ways). PR 134d live as `dbd71d0`.

**What.**
- `frontier_inputs.load_context(extra_sleeves=...)`: catalogue strategies not held load at 0% beside the held ones.
- `frontier_service.score_books`: the goal's chance (with rules), the chance of halving, the median and growth for
  each of several hypothetical sleeve sets -- one context load, one rules replay, the light goal solve per book.
- `app/services/sleeve_moves.py`: `candidate_moves` (each hedge -- badged, not Explore-only, not the same bet as a
  held sleeve -- at 1x and 2x its size out of each High / Very high sleeve; remove each sleeve; for a same-bet pair,
  replace either side with a different-bet strategy at its size) -> `compute` -> stored per user in `kv_settings`.
  Job `sleeve_moves` at 04:40 (raises only when every book failed); `GET /plan/sleeve-moves` (never computes),
  `POST /plan/sleeve-moves/refresh`; `scripts/refresh-sleeve-moves.ps1` scores on demand and prints the moves.
- No card yet (PR 135b). Nothing traded.

**Tests.** `tests/test_pr135a_sleeve_moves.py` (7): hedge moves at 1x / 2x from the leveraged sleeve, other sleeves
untouched; no hedge beside a look-alike; a remove per sleeve; replace both ways for a same-bet pair, never into a
look-alike or an Explore-only; end to end on a seeded book with a goal (scored, stored, served); a book without sleeves
is not scored. `test_every_job_says_when_it_fails` covers the job. Local SQLite: 2,744 passed, 1 failed (the pre-existing `dismissed_count` test). Local Postgres (full): 2,744 passed, 1 failed (the same). CI blocked (billing); merged on local results (owner-authorised).
Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr135a-sleeve-moves.ps1` (read-only). PR 134d smoke: SMOKE134D. Result: SMOKE135A.

---

## PR 134d — every option-3 pass joins the catalogue; Quality Momentum 5 is Explore only (D101)

**Measured on production, 2026-10-18** (owner, on `8ac8554`; PR 134c smoke **PASS 11, FAIL 0, SKIP 0**: the three
hedges badged, none the same bet as the owner's sleeves, S1 measured with MMC dropped).

**Option 2 (hot stocks, 114 names after MMC) — all fail the Beat-the-Market gate on their own** (QQQ 20.65%/yr):

| | /yr | Worst drop | Risk | S1 beats QQQ | S2 selection edge | S3 overfit | S4 sweep | Corr with VTL sleeve |
|---|---|---|---|---|---|---|---|---|
| S1 Momentum 10 | 10.17% | -32.97% | Medium | fail | fail (-8.43) | holds up | pass | 0.642 |
| S2 Quality Momentum 5 | 14.32% | -36.79% | Medium-high | fail | fail (-4.28) | holds up | fail | 0.547 |
| S3 52-Week-High Leaders | 7.62% | -21.55% | Medium | fail | fail (-10.98) | holds up | pass | 0.534 |

**Option 3 re-run** (book alone 30.81%/yr, worst drop -51.38%, return/risk 0.722; QQQ 20.65%): passes at 1x / 2x —
D1 1x only (0.742, exactly +0.020; it failed on 10-16), D2 both (2x now passes: 20.85% > QQQ), D3, D4, D7, D8, D9, D11,
D12, and **S2 both** (28.86% / 26.53%, return/risk 0.755 / 0.772). Fail: D5, D6, D10, D13, S1, S3. The window moved
two days and the book's worst drop deepened (-49.65% -> -51.38%), which is why borderline rows flipped.

**Owner, 2026-10-18: "add the passed strategies".**

**What.**
- `strategy_catalog`: `div_gtaa5` (badged "Borderline: passed by the narrowest margin"), `div_trend_risk_parity`,
  `div_gold_trend`, `div_treasury_trend`, `div_kmlm` ("Short history (since 2020)"), `div_qqq_trend_short` (a Nasdaq
  bet both ways: next to a Nasdaq sleeve it can replace, not join — D97), `r2_quality_momentum_5` (universe US115 less
  MMC, as measured). Each badged "Hedge for a leveraged sleeve", each description stating its measured 1x trade.
  The catalogue now lists 18 strategies.
- `explore_only`: Quality Momentum 5 is shown and measured, and `apply_strategy` refuses it as a new sleeve — the app
  cannot hold and rotate individual stocks yet. Explore shows a disabled "Explore only" button.
- `rank_select` gets a plain-language rule line; a card with no fixed basket says it picks from a list.
- Style chips: a selection rule's style comes from its universe; EFA, IEF, TLT, VNQ, KMLM, DBMF and the geared / -1x legs (SSO, UBT, UGL, PSQ, SH) join the ticker buckets -- they fell through to "single stock" (32% assumed volatility, "Concentrated"), which also mis-stated the static risk of anyone holding them unmeasured.
- `sw.js` iw-v68.

**Tests.** `tests/test_pr134d_more_hedges.py` (16); the catalogue-shape test accepts `rank_select` (a universe, not a
basket); PR 134c's "only these three" test now pins only that the three are present. Local SQLite (full, after the style fix): 2,735 passed, 1 failed (the pre-existing `dismissed_count` test). A first run caught `test_p2_cards::test_every_card_carries_style_and_horizon` (no style for a basket-less rule), fixed above. Local
Postgres (full): 2,735 passed, 1 failed (the same). CI blocked (billing); merged on local results (owner-authorised). Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr134d-more-hedges.ps1` (read-only). Result: SMOKE134D.

---

## PR 134c — three hedges join the catalogue (D100); round 2 no longer aborts on a missing ticker

**Round 2 measured on production, 2026-10-16** (owner ran `scripts/measure-round2.ps1` on `6167c34`; PR 134b smoke
**PASS 9, FAIL 0, SKIP 0**, including D8's book effect on one window from 2019-05-08 — the production check of PR 134a).

**Option 2 did not run:** the provider has no history for MMC, and one missing name aborted S1-S3 (and their option-3
rows). Fixed here (below); option 2 is re-run after deploy.

**Option 3 — taken out of Volatility-Targeted Leverage** (book alone 30.53%/yr, worst drop -49.65%, return per unit of
risk 0.735; QQQ 20.97%; D7 from 2020-12, D8 from 2019-05):

| Code | x | Moved | Book /yr | Worst drop | Return/risk | Verdict |
|---|---|---|---|---|---|---|
| D1 GTAA-5 | 1 / 2 | 20 / 40% | 25.30 / 19.79 | -41.95 / -36.45 | 0.747 / 0.739 | fails F2 / F1, F2 |
| D2 Trend Risk Parity | 1 / 2 | 20 / 40% | 25.57 / 20.10 | -39.52 / -30.75 | 0.765 / 0.775 | **passes** / fails F1 |
| D3 Gold Trend | 1 / 2 | 10 / 20% | 28.53 / 26.32 | -44.67 / -39.93 | 0.764 / 0.790 | **passes / passes** |
| D4 Treasury Trend | 1 / 2 | 15 / 30% | 26.47 / 21.82 | -41.43 / -34.23 | 0.758 / 0.762 | **passes / passes** |
| D5 Non-US Trend | 1 / 2 | 15 / 30% | 26.79 / 22.66 | -41.81 / -37.57 | 0.744 / 0.735 | fails F2 |
| D6 GEM | 1 / 2 | 20 / 40% | 25.05 / 19.34 | -44.05 / -40.84 | 0.710 / 0.657 | fails F2 / F1, F2 |
| D7 KMLM | 1 / 2 | 15 / 30% | 27.71 -> 25.64 / 23.12 | -49.2 -> -41.0 / -36.28 | 0.665 -> 0.729 / 0.794 | **passes / passes** |
| D8 DBMF | 1 / 2 | 15 / 30% | 32.12 -> 29.52 / 26.23 | -49.64 -> -41.82 / -38.22 | 0.732 -> 0.784 / 0.825 | **passes / passes** |
| D9 Nasdaq trend + PSQ | 1 / 2 | 15 / 30% | 27.78 / 24.29 | -40.74 / -36.36 | 0.767 / 0.766 | **passes / passes** |
| D10 S&P trend + SH | 1 / 2 | 15 / 30% | 26.63 / 22.20 | -41.46 / -33.41 | 0.750 / 0.738 | fails F2 |
| D11 2x Trend Risk Parity | 1 / 2 | 15 / 30% | 27.14 / 23.44 | -43.11 / -36.77 | 0.757 / 0.768 | **passes / passes** |
| D12 2x Gold Trend | 1 / 2 | 10 / 20% | 28.89 / 27.11 | -45.18 / -41.24 | 0.769 / 0.799 | **passes / passes** |
| D13 3x Treasury Trend | 1 / 2 | 10 / 20% | 27.24 / 23.95 | -44.62 / -41.72 | 0.741 / 0.742 | fails F2 |

Every pass LOWERS the book's return and cuts its worst drop; none beats the market alone (PR 134a). D9 is "the same
bet" as Volatility-Targeted Leverage under D97 (Nasdaq both ways); D3 and D12 are near-duplicates (0.996).
**Owner: "only the best 3"** — DBMF (best return per risk), 2x Gold Trend (smallest return cost), 2x Trend Risk Parity.

**What.**
- `strategy_catalog`: `div_dbmf`, `div_2x_gold_trend`, `div_2x_trend_risk_parity`, specs identical to the measured
  ones, each badged "Hedge for a leveraged sleeve" (DBMF also "Short history (since 2019)"), descriptions carrying the
  measured trade. Cards carry `badges`; Explore shows them. `risk_parity` gets a plain-language rule line.
- `round2.measurable_spec`: a universe member with no price history is dropped from that run and reported in
  `universe_dropped` (the registered spec is unchanged); used by the gate, S5 and option 3.
- `sw.js` iw-v67.

**Tests.** `tests/test_pr134c_hedges_join.py` (11). Local SQLite: 2,590 passed, 2 failed — the catalogue shape test, whose overlay allow-list predated `risk_parity` in the catalogue (now allowed; 20/20 on re-run), and the pre-existing `dismissed_count` test. Local Postgres (full): 2,591 passed, 1 failed (the pre-existing test). CI blocked (billing); merged on local results (owner-authorised). Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr134c-hedges.ps1` (read-only; measures S1 to prove option 2 now runs). Result on `8ac8554` (owner): **PASS 11, FAIL 0, SKIP 0**.

---

## PR 134b — round 2: hot stocks on 115 US names (option 2) and diversifiers funded from the leveraged sleeve (option 3) (D99)

**Owner, 2026-10-15:** after none of wave 3's 13 candidates passed, "once you complete 134a I want you to run both
option 2 and option 3"; option 2 approved as written; option 3 at the suggested size and at double ("both"). Plan:
[`docs/plans/ROUND2_STOCKS_AND_SLEEVE_FUNDING_2026-10-15.md`](docs/plans/ROUND2_STOCKS_AND_SLEEVE_FUNDING_2026-10-15.md).
Correction recorded there: the approved universe has **115** names (first described as ~125); the list itself is
exactly what was approved.

**What.**
- `app/services/round2.py`: US115; S1 Large-Cap Momentum 10 (`mom_12_1`, top 10, buffer 20), S2 Quality Momentum 5
  (`risk_adj_mom`, top 5, buffer 10), S3 52-Week-High Leaders (`high_52w`, top 6, buffer 12), monthly, T-bills when
  SPY is below its 200-day. `evaluate_stock_blocking`: the Beat-the-Market gate (beats QQQ after tax; selection edge;
  not "likely overfitted"; sweep within 5) plus the book effect and the same-bet verdict against each sleeve held;
  `near_duplicates_blocking` for S5.
- Option 3: `book_effect.compare_blocking(fund_from=...)` takes the candidate's room out of a named held sleeve
  (core untouched; refuses a sleeve not held) and reports QQQ's return over the same window.
  `evaluate_funding_blocking`: D1-D13 and S1-S3 out of Volatility-Targeted Leverage at 1x / 2x; F1 the book still beats
  QQQ, F2 the book-effect rule.
- `GET /strategies/round2/stocks/{S}/measure`, `/strategies/round2/stocks/near-duplicates`,
  `/strategies/round2/funding/{code}/measure?scale=1|2` (read-only). `scripts/measure-round2.ps1` runs it all on
  production and saves the JSON. Nothing joins the catalogue; what passes does in PR 134c.

**Tests.** `tests/test_pr134b_round2.py` (11): US115 once each; S1-S3 match the approved text and their scores exist;
each runs on the engine; `fund_from` shrinks only that sleeve; a sleeve not held is refused; option 3 at 1x and 2x with
F1 / F2; S-candidates take option 3 too; scale is 1 or 2. Local SQLite: 2,540 passed, 1 failed (the pre-existing `dismissed_count` test). Local Postgres (full, resumed after a low-memory stop): 2,540 passed, 1 failed (the same). CI blocked (billing); merged on local results (owner-authorised). Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr134b-round2.ps1` (read-only; D4 x1 end to end, and D8's book effect on one window —
the production check of PR 134a). Result on `6167c34` (owner): **PASS 9, FAIL 0, SKIP 0**.

---

## PR 134a — wave-3 results: none of the 13 passes; the book effect compared young funds on the wrong window

**Measured on production, 2026-10-15** (owner ran `scripts/measure-diversifiers.ps1` on `66e152d`; PR 133 smoke
**PASS 12, FAIL 0, SKIP 0**). Window 2016-10 to 2026-10 unless noted; QQQ 20.81%/yr over it. Book effect against
the owner's book at each candidate's suggested size, core making room: the book alone is **30.41%/yr, worst drop
-49.61%, return per unit of risk 0.732**.

| Code | Strategy | /yr | Worst drop | Risk (measured) | Corr QQQ | Book /yr | Book drop | Return/risk gain | Gate |
|---|---|---|---|---|---|---|---|---|---|
| D1 | GTAA-5 | 3.83% | -22.75% | Medium | 0.62 | 29.06% | -49.34% | -0.017 | fails B1, G2 |
| D2 | Trend Risk Parity | 4.42% | -12.93% | Medium | 0.30 | 29.38% | -49.44% | -0.001 | fails B1, G2 |
| D3 | Gold Trend | 6.52% | -32.35% | Medium | 0.07 | 30.37% | -49.56% | +0.013 | fails B1, G2 |
| D4 | Treasury Trend | 0.95% | -14.92% | Medium | -0.20 | 29.25% | -48.86% | -0.002 | fails B1, G2, G3 |
| D5 | Non-US Stocks Trend | 4.62% | -19.59% | Medium | 0.45 | 29.59% | -49.34% | -0.013 | fails B1, G2 |
| D6 | GEM | 3.95% | -34.23% | Medium | 0.77 | 28.72% | -51.80% | -0.050 | fails B1, G2 |
| D7 | Managed Futures (KMLM) | 6.95% (2020-12+) | -31.01% | Medium | -0.16 | *wrong window* | | | re-measure |
| D8 | Managed Futures (DBMF) | 9.80% (2019-05+) | -20.39% | Medium | 0.17 | *wrong window* | | | re-measure |
| D9 | Nasdaq Trend, Short in Downtrends | 7.83% | -25.72% | Medium | 0.04 | 30.49% | -47.36% | +0.006 | fails G2, G4 |
| D10 | S&P Trend, Short in Downtrends | 1.69% | -31.57% | Medium | -0.11 | 29.44% | -48.69% | -0.007 | fails B1, G2, G3 |
| D11 | 2x Trend Risk Parity | 6.06% | -31.99% | Medium | 0.32 | 29.95% | -50.30% | -0.002 | fails B1, G2 |
| D12 | 2x Gold Trend | 8.13% | -53.04% | High | 0.07 | 30.78% | -49.97% | +0.019 | fails G2 (by 0.001), G3, G4 |
| D13 | 3x Treasury Trend | -8.94% | -84.81% | Very high | -0.22 | 29.10% | -49.47% | -0.008 | fails B1, G2, G3, G4 |

G6: D3 and D12 are near-duplicates (0.996). No candidate beats QQQ on its own; three raise the book's return a
little (D9 +0.08, D12 +0.37 points; D8 to be re-measured). The closest to G2 is 2x Gold Trend, 0.001 short of the
+0.02 bar, and it also fails G3 and G4 (a -53% drop, deeper than QQQ's). As pre-registered, nothing is changed after
the fact: **none joins the catalogue.** The specs and their results stay in `diversifier_candidates`.

**Bug found and fixed.** `book_effect.compare_blocking` aligned each run on its own tickers, so a candidate on a
young fund compared the book over 2016-2026 WITHOUT it against 2019-2026 WITH it (D7: 2020-12, D8: 2019-05). It
also touched the "improves your book" line on catalogue cards for any strategy with a young fund (Factor Stack holds
AVUV, listed 2019). Both runs now align on every ticker either needs (a selection universe's late listings still
join late). Test: `test_pr129_book_effect::test_a_young_fund_is_compared_on_its_own_window_not_a_different_decade`.
D7 and D8 are re-measured after deploy (`scripts/measure-diversifiers.ps1 -Only D7,D8`).

**Tests.** Local SQLite 2,529 passed, local Postgres (full) 2,529 passed; one failure each, the pre-existing `dismissed_count` test. CI blocked (billing); merged on local results (owner-authorised for this plan). Ruff clean.
**Smoke.** The re-measure of D7 / D8 is the check: both windows must start on the fund's first day. Result: SMOKE134A.

**Next (owner, 2026-10-15: "run both option 2 and option 3"):** [`docs/plans/ROUND2_STOCKS_AND_SLEEVE_FUNDING_2026-10-15.md`](docs/plans/ROUND2_STOCKS_AND_SLEEVE_FUNDING_2026-10-15.md), approved: S1-S3 on US115 with a T-bill fall-back; every candidate funded from Volatility-Targeted Leverage at its size and at double. PR 134b.

---

## PR 133 — wave 3: different strategies that beat the market, gated (D98); the book-effect verdict says why

**Owner, 2026-10-15:** approved the candidate list after review, with three changes: "the main goal is not only to
diversify but to beat the market (diversification is just a plus)"; "yes, add them [leveraged versions], but I want to
see the risk level per strategy"; short-history funds "ship with a badge". The list and gate are in
[`docs/plans/DIVERSIFIERS_2026-10-15.md`](docs/plans/DIVERSIFIERS_2026-10-15.md). Earlier, on every strategy card's
"does not improve your book": "is that suggestion that no one of the sleeves are good to be taken?".

**What.**
- `app/services/diversifier_candidates.py`: D1-D13 pre-registered exactly as approved, each with its expected risk
  tier and suggested size — Family A (GTAA-5, trend risk parity, gold / Treasury / non-US trend, GEM), B (KMLM, DBMF;
  short history), C (Nasdaq / S&P trend with a -1x leg), D (2x trend risk parity, 2x gold trend, 3x Treasury trend).
- `app/services/diversifier_gate.py`: B1 (beats QQQ after tax, or raises the whole book's return), G2 (book effect),
  G3 (above T-bills, shallower drop than QQQ), G4 (longest history, or the "short history" badge), G5 (sweep within 5),
  G6 (near-duplicates above 0.90), G1 ("different engine" badge at correlation <= 0.50). Candidate, QQQ and T-bills
  always run on one series dict, so they share one window.
- Engine: SSO, UBT, UGL, PSQ, SH rebuildable for the long history; a -1x fund is rebuilt as earning (1 - L) x the
  T-bill rate less |L| x the spread and fee, not as negative borrowing.
- `GET /strategies/diversifiers`, `GET /strategies/diversifiers/{code}/measure`,
  `GET /strategies/diversifiers/near-duplicates` (read-only; slow). `scripts/measure-diversifiers.ps1` runs all 13 on
  production and saves the JSON. **Nothing joins the catalogue in this PR**; the ones that pass do in PR 134a.
- Book effect: `failed` names the test that failed and its margin ("the worst drop gets 9.1 points deeper; your limit
  is 2"); the line on every strategy card shows it. `book_effect_ratio_gain` (0.02) and
  `book_effect_drop_tolerance_pts` (2) are settings (32 in all). `sw.js` iw-v66.

**Tests.** `tests/test_pr133_diversifiers.py` (16): the list is D1-D13 with risk tiers; every spec runs on the
engine; specs match the approved text; -1x rebuild; the verdict names the failed test; both limits are settings and
flip a verdict; B1 / G3 / G1 on constructed prices; the short-history badge; near-duplicates; multi-leg candidates sit
in T-bills when nothing trends. Local SQLite: 2,528 passed, 1 failed — the pre-existing `dismissed_count` test. Local Postgres (full): 2,528 passed, 1 failed — the same pre-existing test. Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr133-diversifiers.ps1` (read-only; measures D4 end to end). Result on `66e152d` (owner): **PASS 12, FAIL 0, SKIP 0** (D4 measured end to end; the book-effect line named both failed tests).

---

## PR 132 — every sleeve must be a different bet (D97)

**Owner, 2026-10-15:** "each sleeve (that I chose) MUST be different and not similar/depending on the same stocks that
other sleeve already use"; on the limit, "what is your recommendation? 0.8? 0.75? 0.7?" (0.80 chosen, plan v3);
held look-alikes "card only but the cards should be actionable" (the card is wave 4). Wave 2 of the
[sleeve plan](docs/plans/SLEEVE_OVERLAP_PLAN_2026-10-14.md).

**What.**
- `app/services/sleeve_diversity.py`: ticker -> market map (TQQQ / QLD / QQQ are one Nasdaq-100; SOXL / SMH semis;
  cash never counts); a strategy's exposure profile (largest share per market across its on / base / risk-off /
  universe states); `overlap_pct`; `same_bet` (shared market >= `sleeve_overlap_alert_pct` 40, or stored correlation
  >= `sleeve_correlation_limit` 0.80); the correlation of daily returns rebuilt from the engine's own `targets_for`.
- Correlations are measured offline and only read online: `refresh_correlations` stores the matrix in `kv_settings`
  (`strategy_correlation:v1`) and keeps the last good one when prices fail; job `strategy_correlation` at 03:50
  (after the backtest refresh); `POST /strategies/correlations/refresh` on demand; `GET /strategies/correlations` the
  table with each pair's shared market, correlation and verdict.
- Enforced where you act: `apply_strategy` refuses a NEW sleeve that is the same bet as one held (`replace` names the
  sleeve to swap instead); `swap_sleeve` refuses a swap into a bet another remaining sleeve already makes. Resizing a
  held sleeve is never refused.
- `/plan/sleeves`: `same_bet` (catalogue strategy -> the held sleeves it would repeat) and `held_same_bets`.
- Explore: "⚠ Same bet as your … sleeve: <why>" and "Replace <sleeve> with this" instead of "Add as a sleeve"; a refused
  add offers the same replace. Both limits on the Card-thresholds sheet (30 settings). `sw.js` iw-v65.

**Measured on the catalogue.** Shared market (exact, no prices needed): the six Nasdaq strategies are one bet with
each other (100%, or 66.7% for dual momentum, which also holds VTI / VXUS); Semis and Factor Stack share no market with
any of them. **Correlations could not be measured locally**: this machine's price feed returns synthetic, independent
random walks (2,600 calendar-day rows 2019-2026, QQQ vs TQQQ read 0.008). The method is tested on constructed series
(identical moves 1.0, independent ~0). The real table comes from production after deploy (the 03:50 job or the
refresh endpoint) and the smoke prints it; if 0.80 does something unexpected there, the owner sees it before it is
relied on — it is a setting.

**Tests.** `tests/test_pr132_every_sleeve_a_different_bet.py` (15); `test_every_job_says_when_it_fails` covers the new
job; `test_every_decision_is_a_setting` counts 30; PR 131's tests seed their second TQQQ sleeve directly (a book that
already holds two must still be measured). Four older tests (`test_c2_sleeves` x3, `test_c4_per_sleeve` x1) built a two-TQQQ book through the add path, which now refuses it; they test the shared-ticker arithmetic such books still need, so they use a new `look_alikes_allowed` fixture (conftest) that switches the refusal off for them only. Local SQLite: 2,508 passed, 5 failed — those four (then 30/30 on re-run with the fixture) and the pre-existing `dismissed_count` test. Local Postgres (full, resumed after a low-memory stop): 2,512 passed, 1 failed — the pre-existing `dismissed_count` test. **CI did not run** (GitHub billing); merged on the local results at the owner's word (2026-10-15). Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr132-every-sleeve-a-different-bet.ps1` (read-only). Result on `d74e6da` (run by the owner after `POST /strategies/correlations/refresh`, 2026-10-15): **PASS 11, FAIL 0, SKIP 0**. Real correlations: every catalogue pair 0.59-0.99; Semis vs Volatility-Targeted Leverage 0.78 (the owner's two sleeves, just under 0.80, so allowed together); Factor Stack vs it 0.86 (same bet by correlation alone, no shared ticker); every strategy the owner does not hold is a look-alike of that sleeve. 0.80 kept for now (recommendation: revisit, e.g. 0.75, once wave 3 adds genuinely different strategies).

---

## PR 131 — one holding split between the sleeves that share it (D95); one goal chance (D96)

**Owner, 2026-10-14/15:** "the sleeves holds much more than they should but I'm not getting any alert" (Plan mix:
Volatility-Targeted Leverage 45.7% / 25%, Trend-Filtered Leveraged Nasdaq 38.4% / 20%, Semis 13.5% / 15%), then "how
come the chances of meeting the goals are still not aligned?" (Today 43.7% / 44%, Plan 20% with rules, 28.7% without),
"show the 20%/28%". Wave 1 of the approved [sleeve plan](docs/plans/SLEEVE_OVERLAP_PLAN_2026-10-14.md) (v3).

**Root causes.**
- `sleeve_occupancy` credited each sleeve with the WHOLE position of every ticker it targets. Two sleeves both run TQQQ,
  so its 38.4% was counted twice: rows added to 97.6% while the sleeves together held 59.2% of a 60% target — no real
  overweight, so no card was right. The same rows fed the core's "sleeve overshoot" (~39 points of NAV that did not
  exist; the core may sell that much from the sleeves once it is underfunded), the health sleeve score, and the
  measured-return weights (leveraged sleeves ~84% of the book instead of ~38%).
- Every screen reads the goal verdict through `book_expectation`, which returns nothing unless the verdict is fully
  current (age, rules fingerprint, sleeve sizes, dials). Then Today and "Where this could end up" fell back to the
  projection's rough no-rules run — on the inflated measured return above. Two models, one label.

**What.**
- `sleeve_occupancy`: a shared ticker is split pro-rata to each sleeve's target weight on it (D95); rows carry
  `shared_with`; per-sleeve held now adds up to `allocated_held_pct`. `/plan/sleeves` passes `shared_with` through.
- `frontier_service.goal_stale_reason` (why a verdict is not current; `_goal_verdict_current` unchanged in effect) and
  `goal_chance` (the chance, current or not, with `current`, `stale_reason`, `stale_text`, `age_hours`). Withheld when
  the goal itself changed or the measurements are stale (`STALE_WITHHELD`).
- The projection's `goal_headline`, Today's On track (`on_track_basis: goal_model_stale` + "As of … — reason"), the
  assistant context and the Plan goal card (`/plan` → `goal_chance`) all quote it. The rough no-rules figure stands in
  only when there is no quotable verdict, still labelled "rough estimate"; the Today row then says "(rough, no rules)".
- `POST /plan/frontier/refresh?only_if_stale=true`: skipped when current or solved in the last 6 minutes
  (`AUTO_RESOLVE_MIN_AGE_H`); the screens call it once per load for an old chance.
- Mix panel chip: "N pts to fund · M pts over", or "on plan" (it counted only under-funding). `sw.js` iw-v64.

**Correction to the plan (v3, section C).** The goal lever cards (deposit / target / deadline) already exist when the
solver says OUT_OF_REACH (`test_frontier_goal`); they stand down whenever the verdict is not current, which is likely
why the owner never saw one. The owner keeps the goal fixed, so wave 5 replaces them with the optimiser.

**Tests.** `tests/test_pr131_one_number_per_sleeve.py` (11): split by target weight; rows add to the union; a ticker
one sleeve wants unchanged; measured-return weights; an old verdict quoted with its reason on projection, Today and
Plan; current says current; a different goal withheld; the auto re-solve skips (CURRENT, RECENT_SOLVE); every reason
has words; the chip counts both sides; the screens label and re-solve.
Local SQLite: 2,495 passed, 1 failed — `test_portfolio_totals::test_dismissed_recommendations_are_counted_and_restorable`,
which **fails identically on untouched `origin/main` (c5b8e43)** on this machine: live market data is rate-limited
locally, so the second Today build does not rebuild the dismissed card and `dismissed_count` reads 0. Not this PR;
CI is the arbiter. Local Postgres (full, resumed after a low-memory stop): 2,495 passed, 1 failed — the same pre-existing `dismissed_count` test. **CI did not run:** GitHub refused every job (failed account payment / spending limit); the owner chose to merge on the local results (2026-10-15). Ruff clean.

**Smoke.** `scripts/smoke/smoke-pr131-one-number-per-sleeve.ps1` (read-only): rows add to the union; projection, Plan
and Today quote one chance and label an old one; the auto re-solve skips a current goal; shell iw-v64; sleeves behind
the login. Result on `51d46a3` (run by the owner, 2026-10-15): **PASS 11, FAIL 0, SKIP 0** — the live book now runs two sleeves (Volatility-Targeted Leverage 40.4% / 40%, Semis 24.4% / 26.5%), rows add to the union 64.8%, and projection, Plan and Today all quote 20.0% (28.7% without rules), current.

---

## PR 130 — round 2: 3x Nasdaq Trend to Cash and 3x Trend with a Volatility Brake join; MH3 gives way (D94)

**Owner, 2026-10-13:** approved the round-2 candidates (plan section 7, pre-registered before measurement), then, after
seeing that daily correlation joins every pair of Nasdaq rules, chose to apply the near-duplicate test within a measured
tier (D94).

**What.**
- Engine: `vol_managed` (exposure = min(ceiling, target vol ÷ QQQ's 20-day vol), built from BIL/QQQ/QLD/TQQQ with a
  0.15 hysteresis band) and a `trend_gate` on `vol_target` (its targets while QQQ is above its 200-day, otherwise `off`).
  The live signal reads the same `targets_for`, so a card describes exactly what was measured.
- Catalogue: `btm_tqqq_trend_cash` (R6: TQQQ over QQQ's 200-day, otherwise BIL) and `btm_tqqq_trend_vol_brake` (R7).
  `btm_qld_trend` (MH3) retired with a flag (D94), moving to Hold the Nasdaq index. R1-R5 kept in `strategy_candidates`.
- `book_effect.for_all_candidates` covers every pre-registered candidate, catalogue ones included. The PR 129 smoke counts
  them instead of expecting 11.

**Measured.** Plan section 7 has the table. R6: 33.5%/yr (QQQ 21.2%), worst drop -56.6%, 2000-2016 4.3%/yr at -66%
(Trend Nasdaq: 2.1% at -85.5%). R7: 29.5%/yr, -43.2%, 2000-2016 4.8%/yr at -62%. Neither improves the owner's book by the
D93 rule (-0.004 each); each adds about 2.6-3.3%/yr to it for ~1.5 points of drawdown.

**Tests.** `tests/test_pr130_round2.py` (12); PR 125 and PR 129 tests updated for the new retired entry and 15 candidates.

**Smoke.** `scripts/smoke/smoke-pr130-round2.ps1 -Sha <sha>`. Merged without GitHub CI for the same billing reason (owner's
instruction); local SQLite and Postgres both 2,484 passed (the one failure is Python-3.13-only and fails on main too).

---

## PR 129 — what a strategy does to your whole book (D93)

**Owner, 2026-10-13:** "You can proceed with option A (with the relevant fixes) but I want to add to the test also the
'make the whole book better' parameter." Option A: the gate stays as approved (only MH3 passed; D3 replacements to be
designed). The book effect is recorded and shown beside it.

**What.**
- `services/book_effect.py`: the book `target_solver._book_for_solve` loads (core + sleeves at today's sizes), measured
  by `blend.measure_blend` without and with the strategy at its suggested size (or the size you run, for one you hold),
  the core making room and never more than the core has. `improves` = return per unit of volatility up >= 0.02 and
  worst drop <= 2 points deeper. A proxy-measured rule enters the blend as its proxy fund.
- `services/strategy_candidates.py`: the ten pre-registered candidates that failed, kept as specs (not offered, funded
  or signalled) so they can be measured against the book and re-measured exactly as registered.
- `GET /api/v1/strategies/{id}/book-effect` and `GET /api/v1/strategies/candidates/book-effect`, both behind
  `acting_user` (401 without a login, like `/preview`). The literal route is declared first.
- `blend.measure_blend` now aligns with `late_tickers`, so a selection sleeve's universe joins the book's calendar.
- Explore: each strategy card fills in "Added at N% of your book: return per unit of risk a → b, worst drop … —
  improves / does not improve your book" after the tab renders, one at a time. `sw.js` iw-v63.
- `docs/plans/...` build order: PR 129 was "MH2 live picks", dropped because MH2 failed the gate.

**Recorded 2026-10-13 on the live book** (read with the owner's key: core = CVX, VTI, BND, VXUS, UGA, USO, JPM, GOOGL
at held weights; sleeves Trend Semis 40%, Hold the Nasdaq 19%; cash floor 0.66%), by running this PR's
`compare_blocking` offline on the production data window because the endpoint was not yet deployed (CI blocked by
GitHub billing). Book without the candidate: 30.61%/yr, worst drop -45.2%, return per unit of volatility 0.761.

| Candidate | Size | Return / risk | /yr | Worst drop | Improves the book |
| --- | --- | --- | --- | --- | --- |
| M1 Low-Volatility Quality | 25% | 0.773 (+0.012) | 30.11% | -43.3% (-1.9) | no (gain under 0.02) |
| H3 Top-Down Sector Leaders | 10% | 0.769 (+0.008) | 31.45% | -45.9% (+0.7) | no |
| MH1 Large-Cap Momentum 10 | 25% | 0.754 (-0.007) | 31.96% | -48.4% (+3.2) | no |
| H1 Quality Momentum 5 | 15% | 0.754 (-0.007) | 31.20% | -46.0% (+0.8) | no |
| M3 Sector Rotation | 25% | 0.749 (-0.012) | 30.61% | -45.7% (+0.5) | no |
| MH3 2x Nasdaq Trend (in catalogue) | 20% | 0.748 (-0.013) | 33.42% | -49.6% (+4.4) | no |
| H2 52-Week-High Leaders | 15% | 0.741 (-0.020) | 30.16% | -46.3% (+1.1) | no |
| MH2 Magic Formula (QVAL) | 25% | 0.738 (-0.023) | 30.39% | -45.5% (+0.3) | no |
| VH1 Leveraged Risk Parity | 15% | 0.737 (-0.024) | 29.68% | -46.4% (+1.2) | no |
| M2 Accelerating Dual Momentum | 30% | 0.701 (-0.060) | 28.22% | -49.3% (+4.1) | no |
| VH2 Leveraged Sector Momentum | 10% | 0.683 (-0.078) | 31.13% | -49.3% (+4.1) | no |

The book's 30.6%/yr is the backtest of its target (a 40% Trend Semis sleeve that currently holds nothing), not of
today's holdings.

**Tests.** `tests/test_pr129_book_effect.py` (11).

**Smoke.** `scripts/smoke/smoke-pr129-book-effect.ps1 -Sha <sha>`. **Ran against `d11833f` (GitHub PR #34 merge), with the
owner's key: 7 PASS, 0 FAIL, 0 SKIP.** Production measured all 11 round-1 candidates against the live book: none improves
it (closest M1 +0.007, H3 +0.002; MH3 -0.017 for +4.6 points of drawdown), matching the offline table above to a few
hundredths. **Merged without GitHub CI** (owner, 2026-10-13: "Skip the ci in GH"): Actions refused to start any job
("recent account payments have failed or your spending limit needs to be increased"). Local SQLite and Postgres gates
passed.

---

## PR 127 — the eight rotation candidates measured; Trend-Filtered 2x Nasdaq joins the catalogue

**Plan.** PR 127 of [`docs/plans/BEAT_MARKET_EXPANSION_2026-10-13.md`](docs/plans/BEAT_MARKET_EXPANSION_2026-10-13.md).
Every candidate was measured on its pre-registered settings; the full table, with the Very-high pair from PR 128 and MH2
on its proxy, is section 6 of that file.

**Result.** 1 of 11 passed the gate: **MH3, Trend-Filtered 2x Nasdaq** (`btm_qld_trend`): 27.2%/yr against QQQ's
21.2%, worst drop −52.7% (so it shows as High, D88), test 3 "holds up" against its own funds, sweep spread 0.8 points,
and over 2000–2016 2.3%/yr against QQQ's 2.0% with a −84% worst drop. Every candidate that stepped away from mega-cap
tech lost to holding QQQ over this decade; the closest was H3 Top-Down Sector Leaders (19.7%/yr, −1.5).

**What.** `btm_qld_trend` in `CATALOG` (`trend_filter`, QLD over QQQ, `long_history`), fundable like the other trend
sleeves. QLD and the other geared funds the engine now measures join `strategy_profile._LEVERAGED`. Dual Momentum
Rotation and Factor Stack stay: their replacements did not pass.

**Open.** Owner question sent 2026-10-13: keep the gate as approved and design replacements (D3), or add a
"makes the whole book better" way to pass.

**Smoke.** `scripts/smoke/smoke-pr127-catalogue-results.ps1 -Sha <sha>`. **Ran against `47259c7` (GitHub PR #33 merge):
8 PASS, 0 FAIL, 1 SKIP** (the new entry is first measured at the 03:30 refresh).

---

## PR 128 — leverage over 2000–2016, risk parity, and the two Very-high candidates (D92)

**Plan.** PR 128 of [`docs/plans/BEAT_MARKET_EXPANSION_2026-10-13.md`](docs/plans/BEAT_MARKET_EXPANSION_2026-10-13.md).
Shipped before PR 127, whose scope waits on an owner question (whether a strategy can also pass by improving the whole
book).

**What.**
- `YahooMarketDataProvider.get_long_history`: daily bars by date range (`period1/period2`) from 2000. `range=max` returns
  monthly bars, which is why `_daily` stops at 10y; this path refuses an answer under 150 bars a year.
  `registry.guarded_long_history` puts it behind the history tier.
- `strategy_backtest.SYNTHETIC`, `synthetic_leveraged`, `synthetic_cash`: rebuilt leveraged funds and T-bill cash.
  Calibration, synthetic minus real CAGR on 2011–2026 at a 0.75% spread: TQQQ −0.6, UPRO −0.3, TMF −0.9, SOXL (from
  SOXX) +0.1, TECL +1.4, QLD −0.4, CURE +0.3, ERX +2.1, FAS −5.0; daily correlation 0.98–0.999. SOXL is rebuilt from
  SOXX because from SMH it ran 11.6 points a year too high.
- `backtest_service.long_history(spec)`: the spec over 2000-01-01 → 2016-10-01 against its base (or its own funds),
  stored as `robustness.long_history` for specs flagged `long_history`. Flagged: Trend Nasdaq, Trend Semis,
  Volatility-Targeted Leverage, Hold the Nasdaq index.
- `risk_parity` overlay (VH1): legs inverse to their own 60-day volatility, each held only while its index is above its
  200-day average, an off leg's share in cash.
- The card shows "Worst drop incl. 2000–2016" with the comparison in its tooltip. `sw.js` iw-v62.

**Measured (pre-registered settings, production data window, engine a7).**

| | 2016–2026 /yr | Worst drop | vs base or own funds | 2000–2016 /yr | 2000–2016 worst drop | Gate |
| --- | --- | --- | --- | --- | --- | --- |
| VH1 Leveraged Risk Parity | 4.1% | −48.4% | −7.1 (own funds) | 8.9% vs own funds 11.1% | −43.0% | fails tests 1 and long history |
| VH2 Leveraged Sector Momentum | 8.4% | −87.3% | −12.8 | −7.7% vs QQQ 2.0% | −93.1% | fails tests 1, 4 (sweep spread 22.4 pts), long history |
| Trend Nasdaq (kept) | 36.7% | −62.4% | +15.4 | 2.1% vs QQQ 2.0% | **−85.5%** | information only |
| Trend Semis (kept) | 48.7% | −79.4% | +13.4 | 3.4% vs SMH 3.3% | −85.5% | information only |
| Vol-Targeted Leverage (kept) | 32.3% | −63.1% | +11.0 | −0.1% vs QQQ 2.0% | −96.2% | information only: loses to QQQ |

Neither Very-high candidate enters the catalogue (plan D3: the tier is left short and replacements designed). The
`risk_parity` kind stays, tested, for a replacement to use.

**Tests.** `tests/test_pr128_long_history.py` (9).

**Smoke.** `scripts/smoke/smoke-pr128-long-history.ps1 -Sha <sha>`. **Ran against `2903327` (GitHub PR #32 merge): 3 PASS,
1 FAIL, 4 SKIP.** The FAIL was the smoke, not the deploy: it read `/sw.js` (404); the shell is served at `/app/sw.js`,
which returned iw-v62. Script fixed in PR 127; re-run: **4 PASS, 0 FAIL, 4 SKIP** (the four rows re-measure at 03:30).

---

## PR 126 — the selection engine: rank a universe, hold the winners (D90, D91; engine a7)

**Plan.** PR 126 of [`docs/plans/BEAT_MARKET_EXPANSION_2026-10-13.md`](docs/plans/BEAT_MARKET_EXPANSION_2026-10-13.md).
Engine only: nothing in the catalogue uses it until PR 127.

**What.**
- `rank_select`: score a universe (12-1 momentum, risk-adjusted momentum, blended 1/3/6-month, return over N, low
  volatility, nearness to the 52-week high), hold the top N with a rank buffer, on a cadence; optional market gate,
  per-name trend veto, positivity veto with a fallback pair, two-stage sector-then-stock selection, a rank-on-the-index /
  hold-the-fund map with a switching margin, equal or inverse-volatility weights. Unfilled slots ride in the base.
- `align(late=...)`: a universe's late listings JOIN the calendar (NaN before their first price) instead of cutting it.
  Before this, MNDY (2021) would have cut a 44-stock backtest to five years.
- `clean_spikes`: drops a one-day print of 2x or more whose neighbours agree within 10% (Phase 0: TSEM.TA 2017-05-04).
  TECL's real March 2020 swings survive it (tested). Counted in `bad_prints_dropped`.
- Warm-up: a backtest starts on the first day the strategy holds anything. A strategy with no base used to sit in cash
  for a year of warm-up and be scored for it (0.3 points on Accelerating Dual Momentum, about 1 on Low-Volatility).
- **D91** `selection_edge_pct` = return minus `equal_hold_cagr_pct` (every candidate, equal weight, same cadence), plus
  a `survivorship` label. `proxy` specs are measured on the proxy fund and carry `measured_by_proxy`.
- **D90** `out_of_sample.verdict` is now judged against holding the strategy's own instruments (`own_hold_decay_pct`);
  `verdict_vs_benchmark` keeps the SPY reading. `ENGINE_VERSION` a6 → a7: every stored row is stale until the 03:30
  refresh recomputes it (or `POST /strategies/backtests/refresh`).

**Checked against outside numbers before believing the engine.** On the production data window: a 12-1 top-10 on the
44 names measured 17.4%/yr against the MTUM fund's 16.2%; a low-volatility top-12 9.6%/yr against USMV's 10.1%; an
independent day-by-day replay of the dual-momentum targets gave 5.55%/yr gross against the engine's 4.54% net of tax and
costs.

**Tests.** `tests/test_pr126_selection_engine.py` (20). `ENGINE_VERSION` pins in two older tests moved to a7.

**Smoke.** `scripts/smoke/smoke-pr126-selection-engine.ps1 -Sha <sha>`. **Ran against `0b18880` (GitHub PR #31 merge):
5 PASS, 0 FAIL, 1 SKIP** (the 8 rows are stale until the 03:30 refresh re-measures them on a7). Stack gate before the
push (PRs 126-129 together): SQLite and Postgres 2,451 passed, 1 Python-3.13-only failure.

---

## PR 125 — Beat the Market clean-up: two strategies retired, tiers measured, a backtest that stopped over-trading (D87–D89)

**Plan.** First PR of the Beat the Market expansion approved 2026-10-13
([`docs/plans/BEAT_MARKET_EXPANSION_2026-10-13.md`](docs/plans/BEAT_MARKET_EXPANSION_2026-10-13.md), Claude doc linked
there). Phase 0 (the data check) ran first and is recorded in that file's section 4: nothing blocked the plan.

**What.**
- **Retired with a flag (D87):** Swing: Dip-Buy (17.9%/yr against QQQ's 21.3%, deeper drop) and Swing: Channel Breakout
  (21.2%/yr at nearly twice QQQ's worst drop). Each entry keeps resolving through `strategy_catalog.get` and keeps being
  measured; it is no longer offered as a new sleeve (`apply_strategy`) or a swap target (`swap_sleeve`), and the
  sleeve-count search only considers it for a book that still runs it. Explore folds them into "Tried and did not beat
  holding" with their numbers; a sleeve still on one shows a single button, "Move to Hold the Nasdaq index", which is the
  D47 swap (same size, nothing traded). `sw.js` iw-v60.
- **Measured tiers (D88):** `risk_label` is now the band the measured worst drop falls in (Medium ≤ 36%, Medium-high ≤ 45%,
  High ≤ 60%, Very high above). `designed_risk` keeps the hand label; `/strategies/backtests` adds `measured_risk`.
  Channel Breakout (-61.3%) read "High" beside Trend Nasdaq (-62.4%) "Very high"; both now read Very high.
- **Drift band (D89):** `_simulate` takes `drift_band` (default 0.01, so cores, blends and the frontier are unchanged). Volatility
  targeting uses 0.10.

**Root cause of the vol-targeting trade count (proven, not inferred).** The plan said "widen the rebalance band". Measured
on the shipped engine over the production window: widening `rebalance_band` did nothing (0.15 → 162.3 trades a year,
0.25 → 157.9, 0.5 → 201.7). Instrumented: the target moved 10.6 times a year, yet the book was re-trued ~80 times a year,
~70 of them for price drift alone, because `_simulate` re-trues any drift of 1% and a 3x leg beside its 1x base drifts
that far most days. Ruled out: the hysteresis band (above) and the vol estimate itself (10.6 changes a year). Fix:
re-true an unchanged target only past `drift_band`. At 0.10: 24.7 trades a year, 32.27%/yr against 32.03%/yr, worst drop
63.1% against 63.25%. Blast radius: every multi-leg spec at the 1% default; Factor Stack's 69 trades a year on a
buy-and-hold basket is the same effect and is left alone (it is replaced in PR 127 if MH1/MH2 pass). It was silent
because the trade count is reported, not gated, and tax drag hid it inside a plausible-looking 8.8%.

**Not changed on purpose.** `ENGINE_VERSION` stays `a6`: no field changes meaning, only volatility targeting's spec. Its
stored row updates at the 03:30 refresh. Measured on today's data it moves to "Very high" (63.1% worst drop), not "High".

**Tests.** `tests/test_pr125_catalogue_cleanup.py` (23, all failing on the old tree). `test_sleeves_mean_what_they_say`
and `test_the_sleeve_holds_what_the_rule_wants` added `btm_swing_dip` as a fresh sleeve; they now use `btm_trend_tqqq`
(identical basket). Gate: SQLite and Postgres 2,401 passed; the one failure (`test_no_card_rewrites_the_target`) fails
identically on `main` under the sandbox's Python 3.13 (docstring dedent) and not on CI's 3.12.

**Smoke.** `scripts/smoke/smoke-pr125-catalogue-cleanup.ps1 -Sha <sha>`. Public endpoints only. Run against the old build
before the push: 4 PASS, 14 FAIL (every new field), as expected. **Ran against `d0a2508` (GitHub PR #30 merge):
12 PASS, 0 FAIL, 1 SKIP** (volatility targeting is re-measured at the 03:30 refresh).

---

## Docs overhaul — 2026-10-07 (no app change)

- Wrote `docs/`: README (index), PRODUCT, ARCHITECTURE, DOMAIN, DATA_MODEL, API, FRONTEND, DEVELOPMENT, OPERATIONS,
  DECISIONS (D01–D68), HISTORY, BACKLOG, GLOSSARY.
- Rewrote the root README.
- Updated CLAUDE.md: test count, the moot `/dashboard` rule, a docs map, and the known funding exceptions.
- Moved 22 root plan files, 2 reviews, STATUS-V2, STATUS-ARCHIVE and PRODUCTION.md into `docs/archive/` (names unchanged).
  ROTATION.md moved to `docs/ROTATION.md`.
- Split STATUS.md: entries for PR 87 and earlier, plus the old top block, went to `docs/archive/status/STATUS-HISTORY-to-PR87.md` verbatim.
- Moved historical scripts to `scripts/archive/`: 128 deploy scripts, 64 pre-PR 88 smokes, the August phase shippers, the one-shot repairs.
  Repointed `tests/test_sleeves_mean_what_they_say.py` to `scripts/archive/deploy/_common.ps1`, and updated the "See ROTATION.md" messages.
- `docs/AGENTS.md`: fixed its closing "all four are still open" (two were fixed in PR 58) and added a currency note.
- **Left for the owner:** deleting `investwise.db` and `frontend/` (BACKLOG L2), and committing the untracked plans/design (above).

## PR 118b — thin intake routes (L7; Wave F, pure moves; plan v3 complete)

**What.** The business logic leaves `routes/intake.py` (953 → 635 lines) unchanged, by the same AST-driven move as 118a:
- `get_portfolio` → `services/portfolio_view.holdings`;
- `add_holding` → `intake_service.add_by_amount`;
- `_row_to_position` / `_persist` → `intake_service.row_to_position` / `persist`;
- `_last_buy` → `ledger_service.last_buy`;
- `_orders_payload` → `standing_order_service.orders_payload`.

`guarded_quote` is now a module name in `intake_service`, so the two tests that stand in for the quote target it there.
`PERF_RANGES` stays in the route.

**Gate.** Chunked local SQLite + Postgres:
- 2 real failures: `test_the_conversion_and_the_axis` read the NAV code's source in the route. It now reads `portfolio_view.py`.
- the known environment-dependent dismissed-cards test.

**Smoke.** `scripts/smoke/smoke-pr118b-thin-intake-routes.ps1 -Sha <sha>`. `/portfolio`, its rows and
`/portfolio/standing-orders` return exactly the keys recorded from production before the move (`8e19cdd`).

---

## PR 124 — a rule card says what it would do to your goal (D86)

**Owner, 2026-10-13:** "I would expect that the information on the goals chances would be also written in the
recommendation cards". The examples were "UGA is in an uptrend" (arm a 17% trailing stop) and "Arm the discipline for
Trend-Filtered Semiconductors".

**What.**
- **`POST /api/v1/plan/frontier/rule-impact {rules}`** (read-only) calls `preview(extra_rules=)`:
  - `_rules_context(extra=)` adds the proposed rules as if armed (ids `new:<n>`). A proposed stop on a holding with no
    rule yet gets its own column, the PR 123 way.
  - `goal_solve` (light) replays with and without them on the same 500 paths (`_replay_without`) →
    `rules.compare = {with, without, goal_pts}`.
  - The response lists each proposed rule as modelled, or not with the reason ("an entry, alert or weight rule, not a
    sale the goal model replays").
- **Today:** every card whose Accept creates rules (`apply.kind` create_rule/create_rules) gets a line under "Accept
  will". It reads "Goal impact: measuring…" and is filled in one card at a time after Today renders, cached for the
  session: "Goal impact: goal chance +0.4 pts (27.1% → 27.5%); chance the book halves 71.8% → 71.0%. SOXL strategy
  signal: not in the goal model (…)."
- `sw.js` → `iw-v59`.

**Tests (4).** `tests/test_a_rule_card_shows_its_goal_impact.py`:
- a proposed stop is compared with and without on the same paths;
- with no proposed rules there is no comparison;
- the endpoint passes the card's rules and rejects an empty list;
- Today renders the line on every rule-proposing card.

**Gate.** Chunked local SQLite + Postgres:
- one real failure: the new read-only POST had to join the COMPUTE_ONLY list in `test_the_doors_are_shut`. Fixed.
- the environment-dependent `test_dismissed_recommendations_are_counted_and_restorable`, which also fails on `main` locally.

**Smoke.** `scripts/smoke/smoke-pr124-rule-card-goal-impact.ps1 -Sha <sha>`. **Ran against `8e19cdd` (GitHub PR #28 merge): 6 PASS, 0 FAIL.**
- Today has 3 rule-proposing cards: QQQ uptrend, UGA uptrend, and the SOXL discipline card.
- UGA's proposed 17% trailing stop measures 0.0 pts. UGA's existing 15% trailing stop and stop-loss fire first, so the
  card says the new rule adds nothing.
- The SOXL entry signal is named as not modelled.

**QA (Pixel).** Today: "UGA is in an uptrend" and the SOXL discipline card each show a "Goal impact" line within a few
seconds.

---

## PR 118a — thin plan routes (L7; Wave F, pure moves)

**Plan v3, Wave F (structure, no behaviour change).** Owner go-ahead 2026-10-12.

**What.** The business logic leaves `routes/plan.py` (1,126 → 549 lines) unchanged, by an AST-driven move:
- **`services/plan_view.py`:**
  - `positions`, `book_measured`, `frontier_basis_text`, `portfolio_stats`, `goal_of`, `plan_dict`, `PERIOD_MULT`;
  - `sleeves_view` and `core_options_view`. These sit here rather than in `sleeve_service`, which would otherwise import
    itself.
- **`services/projection_service.py`:** `project()` (was the `goal_projection` handler) and `EXCESS_PP`.
- **`book_target.mix_report()`:** was the `mix_check` handler.
- **`services/war_room.war_room_payload`:** was `routes/war_room._war_room_payload`; the route keeps the old name as an
  alias.

Three services stopped calling route handlers as functions:
- plan health (projection + mix);
- the assistant context (projection);
- Today (book stats, war room).

The routes keep validation, `Depends` and response shaping.

**Tests.**
- New guard `tests/test_services_never_import_routes.py`: no file in services, engines, agents, the worker or core
  imports `app.api`.
- Moved targets: 7 tests import from `plan_view` / `projection_service`; 2 monkeypatch the war-room service.

**Gate.** Local SQLite and Postgres, run in six resumable chunks (the session restarts overnight killed hour-long
runs). The first pass found 8 failures, all from the move:
- 5 tests patched `signal_service` through the route module;
- an agent-roster line anchor (`services/war_room.py:18`) had been shifted by two added header lines.

Both are fixed. On the re-run, Postgres passed all 6 chunks. SQLite failed one test,
`test_portfolio_totals::test_dismissed_recommendations_are_counted_and_restorable`, which also fails on `main` on this
machine: it depends on live screener data that the provider rate-limited. CI is the check for it.

**Smoke.** `scripts/smoke/smoke-pr118a-thin-plan-routes.ps1 -Sha <sha>`. **Ran against `b973837` (GitHub PR #27 merge): 11 PASS, 0 FAIL.** All 6 moved endpoints return the keys they returned before the move. The 6 moved endpoints return exactly the keys
recorded from production before the move; `/plan` current value = NAV; plan health and Today build.

---

## PR 123.1 — hotfix: the goal solve failed on a per-asset volatility scale (incident)

**Incident, 2026-10-12, after PR 123 (`1ebe2aa`) deployed.** The first re-solve returned nothing, and the deploy log
showed `ValueError: The truth value of an array with more than one element is ambiguous`
(`goal_solve`, frontier_service.py:610). In production `est_kw["vol_scale"]` is one factor per asset (`fi.vol_scale`);
PR 123's held-ticker column did `float(vol_scale or 1.0)` on it. The tests passed because they never set `vol_scale`.
Every goal solve failed from this deploy until the hotfix, the nightly one included; the last good verdict (17:02)
kept being served.

**Fix.** A held ticker's column takes the mean of the per-asset scale (a scalar or no scale works as before).

**Test.** `test_a_per_asset_vol_scale_does_not_break_the_replay`: the replay with an array `vol_scale`. It fails on
`1ebe2aa` with the production error.

**Gate.** The local full-suite runs were killed twice by session restarts that night. The targeted goal/rules tests
passed locally (27), and CI's full `test` and `test-postgres` jobs were the gate. The fix was merged only when they were
green, because production could not re-solve until it shipped.

**Merged** `2dd8635` (GitHub PR #26) on 2026-10-13 07:55 on a green CI. The 04:10 nightly solve had failed on the broken build.

**Lesson.** A test fixture that omits a production input proves nothing about that input. A PR 123 test now passes
`vol_scale` the way production does.

---

## PR 123 — every rule shows its effect on your goal (D85, closes P3)

**Owner, 2026-10-12:**
- "it says to me that the rules are harming my chances but I have 30 rules... I need to know which one of them need my
  attention";
- "why does it not run on all the rules?";
- "you need to add to the rules cards the impact on the chances of meeting the goals".

**What was true.** The goal replay modelled the book as sleeves + one core basket + cash. A stop on CVX, JPM, GOOGL,
UGA, USO, VTI, VXUS or BND had no column to act on, so 22 of the 30 rules were "not simulated", and the card could only
say "your rules cost growth".

**What.**
- **Held tickers are modelled.** `_rules_context` finds every held ticker outside the sleeves that carries a sale rule
  (stop, trailing stop, activated profit-protect, take-profit). `rules_spec(holding_tickers=)` builds its spec,
  `fi.ticker_ils` prices it on the solve's calendar (carried forward, ≥90% coverage, ILS/USD only), and `goal_solve`
  gives it a column. The column is carved out of the core's share and re-centred on the core's drift, so it asks what
  the rule does, not whether the stock beats the market. The Edit-rules preview models them too.
- **Per-rule effect.** `_per_rule_impact`: each rule is switched off alone, on 500 paths, against the same paths with
  every rule on. It records:
  - `goal_pts` (negative = the rule costs the goal);
  - the halving chance with and without the rule;
  - `covered` when another rule on the same holding acts first;
  - for rules not replayed, `modelled: false` and a reason (an alert or weight rule, not held, profit-protect not active
    yet, too little history).
- **Retune (D82):** it now also searches the held tickers' take-profits and exits.
- **Rules tab:** `GET /rules` adds `goal_impact` per rule, plus whether the solve predates a rule change. Each rule card
  reads "Goal chance −3.4 pts · chance the book halves 6% without it, 1% with it", or why it is not modelled.
- **Plan goal card:** "Most of it comes from the drawdown guard (−10.2 pts), …; every rule's effect is on Holdings ›
  Rules."
- **Rules fingerprint:** it now counts take-profits too, so toggling one marks the verdict stale.
- `sw.js` → `iw-v58`.

**Tests (7).** `tests/test_every_rule_shows_its_goal_impact.py`:
- `ticker_ils` alignment, FX and coverage;
- `rules_spec` models a held ticker;
- every rule gets an effect or a reason (covered, alert, guard);
- the light preview models holdings but skips the per-rule pass;
- the fingerprint counts take-profits;
- GET /rules carries `goal_impact`;
- the retune can pause a held ticker's take-profit.

**Gate.** Local SQLite 2373 and Postgres 2373 passed; ruff clean.

**Smoke.** `scripts/smoke/smoke-pr123-rule-goal-impact.ps1 -Sha <sha>` (after one re-solve). **Ran against `2dd8635` (after the PR 123.1 hotfix, GitHub PR #26): 7 PASS, 0 FAIL.**

**What the first per-rule solve said (2026-10-13 08:00):**
- 8 held tickers modelled: USO, VXUS, JPM, CVX, UGA, VTI, BND, GOOGL. 26 active rules measured, 22 modelled, 4 weight
  rules with a reason.
- No holding rule moves the goal chance by a full point (−0.4 to +0.6 each). 9 are covered by a tighter rule on the
  same holding: the trailing stops on BND, CVX, GOOGL's stop-loss, JPM, UGA, USO, VTI and VXUS.
- The ~72% chance of halving comes from the sleeves. The drawdown guard is paused, so the D83 card offers guard
  25% / sells 50% / re-arms 5 points under: goal 27.1% → 14.3%, halving 71.8% → 2.2%. The solve takes 65 s, up from
  ~20 s.

**QA (Pixel).**
1. Holdings › Rules: each rule card has a "Goal chance …" line or a "not in the goal model (reason)" line.
2. The Plan goal card names the rules the cost comes from.

---

## PR 122 — an ignored goal card stays ignored (hotfix)

**Owner, 2026-10-12:** "this recommendation card keep coming back to me after I click on the ignore button (it should
disappear for one week)". The card was "Set a target this book can reach: 4.1%/yr".

**Cause.** The seven goal/frontier cards built their id from the stored solve's row id (`rec_goal_target_{row.id}`).
Every re-solve writes a new row:
- the nightly solve;
- a thresholds save;
- a refresh (several today: deploys and the PR 121 checks).

So the same card returned under a new id, and Ignore (keyed by id) no longer matched it.

**Fix.** Stable ids per card kind: `rec_frontier_book`, `rec_goal_{core,protect,mix,deposit,target,deadline}_book`. A
mute now lasts its window (Ignore 7 days by default). A severity rise still un-mutes it (`moved_on`). The
`rec_goal_protect_` prefix the Plan tab reads is unchanged.

**Tests.** `tests/test_an_ignored_goal_card_stays_ignored.py`:
- dismiss, re-solve (a new row), and the card stays hidden. This fails on `main`, where it came back as
  `rec_goal_target_<new row id>`;
- no card id carries `{row.id}`.

**After deploy.** Cards ignored before this fix used the old ids, so Ignore the target card once more; it then stays
hidden for 7 days.

**Gate.** Local SQLite 2366 and Postgres 2366 passed; ruff clean.

**Smoke.** `scripts/smoke/smoke-pr122-goal-cards-stay-ignored.ps1 -Sha <sha>`. **Ran against `35b7452` (GitHub PR #24 merge): 5 PASS, 0 FAIL** (Today's target card is `rec_goal_target_book`).

---

## W0-5 — remove what nothing uses (L2)

**Owner, 2026-10-12:** "yes, you can delete them".

**What.**
- `git rm investwise.db` (a Phase-2 SQLite snapshot with no `alembic_version`) and `frontend/package-lock.json` (an abandoned
  React/Vite scaffold).
- The CORS default changes from `http://localhost:5173` to empty, and the middleware is added only when `FRONTEND_ORIGIN` is
  set. The app is same-origin (`/app`).
- `docker-compose.yml` drops the ghost origin; `.env.example` documents the empty default.

**Not changed in production yet.** Railway still sets `FRONTEND_ORIGIN=http://localhost:5173`, so production keeps allowing
that origin until the variable goes. Removing it is one owner step after this merges: delete the `FRONTEND_ORIGIN` line from
`.railway/railway.ts` (Claude can do it), then `railway config plan` shows "1 to change" (the variable deleted) and
`railway config apply` removes it.

**Tests (3).** `tests/test_no_ghost_files_or_origins.py`:
- the files are not tracked;
- the default is empty;
- a ghost origin gets no CORS headers when none is configured.

**Gate.** Local SQLite 2364 and Postgres 2364 passed; ruff clean.

**Smoke.** `scripts/smoke/smoke-w0-5-remove-unused.ps1 -Sha <sha>`. **Ran against `64128a8` (GitHub PR #23 merge): 4 PASS, 0 FAIL, 1 SKIP** (CORS: Railway still sets `FRONTEND_ORIGIN`).

---

## PR 117 — keyboard and focus (L12, D84)

**Plan v3, Wave E, last PR.** D-i: both looks were built and shown, plus today's accidental hybrid. The owner, 2026-10-12:
"I liked option A but I do want the blue highlight" → **D84**.

**What (`index.html` only).**
- **One `.seg`:** look A (full-width rounded track, 14px, 9px padding) with the selected segment in solid blue. The second
  block is deleted, and so are the inline patches it needed (`#planSeg` display/flex, `#h_mode`/`#h_rng` width).
- **Theme:** `:root` gains `--warn` (#e5b857, the colour every fallback already used). The undefined `--muted` → `--mut`,
  which fixes the bright "Ignored" / "Marked done" labels. `--fg` → `--ink`.
- **Focus:** a global `:focus-visible` ring. `.lvl` inputs lose `outline:0` and their row gets a `:focus-within` ring.
- **17 click targets** (4 modal ✕, 8 links, the health chips, the rules banner, the rating, the agent line) get
  `role="button" tabindex="0"`; the ✕ also gets `aria-label="Close"`. The 4 modals get `role="dialog" aria-modal="true"`.
- **One key handler:**
  - Enter/Space press a button-role element;
  - Escape closes the sheet, else the open modal;
  - Tab wraps inside an open sheet.

  The sheet saves the element that opened it, focuses its first control, and gives focus back when it closes.
- `sw.js` → `iw-v57`.

**Tests (4).** `tests/test_the_app_works_from_a_keyboard.py`:
- every `var(--x)` is defined or has a fallback;
- every clickable span/div is a button (backdrops allow-listed);
- `.seg{` appears once, with the blue selection;
- there is a focus ring, the key handler covers Enter/Space/Escape, and the sheet returns focus.

**Gate.** Local SQLite 2361 passed. The local Postgres run was stopped by the host for low memory; the owner accepted CI's test-postgres for this PR (green).

**Smoke.** `scripts/smoke/smoke-pr117-keyboard-focus.ps1 -Sha <sha>`. **Ran against `acc625f` (GitHub PR #22 merge): 7 PASS, 0 FAIL. Wave E complete.**

**QA (Pixel + desktop).**
1. The Pixel: Holdings › Positions/Rules, Plan › Goal/My mix/Explore and a holding's chart range all show the blue look-A
   control.
2. Desktop: Tab shows a blue ring; Enter on "what's this?" opens the explainer; Escape closes it.
3. Desktop: open Plan › Card thresholds, Tab cycles inside the sheet, Escape closes it and focus returns to the button.
4. Today › history: "Ignored" reads grey, not bright.

---

## PR 116 — say the true thing (L3, L4, L5, L6, L9, L14; D80, D81)

**Plan v3, Wave E.**

**What.**
- **L4, the cash target is not a floor.**
  - Renamed `funding_service.cash_floor_pct()` → `cash_target_fraction()` and `cash_floor_ils()` → `cash_target_amount_ils()`.
    These are not `cash_target_pct/ils`: those names belong to the plan columns, and the column is a percentage while the
    function returns a fraction, which is the exact confusion L4 is about. The old names stay as deprecated aliases.
  - The funding payload adds `cash_target_ils` / `cash_target_pct` beside the old keys.
  - `headsup.MIN_TRADE_ILS` → `MIN_CARD_TRADE_ILS` (alias kept).
  - "floor" → "cash target" wherever the value shown is the soft target: the raise-cash card, the plan-health cash line,
    the sleeve-funding refusal, the funded-buy how-line, the buy-back card, the phase-in tip, two Plan-tab lines and the
    on-plan help text. "Hard floor" stays where it is the ₪150 minimum.
- **L6, the copy names real places.** "Cash tab" → "Holdings › Set liquid cash" (the Edit-goal sheet now links to it, and
  the goal-deposit card's how-line changes). "Goal settings" → "Tap Edit next to Target". "the Rules tab" →
  "Holdings › Rules".
- **L5.**
  - Fixed the stale docstrings: the `tables.py` table count, NavSnapshot/nav_history "never written", buyback_hold storage,
    `is_core`, and the frontier pipeline map. `market_state.py` was already gone.
  - Deleted the dead `pyproject.toml` warning filter.
- **L9.** `core.money.money` → `display_money`, `tables.money` → `db_money`, with aliases. A guard forbids importing the
  ambiguous name.
- **L14 / D80.** With a core whose basket holds commodities (All-Weather: IAU, DBC), the commodity card and the redeploy
  research's commodity swaps use only those funds, ranked by the same screen with the same trend-dead filter. New setting
  `commodity_buys_core_only` (1 = on, default; 28 settings). Production's core (`bal_6040`) holds none, so nothing changes
  there today. The "best trend right now" idea is parked as BACKLOG P12.
- **L3 / D81.** Sentry is deleted (the `main.py` block and `settings.sentry_dsn`).
- **Not done: W0-5** (deleting `investwise.db` and `frontend/`). It needs the owner's permission; asked in the PR 116 report.
- `sw.js` → `iw-v56`.

**Tests (8).** `tests/test_say_the_true_thing.py`:
- no copy names a tab that does not exist;
- the soft target is not called a floor;
- the payload names the target and keeps the old keys;
- the commodity card buys the core basket when a core is chosen;
- without a core, or with the setting off, it buys the screen leader;
- redeploy research swaps only within the core's commodities;
- there is no Sentry;
- the two money helpers have their own names.

**Gate.** Local SQLite 2357 and Postgres 2357 passed; ruff clean.

**Smoke.** `scripts/smoke/smoke-pr116-say-the-true-thing.ps1 -Sha <sha>`. **Ran against `83af09f` (GitHub PR #21 merge): 7 PASS, 0 FAIL.** The plan-health cash line reads "between your ₪150 cash target and ₪1,500 redeploy line".

**QA (Pixel).**
1. Plan › Health: the cash line says "cash target".
2. Plan › Edit goal with 2+ standing orders: the "change them in Holdings › Set liquid cash" link opens Liquid cash.
3. Plan with no goal: "Tap Edit next to Target".

---

## PR 121.1 — the halving limit is a hard limit (D83)

**Owner decision, 2026-10-12.** "I want to treat the limit as a hard limit."

**What.**
- `_tune_protection` adds `breach` (today's chance of halving is over the limit). A breach makes the best setup inside
  the limit material even when it lowers the goal odds.
- The card reads "Bring your crash risk inside your limit: halving X% -> Y%". Its why says the risk, the limit and the
  cost ("Staying inside it costs N points of goal odds"), and the impact line keeps the goal odds before -> after.
- Accept is unchanged: it arms or re-levels the guard and pauses what the setup pauses.
- Inside the limit nothing changes: a costlier setup is still never offered. Since the card exists, the money/time
  suggestions are sized on the retuned book (D1 b).

**Tests (4)** in `tests/test_the_retune_searches_properly.py`:
- production's shape (no guard, 68.3% vs 2.6%) → arm guard 20%;
- inside the limit a costlier setup is not offered;
- the breach sentence;
- the card reaches Today and Accept arms the guard.

**Gate.** Local SQLite 2349 and Postgres 2349 passed; ruff clean.

**Smoke.** `scripts/smoke/smoke-pr121-1-hard-limit.ps1 -Sha <sha>` (after one re-solve). **Ran against `b153a73` (GitHub PR #20 merge): 5 PASS, 0 FAIL.**
By the time of the run, the breach card had already appeared and been accepted. Production now has a drawdown guard at
20% (note "armed by the goal's protection card"). The re-solve measures today at 2.2% halving, inside the 2.6% limit, and
18.9% goal odds, so no protect card shows. An older, inactive 30% guard row remains on Holdings › Rules.

**QA (Pixel).** Today shows "Bring your crash risk inside your limit…" with both chips. Accept it only if you want the
guard armed: it arms the guard at the level on the card, and one tap on Holdings › Rules pauses it again.

---

## PR 121 — the protection retune searches properly (D82)

**Plan v3, Wave E.** Owner's question, 2026-10-11: why the goal card said "already the best". Live, that rested on two
setups (guard 15% vs 20%, sleeve stops already paused), and "take-profits measured neutral" was never re-measured.

**What.**
- **The search.** `_tune_protection` now crosses:
  - the sleeve exits, kept or paused;
  - each sleeve's take-profits, kept or paused (all, none, or one at a time);
  - the guard's level × sell size × re-arm gap.

  It runs in two passes: every structure at today's guard plus every guard at today's structure, then every guard at the
  best structure. Each setup is screened on 250 paths, capped at 120 setups, and the best 3 are re-measured on all 1,000.
  The pick is still the best goal odds with halving at or under the limit. On the test book the solve takes about 2×
  as long without resampling (6 → 13 s); the Card-thresholds sheet now says "~1 min" when it re-solves.
- **Four new settings (27 in all):**
  - `guard_sell_fraction_pct` (default 25) and `guard_rearm_gap_pts` (default 2.5): the live guard's sell size and re-arm
    gap. `advanced_rules.derisk_fraction()` / `guard_rearm_pct()` read them in the de-risk card, the re-arm test and the
    replay's `rules_spec`.
  - `guard_fractions_tried` (25, 50) and `guard_rearm_gaps_tried` (2.5, 5): what the retune tries.

  `guard_levels` widens from (15, 20) to (15, 17.5, 20, 25). The live defaults are unchanged.
- **The card can propose:**
  - pausing a take-profit (`rules_spec` now carries `tp_rule_ids`; Accept pauses by id, like the stops);
  - moving the guard's sell size / re-arm gap. Accept writes these plan settings and refuses untouched if they moved
    since the solve.

  The suggestions are sized on the retuned book through the same `_setup_specs`.
- **The sentences.**
  - The card: "N setups of your protective rules were replayed…". It says "Pausing the take-profits was measured too and
    did not do better" only when it was measured.
  - The Plan goal card: "Of the N protection setups measured, this is already the best…".
  - "Every setup" and "measured neutral" are gone from the code.
- `sw.js` → `iw-v55`.

**Tests (9).** `tests/test_the_retune_searches_properly.py`:
- a take-profit that costs the goal is paused;
- guard 17.5% beats 15% under the limit and is proposed;
- the sell size and gap are searched;
- the grid is wide and capped, and the finalists are re-measured in full;
- the sentences claim only what was measured;
- the new settings default to today's behaviour and the live guard reads them;
- `tp_rule_ids` are carried;
- Accept pauses a take-profit and writes the guard settings;
- moved settings are refused untouched.

Updated: the old pins on 6 candidates, 23 settings, `guard_levels` (15, 20) and the guard spec's keys.

**Gate.** Local SQLite and Postgres each ran 2345 tests. The only failures were those two old pins, which pass after
the update on both databases. ruff is clean.

**Also recorded (owner, 2026-10-12).**
- **PR 119 merge smoke:** `b0a8e87`, 7 PASS, 0 FAIL. Merge deploy `69e6bd79` built from the DOCKERFILE.
- **Ops:** the daily Postgres backup schedule is set; `redis-volume` is deleted (OPERATIONS §7).

**Smoke.** `scripts/smoke/smoke-pr121-protection-retune.ps1 -Sha <sha>`. **Ran against `65e6a13` (GitHub PR #19 merge): 8 PASS, 0 FAIL**
- The first run reported a false FAIL: the script compared `15.0` with `15` as text. It is fixed in PR 116.
- One on-demand re-solve took 22 s and measured 20 setups, take-profits included.

**Finding → D83 (owner, 2026-10-12: "treat the limit as a hard limit").** Production has no guard armed, and today's
rules have a 68.3% chance of halving against a limit of 2.6%. Fourteen setups are within the limit; the best is guard
20% at 18.9% goal odds against 30.9% today. The card offered only gains, so it said nothing. Meanwhile the Dials sheet
said "re-arming protection is what the app would suggest", which the card never did. Fixed in PR 121.1.

**QA (Pixel).**
1. The Plan goal card's protection sentence names a count of setups.
2. The Card-thresholds sheet shows the 4 new rows, and the list rows accept "25, 50".
3. If a "Retune your protection" card appears, its action lists exactly what Accept changes.

---

## PR 119 — the deploy is infrastructure as code (Railway retires `railway.json` on 2026-12-01)

**Plan v3, dated item (deadline 2026-11-15).** Done on 2026-10-11. The owner applied the Railway change; Claude
prepared and verified it.

**What we found before touching anything:**
- **Everything that made the deploy safe lived only in `railway.json`:** the Dockerfile build, migrations before
  deploy, the `/health/ready` healthcheck and restart-on-failure. The service's own settings were empty, with
  builder **RAILPACK**.
- **`railway config migrate`'s generated file was incomplete.** It kept the start command, healthcheck and preDeploy,
  left the builder as a comment, and dropped the restart policy and the 300 s pre-deploy timeout. Applying it as
  generated would have built without our Dockerfile (non-root user, no secrets in the image).
- **The first `railway config plan` was destructive.** It proposed deleting **all 32 service variables**
  (`JWT_SECRET`, `DATABASE_URL`, the OAuth and VAPID secrets…) and detaching the GitHub source, because an IaC file
  declares the full desired state. It was caught at plan time and not applied.

**What.** `.railway/railway.ts` declares:
- the GitHub source (`main`);
- all 32 variable names as `preserve()` (values never in the file; add a name before adding a variable in Railway);
- the typed `build` (DOCKERFILE, `Dockerfile`);
- the typed `deploy`: start command, `alembic upgrade head && alembic current` with a 300 s timeout, `/health/ready`
  with a 300 s timeout, 3 restart retries.

`restartPolicyType` is left implicit: ON_FAILURE is Railway's default and its API stores it as null, so declaring it
was a permanent phantom diff. `railway.json` is deleted. The three deploy tests read the TypeScript file
(`tests/_deploy_config.py`), and `test_the_deploy_is_infrastructure_as_code.py` pins the builder, retries, timeout
and that `railway.json` never returns.

**Sequence:**
1. Read-only: `railway config migrate` dry run and `config pull --json`.
2. `migrate --apply` cleared the Config-as-Code setting. No deploy was triggered.
3. `config plan`: destructive, so the file was fixed.
4. `config plan`: `0 to add, 2 to change, 0 to destroy`.
5. The owner ran `config apply` (Claude's attempt was blocked by the tool's safety check).
6. The apply triggered deployment `73db81bd` of `fd525ab`: **SUCCESS**. Its manifest reads DOCKERFILE / `Dockerfile` /
   `/health/ready` 300 / pre-deploy 300 / ON_FAILURE / 3.
7. Read-only after: 32 + 11 Railway-provided variables intact; source `eranganot/Investwise-pro@main`;
   `config plan` reports "already up to date".

**Windows note.** The `railway` npm SDK checks the CLI version through `$_`, which Git Bash and npm shims break. Run
plan/apply from PowerShell with `$env:_` set to the real `railway.exe` (OPERATIONS §6 item 7).

**Gate.** Local SQLite 2333 + Postgres 2335 passed, ruff clean. The SQLite run crossed midnight and two
`test_standing_orders.py` tests failed once; both pass on re-run on both databases, so they are date-boundary flakes
(probably "today" read twice). They are not caused by this PR.

**Smoke.** `scripts/smoke/smoke-pr119-railway-iac.ps1 -Sha <sha>`. Verified against production on `fd525ab` before the push: 7 PASS. **Ran against `b0a8e87` (GitHub PR #18 merge): 7 PASS, 0 FAIL.**

---

## PR 115 — every decision is a setting; one minimum trade (D-c, D-d)

**Plan v3, Wave E, first PR.** Owner decisions at the go-ahead (2026-10-11), recorded as D77–D81:
- **D-c:** one minimum.
- **D-d:** all 13 constants editable.
- **D-g:** core-basket commodities. A "best trend right now" pick is parked, at the owner's request.
- **D-h:** delete Sentry.
- **D-i:** screenshots at PR 117.

**What.**
- **13 more `thresholds.SPEC` keys** (23 in all), each defaulting to the constant beside the code that reads it, read
  through `thresholds.get` under the request's or job's `use(plan)`:
  - `concentration_cap_pct`: default = your risk tolerance's row. `effective_caps` honours the override, so every buy
    cap, trim card and health score follows it.
  - `sleeve_drift_band_pts`.
  - `min_resize_pts`, `material_gap_close_pct`, `material_vol_drop_pts` (the goal solver's resize bars).
  - `ignore_mute_days`, `done_mute_days`, `refire_change_pct`.
  - `near_rule_pct`, `near_trail_giveback_pct`, `near_cap_pts`.
  - `ideas_shown`, `max_idea_cards` (whole numbers).
- **D-c, one minimum.** `thresholds.card_floor_ils(nav)` is the larger of the card's ₪ / %-of-book minimums and the
  smallest funded trade. `headsup.split` uses it, and below it the commodity card is silent: it used to degrade into an
  un-actable "Buy ₪180 of X" heads-up. `/plan` reports `thresholds_effective_card_floor_ils`, and the Card-thresholds
  sheet states it ("Smallest trade card today: ₪…"). `sw.js` → `iw-v54`.
- **Not made settings, by choice (inventory P4):** `CASH_FLOOR_PCT` and Kelly (already overridden per plan),
  `OBJ_TARGET` (the core/frontier sets the book target), ranking internals and computational sizes.

**Tests (6, all fail on HEAD).** `tests/test_every_decision_is_a_setting.py`:
- the 13 defaults equal today's constants;
- each override reaches its reader, including the cap through `effective_caps`;
- the floor is never under the funded minimum;
- a small commodity gap is neither a card nor a heads-up;
- `/plan` has 23 settings and the floor.

**Smoke.** `scripts/smoke/smoke-pr115-settings.ps1 -Sha <sha>`. **Ran against `fd525ab` (GitHub PR #17 merge): 8 PASS, 0 FAIL.** 23
settings live; the concentration-cap default is 40% (risk tolerance High); the smallest trade card is ₪250.

**QA (Pixel).** Plan › Card thresholds shows the 13 new rows and the "Smallest trade card today" line.

---

## PR 114b — migration 0029 drops the legacy tables (D76, stage 3 part 2, ships alone)

**Plan v3, Wave D, last PR.** It runs after PR 114a is live (nothing maps these any more).

**What.** `alembic/versions/0029_drop_legacy_tables.py` drops:
- `user_actions`, `decision_items`, `decision_feeds`, `broker_connections`, `tax_profiles`;
- `positions.bucket_id`, with its FK, via `batch_alter_table`, so SQLite rebuilds and Postgres drops the column and
  its constraint;
- then `buckets`.

Children go before parents. Every drop is guarded, because `0001_initial` builds from today's metadata and a fresh
database never had these tables. The downgrade recreates them empty, `bucket_id` FK included.

**Data dropped.** 1 `decision_feeds` row and 3 `decision_items` rows, from one call to the deleted
`/decision-feed/generate`. Everything else was empty (read-only counts in PR 113's entry).

**Verified locally on Postgres 16 (mandatory for this stage).** On a scratch database: upgrade head, downgrade -1
(the tables and the `fk_positions_bucket_id_buckets` constraint come back), insert a feed row, upgrade head. All six
tables, the column and the FK are gone; only `positions_account_id_fkey` remains; head is 0029.
`tests/test_the_legacy_tables_are_dropped.py` does the same round trip on SQLite in CI.

**Smoke.** `scripts/smoke/smoke-pr114b-drop-legacy.ps1 -Sha <sha>`: schema 0029; `/portfolio`, Today, the health check
and the rules list all read normally. **Ran against `bf224a7` (GitHub PR #16 merge): 6 PASS, 0 FAIL.** Production schema is
`0029_drop_legacy_tables`. A read-only query confirmed none of the six tables and no `positions.bucket_id` remain; 8
positions and 29 rules read normally. **Wave D complete.**

---

## PR 114a — the legacy tables are no longer mapped (D76, stage 3 part 1)

**The plan's order is inverted, deliberately.** It said "114.0: a migration drops the tables; 114: remove the model
classes". But `positions.bucket_id` is mapped on the live `Position` model. Dropping the column while the old code
serves would fail every positions query until the next deploy, which means NAV, Today and Holdings. D17 ("a migration
ships alone; nothing reads it until the next PR") describes ADDS. For a DROP the safe order is the mirror image: the
code stops mapping first, then the schema follows. So:
- **PR 114a (this, code only):** the models `Bucket`, `TaxProfile`, `DecisionFeed`, `DecisionItem`, `UserAction` and
  `BrokerConnection` leave the ORM, along with `Position.bucket_id`, `User.decision_feeds` and `Entity.buckets`. The
  tables stay in the database, unmapped and harmless.
- **PR 114b:** migration 0029 drops them, shipped alone.

**Tests.** `test_persist_feed_with_items` deleted. The migration-chain, startup-DDL and schema tests pass on SQLite and
Postgres.

**Smoke.** `scripts/smoke/smoke-pr114a-unmap-legacy.ps1 -Sha <sha>`. Schema still 0028; `/portfolio` NAV equals the sum
of rows; Today and the health check build. **Ran against `523bbcf` (GitHub PR #15 merge): 5 PASS, 0 FAIL** (8 positions,
NAV = sum, health 61/100).

---

## PR 113 — legacy removal, stage 2: the decision-feed cluster (D76)

**Plan v3, Wave D, second PR.**

**Deleted.**
- Routes: `routes/decision_feed.py` (`/decision-feed/demo|generate|latest`) and `routes/learning.py` (`/actions`,
  `/learning/profile`).
- Functions: `/decision-feed/weekly` and `/tax/review`. `workflows.py` keeps `/health-check`, `/risk/alerts` and
  `/scenario`.
- `services/pipeline.py` and `agents/allocation_agent.py`.
- Engines: `learning_engine`, `xai_engine`, and `safety_engine`, which moved here from stage 1 because only the
  pipeline imported it.
- Two schemas left with no importer (`schemas/feed.py`, `schemas/explainability.py`), plus `schemas/output_contract.py`.
- `feed_service.build_recommendation`, the feed's output mapper, whose only caller was its own test.

**Kept on purpose.** `engines/state_machine.py` and the lag, decision, risk and tax engines (the war room and What-if
use them), and `services/demo_data.py` (the war room's `demo_signals` path).

**Tests.**
- Deleted: `test_xai.py`, `test_learning_engine.py`, `test_safety_engine.py`, the AllocationAgent veto tests (3), the
  feed API tests (3) and the output-mapper test.
- The roster test and `docs/AGENTS.md` changed in the same commit, as that test requires: the AllocationAgent row,
  anchor and section are replaced by a "deleted" note.
- `test_persist_feed_with_items` stays until PR 114 drops the models.

**Smoke.** `scripts/smoke/smoke-pr113-legacy-stage2.ps1 -Sha <sha>`. **Ran against `80c3aed` (GitHub PR #14 merge): 15
PASS, 0 FAIL.** The 7 deleted routes return 404/405; health-check, risk alerts, scenario, the war room, What-if and
Today all answer.

**Production rows before stage 3** (read-only, 2026-10-11, `transaction_read_only = on`):

| Table | Rows |
|---|---|
| `user_actions` | 0 |
| `decision_items` | 3 |
| `decision_feeds` | 1 |
| `broker_connections` | 0 |
| `tax_profiles` | 0 |
| `buckets` | 0 |
| positions with `bucket_id` set | 0 |

The 1 feed / 3 items came from a single call to the now-deleted `/decision-feed/generate`. PR 114.0 drops them.

---

## PR 112 — legacy removal, stage 1 (D76)

**Plan v3, Wave D, first PR.** Owner: "delete in 3 stages" (D-j → D76).

**Re-checked at HEAD:**
- `index.html` calls none of the routes below (0 hits each).
- The only scripts naming them are under `scripts/archive/`.
- No live module imports them.

**Deleted.**
- Routers (each held only legacy routes): `lag`, `whs`, `simulation`, `safety`, `tax` (`/tax/preview`), `risk`
  (`/risk/preview`), `allocation`, `backtest`, `fees`, `screener`, `jobs`, `broker`, `entities`.
  - `/auth/status` moved to `auth.py`, same path.
- Functions: `/market/quote` and `/fx/rate`. `market.py` keeps `/research/events`, `/data-status` and
  `/providers/health`.
- Celery (`worker/celery_app.py`, `worker/tasks.py`) and the `celery`/`redis` pins plus `redis_url`.
- The broker scaffold (`app/brokers/*`, `services/broker_sync.py`) and its settings.
- The `market_refresh` job and `services/market_state.py`: it scanned and discarded the result.
- The unused `google-genai` pin (L3).

**Not deleted, and why.**
- **`engines/safety_engine.py`.** The plan put it in stage 1, but `services/pipeline.py` (stage 2) still imports
  it. It goes in PR 113.
- **The engines behind the deleted routes.** Backtest, fee, screener, whs and simulation are still used by live
  code; only the HTTP routes were legacy.

**Tests.**
- Deleted: `test_broker_sync.py`, `test_jobs.py`, the safety-route API test, the screener-endpoint test, the
  market-refresh test, the broker half of the Tel Aviv test.
- Rewritten to live routes:
  - backtest and fees keep their `/recommendations` halves;
  - the audit probe uses `/recommendations/restore`;
  - the loop-freedom race uses `POST /portfolio/add` (the live route that quotes).
- Updated: the PR 107 job guard (10 jobs) and the PR 110 public allowlist.
- **Found while doing this:** the loop test left a `/__control/slow_async` route on the shared app, which the PR 110
  public-route guard then saw in some orders. It now removes the route afterwards.

**Smoke.** `scripts/smoke/smoke-pr112-legacy-stage1.ps1 -Sha <sha>`. Against `cb4c768` it FAILs, as it should: all 17
routes are still served and the scheduler has 11 jobs. **Ran against `26d2ab0` (GitHub PR #13 merge): 28 PASS, 0 FAIL.**
All 17 deleted routes return 404, every live neighbour returns 200, and the scheduler has 10 jobs.

---

## PR 111 — logging out ends this browser's session

**Plan v3, Wave C, second PR (D73, D-f option 2: "only the specific browser currently used").** No migration:
`revoked_tokens` already existed for refresh-token rotation, so the planned PR 111.0 was dropped.

**What was wrong (S2, reproduced live 2026-10-11).** The PR 111 smoke against the PR 110 build minted a throwaway
token, logged it out, and replayed it: 200. `/auth/logout` deleted the cookie and nothing else. The 30-day SUPERADMIN
JWT inside it stayed valid to anyone holding a copy, and `require_role` never consulted `revoked_tokens`.

**What.**
- `/auth/logout` decodes this browser's cookie (and a bearer token, if one is sent) and writes each `jti` to
  `revoked_tokens`.
- `require_role` refuses a revoked `jti` with 401 "this session was logged out". **PR 111.1:** the revoked set lives
  in memory and is reloaded from `revoked_tokens` at boot, so there is no database read in the auth path. The first
  version read the table per request (cached 60 s). On Postgres that put a pooled connection into every authenticated
  request, and CI showed asyncpg's `Connection._cancel` left un-awaited across loops in
  `test_rbac_enforced_when_auth_on` (the CLAUDE.md cross-loop trap). One process (no `--workers`), so in-memory is
  exact.
- Other devices and the agent key are unaffected. To end every session at once, rotate `JWT_SECRET`.

**Tests.** `tests/test_logout_ends_this_session.py` (4):
- replaying a logged-out cookie or bearer token gets 401, and it still does after a cold cache;
- another device's session still works, and so do a fresh login and the agent key;
- a garbage cookie at logout is harmless.

The two replay tests fail on HEAD.

**Smoke.** `scripts/smoke/smoke-pr111-logout.ps1 -Sha <sha>`. It uses a throwaway m2m token minted by the agent key,
never the owner's session. Against the PR 110 build it FAILs at "the same token after logout -> 200", which is S2,
reproduced live. **Ran against `cb4c768` (GitHub PR #12 merge, 111 + 111.1): 7 PASS, 0 FAIL.** **Wave C complete.**

---

## PR 110 — authorisation and honesty at the edges

**Plan v3, Wave C, first PR.** Owner decisions at the go-ahead (2026-10-11):
- **D74:** "me as admin can do everything." SUPERADMIN keeps every route.
- **D73 (D-f option 2):** logout ends only this browser's session. That is PR 111, and it needs no migration, so
  PR 111.0 is dropped.

**What was wrong, and what changed.** Every item is proven by a test that fails on HEAD.
- **S1.** 18 write routes accepted a READ_ONLY token: card accept, dismiss and restore; heads-up dismiss; position
  PUT/DELETE; rules CRUD, toggle and evaluate; push subscribe, unsubscribe, test and check; broker connect and sync.
  All are ANALYST+ now, and broker is SUPERADMIN. Compute-only POSTs stay READ_ONLY. Nothing changes for the owner:
  the browser session and the agent key are SUPERADMIN.
- **S4.**
  - `/providers/health` (leaked held tickers through `quote:<TICKER>`) and `/adversary/diagnostics` are SUPERADMIN.
  - `/markets/summary` needs sign-in and is cached 15 min. It was one Gemini call per anonymous hit.
  - `/docs`, `/redoc` and `/openapi.json` are off in production.
- **C6.** The mock broker is refused in production. Two bodyless POSTs used to write TEVA/GOLD/BOND into the real
  book with no ledger row.
- **C7b.** `/whatif` falls back to demo observations only when `demo_signals` is on, and reports `grounded`. An empty
  book was shown "Buy TEVA (NYSE)".
- **C8.** `/ask` runs the digest's `unsupported_numbers` check, with numbers in the question allowed. An answer that
  quotes a figure the data doesn't contain is withheld (`verified: false`). Every answer ends with "Not financial
  advice.".
  - The portfolio, holding and macro summaries get the same check plus the disclaimer.
  - Web research is labelled `verified: false`, because it quotes outside figures by design, and is always
    disclaimed.
  - Found while fixing: research labelled a USD price "₪". It now uses the ticker's own currency.
- **S3.** Push unsubscribe deletes only the caller's row; the owner also matches legacy rows saved under the
  superadmin name. Subscribe refuses to move an endpoint to another subject.
- **S5.** `core/security.py`, `require_api_key` and the `api_key` setting are deleted. The false boot warning
  "write endpoints are unauthenticated" is replaced by an ERROR when `REQUIRE_AUTH` is off in production.
- **L15.** Grounded research falls back to ungrounded only on HTTP 400. A 429 is now one call and the billing
  message, not two calls and "temporarily unavailable".

**Not in this PR:** C7 (`/decision-feed/weekly`, no UI caller) goes with the legacy deletion (plan PR 113).

**Class-closers.** `tests/test_the_doors_are_shut.py` (12, all fail on HEAD):
- write routes ANALYST+ unless COMPUTE_ONLY;
- no unauthenticated route outside the PUBLIC allowlist;
- a behavioural READ_ONLY-403 / owner-allowed check.

**Smoke.** `scripts/smoke/smoke-pr110-doors.ps1 -Sha <sha>`. The broker check runs only with a proven `-Sha`: on
the old build it would write. **Ran against `cd673f0` (GitHub PR #11 merge): 13 PASS, 0 FAIL.**
- Anonymous: 401 on all three gated routes; `/docs` and `/openapi.json` 404.
- The agent key gets 200 on all three.
- `/ask` answered (verified); `/whatif` grounded.
- The broker check passed on "No brokerage connection" (sync without connect), so it proved less than it claimed.
  It now calls `/broker/connect`, and a manual call confirmed "the mock aggregator is disabled in production".

---

## PR 109 — reading Today never deletes or retires a rule

**Plan v3, Wave B, third PR (D-b).** Re-proven at HEAD with the C9 probe: one GET of Today deleted the AMZN `buy_dip`
and GOOGL `price_below` watch alerts and the NVDA stop before any card showed.

**What was wrong, and the root cause.**
- **C9, deletes on read.** `list_rules` called `purge_orphan_rules` on every read: Today's build, the Rules tab, and
  every warm-up, push and digest build. The purge deleted every rule on an unheld ticker, watch alerts included. A
  "legacy safety net" in the same function also set `active=False` on read.
- **The inferred stop-loss retirement is PROVEN.** The banner reconciliation "healed" a triggered rule with no served
  card by acknowledging it, and `resolve_rule(..., "acknowledged")` on a one-shot rule sets `active=False`. A read of
  Today could therefore switch off a triggered stop whose card was not served (test: V stop, card withheld,
  `active` 1 → 0 on HEAD). The banner already counts only carded rules (`renderRuleBanner`), so the heal protected
  nothing on screen.
- **The dismissed-card heal ran in the build too.** That meant every background build wrote rules.

**What.**
- **D-b.** `ENTRY_TYPES` (`buy_dip`, `price_below`, `price_above`) on unheld tickers are watch alerts:
  - never purged or retired;
  - quoted by the evaluator (`params.watch_price`, `watch_at`) and evaluated like any rule;
  - read from the stored price on Today (no network). At price 0, a fired `price_above` would have been cleared as
    "back under".
- `purge_orphan_rules` clears only exit rules of positions you no longer hold, and only the evaluator calls it.
- `list_rules` and `triggered_rule_recs` hide orphaned exit rules instead of deleting them, so the screen is right
  in between evaluator runs.
- The build no longer resolves rules:
  - a dismissed card's latch is cleared by `rules_service.heal_dismissed_rules` inside `evaluate_user`;
  - an uncarded triggered rule is reported as `rule_banner.uncarded`.
- **Not done as written:** the plan's `read_only=True` flag on `build_recommendations`. The build no longer writes
  rules at all, so there is nothing for the flag to switch. Remaining GET writes are documented (DOMAIN §4): buy-back
  hold release, handled strategy signals, and standing-alert latch clears.

**Why it was silent.** Every write was "self-healing" with a comment justifying it. No test compared the rule table
before and after a read.

**Tests (all 5 fail on HEAD).** `tests/test_reading_today_never_deletes_anything.py`:
- two reads of Today and one of the Rules tab leave every (id, active) unchanged;
- an unserved triggered stop stays armed;
- the Rules tab lists watch alerts and hides the orphaned stop;
- the evaluator quotes watch alerts (GOOGL fires at 85 ≤ 90) and deletes only the NVDA stop;
- the evaluator, not a read, resolves a dismissed rule.

**Smoke.** `scripts/smoke/smoke-pr109-reading-never-deletes.ps1 -Sha <sha>`. Against `b7d9234`: the rule set is
identical across reads (the live book has no orphaned rules left to delete); FAILs only on the missing
`rule_banner.uncarded`. **Ran against `887113f` (GitHub PR #10 merge): 6 PASS, 0 FAIL, 1 SKIP** (no watch alerts on
unheld tickers on the live book). **Wave B complete.**

**Pixel QA (owner, 2026-10-11):** PR 120 (Today's chance = Plan's) and PR 108 (Markets regime card) passed. PR 107's
07:00 digest check is due the morning of 2026-10-12.

---

## PR 108 — one regime acts, and the futures cross-check is measured right

**Plan v3, Wave B, second PR (D-a).**

**What was wrong, and the root cause.**
- **C11 (re-proven live 2026-10-11).** The futures "day change" used `chartPreviousClose`. With `range=5d` that is the
  close before the window, about four sessions back, and `previousClose` is always `None` on that endpoint. ES=F
  showed −0.18% on a +0.56% day, NQ=F −1.19% on +0.45%, and CL=F +2.69% on +0.39%. `_fetch_one` now uses the
  previous daily bar: the last non-null close before the last bar.
- **C10 / D-a.** Today's "Markets look risk-off" card read `cached_regime()`, the futures regime the code itself calls
  display-only, which had no TTL. The strategies gate on `engines/regime` (SPY's 200-day trend, realised-volatility
  percentile, breadth). New `regime_service`:
  - `regime_proxy()` moved here from the route, so services no longer import a route.
  - `refresh_regime_proxy()` refreshes at most hourly; `futures_warm` and the Markets route call it.
  - `cached_regime_proxy()` is cache-only and empty when cold or more than 6 h old. Today reads it, and a cold cache
    means no card rather than a guess.
  - `cached_regime()` (futures) gets a 30-minute TTL and ignores stale snapshots.
- **Two more futures readers on Today, found while fixing:**
  - The reconciled "Markets look risk-off — phase the rebalance in" heads-up read a futures-only `rationale` field, so
    it would have printed "risk-off ()".
  - The Today AI portfolio summary described the futures regime.

  Both now describe the strategies' regime (`regime_service.describe`).
- **A PR 105 sibling the guard couldn't see.** The AI summary's holdings `value_pct` was `price × qty` over an ILS
  NAV, so a USD holding read at about 27% of its real weight. It now goes through `fx.holding_value_ils`. The PR 105
  AST guard keys on `*ils*` names and this key is `value_pct`, so it slipped past.
- **Markets tab.** The regime card leads with "Market regime (what your strategies read)" plus its components; the
  futures reading is one labelled cross-check line. `sw.js` → `iw-v53`.
- **C16 `_OBJ_RETURN`: investigated, no change.** The hand-typed objective returns feed only the older "behind your
  goal" card. That card stands down whenever a fresh goal verdict exists (`goal_story_active`; it does on the live
  book), takes its headline from the measured return, and labels the objective-table lines as such.

**Why it was silent.**
- The futures numbers were plausible, just shifted by four sessions.
- No test compared the two regimes or pinned the risk card's source.

**Tests (all 5 fail on HEAD).** `tests/test_one_regime_measured_correctly.py`:
- the live 2026-10-06..09 bars give ES +0.56 / NQ +0.45 / CL +0.39 / VIX −3.7;
- futures risk-off with the proxy risk_on gives no card;
- the proxy risk_off gives the message, naming SPY's trend and the 91st percentile, never "()";
- a cold or old cache says nothing;
- the Markets route computes the proxy once per hour.

**Smoke.** `scripts/smoke/smoke-pr108-one-regime.ps1 -Sha <sha>`. Against `1661441` it FAILs, as it should: all three
futures signs are wrong against Yahoo's own previous bar, and the page and `sw.js` are unchanged. **Ran against
`b7d9234` (GitHub PR #9 merge): 10 PASS, 0 FAIL.** ES +0.56, NQ +0.45 and CL +0.39 all match Yahoo's previous bar;
the proxy reads risk_on 0.95, with no risk-off message on Today.

**QA (Pixel).** Markets tab: the regime card shows your strategies' regime with its components, and the futures
cross-check line under it. The tiles' day changes match a broker app.

---

## PR 107 — a job that fails says so

**Plan v3, Wave B, first PR.** Re-proven at HEAD (`8056cb8`) with the C4 probe: with a raise injected, or pointed at a
database with no tables, six jobs recorded `last_ok: True`.

**What was wrong, and the root cause.**
- **C4.** Six jobs caught every exception and returned their healthy-empty shape, so `JOB_STATE` and `/push/status`
  read green while nothing ran: `backtest_refresh`, `strategy_signals`, `push_evaluate`, `push_digest`,
  `futures_warm`, `market_refresh`. (`{"sent": 0}` is also what a quiet hour looks like.) All six now raise, and
  `_guarded` records the failure.
- **A seventh, found while fixing: `nav_snapshot`.** A per-user snapshot failure was logged and counted, and the job
  still reported success with `failed: 1` inside a green result. That is a lost day of history that nothing alerts
  on. It now commits the rows that worked and then raises.
- **Push fan-out.** One bad subscriber aborted the run for everyone after it, and the wrapper hid that too. Each
  subscriber now runs in its own `try`; failures are counted, the heartbeat records `failed=N`, and the run raises at
  the end.
- **L10.** A futures outage overwrote a good cache with an empty one, so the regime silently read "neutral". The last
  snapshot is now kept, marked `stale`, and the warm job raises `FuturesUnavailable`.
- **L11.** Boot called the futures warm and the market refresh directly on the startup thread, so boot waited for the
  slowest of 8 Yahoo fetches. Both are now primed with `next_run_time=now` through `_guarded`. Separately,
  `_http_text`'s timeout cap was not a cap: leaving its `with ThreadPoolExecutor` joined the hung worker (10 s against
  a nominal 6 s). It now uses a shared pool, so a hung worker is abandoned.

**Why it was silent.**
- The exceptions were caught inside the jobs, so the guard (`_guarded`) never saw them.
- No test ran these jobs (C5).

**Tests (fail on HEAD: 11 of 27).** `tests/test_every_job_says_when_it_fails.py` captures every `add_job` from
`start_scheduler()`. For every job it requires:
- a healthy run that records `last_ok: True`;
- an injected failure that records `last_ok: False`;
- a `FAIL_WITH` entry, so a new job without a failure test fails CI.

It also covers one failing push subscriber, the futures outage keeping the last snapshot, the HTTP cap, and boot not
waiting for the futures.

**Docs.** ARCHITECTURE §7 (the PR 107 rule replaces the known-defect note; job table). BACKLOG: C4, C5, L10, L11 closed.

**Smoke.** `scripts/smoke/smoke-pr107-jobs-fail-loudly.ps1 -Sha <sha>`. Against `8056cb8` it FAILs, as it should:
`market_refresh` hasn't run since boot, because it was not primed. **Ran against `1661441` (GitHub PR #8 merge): 10
PASS, 0 FAIL.** All 11 jobs registered; `market_refresh`, `futures_warm`, `price_refresh` and `standing_orders` ran at
boot; none failed. **Next morning:** confirm the 07:00 digest ran
green and was delivered (`recent_notifications`).

---

## PR 120 — one goal chance on every screen

**Found by the owner, 2026-10-11:** Today's health card said "35.3% chance of ₪82,692 in 5.2 years". At the same
moment the Plan tab said 16.3%, and 31% once the drawdown guard was paused.

**Root cause.** Three numbers answered one question, and PR 99's "the same figure everywhere it appears" missed the
health score:
- Today's **On track** (`plan_health`), which is half the health score.
- The Today **"Chance of hitting your goal"** row.
- The **assistant / digest context**, which called it "the ONLY probability".

All three read `/plan/projection`'s `probability_meets_target`: one lognormal over the whole book, with no protective
rules and no rebalancing. The Plan tab reads the goal model's path simulation with the rules as they are, and that
model counts active standing orders. Even with the rules out, the two engines differ by about 5 points (35.3% vs
30.1%).

**What.**
- On track, the Today chance row and the assistant/digest context all quote `goal_headline.p_goal_pct`, the Plan
  number. Live today that is 31%, against 30.1% without the rules.
- With no fresh goal verdict they fall back to the projection's figure, labelled "rough estimate: protective rules
  not simulated".
- The On track info tip now says where the number comes from.
- The projection chart keeps its own no-rules run, labelled as the chart's (unchanged since PR 99).
- `sw.js` → `iw-v52`.
- Also: the sleeve-funding refusal prints drift in points (106.1's "0.05 -> 0.05" hid a rise).

**What the owner sees.** Today's On track goes from 35 to 31 on the live book. The health score moves with it, since On
track is half of it.

**Tests (fail on HEAD).** `tests/test_one_goal_chance_on_every_screen.py` (3):
- with a verdict, health, projection and context agree;
- without one, the fallback is labelled;
- the Today row reads `goal_headline`.

**Smoke.** `scripts/smoke/smoke-pr120-one-goal-chance.ps1 -Sha <sha>`. Against `19cdfc0` it FAILs, as it should:
"Today On track 35 (no_deposits) vs Plan 31.0%"; the page row and `sw.js` are not updated. **Ran against `8056cb8`
(GitHub PR #7 merge): 6 PASS, 0 FAIL, 0 SKIP.** Today now says "31% chance of ₪82,692 in 5.2 years, with your
protective rules as they are (30.1% without them)". **Wave A complete.**

**QA (Pixel).**
- Today's health card and the Plan goal card show the same chance.
- The On track info tip reads correctly.

---

## PR 106.1 — the drift gate measures the whole book, cash included

**Incident: PR 106's smoke was red on `a303f9e`.** Production "Fund sleeves" (dry run) returned a refusal, "drift 0.02 ->
0.06", that named no class, and the smoke counted the refused plan's BND leg as a sale.

**Root cause, two bugs.**
- **Code.** `funding_drift` weighed invested holdings only, against a book target that includes a Cash slice (0.64%).
  On the live book that put Fixed Income at 12.5% (invested basis) instead of 12.11% of NAV (target 12.14%). So the
  refusal's "which class is under target" list came out empty. `/mix` and `rank_trim_candidates` both weigh against
  NAV; the gate now does too (cash is a class, and `from_cash_ils` spends it). Percentages in the refusal print as
  many digits as tell them apart ("12.11% held, 12.14% target").
- **Smoke.** Section 1 judged the sell legs of a refused plan, which never execute.

**Why it was silent.** The PR 106 tests used books with no cash, where the two bases agree.

**What the owner sees.** "Fund sleeves" on the live book now refuses instead of selling ₪377 of BND. The SOXL sleeve
is ₪957 short; ₪580 of cash is spendable. The refusal says it would have to sell Fixed Income (12.11% held, 12.14%
target), and adding cash funds it.

**Tests.** `test_the_gate_measures_the_whole_book_cash_included` reproduces the live book; it fails on `a303f9e`.

**Smoke.** The same script, fixed: a refused plan counts as selling nothing, and the refusal must name the class.
**Ran against `19cdfc0` (GitHub PR #6 merge): 6 PASS, 0 FAIL, 0 SKIP.** The refusal reads "...It would have to sell
Fixed Income (12.11% held, 12.14% target)". It printed the drift as "0.05 -> 0.05" (a real rise, 0.0496 -> 0.0504,
hidden by two decimals). PR 120 prints the drift in points.

---

## PR 106 — sleeve funding obeys the book target

**Plan v3, Wave A, second PR.** The owner chose to go ahead the same day rather than wait a night after PR 105.

**What was wrong, and the root cause.**
- **C1, live on the owner's book.** The production "Fund sleeves" dry run (`95cbd7e`, 2026-10-11) sold ₪377 of BND:
  Fixed Income was 12.11% held against a 12.14% book target, while Cash was the only class over. Re-proven on the
  probe book (Grow + `bal_6040` core + SOXL 10%: FI 20% held vs 32% target). Funding sold ₪37,100 of BND as "the most
  overweight class (20% vs 10%)".
  - **Root cause:** `_fund_sleeve`, `fund_plan`'s `_fits` and the solver's `_funding_preview` called `plan_funding`
    without `book_target`, so they measured against the objective table. The AST guard that should have caught it
    scanned two named files.
  - **Fix:** all three resolve `book_target(...)["target"]` once and pass it. The solver preview also passes the
    sleeves' `buying_class`.
  - **Result:** the probe book now sells V (Equities, 80% vs 58%), labelled as a same-class swap.
- **C2, no post-trade check.** `propose_funded_buy` simulates its trade; sleeve funding didn't (drift 0.44 → 0.64).
  - New `funding_service.funding_drift` simulates legs + sells against the book target.
  - `strategy_service._drift_gate` refuses when total drift rises and a sell comes from a class the legs don't buy.
    A same-class sell is a swap and passes.
  - The refusal names the class: "It would have to sell Fixed Income (20% held, 32% target), which your plan says
    you hold too little of."

**Why it was silent.**
- The funding guard listed `MODULES` by hand, so a new module opted out by existing. It now walks all of `app/`.
- The probe book's numbers looked plausible: "most overweight class" was true against the wrong table.

**Risk, as the plan said.** Some sleeves will now report "not enough fundable money" where they used to sell bonds.
That is the rule working.

**Docs made true.**
- DOMAIN §3 and §10 now say C1/C2 are closed. They also cover PR 105's closures, which that PR left stale.
- The CLAUDE.md funding rule no longer lists C1/C2 as open.
- BACKLOG: C1 and C2 closed.
- Plan: PR 120 moves to right after PR 106 (owner, 2026-10-11).

**Tests (fail on HEAD).**
- `tests/test_sleeve_funding_obeys_the_book_target.py` (3): fund-plan dry run, single sleeve + solver preview, and
  the drift gate.
- `tests/test_every_funding_call_passes_the_book_target.py` now walks all of `app/`.

**Smoke.** `scripts/smoke/smoke-pr106-sleeve-funding-target.ps1 -Sha <sha>`. Against `95cbd7e` it FAILs, as it should:
"sells BND (Fixed Income): 12.11% held vs 12.14% target, while Cash is over". **Against `a303f9e` (GitHub PR #5 merge):
4 PASS, 2 FAIL. That was an incident, fixed forward in PR 106.1** (below). Nothing harmful was live: the new gate
refused the trade, so nothing would have been sold.

---

## PR 105 — every share count is sized in the price's own currency

**Plan v3, Wave A, first PR.** Every fault was re-proven at HEAD (`9541472`) before it was fixed. The probes in
`docs/plans/evidence-2026-10-08/` hard-code the docs-overhaul worktree path, so they were re-run as copies pointed at
the main checkout.

**What was wrong, and the root cause.**
- **C2b, sleeve-drift trim (critical, latent).** "Trim about ₪18,550 of SOXL back to your 25% sleeve" sold 185 of 300
  shares (₪68,635). The trim was `int(_amount / current_price)`: shekels over a dollar price. Now it sells the share
  of the position the gap is (`qty × gap / actual`), the PR 102 form. Re-proven: 300 → 115 shares.
- **C3+, Replace book (critical, latent).** A ₪37,100 USD book became ₪137,641. `_replace_book` sized
  `weight × budget_ILS / price_USD`. It now sizes on the ILS price of the quote's major unit, and takes the market from
  the quote. **D-e was already enforced:** the server has refused replace while sleeves exist since C6
  (`strategy_service.py:1169`). The plan's "the server does not enforce it" was wrong; a test now pins the refusal.
- **C3, valuations.** The assistant context, the risk validation, the sector-hedge card, the fee scan and `/backtest`
  valued `qty × native price` as ILS. All five now go through `fx.holding_value_ils` / `position_value_ils`.
- **C3r + one more site: agorot.** `fx_rate("ILA")` is 1.0, so a `.TA` quote in agorot was read as shekels: 100×
  too few shares, and an agorot price stored on the row. This hit `_apply_redeploy_cash` (in the plan) **and** the
  sleeve-fund buy loop (`strategy_service.py:1105`, not in the plan). One helper, `fx.quote_in_ils`, now does both
  steps (major unit, then FX) for every buy path that quotes.
- **C15 / L-ledger: proven, and worse than inferred.** `POST /portfolio/add` (Holdings › add commodity by amount)
  called `upsert_positions`, an intake writer that **replaces** the row. "Add $1,000 of IAU" to 100 held shares left
  7.54 shares (₪18,550 → ₪3,710). It also took no cash and wrote no ledger row. It now goes through `buy_into_book`
  (blends), pays from cash, refuses when cash is short ("Add money to cash first"), and records a `holdings_add` Buy
  leg. **Owner's decision (2026-10-11):** buys come out of cash; money goes into cash first.
- **Found by the new trim measurement: a "Trim CASH" card.** The concentration trim ranked `exposure_ticker`, which
  includes the cash row, so a cash-heavy book got "sell about ₪13,225 of CASH (~13225 shares)". Cash is excluded now.

**Why it was silent.**
- `test_card_claims` skipped trims (`elif kind == "trim": pass`).
- The C3 sites pass on an all-ILS test book.
- No test priced a `.TA` buy.
- Nothing read the holding back after `/portfolio/add`.

**Ruled out.** VAPID / C2c / L6c (closed by the investigation). The live book: 0 actionable cards and no trim on
Today, so none of these fired on production in the window measured.

**Tests (all fail on HEAD).**
- `tests/test_every_share_count_is_sized_in_its_own_currency.py` (9 tests).
- `tests/test_card_claims.py` now prices every trim's shares from the book (`test_every_trim_sells_what_its_card_says`).
- **Class-closer:** `tests/test_no_native_value_is_called_shekels.py` walks all of `app/`. It fails on any
  `qty × price` stored under an `*ils*` name or key without an FX step, and it proves itself on a planted line.

**Smoke.** `scripts/smoke/smoke-pr105-own-currency.ps1 -Sha <sha>`. Dry run against `88bb5d4` (no `-Sha`): 5 PASS,
0 FAIL, 3 SKIP. **Ran against `95cbd7e` (GitHub PR #4 merge): 8 PASS, 0 FAIL, 1 SKIP.** The skip: no sized trim card on
Today. `/portfolio/add` refused "not enough cash" (₪730 in cash) and the book was untouched.

---

## PR 104d — every card threshold is a setting (Card-thresholds sheet)

**Decision (Eran, 2026-10-07).** *"I want every decision to be controlled and changeable through the app."*

**What.**
- `app/services/thresholds.py`: SPEC (label, what it decides, bounds) for ten thresholds; `defaults()` read from the
  constants that own them; `clean()` (known keys, bounds); `effective(plan)`; `use(plan)` sets the user's overrides
  in a context variable; `get(key, default)` reads them. Set once per API request (`acting_user`), per Today build,
  per goal solve / preview, and per user when rules are evaluated; worker threads inherit it. Nothing set = today's
  behaviour exactly.
- Readers: smallest tax card ₪50 and smallest trade card ₪100 / 0.5% (`headsup`); smallest funded trade ₪250 and the
  cash hard floor ₪150 (`funding_service.min_trade_ils()` / `cash_hard_floor_ils()`, and `MIN_TRADE_ILS` /
  `CASH_HARD_FLOOR_ILS` still resolve per call via module `__getattr__` for the ~80 importers); rebalance band ±3
  (`advanced_rules._band_default()`, "raise the cap to target + band"); take-profit slice 25%
  (`rules_service.house_take_profit_fraction()`, `TAKE_PROFIT_FRACTION` via `__getattr__`); gain line +25%;
  smallest goal-odds gain worth a card 5 pts (`frontier_service._material()`); the retune's guard levels 15/20%.
- `PUT /plan {"thresholds": {...}}` merges (null resets one), 422 on unknown / out of bounds; `/plan` returns
  `thresholds`, `thresholds_overrides`, `thresholds_defaults`, `thresholds_spec`.
- Plan > Goal: **Card thresholds** row → sheet: each value with what it decides, its default, Reset; Save (re-solves
  when the goal-odds gain or guard levels change). The ₪100-vs-₪250 conflict is visible as two settings he can align.
  `sw.js` → `iw-v51`.

**Tests.** `tests/test_every_threshold_is_a_setting.py` (4). **Smoke.** `scripts/smoke/smoke-pr104d-thresholds.ps1`. Ran 2eff74a: 4 PASS 1 FAIL -- the FAIL was the script (guard levels compared as text "15.0,20.0" vs "15,20"); fixed to compare numbers, 104d.1. Values are the defaults. Pixel QA: Today speed, risk dials, Edit buttons, thresholds sheet OK; Reset shows only on a value you saved (by design). **QA passed 2026-10-07** (104c, 104c.1, 104d: all checks incl. Reset and out-of-bounds); smoke 96427f5 5 PASS 0 FAIL. Execution plan v2 complete.

---

## PR 104d.0 — migration 0028 alone: the card thresholds as one settings object

**What.** `plans.thresholds` (JSON, nullable): OVERRIDES of the card thresholds — an absent key keeps today's default,
so NULL changes nothing and a threshold added later needs no migration. Add-only, guarded, mirrored into main.py's
startup DDL, model column added. Nothing reads it yet (PR 47). PR 104d reads it and adds the Card-thresholds sheet.

**Smoke.** `scripts/smoke/smoke-pr104d0-migration.ps1 -Sha <sha>` (schema `0028_plan_thresholds`).

**104c.2 on production (`c0be12e`):** Railway log "warm-up: built Today for 1 user(s)" at 10:48:29, right after
startup; the timed first request (17.2 s) raced it, the next 0.8 s.

---

## PR 104c.2 — Today is warm before you open it

**Measured on production right after 104c.1's deploy:** first `/recommendations` **22.2 s** (buy ideas 15.8 s — the
screener fetching a year of history per universe ticker — war room 3.5 s), the next one **0.9 s**. Eran's "very long
time to upload" was the cold cache, which every deploy empties and the history tier drops after an hour.

**What.** `app/services/warmup.py`: `warm_once()` builds Today for every user; `warm_loop()` runs it 20 s after start
and every 45 min (inside the history cache's hour), started from `lifespan` as a task in the APP's own event loop when
the scheduler is enabled (no cross-loop engine); cancelled on shutdown. Building Today sends no notification.

**Tests.** `tests/test_today_is_warm_before_you_open_it.py` (2) — runs the job (CLAUDE.md: a job nothing calls is a
job nobody has tested).

**104c.1's CI was red (run #296):** every test passed, but `tests/conftest.py` fails the run on UNREGISTERED SKIPS —
two `test_card_claims` tests skipped with "war room approved nothing on this book". 104c.1's war-room cache served
them a previous test's answer (same book, same prices, different mocked signals). Locally the "2 skipped" was read
as noise; it was the guard working. Fix: the cache lifetime is a setting, `war_room_cache_ttl_sec` (600 s), and the
test suite sets 0 (`WAR_ROOM_CACHE_TTL_SEC`); the cache test sets production's value itself.

---

## PR 104c.1 — speed, what the replay still simulates, Edit buttons, the two "What would it take?" answers

**From Eran's QA of 104c (2026-10-07).**
1. *"It takes very long time for the goals, holdings prices, and cards to upload."* Measured on production: each
   endpoint 0.2–1 s; `/recommendations` 3.5 s of which **war_room 2.8 s**; and Today fetched its six blocks **one after
   another**, so the goal and projection waited behind the card build. Now every Today request starts at once
   (`loadToday` → `TP`), and the war-room payload is cached per book + prices for 10 min
   (`_war_room_payload_cached`; only grounded answers kept).
2. *"I paused all the relevant rules but it still shows a gap."* Still armed on the sleeves: QQQ stop-loss + trailing
   stop, SOXL and QQQ **take-profits** (simulated, but not shown — My mix listed only stops and the guard), guard 30%.
   Take-profits on sleeve tickers now appear in My mix and the Edit-rules sheet; the goal card names what is still
   armed with an "edit rules" link.
3. Edit buttons: centred against their row, highlighted (green, bold).
4. *"It recommends 60% but the best split is 40+15 = 55."* Two questions: the Target answer keeps today's sleeve
   RATIO (40:19) and scales; the split sizes each sleeve alone. When the split reaches the typed excess with LESS in
   sleeves it now says so and says to prefer it; the "normally smaller" line shows only when true.
5. *"My portfolio didn't change in the last couple of days."* Checked: every holding priced at the 2026-10-06 close;
   nav history has every trading day (24,558 → 23,479 → 24,166 → 24,611 → 24,637 → 24,618, 25 Sep → 6 Oct) — it moved
   ~₪1,200 over the week, ~₪25 over the last three days. Nothing stuck.

**Tests.** `tests/test_today_loads_fast.py` (2); layout test (+take_profit). `sw.js` → `iw-v50`.
Also: `frontier_service.latest()` orders verdicts by `created_at`, which came from the database default (SQLite:
whole seconds), so two verdicts written in one second came back in either order — the cause of the order-dependent
`test_a_rules_change_dates_the_goal` failure (CI 104c.0, local 104c.1), and in the app a re-solve right after another
could serve the older one. `record()` now stamps `created_at` itself, to the microsecond.

---

## PR 104c — the Risk-dials sheet; the crash-risk limit and on-track bar are settings (step c of 3)

**What.**
- `settings_of(plan)` returns `halve_limit_pct` (plan's, else 1.0) and `goal_confidence` (`on_track_pct`/100, else
  0.70) with their sources; `compute_for` / `preview` pass them to `goal_solve(p_star=, halve_floor_pct=)` and
  `core_solve(p_star=)`; `_tune_protection(floor=)` picks the best setup within the plan's limit.
  `_goal_verdict_current` treats a verdict solved under other limits as not current (Save re-solves).
  `PUT /plan` accepts `halve_limit_pct` 0.1–100 and `on_track_pct` 50–95.
- Plan > Goal > **Risk dials → Edit**: one sheet — objective, risk tolerance, Kelly ceiling, trust in backtests,
  **crash-risk limit**, **on track at**, and under More: investment flavor, target yield. Preview from the last
  solve's measured setups ("best protection within X%: … chance, … halving"; on/off track at the bar). Save → PUT
  /plan → re-solve → reload. The goal card's "best within your limit" line links to it ("change the limit").
- **Removed:** the old "Goal settings" form — "Years invested" (the deadline governs), the second objective/risk
  control, the Kelly/trust selects, the single "Save my plan" — and its functions (`savePlan`, `recalcTarget`,
  `renderDials`, `renderGoal`, `renderRoi`, `renderPlanNote`). `loadPlan` is a fetch. `sw.js` → `iw-v49`.
- `HALVE_FLOOR_PCT` moved beside `GOAL_CONFIDENCE`; both are now only the defaults of an unset plan.

**Tests.** `tests/test_every_limit_is_a_setting.py` (4). **Smoke.** `scripts/smoke/smoke-pr104c-dials.ps1` (read-only).
**Next (104d, Eran 2026-10-07 "every decision"):** a Card-thresholds sheet for the remaining constants — minimum card
sizes (₪50 tax / ₪100 or 0.5%), the ₪250 funding minimum (conflicts with D4), cash hard floor ₪150, rebalance band ±3,
take-profit slice 25%, the +25% gain line, material odds gain 5 pts, the retune's guard levels 15/20%.

---

## PR 104c.0 — migration 0027 alone: the goal's two limits become plan settings

**Decision (Eran, 2026-10-07).** *"where did I set this limit of 1% maximum chance?"* — nowhere in the app: it was his
chat answer on 2026-10-05 ("Guard 15%: 0.8% / 22.7%"), coded as `frontier_service.HALVE_FLOOR_PCT = 1.0`. Then:
*"add the 1% dial as part of PR104c. I want every decision to be controlled and changeable through the app."*
(Memory: every decision is a setting.)

**What.** `plans.halve_limit_pct` (crash-risk limit, %, NULL = 1.0) and `plans.on_track_pct` (the goal's on-track
bar, %, NULL = 70). Add-only, nullable, guarded like 0021–0026, mirrored into main.py's startup DDL, model columns
added. **Nothing reads them yet** (PR 47: a migration ships alone). PR 104c reads them.

**Smoke.** `scripts/smoke/smoke-pr104c0-migration.ps1 -Sha <sha>` (schema `0027_plan_goal_limits`).

**PR 104b: Pixel QA passed** (Eran, 2026-10-07).

---

## PR 104b — the Edit-goal and Edit-rules sheets, with a live odds preview (step b of 3)

**What (canvas AC-EditGoal, AC-Protect; Eran's QA: "my mix has the rules but I can't change it").**
- `POST /plan/frontier/preview` → `frontier_service.preview()`: the goal's odds as they WOULD be — another ROI,
  deadline or monthly deposit (`_goal_context(roi_pct=, target_date=, monthly=)`, the same goal formula; a deposit
  raises a "ROI on every shekel" goal by the extra deposits compounded, PR 99's rule), or other rules armed / the guard
  elsewhere (`_rules_context(armed=, guard_pct=)`). Same model and rules replay as the nightly solve, `goal_solve(
  light=True)`: no resampling, no retune search, no stress case, no lever search. **Stores nothing.**
- Plan > Goal: rows **Target / Monthly deposit / Risk dials** with Edit. **Edit your goal** sheet: ROI, deadline,
  monthly deposit (one standing order is created / changed / removed; with several the field is read-only → Cash
  tab), "If you save this": goal amount, chance with your rules, with none (and its halving), halving. Save → PUT /plan
  (+ standing order) → re-solve → reload.
- Plan > My mix: **Edit rules** → sheet: each stop on the sleeves' tickers (ticked = armed) and the drawdown guard
  (level + armed), pre-filled with the app's suggested retune when there is one; live preview; Save → toggles /
  PATCHes the rules → re-solve → reload.
- One bottom sheet for the app (`openSheet` / `closeSheet`), preview debounced 650 ms with "Updating…". `sw.js` →
  `iw-v48`. Risk dials still edit in the old form until step (c).
- From Eran's QA (2026-10-07): a restored "BND … protect it with a stop" card offered a second stop (64.42) while one
  at 64.46 was armed. `_holding_review_recs(armed_stops=)`: no stop card for a holding with a stop-loss armed.
  (His other question — "I restored the last rule, why is it still 16.7% and not 28.7%?": stops on BND/GOOGL/VTI/
  UGA/USO are not simulated by the goal model; the gap 16.7% → 29.7% is the drawdown guard alone, which holds halving
  at 0.5% vs 71% under his 1% limit. Restore brings a card back, it does not undo a rule.)

**Tests.** `tests/test_the_sheets_preview_the_odds.py` (2): later deadline / deposit raise the goal, lower ROI lowers
it, rules-as-they-would-be change the replay, nothing is stored or changed; `test_plan_tab_layout` (+1).
**Smoke.** `scripts/smoke/smoke-pr104b-sheets.ps1` (read-only).

---

## PR 104a.2 — a paused rule is a decision; Ignore works on Plan; the review says what to do

**From Eran's QA of 104a.1 (2026-10-06).**
1. *Holding review "if you have recommendation, why it's not a recommendation card?"* — BND "Exit", GOOGL/VTI
   "Trim" were TREND states; on each one's own history selling on the signal did worse than holding, so by design no
   sell card. The row label now says the action: **Protect** / **Sell** when a card exists ("→ the card on Today: …"),
   **Hold** with "the trend says exit, but selling on it did worse than holding…" otherwise.
2. *"After I stopped them I've got a new recommendation card"* ("4 protective rules ready to arm" for SOXL, QQQ) —
   `suggest_rules_for_holdings` counted only ARMED rules, so the stops the retune had paused were offered back. Now
   every rule counts, armed or paused: a paused or spent rule is a decision about that holding.
3. *Ignore did nothing* on the Plan tab — `snooze` reloaded Today; now `_reloadView`.
4. *"I accepted removing all the rules to reach 28.7%"* — the retune paused the five stops and KEPT the guard at 15%,
   which holds halving at 0.5% (71% with no rules) under his 1% limit (PR 97). Goal card now says it is the best
   chance within that limit; the My mix chip reads "cost your goal 13 pts, keep halving at 0.5% (not 71%)".

**Tests.** `test_trading_rule_suggestions::test_a_paused_rule_is_a_decision_not_a_gap`. `sw.js` → `iw-v47`.

---

## PR 104a.1 — Accept on the retune re-solves the goal; the rules trade-off in words

**From Eran's QA of 104a (2026-10-06).** (1) *"with my rules it's only 0.7% chance but without them it 28.7%... the
rules should help me"* — the screen showed only half the trade-off. Live: rules on 0.7% chance / **0% halving** /
worst 5% ₪22,601; rules off 28.7% / **69.2% halving** / worst 5% ₪6,663. The stops buy crash protection with growth:
after a stop fires the sleeve sits out until its price falls back below the sale price (SOXL out 64% of the time).
(2) *"I clicked on the accept button but nothing happened"* — **it had worked** (all five stops paused, guard
10% → 15%), but the verdict on screen was solved on the OLD rules and nothing re-solved it, so the 0.7%, "cost your
goal 28 pts" and the card itself all stayed. (3) No Hebrew check in QA lists unless asked.

**What.**
- `frontier_service.rules_fingerprint()` (armed stops + guard: id, level, active) is stored on every verdict
  (`rules_fp`); `_goal_verdict_current` treats a verdict whose rules moved as not current (goal cards and
  `book_expectation` stand down; `goal_story_active` deliberately still owns the story so the older behind-goal card
  does not return with a second number). Old verdicts without `rules_fp` are judged as before.
- Accept on `frontier_rules` re-solves at once (`compute_for(source="rules_changed")`) and says the new chance;
  the button shows "Applying…" meanwhile.
- Plan > Goal: the chip reads "28.7% without them, but a 69% chance the book halves" with one line on why; "needs
  26%/yr · expected 18%" rounded; when the odds are out of date the card says so with **Re-solve now**.
- The protection summary names sleeves by what they hold ("SOXL and QQQ"), per the plan's example. `sw.js` → `iw-v46`.

**Tests.** `tests/test_a_rules_change_dates_the_goal.py` (3).

---

## PR 104a — the Plan tab: Goal · My mix · Explore (step a of 3)

**Decision (Eran, 2026-10-06; Execution plan v2.2).** D6 = **A + C**: A's three sub-tabs, each built the C way
(status rows + edit sheets with a live odds preview), protective rules in My mix. D5 = "What would it take?" folded
at the foot of Explore. Reference screens: canvas "InvestWise Plan tab options", row "Suggested: A's sub-tabs, built
the C way…" (AC-Goal, AC-Mix, AC-Explore, AC-EditGoal, AC-Protect). Built in three steps, each shipped and
Pixel-QA'd: **(a) the sub-tabs with today's blocks moved in** ← this; (b) the Goal and Rules sheets; (c) the
risk-dials sheet and the removals ("Years invested", the duplicate objective/risk).

**Root cause of the old screen (from the canvas).** One long scroll: objective + risk twice with two save paths;
"Years invested" governs nothing (the deadline does); risk set in five places; two solvers side by side; browsing
the catalog in the middle of managing the book; one Save at the bottom.

**What.**
- `#view-plan` → a Goal · My mix · Explore switch (`planTab`, remembered per device).
- **Goal:** summary card — goal by deadline, progress, the one headline chance (with your rules; "without them"
  and "needs X%/yr · expected Y%" chips; on/off-track chip); "Ways to close the gap" = the goal cards (Accept works
  in place, `_reloadView`), with the retune as a one-line link to My mix; the old goal form below as "Goal settings"
  until (b)/(c) replace it.
- **My mix:** held vs target for each sleeve, the core, commodities and cash (core target = 100 − sleeves −
  commodities − cash, as `book_target` composes it); "… pts to fund"; Fund all sleeves / Change core (the core
  picker opens in place); **Your protective rules**: stops (profit-protect, trailing, stop-loss) on the sleeves'
  tickers and the drawdown guard, "cost your goal N pts" from the verdict's rules replay, the Retune card; link to
  Holdings › Rules for take-profits, caps and buy-back holds.
- **Explore:** the strategy catalog; "What would it take?" in a closed fold at the bottom.
- The core's own objective/risk selector is gone from the sleeves panel (it duplicated Goal settings). `sw.js` →
  `iw-v45`.

**Tests.** `tests/test_plan_tab_layout.py` (4): the sub-tabs, which block is in which, D5's fold, the rules filter.
**Smoke.** `scripts/smoke/smoke-pr104a-plan-tabs.ps1 -Sha <serving sha>`. **QA.** `qa/QA-2026-10-06-pr104a-plan-tabs.md`
(8 checks, Pixel 9).

---

## PR 103 — shorter cards

**Root cause.** Every goal card opened with the same ~150-word goal paragraph (goal, paths, market, stress case,
rules replay, core spread, money/time) before its own claim, and every card rendered Why, the action, Impact and a
How list at the same weight. The card's ask was the fourth thing on it.

**What (approved; word limits are guidelines).**
- One shape: **title with its number → one or two plain sentences → "Accept will…" → before → after chips →
  Details**. `summary` is the card's own first two sentences (`first_sentences`) unless the card writes one; the
  full why, impact, steps, funding legs and audit trail sit behind *Details*. Warnings, "it is back because…" and
  a decision card's options stay in view. The "app can do this / guidance" tag is gone (PR 102: every card can).
- Goal cards: `goal_summary` on the payload, rendered once as **"Your goal"** above the goal group; each goal card
  keeps its own claim (`summary`), what Accept does, and `chips` (`frontier_service._chip`). The protection card
  follows the plan's example: *"Retune your protection: goal odds 1% -> 16%"*, *"After a stop fires, the app keeps
  … out … That costs your goal 28 points."*, chips odds / halving / median / worst 5%. `sw.js` → `iw-v43`.

**PR 103.1 (same day, from production `4d53052`).** Three cards still missed the shape: the protection card's
Accept listed all five rules with their levels (99 words) — now *"Accept will pause 5 stop rules and move the
drawdown guard 10% -> 15%. Nothing is bought or sold; one tap re-arms them."*, the list stays under Details; the
"Your goal" box was the whole 227-word goal paragraph — now `goal_summary_head` (goal, the one headline chance,
the money/time line) with the rest behind *More*; the BND stop card's body was raw moving-average figures — now
*"BND's moving averages point down on both horizons and it is 6.8% below its 52-week high."* `sw.js` → `iw-v44`.
**PR 103 / 103.1 CI red on `test-postgres` only — and it was a real bug (PR 103.2).** First read as test
pollution (wrong; 103.1's sleeve-clearing changed nothing). The failing line was the protection summary's sleeve
ORDER: Postgres JSONB returns object keys sorted, and the rules replay's per-sleeve figures (`pct_time_out`, …) were
paired with sleeves by zipping `rules["sleeves"]` — an object — against those lists. On production (Postgres) the
"time out of the market" figures could sit under the wrong sleeve since PR 95. SQLite keeps insertion order, so
`test` was green. Fix: the verdict stores `rules.sleeve_ids` (a list); `rule_sleeve_order()` reads it, falling back
to the verdict's own sleeve rows (a list, order intact) for verdicts stored before. Test reproduces the sorted keys.

**Guard.** `tests/test_cards_are_short.py` (4): flags a card whose title + summary + Accept passes ~2× the example
(150 words); today's longest on the adversarial books is 87. **Smoke.** `scripts/smoke/smoke-pr103-short-cards.ps1`.

**PR 102 on production (`0d5d006`, smoke checks from Python).** 4 cards, all with an Accept: retune protection
(`frontier_rules`), target 6.2%/yr (`set_plan`), core back to Classic 60/40 ₪129 (`core_to_basket`), protect BND
with a stop (`create_rules`); 1 heads-up ("QQQ is closing on your take-profit"); the ₪5 tax harvest dropped; no
trade card under the ₪124 floor; banner clean. CI `37484402108` green on all three jobs.

---

## PR 102 — every card can be acted on; the rest is a heads-up

**Root cause.** Twelve card types gave advice with no Accept (`apply: none`); their only button was "Mark as done",
which cleared the card with nothing having happened, and `moved_on` then re-fired some of them. "Card" meant two
different things — an ask, and a piece of knowledge — with one shape and one button.

**Decisions (Eran).** D2: heads-ups at the bottom of Today, above the Holding review. D3: the near-cap heads-up
offers "raise the cap to target + band". D4: ₪50 floor for tax harvests; ₪100 or 0.5% of the book for the rest
(read as whichever is larger).

**What.**
- `app/services/headsup.py`: `split(recs)` → cards (Accept does something, big enough), heads-ups (one line: the
  card's own first sentence — no new text), dropped (row 9 "Put idle cash to work"; tax harvests saving < ₪50).
  A trade card under `max(₪100, 0.5% × NAV)` becomes a heads-up; a triggered rule's card is exempt.
- Response: `headsups`, `headsups_dropped`; heads-ups count as carded for the rule banner (a triggered rule shown
  as a heads-up is never healed). `POST /recommendations/headsups/{id}/dismiss` stores the id for good.
- Row 1: the plan-cap "Trim {ticker}" card (guidance-only since 09-22) now sells the excess — and its share count
  was `int(trim_ils / price)`, shekels over a native price (a USD ticker came out too many shares by the USD/ILS rate, ~3×); it is now
  the position's own fraction, qty × (w − cap) / w.
- Row 6: over its plan target the gain card's Accept trims the excess (`trim`, every row). Row 7 / D3: near-cap →
  heads-up with an `edit_rule` act to target + `DEFAULTS["rebalance_band"]` (3) when |cap − target| ≤ band; Accept
  finds a heads-up's act. Rows 2, 3, 5, 10, 11 and the fundamentals verdicts (row 4 — no measurement backs them,
  the bar is "only when measured") and sector concentration (row 8 — no funded swap exists yet) → heads-ups.
- Today: collapsed "Heads-up · N"; swipe left or ✕ dismisses; no Mark as done. `sw.js` → `iw-v42`.

A heads-up keeps its source card under `card` (audit trail, numbers); tests read cards through
`tests/_cards.all_cards()`.

**Guard.** `tests/test_every_card_can_be_acted_on.py` (5): walks the real card set for every adversarial book
and fails on any card whose kind `apply_recommendation` does not handle. **Smoke.**
`scripts/smoke/smoke-pr102-actionable.ps1 -Sha <sha>` (read-only).

**PR 100 on production (`63f2d42`, smoke checks from Python).** No card carries boilerplate why/impact; the SOXL
gain card reads "SOXL +36% since you bought: ₪2,184 of gain" (hidden — marked done 10-02 — and, with no trade
asked, no longer re-fired with a false "to move"); the QQQ near-cap card likewise; chart payload You 54.71% / SPY
15.37%; history recorded since 2026-08-16, one gap 08-17 → 08-24. CI `37380897108` green on all three jobs.

---

## PR 100 — every number says what it measures

**Eran's rule for this PR:** don't make the cards more complicated — no card gets a new sentence; each fix deletes
a false one or replaces it with a shorter true one.

**Root causes.**
- **F4, the SOXL card.** `_ensure_why_impact` filled any missing why/impact from a per-dimension table, falling
  back to *"Moves your portfolio closer to your plan."* The gain card ("SOXL is up 36% — decide what to do") has
  dimension `holding` and no impact of its own, so it claimed a trim moved him toward his plan while SOXL sat at
  33% of a 40% target and its buy-back rule said the plan wanted ₪1,673 **more**.
- **F5, "still ₪187 / ₪2,155 to move".** `moved_on(done=True)` read `est_amount` as an ask on every card; the
  near-cap card carries its headroom and the gain card its unrealised gain.
- **F6, "(vs SPY +38.95%)".** The caption printed the **excess** where a reader sees SPY's return (SPY did +15.3%).
- **F7, account history.** "Recorded every trading day" printed beside "Not recorded 17–24 Aug", 4-decimal
  percentages, and a 13-date list inline.

**What.**
- No generic why/impact: a card without its own says nothing (`why`/`impact` = ""); the audit trail is unchanged.
- `_profit_recs(targets=)` (from `plan_ticker_targets`): a gain card **under or at its plan target** (or with no
  target known) is one line — *"SOXL +36% since you bought: ₪2,155 of gain"* / *"Your take-profit at 183.17 covers
  it."* — no trim suggestion. **Over target** it is *"Trim SOXL to target: 48% of your book vs 40%"*, sized on
  the excess (≥ `MIN_TRADE_ILS`); Accept for it comes in PR 102.
- `moved_on`: a card whose `apply.kind` is `none` never says money is still to move.
- Benchmark chart: *"You +54.5% · SPY +15.3%"* (and CAGR the same way); title *"If you had held today's holdings
  for the past year"* (span from the data). Account history: *"Recorded since 16 Aug (one gap: 17–24 Aug)"*,
  2 decimals on screen, change dates and multiple gaps behind *Details*. `sw.js` → `iw-v41`.

**Smoke.** `scripts/smoke/smoke-pr100-true-labels.ps1 -Sha <sha>` (read-only; UI copy by eye). **Tests.**
`tests/test_every_number_says_what_it_measures.py` (5); `test_the_app_says_when_to_take_profits` updated.

**PR 99.1** (`5ff69b0`): live; CI green on all three jobs; `btm_vol_target_tqqq` re-measured → `yahoo:total_return`,
benchmark SPY; goal cards back (views fresh).

---

## PR 99.1 — a stale measurement silences the goal

**Found on production right after PR 99 (`ccb33aa`).** PR 101's a5 → a6 bump made every sleeve backtest stale
until 03:30; the goal solve dropped both sleeve views (`ENGINE_VERSION_MOVED`), fell back to priors, read the book
at **0.19%/yr** (17.9% the day before) and the goal cards offered **"Set a target this book can reach: −7%/yr"**.
PR 101 promised "no card acts on an out-of-date number"; the goal cards were the one place that did not check.
Fixed on prod at once by `POST /strategies/backtests/refresh` (22 rows re-measured in 5 s, a measurement only).

**What.**
- `frontier_service.stale_views(v)`: a verdict with a sleeve view unused for `ENGINE_VERSION_MOVED` speaks for
  nothing — `_goal_cards` returns none and `book_expectation` returns None (screens fall back to the measured
  blend, labelled). `goal_story_active` is unchanged, so the older behind-goal card stays down: the goal goes quiet.
- A target lever at or below 0%/yr is never offered (card or "aim for" text).
- `backtest_service.measure`: an opted-in regime-gated headline is a fresh dict and lost `return_basis` **and**
  `benchmark_ticker` — `btm_vol_target_tqqq` was stored `yahoo:price_only` on dividend-adjusted data. Both carried.

**Tests.** `tests/test_a_stale_measurement_silences_the_goal.py` (4).

**PR 99 on production (`ccb33aa`, after the re-measure; smoke checks run from Python).** Headline **0.4% with your
rules (29.7% without)** — the same figure on the goal cards and the projection caption (its own no-rules run:
38.3%). Model 39.1%, history 34.0%. Two goal cards: "Retune your protection: odds 0.4% → 16.8%, halving 0% → 0.4%"
and "Set a target this book can reach: 6.1%/yr" (sized after the retune: rules-path amount 27,585 < model 32,774 /
history 32,613; v1's 9% was the no-rules figure). No deposit or deadline card; the money-and-time line shows (asks
30%/yr, book ~18.5%). Re-derived: v1's "+680/month" was 89.9% with the goal frozen and **32.2%** on the goal after
Accept (171,255). Holdings unchanged. CI `37374139627` green on all three jobs, `test-postgres` included (covers
PR 101 too).

---

## PR 99 — the goal cards only promise what Accept delivers

**Root cause.** The goal is *30%/yr on every shekel put in* (Eran, 09-28), so a deposit or a later deadline makes
the goal itself bigger. `goal_solve`'s levers (~604-650) solved `P(W >= target)` with `target` frozen: "add
680/month → 70%" and "move the deadline to 2039 → 70%" were true of a goal Accept would no longer have (real chance
after Accept 30.4% / 26.9%, below today's 38.1%). Silent because the engine reproduced the cards' own 70.2% —
the arithmetic was right, the question was wrong.

**Decisions (Eran, 2026-10-05).** D1 (b): size the suggestions on the book after "Retune your protection".
Headline = chance with the rules as they work, **rules-off from the same replay** beside it; projection caption
quotes it; no rules replay → lower of model and history. Deposit lever grows the goal by the **added** deposit only.

**What.**
- `goal_solve(goal_roi=)` (`_goal_context` passes `annual_roi(plan)` for a contributions-derived goal; a fixed
  amount passes None and nothing grows). Deposit lever: goal after Accept = target + `_fv_monthly(extra, roi,
  years)` (month-end deposits through `goal_service.compound`'s convention); deadline lever: target × (1+roi)^e.
  Each must reach 70% on the model **and** history **and** the rules replay it is sized on, else it is not offered.
- `verdict.headline` `{p_goal_pct, without_rules_pct, basis}`; `levers.sized_on` (`after_retune` /
  `rules_as_they_are` / `no_rules`) and `sized_p_goal_pct` gate the lever cards; the target lever's amount is the
  smallest of model / history / rules (`paths.rules_stats` now returns `amount_at_confidence`).
- `levers.money_time_note` when neither lever exists and the book earns less than the goal asks → one line on the
  goal summary: *"Adding money or time doesn't help this goal: it asks 30%/yr on every shekel, and the book is
  expected to make about 18%."*
- Cards: "Your chance today: X% with your protective rules as they work (Y% without them)" replaces the three
  separate chance figures; deposit / deadline cards state the goal after Accept. `/plan/projection` carries
  `goal_headline`; the caption quotes it and labels the chart's own figure as the no-rules run. `sw.js` → `iw-v40`.

**Check vs the plan's evidence.** `_fv_monthly`: 2039 deadline → 674,544 (plan 674,543); +680/month → 171,255
(plan 173,172, which counts the first deposit now rather than at month end).

**Smoke.** `scripts/smoke/smoke-pr99-goal-levers.ps1 -Sha <sha>`. **Tests.**
`tests/test_goal_cards_promise_what_accept_delivers.py` (5); `test_frontier_goal` / `test_rules_paths` /
`test_one_basis` updated to the new wording and fields.

**PR 101 on production (`95f0e5c`, verified 2026-10-05 with the smoke's checks run from Python):** all 7 holdings
re-measured on engine a6, every one `total_return`; BND hold +1.23%/yr vs signals 0.97 / 1.05 → no edge; no "Sell
… BND" card (BND now shows the no-edge "protect it with a stop" card — PR 102 sorts that into a Heads-up); USO's
short signal still beats holding. CI: lint + test green; `test-postgres` not acquired by a hosted runner (infra),
re-run requested.

---

## PR 101 — backtest history includes dividends (total return)

**Root cause.** Every backtest (holdings review, sleeves' measured returns, core baskets, the goal model's inputs,
both solvers, walk-forward) fetched ten years through `backtest_service._fetch` → `guarded_history`, which reads
Yahoo's `indicators.quote.close`: the plain close, dividends left out. A fund that pays out its return looks like
it slowly loses value. BND measured **−1.76%/yr** held over 2016-10 → 2026-10, so the 20/50 sell signal (0.05%/yr)
"beat holding" and Today showed **"Sell all of BND"**. Silent because nothing compared a measured CAGR with a
total-return figure; every number moved together.

**What.**
- `get_total_return_history` on the provider (Yahoo: `indicators.adjclose`, same request) and
  `registry.guarded_total_return_history` → `(rows, basis)`, its own cache key (`histtr:`). No adjusted series (FMP,
  builtin, or Yahoo omits it) → plain closes, basis **`price_only`** (Eran: fall back, labelled).
- `_fetch(basis=)` records each ticker's basis; strategy and core rows store `return_basis` /
  `price_only_tickers` and `data_source = <provider>:<basis>`; holdings-review measurements carry `return_basis`.
  A price-only figure says "price history, dividends not included" on the card and in the Holding review list.
- `ENGINE_VERSION` a5 → **a6**: every stored measurement is stale until re-measured (nightly, or the refresh
  endpoints), and no card acts on a stale one.
- **Unchanged (Eran):** live prices, charts, the performance/benchmark chart (price-only, relabelled in PR 100),
  stops / take-profits / 200-day trend rules, screener, signal service — they keep `guarded_history`. `sw.js` → `iw-v39`.

**Measured on live Yahoo** (this code, 2016-10-06 → 2026-10-05): BND hold **+1.23%/yr**, 50/200 1.05%, 20/50 0.97%
→ no edge, the sell card goes. SPY hold 15.54%. USO short signal still beats holding (8.78% vs 4.75%).

**Smoke.** `scripts/smoke/smoke-pr101-total-return.ps1 -Sha <sha>` (re-measures the holdings review and one
strategy; executes nothing). **Tests.** `tests/test_backtests_include_dividends.py` (6); fake `_fetch`s take `basis`.

---

## PR 98 — one return basis across the app

**Why.** The Plan screen's "expected compound return ~22.5%/yr vs your 30% target", the projection chart and the
risk report's goal probability all read the measured backtest blend (`book_assumptions`). The goal cards read the
goal model (blended confidence, today's volatility): ~17.9%/yr at 50% vol on the live book. Two stories about the
same book on two screens.

**What.**
- `frontier_service.book_expectation()`: when a fresh goal verdict speaks for this plan and book (same freshness
  test as the cards), its own figures for the book as it stands become **the** expected return and volatility, with
  basis `frontier` (confidence, regime, recent weight, age).
- `routes/plan._measured()`, which feeds `/plan`, `/plan/projection` and the behind-goal card, uses it and keeps the
  measured blend alongside (`portfolio_expected_roi_pct_measured`).
- `portfolio_risk_service` uses it for the risk report's goal projection.
- The Plan screen labels the basis ("From your goal model — the same numbers as your goal cards …") and shows the
  measured figure beside it. With no current verdict, every screen is exactly as before. `sw.js` → `iw-v38`.

**Smoke.** `scripts/smoke/smoke-pr98-one-basis.ps1 -Sha <sha>`. **Tests.** `tests/test_one_basis.py` (3).

---

## PR 97 — the goal reacts to today's market

**Decisions (Eran, 2026-10-05).** Crash-risk limit **1%** (*"Guard 15%: 0.8% / 22.7%"*), so the protection card now
proposes pausing the SOXL/QQQ exits with the guard at **15%**. Then *"continue to PR97"*: faster reactions.

**What.**
- **Recent volatility** (`frontier_inputs.vol_scale` / `ewma_vol`): each asset's volatility is blended between its
  10-year level and an exponentially weighted recent one (63-day half-life); correlations stay the long run's. The
  weight follows the app's **price-derived regime** (`engines/regime.latest`, the same function the backtests gate
  on): risk-on 40%, neutral 50%, **risk-off 70%**. Applied to the covariance (`estimate(vol_scale=)`), to the
  historical paths and rules replay (`paths.recentre(vol_scale=)`), and to `/plan/frontier/inputs` (so the smoke's
  re-derivation still matches).
- **The market on every goal card**: regime, trend, volatility percentile, the recent weight, and the asset whose
  volatility moved most against its long-run level.
- **Re-solve when a rule fires**: `rules_service.evaluate_all` (the 30-minute price job) calls
  `frontier_service.resolve_after_rule` when a protective rule newly fires (stops, profit-protect, take-profit,
  buy-back, trend break, drawdown guard, strategy signal). At most once an hour; a failure never costs the rule
  evaluation.

**Smoke.** `scripts/smoke/smoke-pr97-faster-reactions.ps1 -Sha <sha>`. The rule-fired re-solve cannot be triggered
from a smoke without a real firing; it is covered by a test that runs the rules pass. **Tests.**
`tests/test_faster_reactions.py` (10) + PR 96 tuning test updated for the 1% limit.

---

## PR 96 — protection tuned for the goal (actionable)

**Why.** PR 95 measured the 28 armed rules on the goal's paths. As executed, they cut the odds from 32.9% to 0.5%:
the sleeve stops' buy-back holds keep SOXL out 62% of days, while the drawdown guard alone does nearly all the
crash protection. Eran, 2026-10-05: "continue to PR96".

**What.**
- `frontier_service._tune_protection`, on the same replay: {retire the sleeve exits (trailing / activated
  profit-protect / hard stop on sleeve tickers), keep them} × {guard at today's level, 15%, 20%}. Take-profits stay
  (measured neutral).
- **The pick: the best goal odds among setups with ≤ 5% chance of halving** (`HALVE_FLOOR_PCT`). Card only if
  ≥ +5 points.
- Card `frontier_rules` ("Retune your protection for your goal") names every rule it pauses and the guard change.
  `apply_rules_tuning` **pauses** (active=False, one tap re-arms on the Rules tab, never deleted), re-levels the guard
  via `update_rule` (or arms one via `create_rule`), and refuses untouched if the rule set moved since the solve.
  Nothing is bought or sold.
- `rules_spec` carries the rule ids.

**Expected on the live book (PR 95's measurement, blended):** retire the SOXL/QQQ exits and set the guard to **20%** →
**24.7%** goal odds with **2.9%** chance of halving (today 0.5% / 0%). Guard 15% would be 22.7% / 0.8%. The 5% floor
picks 20%; a stricter floor is a one-constant change if Eran prefers.

**Smoke.** `scripts/smoke/smoke-pr96-protection-tuning.ps1 -Sha <sha>`. It does not accept. **Tests.**
`tests/test_protection_tuning.py` (6), including accept → paused + guard moved, and a moved rule set refused untouched.

---

## PR 95 — blended is the default (prior = 5 years); the protective rules replayed on the goal's paths

**Decisions (Eran, 2026-10-05).** Blended becomes the default, with **shrunk as the stress line** on every goal
card. *"Prior = 5 years"*: blended is Black-Litterman with τ = 0.2, so a backtest weighs ~T/(T+5). Today the SOXL
rule gets ~49% (the old 50/50-of-estimates formula really gave it ~61%), and the weight rises on its own as
out-of-sample years accumulate. Supersedes "shrunk by default" (PR 90/91). The next PRs: rules-aware odds (this
one), then faster reactions, then one return basis app-wide.

**What.**
- `engines/paths.simulate_rules`: the user's **armed** rules replayed on the same filtered-history paths, with the
  semantics the app executes (read from the code):
  - trailing exit = the tightest of trailing_stop / activated profit_protect / stop_loss on a sleeve ticker;
  - take-profit sells `trim_fraction` (25%), next rung +10%;
  - the **buy-back hold** keeps a sold holding out until its price is **below the sale price**;
  - drawdown guard sells 25% of the most volatile sleeve and holds it until the drawdown is < max(L/2, L−2.5);
  - monthly two-sided rebalance of everything not held out; deposits monthly.
- Three runs on identical paths: rules off, as today, and the **rebound fix** (buy back only after a 15% rebound).
- `rules_spec` maps the DB rules onto sleeves (core-ticker rules listed as not simulated).
- Every goal verdict carries `rules` and `stress`. Cards state the shrunk stress odds, the rules-on/off/fix odds and
  halving chances, and why when the rules cost ≥ 5 points.
- Assumptions stated: every rule card is accepted the day it fires; sleeve rules act on the sleeve's stream.

**On the live book (real data, 28 armed rules, blended, 2026-10-05):**

| | goal odds | halving |
|---|---|---|
| rules off | 32.9% | 39.6% |
| **rules as today** | **0.5%** | 0% |
| rebound fix | 1.0% | 0% |
| sleeve stops/trails only | 7.8% | 9.4% |
| take-profits only | 33.3% | 38.7% |
| drawdown guard only | 18.8% | 0.7% |
| guard 15% + take-profits, no sleeve stops | 22.7% | 0.8% |

**The sleeve stops are what cost the goal.** After an exit the buy-back hold keeps SOXL out **62%** of days and QQQ
**49%** in rising markets. **The drawdown guard alone does nearly all the crash protection.** The take-profit ladder
is neutral to slightly positive. **Not yet acted on**: retiring the sleeve stops or re-levelling the guard changes
his rules, and is offered as a decision (next PR).

**Smoke.** `scripts/smoke/smoke-pr95-rules-aware.ps1 -Sha <sha>`. **Tests.** `tests/test_rules_paths.py` (9) plus updated
dial/goal tests.

---

## PR 94 — which core serves the goal

**What.** `frontier_service.core_solve`: every catalog core is **priced from its own tickers' real ILS history**,
never through a proxy (NVDA modelled as VTI is a lie by approximation). It is added as one more asset beside the
sleeves, and the current core is priced the same way, so the comparison is like for like. Score = the **lower** of
the model's and the history's goal probability.

A switch requires all of:
- **+5 points** of score;
- no loss on either method;
- best in **≥ 50% of 30 redraws**;
- never pushing the book further past the Kelly cap.

Cores whose tickers were not fetched are **listed as not modelled**. The card (`frontier_core`) switches the core
via `sleeve_service.set_core`, then realigns through `_apply_core_to_basket` (prices every buy before selling,
re-plans from live rows). It refuses untouched if the core changed. Every goal card now says how much changing the
core can move the odds.

**On the live book (real data, 2026-10-05):** **KEEP under every estimate.** The core moves the odds by ≤ ~2 points:
- shrunk: Diversified Global Growth 17.8 vs 60/40 15.8, but it pushes the book to 1.22× Kelly, so it is ineligible;
- blended: all 41.4–42.0;
- measured: All-Weather 71.5 vs 71.1 (halving 18.8% → 15.6%, immaterial to the goal).

**The goal is decided by the sleeves, not the core** (the core is 37% of the book). Nine catalog cores are not
modelled (single names / income / short-bond tickers not in the fetched history).

**CI.** GitHub created two runs for the single push of `bea66a2` (#273/#274: same commit, event and second).
`ci.yml` now has a `concurrency` group per workflow+event+commit with `cancel-in-progress`, so a duplicate cancels
the older run.

**Smoke.** `scripts/smoke/smoke-pr94-goal-core.ps1 -Sha <sha>`. **Tests.** `tests/test_frontier_core.py` (6), including
an end-to-end switch.

---

## PR 93 — does the goal survive real markets? Filtered historical paths

**Why.** PR 92 decides with a lognormal: no crash days, no volatility clustering, no 3× compounding drag through a
drawdown, which is exactly where an 88%-vol leveraged sleeve's risk lives. The planned "mean-CVaR" step, re-aimed
at the goal: every number a goal card states is checked a second way.

**What.** `app/engines/paths.py` (pure): 2,000 stationary-block paths (21-day blocks) to the deadline, drawn from the
book's **real ILS daily returns**, each asset **re-centred on the user's chosen estimate** (filtered historical
simulation). History supplies the shape, his confidence the centre, so a 'shrunk' user is never shown 'measured' odds
through the back door. Deposits are linear on a path (final = nav·C_T + c·S), so the deposit lever is an exact
percentile with no search. In `goal_solve`:
- a trade card is withdrawn if it **lowers the odds on history** (`TAIL_DISAGREES`, 1-pt tolerance);
- "on track" needs ≥ 70% on **both** (`TAIL_SHORT` otherwise);
- levers hold both ways: the **larger** deposit, the **smaller** reachable amount, and the deadline lever only if
  history also reaches 70% at the new date.

Cards state the history odds, the **worst-5% outcome** at the deadline, and the **chance the book halves** at some
point.

**On the live book (real data, 2026-10-05):**
- **Shrunk:** model 23% / **history 15.8%**; **55% chance the book halves at some point**; worst 5% ≈ ₪7,850 from
  ₪24,611. Deposit lever **₪720 → ₪890/month** (history binds). The deadline lever (+18.75y) does not survive.
- **Blended:** 46% / 42%; deposit ₪320 → ₪400; +3.5y holds (71.5% on history).
- **Measured:** 71% / 72.7%, on track on both.

**Smoke.** `scripts/smoke/smoke-pr93-tail-check.ps1 -Sha <sha>`. **Tests.** `tests/test_paths.py` (6, closed forms) +
goal tests updated (17).

---

## PR 92 — the goal is the objective; the frontier and Kelly are how

**Why.** Eran, 2026-10-05: *"the end goal is to meet the ROI goals the user set … the kelly parameter and the
efficient frontier are tools and not the objectives."* Measured first, on production inputs: PR 91's ½-Kelly
resize **lowers** the goal's odds under every estimate (shrunk 23% → 5%, blended 46% → 41%). And "the lowest risk
whose *median* reaches the goal" would trim a 71% book to a coin flip. The goal needs 26.0%/yr, not 30%: the book
is ahead of its contribution schedule (₪24,611 → ₪82,692 by 2031-12-31).

**Decisions (Eran, 2026-10-05).** *Meeting the goal = at least a 70% chance.* *The goal picks the risk, capped at
full Kelly; the Kelly dial is an optional extra ceiling.* This **supersedes** PR 91's "0.5 is the default" for plans
that have an ROI target. Without a target, PR 91's risk mode (dial default by objective) still applies.

**What.**
- `engines/frontier.py`: `required_log_growth`, `goal_probability` (lognormal on the book, deposits at median
  FV), `median_wealth`, `fv_contributions`.
- `frontier_service.goal_solve`: on each of 60 bootstrap draws, walk a 16-point frontier from the cap (1.0× or
  the user's lower dial) to the safest mix. Take the **safest mix with ≥ 70%**, else the **best odds**. Sleeves may
  **shrink or grow** (to the plan's concentration cap, 40% on High); the core is held to its basket.
  Outcomes: ON_TRACK / LESS_RISK / REBALANCE / IMPROVE / OUT_OF_REACH. Material = +5 pts of odds, or −3 vol pts
  while still ≥ 70%.
- **Lever cards** when the odds stay under 70%, each with the existing actionable kinds:
  - *add ₪X/month* → `set_standing_order`, solved to reach exactly 70%;
  - *set a target this book can reach* → `set_plan target_roi_pct`, the amount reached at 70% converted back
    through `goal_service.compound`;
  - *move the deadline* → `set_plan target_date`, only when ≤ 15 years.
- **Mix card** (`frontier_resize`, extended): shrinks as before. A **growing** sleeve is funded by
  `strategy_service.load_basket(mode="fund")`, the path that only sells what the plan holds too much of. The
  shrink legs are recorded by the handler and `ledger_recorded` set, so nothing is double-counted.
- **One goal story:** while a fresh goal verdict is current (same ROI, deadline, objective, sleeves, dials), the
  older `_behind_goal_recs` card stands down. It projects at the app-wide measured return; the goal cards use the
  user's return confidence.
- `GET /plan.frontier` gains `mode` (goal|risk) and `goal_confidence`. The Plan tab note explains the ceiling.
  `sw.js` → `iw-v37`.

**On the live book, real data (2026-10-05), at 70% and a 1.0× cap:**
- **Measured:** ON_TRACK (71%), no cards.
- **Blended:** OUT_OF_REACH (best 47%), no trade helps materially. Levers: +₪320/month, or +3.5 years, or a goal
  of ₪45,834.
- **Shrunk** (his setting): OUT_OF_REACH (today 23%; the stable trade raises growth but *lowers* odds to 19%,
  so no mix card). Levers: **+₪720/month**; the target lever (the amount reachable at 70% is about today's NAV); the
  deadline lever is +18.75y, past the 15y limit, so no card.

**Smoke.** `scripts/smoke/smoke-pr92-goal-seeking.ps1 -Sha <sha>`. It re-derives today's goal probability and the
deposit lever from production's inputs, and does not accept.

**Tests.** `tests/test_frontier_goal.py` (16), including accepting a deposit lever, a grow card end-to-end, and
the older goal card standing down.

---

## PR 91 — the frontier card: Accept executes a resampled sleeve resize, on the user's dials, against his target

**Why.** Eran, 2026-10-05: cards must be *"actionable … once I approve them will execute it"*. The Kelly fraction is
*"the default but I want to be able to change it"*. Return confidence defaults to shrunk, with *"blended as an
option"*. And the recommendations must be measured against the ROI he set (30%/yr).

**What.** `app/services/frontier_service.py` (new) plus wiring.
- **Solve:** max μ'x − (λ/2)x'Σx, λ = 1/(plan's Kelly fraction). Sleeves are **shrink-only**; the core is held to
  its basket (one composite asset); cash is fixed. Resampled 100× (21-day block bootstrap). The proposal is the
  mean and the band is p10–p90. A sleeve acts only above its whole band and by ≥ 2 pts.
- **Materiality gate:** a stable resize must close ≥ ⅓ of the gap to the Kelly fraction or cut vol ≥ 3 pts,
  else `IMMATERIAL` (no card). Found on real data: under 'blended' the stable answer was "sell all of QQQ" for
  0.64× → 0.61× Kelly.
- **Dials** (migration 0026): `PUT /plan` takes `kelly_fraction` 0.25–1.0 (422 outside; full Kelly is the cap)
  and `return_confidence` shrunk|blended|measured. `GET /plan.frontier` returns the effective values and their
  source. The Plan tab has both selects; a dial is sent only when changed, and a change triggers a re-solve.
  `estimate()` applies the confidence only to assets with a measured view.
- **Target-aware:** every verdict carries `scenarios` for all three confidences (growth before and after, plus
  the most any long-only mix compounds, i.e. the λ = 1 optimum) and a `target` block. The card says out loud
  when the target is unreachable on the chosen estimate, and when the resize would drop the book below target
  if the backtests are right.
- **Card ↔ verdict:** the card hides when the verdict is > 36h old, or the objective, a sleeve size, the Kelly
  fraction or the confidence changed.
- **Accept** (`frontier_resize`): refuses untouched if the book moved or a buy can't be priced. Otherwise it
  resizes, sells the same fraction of every ticker the sleeve holds (CGT), buys the core basket from the actual
  net proceeds, and re-levels caps. One ledger call at the boundary.
- **Store/jobs:** `SolverVerdict` rows tagged `frontier-f1` (`solver_store.latest()` excludes them). The
  nightly job runs the frontier pass. `POST /plan/frontier/refresh` and `GET /plan/frontier` are new. Cold
  cache: one retry after 35s (breaker recovery); still refused → `UNAVAILABLE`. This was seen on PR 90's deploy.
- **Engine:** FISTA, an exact capped-simplex projection and vectorised Ledoit-Wolf. The real resample went from
  62s to 11s with an identical answer.
- `sw.js` → `iw-v36` (new Plan controls).

**On the live book, real data (2026-10-05):**
- **Shrunk** (default): `btm_trend_soxl` 40% → **10.5%** (band 9.0–12.6%). The book goes from 1.14× to 0.52×
  Kelly and vol from 41.9% to 20.9%; growth 10.1% → 9.6%/yr. The card says: "Your target is 30%/yr … the most
  any mix of these assets compounds is 10.85%/yr, so the target is not reachable on this estimate … If the
  backtests are right (measured), the book compounds 39.56% today - above your target - and 17.29% after:
  below it."
- **Blended:** `IMMATERIAL`, no card. The max is 28.2%/yr, so 30% is unreachable on this estimate too.

**Smoke.** `scripts/smoke/smoke-pr91-frontier-card.ps1 -Sha <sha>`. It does **not** accept.

**Tests.** `test_frontier_resize.py` (15, incl. an end-to-end accept re-measured and the nightly job) and
`test_frontier_dials.py` (14).

---

## PR 90 — migration 0026: `plans.kelly_fraction` + `plans.return_confidence` (add-only, ships alone)

_2026-10-05, Eran's decisions on the frontier card:_ "0.5 is the default but I want to be able to change it"
(Kelly fraction, 0.25–1.0, capped at full Kelly because above it the model gives less growth for more risk), and
return confidence defaults to **shrunk**, with "blended as an option to change" (Measured stays available, as
part of the 'add all three' choice). NULL means today's behaviour: the objective's Kelly default and 'shrunk'.
Guarded like 0021–0025, mirrored into `main.py`'s ADD COLUMN list, and the model columns added. Shipped
**alone**, before PR 91 reads it (PR 47). Local check on SQLite: upgrade → head; `downgrade -1` removes both;
re-upgrade on the table without them (the production shape) adds them and stamps 0026.

**Why the dials exist (measured on production inputs, 2026-10-05).** Plan: Grow, 30%/yr target, risk tolerance High.
Under the shrunk estimate the best compound growth these assets offer at any Kelly fraction is ~10.8%/yr, so the
30% target is unreachable. Under the raw OOS backtest, today's plan compounds 39.6%/yr at 0.45× Kelly, and
the resize would cut it to 17.3%. Blended: 24.0% → 13.4%. **The card's verdict depends on how far the backtest is
trusted more than on the Kelly fraction**, so PR 91's card will show both estimates against the user's target.
BL already weights the SOXL backtest at 21% (±40%/yr std error over 4.7y) and QQQ's at 49%.

**Smoke.** `scripts/smoke/smoke-pr90-migration-0026.ps1 -Sha <sha>`. The schema must read `0026_plan_frontier_settings`
before PR 91 ships.

---

## PR 89 — the frontier's inputs: ILS returns, shrunk covariance, Black-Litterman (read-only)

**What.** `app/services/frontier_inputs.py` + `GET /api/v1/plan/frontier/inputs` (diagnostic; nothing
reads it until PR 90).
- **Universe:** VTI / VXUS / BND / IAU+DBC as class proxies, plus each **sleeve's simulated rule
  stream** (pre-tax; tax lives in the measured CAGR), plus ILS cash.
- **ILS:** every risky return is compounded with the daily USD/ILS change (`ILS=X`). If FX history is
  missing it falls back to USD and says `fx_basis: "spot"` / `degraded: FX_SPOT`.
- **Covariance:** `frontier.ledoit_wolf`. Cash is appended as a zero row, after every inversion.
- **Prior:** reverse-optimised from the plan's fixed `OBJ_TARGET` (Equities split 60/40 US/intl),
  with λ calibrated so the reference earns the instrument table's premium. **With no views the
  optimiser returns the plan's own target.** That is tested, and the smoke checks it on prod data.
- **Views:** one per sleeve with a usable OOS measurement. Ω = variance / OOS years (no knob).
  Unusable measurements are named (`NOT_MEASURED`, `ENGINE_VERSION_MOVED`, `NO_OUT_OF_SAMPLE`, …).

**Measured on real data before shipping (2026-10-05, Yahoo + prod sleeves).** 2,215 shared
sessions (2016-10 → 2026-10), FX historical, shrinkage 0.003, nothing excluded. Sleeves:
`btm_trend_soxl` 40% and `btm_qqq_hold` 19%, both with views. The sleeve stream matches the stored
backtest: SOXL rule 83.95% USD vol vs 84.32% stored (the difference is CGT lumps); QQQ 22.56% vs 22.56%.
**Finding:** `btm_trend_soxl` is 87.8% vol in ILS (the rule holds SMH, not cash, when it is off). BL
shrinks its 59% OOS CAGR (4.7y at 93% vol) to a 32% drift, and at that vol the **expected
compound growth is −6%/yr**. That is a fact for PR 90's card, not a trade.

**Smoke.** `scripts/smoke/smoke-pr89-frontier-inputs.ps1 -Sha <sha>`.

**Tests.** `tests/test_frontier_inputs.py` (20). **Behaviour change:** one new read-only endpoint.

---

## PR 88 — the efficient-frontier engine (pure math; nothing reads it yet)

**Why.** Validation on 2026-10-05: the plan's targets are constants (`OBJ_TARGET`, each catalog
`target_allocation`); `portfolio_risk.analyze` measures a covariance matrix that no weight decision
reads; T2/T6 optimise sleeve SHARE only, on drawdown. Eran approved a five-PR pipeline —
`EXECUTION_PLAN_2026-10-05_frontier.md` — of which this is the first.

**What.** `app/engines/frontier.py`, numpy only, no I/O:
- `ledoit_wolf` — shrunk, annualised covariance; the shrinkage is returned, not hidden.
- `optimize` — max mu'x − (λ/2)x'Σx, long-only, capped, with **fixed weights** (the sleeves) inside
  the covariance but never moved. `risk_aversion=inf` is minimum variance (the no-return fallback).
- `frontier`, `for_volatility` — the constrained frontier; an unreachable target says which end.
- Kelly: `kelly_weights`, `growth`, `kelly_position` (fraction of Kelly along the book's own mix;
  `over_kelly` when holding less would grow faster). λ = 1 / Kelly fraction:
  Grow ½, Balanced ⅓, Preserve/Income ¼ — never full Kelly.
- Returns go in as CAGR → `return_convention.drift_pct`; growth comes out via expm1.

**Tests.** `tests/test_frontier_engine.py` (18): 2-asset closed forms (min-var, mean-variance),
long-only corner, caps/infeasible caps, the core leaning away from equity beside a 64% sleeve,
Ledoit-Wolf shrinkage/invertibility, projection, frontier dominance, Kelly arithmetic (3× a
10%/22% asset grows ~0.2%/yr vs ~7.7% at full Kelly).

**Smoke.** `scripts/smoke/smoke-pr88-frontier-engine.ps1 -Sha <sha>` on the new shared
`_smoke-common.ps1` (every PR now ships one — CLAUDE.md ship rules). Its endpoint fields were
verified against production on 2026-10-05 (serving `501e8a7`): `/mix target_source` =
`sleeves+core`; `GET /plan/target` is 422 without params, so the script reads
`/plan/target/accepted`. **First live engine reading:** 22.49% stated CAGR, 50.46% realised
vol, so the book sits at **0.88× full Kelly** (4% risk-free assumed). That is not over-Kelly, but it
is above Grow's ½. The `.ps1` itself has not been run yet: an isolated session cannot launch
PowerShell.

**Behaviour change: none.** Next: PR 89 (ILS inputs + Black-Litterman).

---

