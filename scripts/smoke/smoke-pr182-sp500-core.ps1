# SMOKE - PR 182: the S&P 500 as a core -- the benchmark itself, held (D166).
#
#   .\scripts\smoke\smoke-pr182-sp500-core.ps1 -Sha <short sha>
#
#   1  the choice: /plan/core/options offers 15 families; grow_sp500 is eligible, 100% Equities, one holding
#   2  the book: says which core it is on. On High-Yield Income (before the switch) nothing else is checked;
#      on the index, the plan asks for SPY at the core's size and no card trims or sells SPY
#   3  NOT CHANGED: the sleeves and their sizes; no money in or out; Today not degraded; SPY in shekels
#
# READ-ONLY (GETs only). The switch is POST /plan/core, made once, by the owner's word. ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 182"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

Sec "1  the choice"
$o = Api GET "/api/v1/plan/core/options" 120
$opts = @($o.options)
if ($opts.Count -eq 15) { Ok "15 families offered" } else { Bad ("{0} families offered, expected 15" -f $opts.Count) }
$sp = @($opts | Where-Object { $_.strategy_id -eq 'grow_sp500' })
if ($sp.Count -ne 1) { Bad "grow_sp500 is not offered" }
else {
    $x = $sp[0]
    if ($x.eligible -and $x.name -eq 'S&P 500 Index') { Ok "S&P 500 Index is eligible as a core" } else { Bad ("not eligible: {0}" -f $x.ineligible_reason) }
    if ([double]$x.target_allocation.Equities -eq 1 -and [int]$x.holdings_count -eq 1) { Ok "100% Equities, one holding" } else { Bad "its mix or holdings count is not the index alone" }
    Note ("worst fall: {0}% ({1})" -f $(if ($null -ne $x.measured_max_drawdown_pct) { $x.measured_max_drawdown_pct } else { $x.est_max_drawdown_pct }), $x.drawdown_source)
}

Sec "2  the book"
$s = Api GET "/api/v1/plan/sleeves" 180
$j = Api GET "/api/v1/recommendations" 300
$core = $s.core.strategy_id
Note ("core: {0} ({1}% of the book)" -f $core, $s.core_pct)
if ($core -eq 'grow_sp500') {
    $h = @($s.core_holdings | Where-Object { $_.ticker -eq 'SPY' })
    if ($h.Count -eq 1 -and [math]::Abs([double]$h[0].target_pct * 100 - [double]$s.core_target_pct * 100) -le 0.6) { Ok ("the plan asks for SPY at {0:P1} of the book" -f [double]$h[0].target_pct) } else { Bad "SPY is not the core's one holding at the core's size" }
    $all = @(@($j.recommendations) + @($j.more_recommendations) + @($j.ticket.held) | Where-Object { $_ })
    $fight = @($all | Where-Object { ($_.apply.kind -eq 'trim' -or $_.apply.kind -eq 'sell_position') -and $_.apply.ticker -eq 'SPY' })
    if ($fight.Count -eq 0) { Ok "no card trims or sells SPY" } else { Bad ("a card sells SPY: {0}" -f $fight[0].title) }
    $re = @($all | Where-Object { $_.apply.kind -eq 'core_to_basket' })
    if ($re.Count -gt 0) { Note ("waiting for your Accept: {0}" -f $re[0].title) } else { Note ("held: SPY {0:P1} of the book" -f [double]$h[0].held_pct) }
}
elseif ($core) { Skip ("still on {0}: the switch has not been made" -f $core) }
else { Bad "no core is set" }

Sec "3  NOT CHANGED"
$ids = @($s.sleeves | ForEach-Object { "{0}:{1}" -f $_.strategy_id, $_.sleeve_pct }) -join ', '
if (@($s.sleeves).Count -ge 1) { Ok ("sleeves: {0}" -f $ids) } else { Bad "no sleeves on the plan" }
$n = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($n -and [math]::Abs([double]$n.flow_total_ils) -le 0.01) { Ok "no money in or out in the last month" } else { Bad ("flows {0}" -f $n.flow_total_ils) }
if ($n -and $n.benchmark -and $n.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
Stop-Smoke
