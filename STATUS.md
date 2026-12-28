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
- Entries **PR 88 → PR 136b** (shipped up to 2026-10-18) moved on 2026-11-30 to
  [`docs/archive/status/STATUS-PR88-to-PR136b.md`](docs/archive/status/STATUS-PR88-to-PR136b.md); a citation such as
  "STATUS, PR 132" or "STATUS.md PR 105" now means that file.
- Entries **PR 137 → PR 154** (2026-10-22 → 10-26, including C13-C29, A1r-A3r, D122-D134, P1, P17) moved on 2026-12-14 to
  [`docs/archive/status/STATUS-PR137-to-PR154.md`](docs/archive/status/STATUS-PR137-to-PR154.md); a citation such as
  "STATUS, PR 141" now means that file.
- Entries **PR 155 → PR 158** and **O6** (2026-11-02 → 11-08) moved on 2026-12-21 to
  [`docs/archive/status/STATUS-PR155-to-PR158.md`](docs/archive/status/STATUS-PR155-to-PR158.md); a citation such as
  "STATUS, PR 157" now means that file.
- Entries **PR 159 → PR 166** (2026-11-09 → 11-12, C34-C38, P9, V4) moved on 2026-12-28 to
  [`docs/archive/status/STATUS-PR159-to-PR166.md`](docs/archive/status/STATUS-PR159-to-PR166.md); a citation such as
  "STATUS, PR 163" now means that file.

## Where things are — 2026-12-28 (weekly STATUS review)

- **Production:** `acdd2a3` = GitHub `main` (PR 186 + its smoke record), schema `0032_plan_versions` — read from
  `/health` on 2026-12-28. CI (test-postgres, lint) green on `acdd2a3`.
- **Shipped this week (2026-12-24/25), all with production smoke PASS:** PR 181 tax losses from earlier 2026 sells and
  their refund (D165), PR 182 the S&P 500 as a core (D166), PR 183 drawdown warning from 20% / hard limit above 35%
  (D167), PR 184 a cap on each 2x/3x fund (D168), PR 185 the admission gate against SPY after tax (D169), PR 186 the
  reviewer sizes inside the fund cap (C49). Open: PR 187 (GitHub #113, 2026-12-27) — the daily production smoke as a
  scheduled workflow.
- **Open work:** [`docs/BACKLOG.md`](docs/BACKLOG.md). Owner-only: **O2, rotate the GitHub PAT and the Railway token** —
  open since 2026-08-03 (21 weeks, BLOCKING by age; BACKLOG still lists it as open, and only the owner can see the tokens).
- Open PR #49 (since 2026-10-22, now 9 weeks) is superseded and can be closed: its one commit `33f6d92` shipped as PR 138b
  (GitHub #65, `eac1df4`), see [`docs/archive/status/STATUS-PR137-to-PR154.md`](docs/archive/status/STATUS-PR137-to-PR154.md).
- Archived: entries up to PR 166 (2026-11-12) — see the list at the top of this file.

---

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

---

_Entries PR 159 → PR 166 (2026-11-09 → 11-12) moved on 2026-12-28 to [`docs/archive/status/STATUS-PR159-to-PR166.md`](docs/archive/status/STATUS-PR159-to-PR166.md)._

_Entries PR 155 → PR 158 and O6 (2026-11-02 → 11-08) moved on 2026-12-21 to [`docs/archive/status/STATUS-PR155-to-PR158.md`](docs/archive/status/STATUS-PR155-to-PR158.md)._

_Entries PR 137 → PR 154 (2026-10-22 → 10-26) moved on 2026-12-14 to [`docs/archive/status/STATUS-PR137-to-PR154.md`](docs/archive/status/STATUS-PR137-to-PR154.md)._
