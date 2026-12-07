# Trade-quality plan (2026-12-06): review of Sep 4 - Dec 4 and PR 175-180

**Status:** approved by the owner 2026-12-06, defaults included (D155). Active plan. Done: PR 175 (D154), PR 176.0-176.2
(tax offset D156, decision journal D157), PR 177 (weekly ticket + cooldown, D158), PR 177b (one Accept for the
ticket; true netting deferred until the journal shows it matters), PR 178 (cost line, turnover budget, family
track record in place of the 2x-cost test, bands at the tuner's width; D159), PR 179.0-179.1 (plan versions on every path, one change a month with a logged
override, switching cost and record on plan cards; D160), PR 179.2 (realign in 20% steps, the switch exempt from
the budget, stop widths with the plan or monthly; D161), PR 180.1 (worst fall and chance to end ahead of SPY on every option,
path by path; D162), PR 180.2 (the 20% drawdown budget measured from 2026-12-07, the book's guard at 15%; D163).
PR 180.3 (the budget as the optimiser's hard limit; D164). The plan is complete; next: revisit the 70% leveraged
ceiling with the worst-fall numbers, and judge the core-switch card by the budget.
Review doc (charts, evidence): https://claude.ai/artifact/8HQP6nWgnmgPURhbBWK2Qj
How to work (gate, smokes, shipping): `EXECUTION_PLAN_2026-10-23_after-review.md` §0-§1, unchanged.
Each PR is live and its smoke PASS before the next starts.

## Findings (production GETs + Yahoo prices, read 2026-12-06)
- Book -13.1% in ILS (21,884 -> 19,007); SPY +2.6% in ILS. The chart's SPY line read -5.47% because
  `nav_history.benchmark_series` chained SPY's USD closes against an ILS book (USD/ILS +8.3%). PROVEN; fixed in PR 175.
- Worst fall -23.5% (Sep 28 -> Dec 1) vs SPY in ILS -6.2%. Phases: Sep 4-Oct 2 +12.5%; Oct 2-23 -19.6% (SOXL -48%,
  about a third of the book); Oct 23-Dec 4 -3.9% (holding the Oct 23 book untouched: -6.7%).
- 924 legs / 1.08M ILS on a ~20k model book (~54x NAV); 984 ILS tax; 143 ticker-days with both a buy and a sell of the
  same ticker (287k, 27% of volume); ~592k reversed within 7 days. Oct 31: BND traded 5 times in 3 hours by 4 cards.
- Each leg scored against not trading (to Dec 4): protective exits +22.9k; sleeve buys -24.5k (SOXL bought back after
  each exit until PR 141); rebalance and realign +4.4k; all legs +2.8k before tax.
- ~7 book reshapes Oct 23-Dec 1. VTI's band target moved 19.7/12.0/10.5/39.7/5.7/19.7/21.7/15.7/11.7%; SMH's trailing
  stop was set 12 times (24.9%-90%).
- The ledger before ~Oct 23 cannot rebuild the book (a backwards replay gives negative holdings).
- INFERRED (BACKLOG T1): tax is `max(0, gain) x cgt` per winning sell, with no offset from losing sells in the year.

## Owner answers (2026-12-06)
Model book (not mirrored at a broker). Success = beat SPY in ILS after tax, smaller drawdowns, the 30%/yr goal, and
fewer, calmer decisions. Cadence: daily for urgent, weekly for the rest. A phased roadmap of 4-6 PRs.

## The PRs
1. **PR 175 Honest scoreboard.** SPY in ILS on the same measured steps (D154); worst fall from a high for both lines;
   tax offset investigated -> T1 (inferred, owner decision).
2. **PR 176 Decision journal + "Did it work?".** Every accept writes a decision (card, family, plan version, legs,
   prices, reason). A nightly job scores each at +5/+20/+60 trading days against not doing it, in ILS, after tax, and
   against SPY. Backfill from the ledger from Oct 23. Plan > Did it work: per family count, turnover, tax, value
   added; best and worst five. One test runs the job.
3. **PR 177 One trade ticket per cycle.** Urgent tier (protective exits, stop hold, drawdown guard): pushed at once,
   daily. Routine tier (realign, bands, cash redeploy, sleeve top-ups, ideas, plan transitions): one weekly ticket,
   Sunday 20:00 Israel time. The ticket runs the routine generators against one simulated book, nets legs per ticker,
   drops legs under max(300 ILS, 1.5% NAV), checks the netted mix through `propose_funded_buy` / `funding_drift`; one
   Accept with a skip per leg. Cooldown: no opposite routine trade in the same ticker for 10 trading days. Re-entry:
   after any protective exit, no re-buy until the signal goes out and back in, or 10 trading days pass and the price is
   back above the exit (generalises PR 141). Closes the C30-C47 family at its root.
4. **PR 178 Cost-aware legs and a turnover budget.** Each routine leg shows benefit vs cost (tax + 0.05% spread); a
   leg under 2x its cost is dropped with a line saying why. Turnover budget 4x NAV a quarter; past it only urgent and
   plan-mandated legs. Bands arm at the tuner's width (C45).
   *Shipped with one change (owner, 2026-12-06): the "under 2x its cost" test became the family track record --
   a card type whose last 10+ scored decisions lost money after tax at +20 trading days waits, with that record shown.
   The budget holds every routine card; protective exits still run.*
5. **PR 179 Plan changes with a record and a cost.** Plan versions stored and scored (PR 176). "Change plan" shows the
   switching cost and the current plan's record before Accept. 30 days minimum between reshapes (one-tap override,
   logged). The switch goes through the ticket, over two tickets past 20% turnover. Stop widths change only with a plan
   change or a monthly retune.
6. **PR 180 Drawdown budget beside the goal.** A goal setting (default 20%); the optimiser treats it as a limit or
   shows what breaking it buys; each option shows its expected worst fall beside goal chance and SPY, and the chance the book ends ahead of SPY,
   counted path by path on the same simulations (owner, 2026-12-06: "what's the chance to beat the SPY?"). The drawdown
   guard fires an urgent de-risk card at 75% of the budget. Then revisit the 70% leveraged ceiling.

## Targets (review early March 2027, from PR 176's data)
| Measure | Last quarter | Target |
| --- | --- | --- |
| Turnover per quarter | 54x NAV | under 4x NAV |
| Legs per month | 409 (Oct), 362 (Nov) | under 30 |
| Same-day buy and sell of one ticker | 143 ticker-days | 0 |
| Re-buys within 10 days of a protective exit | 4 episodes (SOXL) | 0 |
| Book reshapes | ~7 in 6 weeks | at most 1 a month |
| Return vs SPY in ILS, after tax | -15.7 pts | at or above SPY |
| Worst fall from a high | -23.5% | within the drawdown budget |
