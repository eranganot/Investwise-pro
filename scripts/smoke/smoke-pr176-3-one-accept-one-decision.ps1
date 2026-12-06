# SMOKE - PR 176.3: the ledger rebuild makes one decision per accept, not per card id.
#
#   .\scripts\smoke\smoke-pr176-3-one-accept-one-decision.ps1 -Sha <short sha>
#
# Live 2026-12-06 on 878ed52: rec_f6f017 (the core realign, accepted 10-23 and
# again 10-31) was ONE decision of 99 legs and 120,617 ILS; realign read 6
# decisions for 290,914 ILS traded. A card id is reused across days.
#
#   1  rec_f6f017 is now more than one decision, none of them 99 legs
#   2  nothing was lost: the 90-day turnover is at least the 665,598 ILS read
#      before the rebuild (the same ledger legs, regrouped, plus any new accept)
#   3  NOT CHANGED: nothing before 2026-10-23; Today not degraded
#
# READ-ONLY (GETs only; the first scorecard read performs the one-time rebuild,
# as designed in PR 176.2). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 176.3"
Assert-Build -Sha $Sha -Schema '0031_decisions_and_gain' -Why "(no migration in this change)"
function Day($v) { if ($v -is [datetime]) { return $v.ToUniversalTime().ToString('yyyy-MM-dd') } return ([string]$v).Substring(0, 10) }

$sc = Api GET "/api/v1/decisions/scorecard?days=90" 120
$l = Api GET "/api/v1/decisions?limit=500" 120
if ($null -eq $sc -or $null -eq $l) { Bad "the journal did not answer"; Stop-Smoke }
$all = @($l.decisions)

Sec "1  one accept, one decision"
$f6 = @($all | Where-Object { $_.card_id -eq 'rec_f6f017' })
$big = @($f6 | Where-Object { @($_.legs).Count -ge 99 })
Note ("rec_f6f017: {0} decision(s), legs {1}" -f $f6.Count, (($f6 | ForEach-Object { @($_.legs).Count }) -join '/'))
if ($f6.Count -gt 1 -and $big.Count -eq 0) { Ok "rec_f6f017 is one decision per accept" } else { Bad "rec_f6f017 is still merged" }

Sec "2  nothing lost"
$t = [double]$sc.total.turnover_ils
if ($t -ge 665598 - 1) { Ok ("90-day turnover {0:N0} (was 665,598 before the rebuild)" -f $t) } else { Bad ("turnover {0:N0} is below the 665,598 read before" -f $t) }
Note (($sc.families | ForEach-Object { "{0} {1}" -f $_.family, $_.count }) -join ', ')

Sec "3  NOT CHANGED"
$oldest = ($all | ForEach-Object { Day $_.decided_at } | Sort-Object | Select-Object -First 1)
if ($oldest -ge '2026-10-23') { Ok "oldest decision $oldest" } else { Bad "a decision before 2026-10-23: $oldest" }
$j = Api GET "/api/v1/recommendations" 300
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today built, degraded: none" } else { Bad "Today degraded or did not build" }
Stop-Smoke
