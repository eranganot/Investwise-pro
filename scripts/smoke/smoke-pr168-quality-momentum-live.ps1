# SMOKE - PR 168 (D151): Quality Momentum 5 is a live sleeve; 2x Gold is a gold
# bet, not a US-stock bet; applying a sleeve keeps the owner's flavor.
#
#   .\scripts\smoke\smoke-pr168-quality-momentum-live.ps1 -Sha <short sha>
#
#   1  Quality Momentum 5 is offered as a sleeve (not Explore-only) and its card
#      says it picks 5 stocks and trails the S&P on its own
#   2  same-bet: Quality Momentum 5 and 2x Trend Risk Parity are no longer the
#      "same bet" as the 2x Gold sleeve on a shared "US large-cap stocks" market
#   3  the on-demand signal refresh route is deployed (a GET answers 405; this
#      script never calls it: a POST writes the signal state)
#   4  NOT CHANGED: Gold Trend (1x) is still the same bet as 2x Gold (they move
#      together); the plan's flavor reads as saved; Today builds, no degraded agent
#
# Production on 2026-11-30 (0b469bc): /strategies had r2_quality_momentum_5
# explore_only=true; /plan/sleeves same_bet listed it against div_2x_gold_trend
# at "99.1% US large-cap stocks", and div_2x_trend_risk_parity at 66.7%.
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 168"
Assert-Build -Sha $Sha -Schema '0030_card_sightings' -Why "(no migration in this change)"

$QM = 'r2_quality_momentum_5'
$G2 = 'div_2x_gold_trend'

Sec "1  Quality Momentum 5 can be chosen as a sleeve"
$st = Api GET "/api/v1/strategies"
$cards = @()
foreach ($g in @($st.goals)) { $cards += @($st.by_goal.$g) }
$q = @($cards | Where-Object { $_.id -eq $QM }) | Select-Object -First 1
if ($null -eq $q) { Bad "$QM is not in /strategies" }
else {
    if ($q.explore_only -eq $false) { Ok "$QM explore_only=false" } else { Bad "$QM explore_only=$($q.explore_only)" }
    $b = (@($q.badges) -join ' | ')
    Note "badges: $b"
    if ($b -match 'Explore only') { Bad "the card still says Explore only" } else { Ok "no Explore-only badge" }
    if ($b -match '5 individual US stocks' -and $b -match 'Trails the S&P') { Ok "the card says it picks 5 stocks and trails the S&P alone" }
    else { Bad "the card does not say what it holds and how it measured" }
}
$eo = @($cards | Where-Object { $_.explore_only -eq $true })
if ($eo.Count -eq 0) { Ok "no strategy is Explore-only" } else { Note ("still Explore-only: {0}" -f (($eo | ForEach-Object { $_.id }) -join ', ')) }

Sec "2  2x Gold is a gold bet, not a US-stock bet"
$sl = Api GET "/api/v1/plan/sleeves"
if ($null -eq $sl) { Bad "/plan/sleeves did not read -- sections 2 and 4 cannot judge the clashes" }
$held = @(@($sl.sleeves) | ForEach-Object { $_.strategy_id })
Note ("sleeves held: {0}" -f ($held -join ', '))
if ($held -notcontains $G2) { Skip "2x Gold is not held, so its clashes are not listed" }
else {
    foreach ($sid in @($QM, 'div_2x_trend_risk_parity')) {
        $hits = @($sl.same_bet.$sid) | Where-Object { $_ -and $_.strategy_id -eq $G2 }
        $stock = @($hits | Where-Object { @($_.markets) -contains 'US large-cap stocks' })
        if ($stock.Count) { Bad ("{0} vs 2x Gold: {1}" -f $sid, $stock[0].why) }
        elseif ($hits.Count) { Note ("{0} vs 2x Gold still flagged, for another reason: {1}" -f $sid, $hits[0].why); Ok "$sid not flagged on a shared US-stock market" }
        else { Ok "$sid is a different bet from 2x Gold" }
    }
}

Sec "3  the on-demand signal refresh is deployed"
# Production serves no /openapi.json. A GET on a POST-only route answers 405 when
# the route exists and 404 when it does not -- probed, never called (POST writes).
$null = Api GET "/api/v1/strategies/signal/refresh" 60
if ($script:LastStatus -eq 405) { Ok "POST /api/v1/strategies/signal/refresh exists (GET -> 405)" }
else { Bad ("the refresh route answered GET with {0}, expected 405" -f $script:LastStatus) }

Sec "4  NOT CHANGED"
if ($held -contains $G2) {
    $g1 = @(@($sl.same_bet.div_gold_trend) | Where-Object { $_ -and $_.strategy_id -eq $G2 })
    if ($g1.Count) { Ok ("Gold Trend (1x) still the same bet as 2x Gold: {0}" -f $g1[0].why) }
    else { Bad "Gold Trend (1x) is no longer flagged against 2x Gold -- the real clash was lost" }
}
$plan = Api GET "/api/v1/plan"
Note ("flavor (preferred_depth): {0}" -f $plan.preferred_depth)
if ($null -ne $plan.objective) { Ok "plan reads (objective $($plan.objective), risk $($plan.risk_tolerance))" } else { Bad "plan did not read" }
$r = Api GET "/api/v1/recommendations"
if ($null -eq $r) { Bad "Today did not build" }
else {
    $deg = @($r.degraded)
    if ($deg.Count -eq 0) { Ok "Today builds; no degraded agent" } else { Bad ("degraded: {0}" -f ($deg -join ', ')) }
}

Stop-Smoke
