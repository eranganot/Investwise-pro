# SMOKE - PR 178: what a trade costs, a quarterly turnover budget, a family's track record, and
# rebalance bands armed at the tuner's width (D159, C45).
#
#   .\scripts\smoke\smoke-pr178-cost-and-budget.ps1 -Sha <short sha>
#
#   1  Today's ticket block carries the quarter's turnover budget (spent, budget, over)
#   2  every routine card (shown or held) that trades an amount carries its cost: tax after this
#      year's losses + spread, and the total is their sum
#   3  a card held for its family's track record or the budget says why; no urgent card is held
#   4  the two new settings read on /plan (4x the book a quarter, 10 scored decisions)
#   5  C45: a rebalance band offered on /rules/suggestions is never one the tuner would change
#   6  NOT CHANGED: nothing degraded; the scorecard answers; SPY in shekels
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 178"
Assert-Build -Sha $Sha -Schema '0031_decisions_and_gain' -Why "(no migration in this change)"

$j = Api GET "/api/v1/recommendations" 300
if ($null -eq $j) { Bad "Today did not build"; Stop-Smoke }
$t = $j.ticket

Sec "1  the turnover budget"
$b = $t.budget
if ($null -ne $b -and $null -ne $b.quarter_turnover_ils) {
    Ok ("routine turnover this quarter {0:N0} ILS of a {1:N0} ILS budget; over: {2}" -f [double]$b.quarter_turnover_ils, [double]$b.budget_ils, $b.over)
} else { Bad "no ticket.budget on /recommendations" }

Sec "2  the cost line"
$shown = @($j.recommendations) + @($j.more_recommendations) | Where-Object { $_ }
$routine = @(@($shown) + @($t.held) | Where-Object { $_ -and $_.tier -eq 'routine' -and [double]$_.est_amount -ne 0 })
if ($routine.Count -eq 0) { Skip "no routine card with an amount right now (the ticket is closed or nothing to trade)" }
else {
    $noCost = @($routine | Where-Object { $null -eq $_.cost })
    if ($noCost.Count -eq 0) { Ok ("{0} routine card(s), every one with a cost" -f $routine.Count) }
    else { Bad ("routine card without a cost: " + (($noCost | ForEach-Object { $_.id }) -join ', ')) }
    $badSum = @($routine | Where-Object { $_.cost -and [math]::Abs([double]$_.cost.total_ils - [double]$_.cost.tax_ils - [double]$_.cost.spread_ils) -gt 0.02 })
    if ($badSum.Count -eq 0) { Ok "every total is tax + spread" } else { Bad ("total is not tax + spread on: " + (($badSum | ForEach-Object { $_.id }) -join ', ')) }
    foreach ($c in $routine) { if ($c.cost) { Note ("{0}: {1:N0} ILS ({2}% of the trade) -- {3}" -f $c.id, [double]$c.cost.total_ils, $c.cost.pct_of_trade, $c.title) } }
}

Sec "3  held cards"
$held = @($t.held | Where-Object { $_ })
$prot = @('stop_loss','trailing_stop','profit_protect','trend_break','drawdown_guard')
if ($held.Count -eq 0) { Skip "nothing held right now" }
else {
    $bad = @($held | Where-Object { $_.tier -ne 'routine' -or ($prot -contains [string]$_.apply.rule_type) -or $_.apply.kind -eq 'sell_position' })
    if ($bad.Count -eq 0) { Ok ("{0} held, all routine" -f $held.Count) } else { Bad ("urgent card held: " + (($bad | ForEach-Object { $_.id }) -join ', ')) }
    $noWhy = @($held | Where-Object { -not $_.ticket_hold.why -or -not $_.ticket_hold.reason })
    if ($noWhy.Count -eq 0) { Ok "every held card says why" } else { Bad "a held card has no reason" }
    foreach ($c in $held) { Note ("{0}: {1} -- {2}" -f $c.id, $c.ticket_hold.reason, $c.title) }
}

Sec "4  settings"
$p = Api GET "/api/v1/plan" 120
$d = $p.thresholds_defaults
if ([double]$d.turnover_budget_x -eq 4 -and [double]$d.track_record_min_scored -eq 10) { Ok "defaults: 4x the book a quarter, 10 scored decisions" }
else { Bad ("defaults differ: turnover_budget_x={0}, track_record_min_scored={1}" -f $d.turnover_budget_x, $d.track_record_min_scored) }
if ($p.thresholds_spec.turnover_budget_x -and $p.thresholds_spec.track_record_min_scored) { Ok "the settings sheet lists both" } else { Bad "a new setting is missing from thresholds_spec" }

Sec "5  C45: bands armed at the tuner's width"
$s = Api GET "/api/v1/rules/suggestions" 180
if ($null -eq $s) { Bad "/rules/suggestions did not answer" }
else {
    $bands = @(@($s.suggestions) | ForEach-Object { @($_.rules) } | Where-Object { $_ -and $_.rule_type -eq 'rebalance_band' })
    if ($bands.Count -eq 0) { Skip "no band offered right now (every planned holding has one)" }
    else { Ok ("{0} band(s) offered: " -f $bands.Count) ; foreach ($r in $bands) { Note ("{0} +-{1}" -f $r.ticker, $r.level) } }
    $tunes = @($shown | Where-Object { $_ -and $_.apply.kind -eq 'edit_rule' -and $_.meta.rule_type -eq 'rebalance_band' })
    $clash = @($tunes | Where-Object { $tk = $_.meta.ticker; @($bands | Where-Object { $_.ticker -eq $tk }).Count -gt 0 })
    if ($clash.Count -eq 0) { Ok "no tune card for a band being offered" } else { Bad ("a band offered and retuned at once: " + (($clash | ForEach-Object { $_.id }) -join ', ')) }
}

Sec "6  NOT CHANGED"
if (@($j.degraded).Count -eq 0) { Ok "degraded: none" } else { Bad ("degraded: " + (@($j.degraded) -join ', ')) }
$sc = Api GET "/api/v1/decisions/scorecard?days=90" 120
if ($sc -and $sc.families) { Ok ("scorecard: {0} decisions" -f [int]$sc.total.count) } else { Bad "the scorecard did not answer" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
