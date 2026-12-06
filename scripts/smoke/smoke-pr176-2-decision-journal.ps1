# SMOKE - PR 176.2: the decision journal and "Did it work?" (D157).
#
#   .\scripts\smoke\smoke-pr176-2-decision-journal.ps1 -Sha <short sha>
#
#   1  /decisions/scorecard answers with families, totals and the basis line
#   2  the backfill ran on the first read (decisions exist, none before 2026-10-23)
#   3  scored decisions carry +5/+20 results in shekels, and the family totals
#      equal the sum of their decisions -- SKIP before the first 22:40 UTC run
#   4  NOT CHANGED: Today builds with nothing degraded; the SPY line is in shekels
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 176.2"
Assert-Build -Sha $Sha -Schema '0031_decisions_and_gain' -Why "(no migration in this change; 0031 shipped in 176.0)"

Sec "1  the scorecard answers"
$sc = Api GET "/api/v1/decisions/scorecard?days=90" 120
if ($null -eq $sc) { Bad "the scorecard did not answer"; Stop-Smoke }
if ($null -ne $sc.families -and $sc.basis) { Ok ("{0} families, {1} decisions, traded {2:N0}" -f @($sc.families).Count, [int]$sc.total.count, [double]$sc.total.turnover_ils) } else { Bad "no families or no basis line" }

Sec "2  the backfill"
$l = Api GET "/api/v1/decisions?limit=500" 120
$all = @($l.decisions)
# PowerShell turns an ISO timestamp in JSON into a [datetime]; compare as yyyy-MM-dd.
function Day($v) { if ($v -is [datetime]) { return $v.ToUniversalTime().ToString('yyyy-MM-dd') } return ([string]$v).Substring(0, 10) }
if ($all.Count -eq 0) { Bad "no decisions -- the first scorecard read should have rebuilt them from the ledger" }
else {
    $oldest = ($all | ForEach-Object { Day $_.decided_at } | Sort-Object | Select-Object -First 1)
    Note ("{0} decisions, oldest {1}" -f $all.Count, $oldest)
    if ($oldest -ge '2026-10-23') { Ok "nothing before 2026-10-23 (the ledger before it cannot rebuild the book)" } else { Bad "a decision before 2026-10-23" }
}

Sec "3  the scores"
$scored = @($all | Where-Object { $_.scores.h5 })
if ($scored.Count -eq 0) { Skip "nothing scored yet" }
else {
    Ok ("{0} decision(s) scored at +5 days; e.g. {1} {2}: {3:N2}" -f $scored.Count, $scored[0].kind, (Day $scored[0].decided_at), [double]$scored[0].scores.h5.after_tax_ils)
    $fam = @{}; foreach ($d in $all) { if ($d.scores.h5 -and (Day $d.decided_at) -ge (Day $sc.since)) { $fam[$d.family] = [double]$fam[$d.family] + [double]$d.scores.h5.after_tax_ils } }
    $bad = @(); foreach ($f in $sc.families) { $want = [double]$fam[$f.family]; if ([math]::Abs($want - [double]$f.h5.after_tax_ils) -gt 1.0) { $bad += ("{0}: {1:N2} vs {2:N2}" -f $f.family, [double]$f.h5.after_tax_ils, $want) } }
    if ($all.Count -ge 500) { Skip "500+ decisions -- the family sum check needs the whole list" }
    elseif ($bad.Count -eq 0) { Ok "family totals at +5 days equal the sum of their decisions" } else { Bad ("family totals differ: " + ($bad -join '; ')) }
}

Sec "4  NOT CHANGED"
$j = Api GET "/api/v1/recommendations" 300
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today built, degraded: none" } else { Bad "Today degraded or did not build" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
