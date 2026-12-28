# InvestWise Pro — STATUS archive: PR 159 → PR 166

_Moved out of `STATUS.md` on 2026-12-28 (weekly STATUS review): entries shipped 2026-11-09 → 2026-11-12, unchanged. Newest first._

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
