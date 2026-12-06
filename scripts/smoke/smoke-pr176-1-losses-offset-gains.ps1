# SMOKE - PR 176.1: a loss offsets gains in the same tax year (BACKLOG T1, D156).
#
#   .\scripts\smoke\smoke-pr176-1-losses-offset-gains.ps1 -Sha <short sha>
#
#   1  the ledger now reports each leg's gain_ils (null on legs written before
#      this PR; a Sell written after it carries a number)
#   2  any tax_offset leg is a CASH Adjust with value 0 (never a deposit), and its
#      settlement never refunds more than the year's sells were charged
#   3  NOT CHANGED: Today builds with nothing degraded; the SPY line is in shekels
#
# Right after the deploy there may be no Sell yet: section 1's second check and
# section 2 SKIP until the first sale.
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 176.1"
Assert-Build -Sha $Sha -Schema '0031_decisions_and_gain' -Why "(no migration in this change; 0031 shipped in 176.0)"

$l = Api GET "/api/v1/portfolio/ledger?limit=2000" 120
if ($null -eq $l) { Bad "the ledger did not read"; Stop-Smoke }
$e = @($l.entries)

Sec "1  every leg reports its gain"
$keys = @($e[0].PSObject.Properties.Name)
if ($keys -contains 'gain_ils') { Ok "ledger legs carry gain_ils" } else { Bad "the ledger has no gain_ils field" }
$withGain = @($e | Where-Object { $_.side -eq 'Sell' -and $null -ne $_.gain_ils })
if ($withGain.Count -gt 0) { Ok ("{0} Sell leg(s) carry a signed gain; newest {1} {2:N2}" -f $withGain.Count, $withGain[0].ticker, [double]$withGain[0].gain_ils) }
else { Skip "no Sell since the deploy yet" }

Sec "2  the year's tax account"
$year = (Get-Date).ToUniversalTime().Year.ToString()
$off = @($e | Where-Object { $_.source -eq 'tax_offset' })
if ($off.Count -eq 0) { Skip "no tax_offset leg yet (no sale has settled the year since the deploy)" }
else {
    $bad = @($off | Where-Object { $_.ticker -ne 'CASH' -or $_.side -ne 'Adjust' -or [double]$_.value_ils -ne 0 })
    if ($bad.Count -eq 0) { Ok ("{0} settlement(s), all CASH Adjust with value 0" -f $off.Count) } else { Bad "a settlement is not a zero-value CASH Adjust" }
    $charged = 0.0; foreach ($x in $e) { if ($x.side -eq 'Sell' -and ([string]$x.at).StartsWith($year)) { $charged += [double]$x.tax_ils } }
    $settled = 0.0; foreach ($x in $off) { if (([string]$x.at).StartsWith($year)) { $settled += [double]$x.tax_ils } }
    Note ("{0}: charged on sells {1:N2}, settled {2:N2}, net {3:N2}" -f $year, $charged, $settled, ($charged + $settled))
    if ($charged + $settled -ge -0.01) { Ok "never refunded more than was charged" } else { Bad "refunded more than the year was charged" }
}

Sec "3  NOT CHANGED"
$j = Api GET "/api/v1/recommendations" 300
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today built, degraded: none" } else { Bad "Today degraded or did not build" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
