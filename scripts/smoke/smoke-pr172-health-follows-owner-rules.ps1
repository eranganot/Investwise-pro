# SMOKE - PR 172: "On plan" judges concentration by the plan's own weights (D150)
# and counts only the holdings the exit policy gives a stop (D132, D141).
#
#   .\scripts\smoke\smoke-pr172-health-follows-owner-rules.ps1 -Sha <short sha>
#
#   1  concentration: the worst name is judged against max(plan-wide cap, its
#      planned weight) -- a name inside its planned weight scores 100
#   2  rules: the detail counts holdings that take a stop; every sleeve or 2x/3x
#      holding the book holds (not cash-like) is in that count
#   3  NOT CHANGED: sleeves, mix and cash parts still read; on_plan is the
#      weighted sum of the parts
#
# Live 2026-12-01 (2c59af0): On plan 69 -- concentration 0 "BIL 57.0% vs your
# 35% limit" (plan: BIL 59%), rules 20 "1 of 5 holdings have a stop".
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 172"
Assert-Build -Sha $Sha -Schema '0030_card_sightings' -Why "(no migration in this change)"

$h = Api GET "/api/v1/health-check" 180
if ($null -eq $h) { Bad "/health-check did not read"; Stop-Smoke }
$p = $h.plan_parts

Sec "1  concentration by the plan's weights"
Note ("concentration {0}: {1}" -f $p.concentration.score, $p.concentration.detail)
if ("$($p.concentration.detail)" -match 'vs (its planned weight|your limit) ') { Ok "the detail names which limit it used" }
else { Bad "the detail is the old wording (bare cap only)" }
if ("$($p.concentration.detail)" -match 'its planned weight' -and [int]$p.concentration.score -lt 100) { Note "a name is over its planned weight" }

Sec "2  rules count only the holdings that take a stop"
Note ("rules {0}: {1}" -f $p.rules.score, $p.rules.detail)
if ("$($p.rules.detail)" -match 'that take a stop have one') { Ok "the count is of holdings due a stop" } else { Bad "the detail still counts every holding" }

Sec "3  NOT CHANGED"
$w = $h.plan_weights
$sum = 0.0
foreach ($k in @('sleeves','mix','rules','concentration','cash')) { $sum += [double]$w.$k * [double]$p.$k.score }
if ([math]::Abs($sum - [double]$h.on_plan) -le 1.0) { Ok ("on_plan {0} = weighted parts {1:N1}" -f $h.on_plan, $sum) } else { Bad ("on_plan {0} but the parts weigh {1:N1}" -f $h.on_plan, $sum) }
foreach ($k in @('sleeves','mix','cash')) { if ($null -ne $p.$k.score) { Ok ("{0} {1}: {2}" -f $k, $p.$k.score, $p.$k.detail) } else { Bad "$k part missing" } }

Stop-Smoke
