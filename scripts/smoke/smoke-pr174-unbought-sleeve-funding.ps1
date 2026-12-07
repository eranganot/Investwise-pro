# SMOKE - PR 174: an unbought sleeve is bought with its own stocks, paid for by what
# is over plan (D153).
#
#   .\scripts\smoke\smoke-pr174-unbought-sleeve-funding.ps1 -Sha <short sha>
#
#   1  funding (dry run): no sale takes a name below the plan's weight for it, and a
#      name already under its plan weight is not sold
#   2  the class rebalance: while a sleeve ticker is unbought, no rebalance card buys
#      that ticker's class with core funds (SKIP when every sleeve is bought)
#   3  NOT CHANGED: /mix still reports the plan's target (Equities from sleeves +
#      core); the sleeves are the owner's (Gold 35 / QM5 24 / Semis 10)
#
# Live 2026-12-03: QM5's five picks unbought (24%), cash 14.6%; a whole-book
# rebalance bought JEPI/SCHD/SMH, "Buy Equities ~2,300 e.g. VTI" followed, and
# Fund sleeves planned to sell all of HYG (under plan).
#
# READ-ONLY (GETs and one dry-run POST that writes nothing). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 174"
Assert-Build -Sha $Sha -Schema '0030_card_sightings' -Why "(no migration in this change)"

$sl = Api GET "/api/v1/plan/sleeves" 120
if ($null -eq $sl) { Bad "/plan/sleeves did not read"; Stop-Smoke }
$nav = [double]$sl.nav_ils
$plan = @{}
foreach ($h in $sl.core_holdings) { $plan[$h.ticker] = [double]$h.target_pct; Note ("{0}: held {1:P1}, plan {2:P1}" -f $h.ticker, [double]$h.held_pct, [double]$h.target_pct) }

Sec "1  funding sells only what is over plan"
$f = Api POST "/api/v1/plan/sleeves/fund?dry_run=true" 170
if ($null -eq $f) { Bad "fund dry run did not answer" }
else {
    $sells = @($f.funding.sells | Where-Object { $_ })
    Note ("{0} sale(s); sleeves: {1}" -f $sells.Count, (($f.sleeves | ForEach-Object { "$($_.strategy_id)=$($_.status)" }) -join ', '))
    $bad = @()
    foreach ($s in $sells) {
        $h = $sl.core_holdings | Where-Object { $_.ticker -eq $s.ticker } | Select-Object -First 1
        if ($h) {
            $after = ([double]$h.held_ils - [double]$s.value_ils) / $nav
            if ($after -lt [double]$h.target_pct - 0.001) { $bad += ("{0} to {1:P1} (plan {2:P1})" -f $s.ticker, $after, [double]$h.target_pct) }
        }
    }
    if ($bad.Count -eq 0) { Ok "no sale takes a core name below its plan weight" } else { Bad ("below plan: " + ($bad -join '; ')) }
}

Sec "2  the class rebalance leaves an unbought sleeve to itself"
$unbought = @()
foreach ($s in $sl.sleeves) { if ([double]$s.held_pct * 100 -lt [double]$s.sleeve_pct - 1.0) { $unbought += $s.strategy_id } }
$j = Api GET "/api/v1/recommendations" 300
$all = @($j.recommendations) + @($j.more_recommendations)
$buyEq = @($all | Where-Object { $_ -and $_.apply.kind -eq 'rebalance_to_objective' -and $_.apply.direction -eq 'buy' -and $_.apply.asset_class -eq 'Equities' })
if ($unbought.Count -eq 0) { Skip "every sleeve is bought -- nothing to leave aside (cards: $($all.Count))" }
elseif ($buyEq.Count -eq 0) { Ok ("unbought: {0}; no class card buys Equities for it" -f ($unbought -join ', ')) }
else { Bad ("unbought: {0}; a class card still buys Equities: {1}" -f ($unbought -join ', '), $buyEq[0].title) }

Sec "3  NOT CHANGED"
$mx = Api GET "/api/v1/mix" 120
$eq = [double]$mx.target_allocation.Equities
$parts = [double]$mx.target_from_sleeves.Equities + [double]$mx.target_from_core.Equities
if ([math]::Abs($eq - $parts) -lt 0.002) { Ok ("/mix Equities target {0:P1} = sleeves + core (the plan's, not parked)" -f $eq) } else { Bad ("/mix Equities {0:P1} vs parts {1:P1}" -f $eq, $parts) }
$sizes = @{}; foreach ($s in $sl.sleeves) { $sizes[$s.strategy_id] = [double]$s.sleeve_pct }
if ($sizes['div_2x_gold_trend'] -eq 35 -and $sizes['r2_quality_momentum_5'] -eq 24 -and $sizes['btm_trend_soxl'] -eq 10) { Ok "sleeves are the owner's" } else { Bad "the sleeves changed" }
Stop-Smoke
