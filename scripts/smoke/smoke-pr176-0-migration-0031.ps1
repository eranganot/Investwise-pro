# SMOKE - PR 176.0: migration 0031 alone (transactions.gain_ils + decisions).
#
#   .\scripts\smoke\smoke-pr176-0-migration-0031.ps1 -Sha <short sha>
#
#   0  the pushed SHA is serving and the schema is 0031_decisions_and_gain
#   1  NOT CHANGED: the ledger reads (newest legs, with tax) and its shape is the
#      same as before (no field is read from the new column yet, D17)
#   2  NOT CHANGED: Today builds with no degraded agent
#   3  NOT CHANGED: PR 175's SPY line is still in shekels
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 176.0"
Assert-Build -Sha $Sha -Schema '0031_decisions_and_gain' -Why "(transactions.gain_ils + decisions, read by nothing yet)"

Sec "1  NOT CHANGED: the ledger"
$l = Api GET "/api/v1/portfolio/ledger?limit=20" 120
if ($null -eq $l) { Bad "the ledger did not read" }
else {
    $n = @($l.entries).Count
    if ($n -gt 0) { Ok ("{0} newest legs read; first: {1} {2} {3}" -f $n, $l.entries[0].side, $l.entries[0].ticker, $l.entries[0].source) } else { Bad "the ledger is empty" }
    $keys = @($l.entries[0].PSObject.Properties.Name)
    if ($keys -contains 'gain_ils') { Bad "the ledger already returns gain_ils (D17: nothing reads it until 176.1)" } else { Ok "the ledger's shape is unchanged" }
}

Sec "2  NOT CHANGED: Today"
$j = Api GET "/api/v1/recommendations" 300
if ($null -eq $j) { Bad "Today did not build" }
elseif (@($j.degraded).Count -eq 0) { Ok ("Today built, {0} card(s), degraded: none" -f @($j.recommendations).Count) }
else { Bad ("degraded: " + (@($j.degraded) -join ', ')) }

Sec "3  NOT CHANGED: the SPY line"
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
