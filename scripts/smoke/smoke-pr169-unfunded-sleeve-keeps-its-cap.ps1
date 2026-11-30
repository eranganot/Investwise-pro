# SMOKE - PR 169: the rules check no longer deletes the cap a sleeve armed on a
# ticker it targets but the book does not hold yet.
#
#   .\scripts\smoke\smoke-pr169-unfunded-sleeve-keeps-its-cap.ps1 -Sha <short sha>
#
#   1  every ticker a sleeve targets now has ONE sleeve-owned max_weight cap,
#      at or above that sleeve's size, and the Rules list shows it
#   2  NOT CHANGED: hand-set caps are still listed as hand-set; Today builds
#      with no degraded agent
#
# Live on 2026-11-30 (3003725): applying Trend-Filtered Leveraged Nasdaq at 35%
# armed "QQQ 35.0"; ~15 minutes later, after funding, /rules had no QQQ cap and
# re-applying answered previous_level None. The purge runs every 30 minutes, so
# a cap that is still listed after the deploy + 30 minutes is the claim kept.
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 169"
Assert-Build -Sha $Sha -Schema '0030_card_sightings' -Why "(no migration in this change)"

$sl = Api GET "/api/v1/plan/sleeves"
$rules = Api GET "/api/v1/rules"
if ($null -eq $sl -or $null -eq $rules) { Bad "/plan/sleeves or /rules did not read"; Stop-Smoke }

Sec "1  every sleeve ticker keeps its sleeve-owned cap"
$caps = @(@($rules.rules) | Where-Object { $_.rule_type -eq 'max_weight' -and $_.active -ne $false })
foreach ($s in @($sl.sleeves)) {
    foreach ($t in @($s.tickers)) {
        $tk = "$t".ToUpper()
        $c = @($caps | Where-Object { "$($_.ticker)".ToUpper() -eq $tk })
        if ($c.Count -eq 0) { Bad ("{0} ({1}): no max_weight cap listed" -f $tk, $s.strategy_id); continue }
        if ($c.Count -gt 1) { Bad ("{0}: {1} caps on one ticker" -f $tk, $c.Count); continue }
        if ("$($c[0].strategy_id)" -ne 'sleeve') { Note ("{0}: cap {1:N1}% is hand-set (adopted on the next apply)" -f $tk, [double]$c[0].level); Ok "$tk has a cap"; continue }
        if ([double]$c[0].level -ge [double]$s.sleeve_pct - 0.05) { Ok ("{0}: sleeve cap {1:N1}% (sleeve {2:N1}%)" -f $tk, [double]$c[0].level, [double]$s.sleeve_pct) }
        else { Bad ("{0}: cap {1:N1}% below the sleeve's {2:N1}%" -f $tk, [double]$c[0].level, [double]$s.sleeve_pct) }
    }
}

Sec "2  NOT CHANGED"
$hand = @($caps | Where-Object { "$($_.strategy_id)" -ne 'sleeve' })
Note ("hand-set caps listed: {0}" -f (($hand | ForEach-Object { "$($_.ticker) $($_.level)%" }) -join ', '))
$r = Api GET "/api/v1/recommendations"
if ($null -eq $r) { Bad "Today did not build" }
elseif (@($r.degraded).Count -eq 0) { Ok "Today builds; no degraded agent" }
else { Bad ("degraded: {0}" -f (@($r.degraded) -join ', ')) }

Stop-Smoke
