# SMOKE - PR 175: the SPY line on the account chart is SPY in shekels (D154).
#
#   .\scripts\smoke\smoke-pr175-benchmark-in-shekels.ps1 -Sha <short sha>
#
#   1  /portfolio/nav-history?range=1Q carries a benchmark with basis ILS, on the
#      same dates as the account line (one point per date, same breaks)
#   2  the benchmark is no longer SPY's dollar return: over 2026-09-04 -> 12-04 the
#      dollar line read -5.47% and SPY in shekels +2.6%; the gap is reported
#   3  NOT CHANGED: the account line itself (with no flows, its total equals the
#      NAV change first -> last within 0.1 pt)
#
# Live 2026-12-06 before the fix: account -13.15%, SPY line -5.47% (USD closes).
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 175"
Assert-Build -Sha $Sha -Schema '0030_card_sightings' -Why "(no migration in this change)"

$h = Api GET "/api/v1/portfolio/nav-history?range=1Q" 120
if ($null -eq $h -or -not $h.ok) { Bad "nav-history 1Q did not read"; Stop-Smoke }
$bm = $h.benchmark

Sec "1  the benchmark is in shekels, on the account line's dates"
if ($null -eq $bm) { Bad "no benchmark line (FX history missing would withhold it -- check the logs)" }
else {
    if ($bm.basis -eq 'ILS') { Ok ("benchmark {0}, basis ILS" -f $bm.ticker) } else { Bad ("benchmark basis is '{0}', not ILS" -f $bm.basis) }
    $n = @($h.dates).Count; $m = @($bm.pct).Count
    if ($n -eq $m) { Ok ("{0} points on {1} dates" -f $m, $n) } else { Bad ("benchmark has {0} points for {1} dates" -f $m, $n) }
}

Sec "2  the gap is the shekel gap"
if ($bm) {
    $gap = [double]$h.total_pct - [double]$bm.total_pct
    Note ("account {0:N2}%  SPY in ILS {1:N2}%  gap {2:N2} pts ({3} to {4})" -f [double]$h.total_pct, [double]$bm.total_pct, $gap, $h.dates[0], $h.dates[-1])
    if ([math]::Abs([double]$bm.total_pct - (-5.47)) -gt 0.5 -or $h.dates[0] -ne '2026-09-04') { Ok "the SPY line no longer reads the dollar figure" }
    else { Bad "the SPY line still reads -5.47% over the 2026-12-06 window (dollar closes)" }
}

Sec "3  NOT CHANGED: the account line"
$nav = @($h.nav_ils); $first = [double]$nav[0]; $last = [double]$nav[-1]
if ([double]$h.flow_total_ils -eq 0 -and $first -gt 0) {
    $simple = ($last / $first - 1) * 100
    if ([math]::Abs($simple - [double]$h.total_pct) -lt 0.1) { Ok ("account total {0:N2}% = NAV change {1:N2}%" -f [double]$h.total_pct, $simple) }
    else { Bad ("account total {0:N2}% vs NAV change {1:N2}%" -f [double]$h.total_pct, $simple) }
} else { Skip "flows in the window -- the total is time-weighted, not the plain change" }
Stop-Smoke
