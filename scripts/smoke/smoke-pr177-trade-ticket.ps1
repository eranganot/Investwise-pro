# SMOKE - PR 177: urgent trades now, routine ones on one weekly ticket (D158).
#
#   .\scripts\smoke\smoke-pr177-trade-ticket.ps1 -Sha <short sha>
#
#   1  Today serves a "ticket" block: the window (open / next opening) and the held cards
#   2  no held card is urgent (a stop, trailing stop, profit-protect, trend break or
#      drawdown guard never waits) and every held card says why and until when
#   3  while the ticket is closed, no routine trading card is shown
#   4  the four new settings and the new card minimum (300 ILS / 1.5%) read on /plan
#   5  NOT CHANGED: nothing degraded; the decision scorecard answers; SPY in shekels
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 177"
Assert-Build -Sha $Sha -Schema '0031_decisions_and_gain' -Why "(no migration in this change)"

$j = Api GET "/api/v1/recommendations" 300
if ($null -eq $j) { Bad "Today did not build"; Stop-Smoke }

Sec "1  the ticket block"
$t = $j.ticket
if ($null -ne $t -and $null -ne $t.window) { Ok ("window open: {0}; next opens {1}; held {2}" -f $t.window.open, $t.window.next_opens_at, @($t.held).Count) }
else { Bad "no ticket block (or no window) on /recommendations" }

Sec "2  held cards"
$held = @($t.held | Where-Object { $_ })
$prot = @('stop_loss','trailing_stop','profit_protect','trend_break','drawdown_guard')
if ($held.Count -eq 0) { Skip "nothing held right now" }
else {
    $bad = @($held | Where-Object { $_.tier -ne 'routine' -or ($prot -contains [string]$_.apply.rule_type) -or $_.apply.kind -eq 'sell_position' })
    if ($bad.Count -eq 0) { Ok ("{0} held, all routine" -f $held.Count) } else { Bad ("urgent card held: " + ($bad | ForEach-Object { $_.id }) -join ', ') }
    $noWhy = @($held | Where-Object { -not $_.ticket_hold.why -or -not $_.ticket_hold.until })
    if ($noWhy.Count -eq 0) { Ok "every held card says why and until when" } else { Bad "a held card has no reason or date" }
    foreach ($c in $held) { Note ("{0}: {1} -- {2}" -f $c.id, $c.ticket_hold.reason, $c.title) }
}

Sec "3  closed means closed"
$shown = @($j.recommendations) + @($j.more_recommendations) | Where-Object { $_ }
$routine = @($shown | Where-Object { $_.tier -eq 'routine' })
if ($t.window.open) { Skip ("the ticket is open now ({0} routine shown)" -f $routine.Count) }
elseif ($routine.Count -eq 0) { Ok ("ticket closed: {0} card(s) shown, none routine" -f $shown.Count) }
else { Bad ("ticket closed but routine shown: " + (($routine | ForEach-Object { $_.id }) -join ', ')) }

Sec "4  settings"
$p = Api GET "/api/v1/plan" 120
$d = $p.thresholds_defaults
$want = @{ ticket_weekday = 6; ticket_hour = 20; ticket_open_hours = 28; cooldown_trading_days = 10; min_card_trade_ils = 300; min_card_trade_pct = 1.5 }
$miss = @(); foreach ($k in $want.Keys) { if ([double]$d.$k -ne [double]$want[$k]) { $miss += ("{0}={1}" -f $k, $d.$k) } }
if ($miss.Count -eq 0) { Ok "defaults: Sunday 20:00, 28h, 10 trading days, 300 ILS / 1.5%" } else { Bad ("defaults differ: " + ($miss -join ', ')) }
if ($p.thresholds_spec.ticket_weekday) { Ok "the settings sheet lists the ticket settings" } else { Bad "ticket settings missing from thresholds_spec" }

Sec "5  NOT CHANGED"
if (@($j.degraded).Count -eq 0) { Ok "degraded: none" } else { Bad ("degraded: " + (@($j.degraded) -join ', ')) }
$sc = Api GET "/api/v1/decisions/scorecard?days=90" 120
if ($sc -and $sc.families) { Ok ("scorecard: {0} decisions" -f [int]$sc.total.count) } else { Bad "the scorecard did not answer" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
