# SMOKE - PR 170: a sleeve added after the goal solve marks the goal chance stale.
#
#   .\scripts\smoke\smoke-pr170-new-sleeve-goal-chance-stale.ps1 -Sha <short sha>
#
#   1  invariant: if the stored solve lacks any live sleeve (in neither its
#      sleeves nor its excluded list), /plan goal_chance must NOT say current;
#      if it covers them all, the stale reason is not SLEEVES_CHANGED
#   2  NOT CHANGED: the goal chance still reads (quoted, not withheld); Today
#      builds with no degraded agent
#
# Live 2026-11-30: the 04:10 UTC solve covered [2x Gold]; after Lev. Nasdaq was
# added the Plan tab read 0.1% with current=true for 18.6 hours.
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 170"
Assert-Build -Sha $Sha -Schema '0030_card_sightings' -Why "(no migration in this change)"

$plan = Api GET "/api/v1/plan"
$fr = Api GET "/api/v1/plan/frontier"
$sl = Api GET "/api/v1/plan/sleeves"
if ($null -eq $plan -or $null -eq $fr -or $null -eq $sl) { Bad "plan, frontier or sleeves did not read"; Stop-Smoke }

Sec "1  the solve covers every live sleeve, or the chance says it does not"
$known = @()
$known += @(@($fr.sleeves) | ForEach-Object { "$($_.id)" })
$known += @(@($fr.excluded) | ForEach-Object { "$($_.id)" })
$live = @(@($sl.sleeves) | Where-Object { [double]$_.sleeve_pct -gt 0.01 } | ForEach-Object { "$($_.strategy_id)" })
$missing = @($live | Where-Object { $known -notcontains $_ })
$gc = $plan.goal_chance
Note ("solve {0} covers: {1}; live: {2}" -f $fr.computed_at, ($known -join ', '), ($live -join ', '))
if ($null -eq $gc) { Bad "goal_chance is missing from /plan" }
elseif ($missing.Count) {
    if ($gc.current -eq $false -and "$($gc.stale_reason)" -eq 'SLEEVES_CHANGED') { Ok ("solve lacks {0}: chance labelled stale ({1})" -f ($missing -join ', '), $gc.stale_text) }
    else { Bad ("solve lacks {0} but the chance says current={1} reason={2}" -f ($missing -join ', '), $gc.current, $gc.stale_reason) }
}
else {
    if ("$($gc.stale_reason)" -ne 'SLEEVES_CHANGED') { Ok ("solve covers every live sleeve; current={0} reason={1}" -f $gc.current, $gc.stale_reason) }
    else { Bad "every live sleeve is covered yet the reason is SLEEVES_CHANGED" }
}

Sec "2  NOT CHANGED"
if ($null -ne $gc -and $null -ne $gc.p_goal_pct) { Ok ("goal chance quoted: {0}% (age {1} h)" -f $gc.p_goal_pct, $gc.age_hours) } else { Bad "goal chance not quoted" }
$r = Api GET "/api/v1/recommendations"
if ($null -eq $r) { Bad "Today did not build" }
elseif (@($r.degraded).Count -eq 0) { Ok "Today builds; no degraded agent" }
else { Bad ("degraded: {0}" -f (@($r.degraded) -join ', ')) }

Stop-Smoke
