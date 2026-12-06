# SMOKE - PR 177b: the open weekly ticket is accepted in one action.
#
#   .\scripts\smoke\smoke-pr177b-one-ticket.ps1 -Sha <short sha>
#
#   1  POST /api/v1/trade-ticket/accept exists: a GET to it answers 405 (method not
#      allowed -- the route is there), not 404. Nothing is ever POSTed: an open
#      ticket would trade. The run itself is covered by test_pr177b_one_ticket.py.
#   2  Today still serves the ticket block; while it is open, the routine cards it
#      would run are listed with tier "routine"
#   3  NOT CHANGED: one card's own Accept route still exists (405 to a GET);
#      nothing degraded; the scorecard answers
#
# READ-ONLY. ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 177b"
Assert-Build -Sha $Sha -Schema '0031_decisions_and_gain' -Why "(no migration in this change)"

# A GET to a POST-only route: 405 = the route exists, 404 = it does not. Writes nothing.
function Status-Get($path) {
    try { Invoke-WebRequest -Uri "$BaseUrl$path" -TimeoutSec 30 -UseBasicParsing | Out-Null; return 200 }
    catch { try { return [int]$_.Exception.Response.StatusCode } catch { return 0 } }
}

Sec "1  the ticket route exists"
$s = Status-Get "/api/v1/trade-ticket/accept"
if ($s -eq 405) { Ok "GET /trade-ticket/accept -> 405 (the POST route is there)" } else { Bad "GET /trade-ticket/accept -> $s (want 405; 404 = no route)" }

Sec "2  the ticket block"
$j = Api GET "/api/v1/recommendations" 300
if ($null -eq $j -or $null -eq $j.ticket) { Bad "no ticket block" }
else {
    $w = $j.ticket.window
    $shown = @($j.recommendations) + @($j.more_recommendations) | Where-Object { $_ }
    $routine = @($shown | Where-Object { $_.tier -eq 'routine' })
    Ok ("window open: {0}; routine shown: {1}; held: {2}" -f $w.open, $routine.Count, @($j.ticket.held).Count)
    foreach ($c in $routine) { Note ("on the ticket: {0} -- {1}" -f $c.id, $c.title) }
}

Sec "3  NOT CHANGED"
$s2 = Status-Get "/api/v1/recommendations/none/accept"
if ($s2 -eq 405) { Ok "single-card Accept route still there (405 to a GET)" } else { Bad "single-card Accept route -> $s2 (want 405)" }
if ($j -and @($j.degraded).Count -eq 0) { Ok "degraded: none" } else { Bad "Today degraded" }
$sc = Api GET "/api/v1/decisions/scorecard?days=90" 120
if ($sc -and $sc.families) { Ok ("scorecard: {0} decisions" -f [int]$sc.total.count) } else { Bad "the scorecard did not answer" }
Stop-Smoke
