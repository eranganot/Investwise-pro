# SMOKE - PR 173: the book optimiser ranks by goal chance again (D152, supersedes
# D130's ranking). The amount at the 65% bar only breaks a tie; no change may cost
# 1 point of goal chance or more; each option's arrow comes from its own solve; a
# result measured on rules no longer armed is not shown; the nightly pass uses the
# owner's thresholds.
#
#   .\scripts\smoke\smoke-pr173-optimizer-ranks-by-goal-chance.ps1 -Sha <short sha>
#
#   1  the stored result was made by this code (it carries rules_fp and the
#      review's min_step_pts / goal_drop_guard_pts) -- SKIP until a run on it
#   2  no step and no option costs goal chance past the guard; every step adds
#      at least min_step_pts; every option carries its own baseline
#   3  the review card on Today (if shown) states the goal chance in each option
#   4  NOT CHANGED: the sleeves are the owner's (Gold 35 / QM5 24 / Semis 10)
#
# Live 2026-12-02 (b64673e, run 05:11): step 1 removed Semis, goal 2.9% -> 0.0%,
# for +1,014 at the bar; the card offered it.
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 173"
Assert-Build -Sha $Sha -Schema '0030_card_sightings' -Why "(no migration in this change)"

$r = Api GET "/api/v1/plan/optimizer" 120
if ($null -eq $r -or -not $r.ok) { Bad "/plan/optimizer did not read"; Stop-Smoke }
Note ("stored run {0}" -f $r.as_of)

Sec "1  made by this code"
$fresh = ($null -ne $r.rules_fp) -and ($null -ne $r.review.goal_drop_guard_pts)
if ($fresh) { Ok ("rules_fp {0}; min step {1} pts; guard {2} pts" -f $r.rules_fp, $r.review.min_step_pts, $r.review.goal_drop_guard_pts) }
else { Skip "the stored result predates PR 173 -- run scripts\run-optimizer.ps1 (or wait for 05:10) and re-run" ; Stop-Smoke }

Sec "2  goal chance first"
$min = [double]$r.min_step_pts
$guard = [double]$r.review.goal_drop_guard_pts
$badStep = @($r.steps | Where-Object { [double]$_.goal_pts -lt $min })
$flat = @($r.steps | Where-Object { [double]$_.goal_pts -lt $min -and [double]$_.goal_pts -gt -$guard })
if (@($r.steps).Count -eq 0) { Ok "no step (nothing raises the goal chance enough)" }
elseif ($badStep.Count -eq $flat.Count) { Ok ("{0} step(s); none costs {1} points of goal chance" -f @($r.steps).Count, $guard) }
else { Bad ("a step costs goal chance: {0}" -f (($badStep | ForEach-Object { "$($_.kind) $($_.sleeve) $($_.goal_pts)" }) -join '; ')) }
foreach ($s in $r.steps) { Note ("step {0} {1}: goal {2:+0.0;-0.0} pts, {3} at the bar" -f $s.kind, $s.sleeve, [double]$s.goal_pts, $s.gain) }
$opts = @($r.review.options)
$costly = @($opts | Where-Object { $null -ne $_.goal_pts -and [double]$_.goal_pts -le -$guard })
if ($costly.Count -eq 0) { Ok ("{0} option(s); none costs {1} points or more" -f $opts.Count, $guard) } else { Bad ("{0} option(s) cost goal chance" -f $costly.Count) }
$noBase = @($opts | Where-Object { $null -eq $_.before })
if ($noBase.Count -eq 0) { Ok "every option carries its own baseline" } else { Bad ("{0} option(s) without a baseline" -f $noBase.Count) }
foreach ($o in $opts) { Note ("{0} {1}: goal {2}% -> {3}%, {4} -> {5}" -f $o.move, $o.sleeve, $o.before.p_goal_pct, $o.p_goal_pct, $o.before.amount_at_confidence, $o.amount_at_confidence) }

Sec "3  the card"
$j = Api GET "/api/v1/recommendations" 300
$all = @($j.recommendations) + @($j.more_recommendations) + @($j.headsups | ForEach-Object { $_.card })
$card = $all | Where-Object { $_ -and $_.meta.optimizer -and $_.meta.review } | Select-Object -First 1
if ($null -eq $card) { Skip "no review card on Today (hidden, muted, or nothing to say)" }
else {
    Note $card.title
    $ranked = @($card.apply.ranked | Where-Object { $_ })   # @($null).Count is 1
    if ($ranked.Count -eq 0) { Ok "the no-option card (nothing raises the goal chance enough)" }
    elseif (@($ranked | Where-Object { "$($_.detail)" -notmatch '^goal chance ' }).Count -eq 0) { Ok "each option states its goal chance" }
    else { Bad "an option does not state its goal chance" }
    if ("$($card.why)" -match 'raises your goal chance by') { Ok "the card says what an option must do" } else { Bad "the card still describes the amount-only rule" }
}

Sec "4  NOT CHANGED"
$sl = Api GET "/api/v1/plan/sleeves" 120
$sizes = @{}; foreach ($s in $sl.sleeves) { $sizes[$s.strategy_id] = [double]$s.sleeve_pct }
Note (($sizes.GetEnumerator() | Sort-Object Name | ForEach-Object { "$($_.Name) $($_.Value)" }) -join ', ')
if ($sizes['div_2x_gold_trend'] -eq 35 -and $sizes['r2_quality_momentum_5'] -eq 24 -and $sizes['btm_trend_soxl'] -eq 10) { Ok "sleeves are the owner's" } else { Bad "the sleeves changed" }
Stop-Smoke
