# SMOKE - PR 179.0: migration 0032 alone (plan_versions).
#
#   .\scripts\smoke\smoke-pr179-0-migration-0032.ps1 -Sha <short sha>
#
#   0  the pushed SHA is serving and the schema is 0032_plan_versions
#   1  NOT CHANGED: the plan reads (objective, sleeves) and Today builds with no degraded agent
#   2  NOT CHANGED: the ticket block still serves (PR 177/178) and the scorecard answers (PR 176)
#   3  NOT CHANGED: the SPY line is still in shekels (PR 175)
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 179.0"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(plan_versions, read by nothing yet)"

Sec "1  NOT CHANGED: the plan and Today"
$p = Api GET "/api/v1/plan" 120
if ($p -and $p.objective) { Ok ("plan reads: objective {0}" -f $p.objective) } else { Bad "the plan did not read" }
$s = Api GET "/api/v1/plan/sleeves" 120
if ($null -ne $s) { Ok "sleeves read" } else { Bad "the sleeves did not read" }
$j = Api GET "/api/v1/recommendations" 300
if ($null -eq $j) { Bad "Today did not build" }
elseif (@($j.degraded).Count -eq 0) { Ok "Today built, degraded: none" }
else { Bad ("degraded: " + (@($j.degraded) -join ', ')) }

Sec "2  NOT CHANGED: the ticket and the scorecard"
if ($j -and $j.ticket -and $j.ticket.window -and $null -ne $j.ticket.budget) { Ok ("ticket serves (open: {0}; budget over: {1})" -f $j.ticket.window.open, $j.ticket.budget.over) } else { Bad "no ticket block on Today" }
$sc = Api GET "/api/v1/decisions/scorecard?days=90" 120
if ($sc -and $sc.families) { Ok ("scorecard: {0} decisions" -f [int]$sc.total.count) } else { Bad "the scorecard did not answer" }

Sec "3  NOT CHANGED: the SPY line"
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
