# SMOKE - PR 179.2: a big move in steps, the switch not budget-blocked, stop widths monthly (D161).
#
#   .\scripts\smoke\smoke-pr179-2-transition-and-stops.ps1 -Sha <short sha>
#
#   1  the two settings read on /plan (realign_step_pct 20, stop_retune_days 30)
#   2  a core realign card on Today moves at most 20% of the book; if it is a step it says so
#   3  stop widths: the rule history's last card change; a card that only re-sets stops waits for
#      30 days after it (reason stop_cadence) unless the plan changed since; a card adding a stop does not
#   4  transition: no realign or sleeve-funding card is budget-held inside the 30 days after a plan change
#   5  NOT CHANGED: nothing degraded; plan versions; the ticket; the scorecard; SPY in shekels
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 179.2"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

Sec "1  settings"
$p = Api GET "/api/v1/plan" 120
$d = $p.thresholds_defaults
if ([double]$d.realign_step_pct -eq 20 -and [double]$d.stop_retune_days -eq 30) { Ok "defaults: 20% of the book a ticket, 30 days between stop-width changes" }
else { Bad ("defaults differ: realign_step_pct={0}, stop_retune_days={1}" -f $d.realign_step_pct, $d.stop_retune_days) }
if ($p.thresholds_spec.realign_step_pct -and $p.thresholds_spec.stop_retune_days) { Ok "the settings sheet lists both" } else { Bad "a new setting is missing from thresholds_spec" }

$j = Api GET "/api/v1/recommendations" 300
if ($null -eq $j) { Bad "Today did not build"; Stop-Smoke }
$all = @(@($j.recommendations) + @($j.more_recommendations) + @($j.ticket.held) | Where-Object { $_ })
$s = Api GET "/api/v1/plan/sleeves" 120
$nav = [double]$s.nav_ils

Sec "2  realign in steps"
$core = @($all | Where-Object { $_.apply.kind -eq 'core_to_basket' })
if ($core.Count -eq 0) { Skip "no core realign card on Today right now" }
foreach ($c in $core) {
    $pl = $c.meta.plan
    $moved = [double]$pl.sells_ils + [double]$pl.sleeve_trim_ils + [double]$pl.buys_ils
    if ($nav -gt 0 -and $moved -le 0.2 * $nav * 1.01) { Ok ("{0}: moves {1:N0} ILS, {2:N1}% of the book" -f $c.id, $moved, (100 * $moved / $nav)) }
    else { Bad ("{0}: moves {1:N0} ILS of a {2:N0} ILS book" -f $c.id, $moved, $nav) }
    if ($pl.step) {
        if ($c.impact -match 'later ticket') { Ok ("a step of a {0:N0} ILS move, and the card says so" -f [double]$pl.step.whole_move_ils) } else { Bad "a capped card does not say the rest comes later" }
    }
}

Sec "3  stop widths"
$ev = Api GET "/api/v1/rules/events?limit=300" 120
$evs = @($ev.events)
if ($evs.Count -eq 0 -and $ev -is [array]) { $evs = @($ev) }
$cardChanges = @($evs | Where-Object { $_.action.by -eq 'card' -and ($_.outcome -eq 'edited' -or $_.outcome -eq 'deleted') })
$last = $null
if ($cardChanges.Count -gt 0) { $last = ($cardChanges | ForEach-Object { [string]$_.triggered_at } | Sort-Object -Descending)[0] }
Note ("{0} stop-width changes by cards in the history; last {1}" -f $cardChanges.Count, $last)
$v = Api GET "/api/v1/plan/versions" 120
$real = @(@($v.versions) | Where-Object { $_.source -ne 'baseline' })
$planSince = $false
if ($last) { $planSince = @($real | Where-Object { [string]$_.at -gt $last }).Count -gt 0 }
$stopCards = @($all | Where-Object { $_.apply.kind -eq 'protection_plan' -or $_.apply.kind -eq 'frontier_rules' })
if ($stopCards.Count -eq 0) { Skip "no stop-width card on Today right now" }
foreach ($c in $stopCards) {
    $adds = @($c.apply.create).Count -gt 0
    $reason = [string]$c.ticket_hold.reason
    $inside = $false
    if ($last) { $inside = ((Get-Date).ToUniversalTime() - [datetime]::Parse($last).ToUniversalTime()).TotalDays -lt 30 }
    if ($adds) {
        if ($reason -ne 'stop_cadence') { Ok ("{0} adds a stop: not held" -f $c.id) } else { Bad ("{0} adds a stop but waits" -f $c.id) }
    } elseif ($inside -and -not $planSince) {
        if ($reason -eq 'stop_cadence') { Ok ("{0} waits until {1}" -f $c.id, $c.ticket_hold.until) } else { Bad ("{0} re-sets stops {1} after the last change, not held" -f $c.id, $last) }
    } else {
        if ($reason -ne 'stop_cadence') { Ok ("{0} may run (a month passed or the plan changed)" -f $c.id) } else { Bad ("{0} held without cause" -f $c.id) }
    }
}

Sec "4  transition"
$cd = $v.cooldown
$tk = @('core_to_basket','rebalance_to_objective','set_objective_and_rebalance','fund_sleeve','fund_plan','sleeve_fund')
$budgetHeld = @(@($j.ticket.held) | Where-Object { $_ -and $_.ticket_hold.reason -eq 'budget' -and ($tk -contains [string]$_.apply.kind) })
if (-not $cd.active) { Skip "no plan change in the last 30 days: the transition rule has nothing to do" }
elseif ($budgetHeld.Count -eq 0) { Ok "inside the 30 days no transition card is budget-held" }
else { Bad ("transition card held by the budget: " + (($budgetHeld | ForEach-Object { $_.id }) -join ', ')) }

Sec "5  NOT CHANGED"
if (@($j.degraded).Count -eq 0) { Ok "degraded: none" } else { Bad ("degraded: " + (@($j.degraded) -join ', ')) }
if ($v -and $v.ok -and @($v.versions).Count -ge 1) { Ok ("plan versions: {0}" -f @($v.versions).Count) } else { Bad "/plan/versions did not answer" }
if ($j.ticket -and $j.ticket.window -and $null -ne $j.ticket.budget) { Ok ("ticket serves (budget over: {0})" -f $j.ticket.budget.over) } else { Bad "no ticket block" }
$sc = Api GET "/api/v1/decisions/scorecard?days=90" 120
if ($sc -and $sc.families) { Ok ("scorecard: {0} decisions" -f [int]$sc.total.count) } else { Bad "the scorecard did not answer" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
