# SMOKE - PR 185: the admission gate -- a strategy takes NEW money only if it beats SPY after tax (D169).
#
#   .\scripts\smoke\smoke-pr185-admission-gate.ps1 -Sha <short sha>
#
#   1  every catalogue strategy carries a verdict against SPY; "passes" agrees with its own two numbers
#      (above SPY over the whole window AND since the split); a warning only ever on one that passes
#   2  the gate is on, and it is a setting
#   3  the book review offers no option that ADDS a strategy the gate refuses. Run after one
#      POST /plan/optimizer/refresh: a review solved before this build may still hold one
#   4  NOT CHANGED: the sleeves already on the plan and their sizes (the gate judges new ones only);
#      the core; Today not degraded
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 185"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

Sec "1  the verdicts"
$b = Api GET "/api/v1/strategies/backtests" 180
$rows = @($b.strategies)
$none = @($rows | Where-Object { $null -eq $_.vs_spy })
if ($rows.Count -gt 0 -and $none.Count -eq 0) { Ok ("{0} strategies, each with a verdict" -f $rows.Count) } else { Bad ("{0} of {1} carry no verdict" -f $none.Count, $rows.Count) }
$wrong = @(); $warnOnFail = @(); $blocked = @()
foreach ($r in $rows) {
    $v = $r.vs_spy
    if ($null -eq $v.passes) { $blocked += $r.id; Note ("{0}: not measured" -f $r.id); continue }
    $want = ([double]$v.full.excess_pts -gt 0 -and [double]$v.since_split.excess_pts -gt 0)
    if ([bool]$v.passes -ne $want) { $wrong += $r.id }
    if (-not $v.passes) { $blocked += $r.id; if ($v.warning) { $warnOnFail += $r.id } }
    Note ("{0}: {1}  whole {2:+0.0;-0.0} pts, since {3} {4:+0.0;-0.0} pts{5}" -f $r.id, $(if ($v.passes) { 'PASS' } else { 'FAIL' }), [double]$v.full.excess_pts, ([string]$v.split_date).Substring(0,4), [double]$v.since_split.excess_pts, $(if ($v.warning) { '  [' + $v.warning + ']' } else { '' }))
}
if ($wrong.Count -eq 0) { Ok "every verdict agrees with its own two numbers" } else { Bad ("disagree: " + ($wrong -join ', ')) }
if ($warnOnFail.Count -eq 0) { Ok "a warning only on a strategy that passes" } else { Bad ("a failing strategy carries a warning: " + ($warnOnFail -join ', ')) }

Sec "2  the setting"
$p = Api GET "/api/v1/plan" 180
if ($b.admission_gate_on -eq $true) { Ok "the gate is on" } else { Bad "the gate is not on" }
if ([double]$p.thresholds_defaults.admission_gate_on -eq 1 -and $null -ne $p.thresholds_spec.admission_gate_on) { Ok "admission_gate_on is on the Card-thresholds sheet (default 1)" } else { Bad "the setting is missing" }

Sec "3  the book review"
$j = Api GET "/api/v1/recommendations" 300
$all = @(@($j.recommendations) + @($j.more_recommendations) + @($j.ticket.held) | Where-Object { $_ })
$card = @($all | Where-Object { $_.apply.kind -eq 'book_review' })
if ($card.Count -eq 0) { Skip "no book-review card on Today right now" }
else {
    $bad = @()
    foreach ($o in $card[0].apply.options.PSObject.Properties) {
        $spec = $o.Value
        if ($spec.kind -ne 'sleeve_move') { continue }
        $heldIds = @($spec.held.PSObject.Properties | ForEach-Object { $_.Name })
        foreach ($k in $spec.book.PSObject.Properties) {
            if ([double]$k.Value -gt 0 -and $heldIds -notcontains $k.Name -and $blocked -contains $k.Name) { $bad += $k.Name }
        }
    }
    if ($bad.Count -eq 0) { Ok "no option adds a strategy the gate refuses" } else { Bad ("the review offers to add: " + (($bad | Select-Object -Unique) -join ', ')) }
}

Sec "4  NOT CHANGED"
$s = Api GET "/api/v1/plan/sleeves" 180
$ids = @($s.sleeves | ForEach-Object { "{0}:{1}" -f $_.strategy_id, $_.sleeve_pct }) -join ', '
if (@($s.sleeves).Count -ge 1) { Ok ("sleeves on the plan, untouched: {0}" -f $ids) } else { Note "no sleeves on the plan" }
foreach ($x in @($s.sleeves)) { if ($blocked -contains $x.strategy_id) { Note ("{0} is held and would not pass as a NEW sleeve: the owner decides" -f $x.strategy_id) } }
if ($s.core.strategy_id) { Ok ("core: {0}" -f $s.core.strategy_id) } else { Bad "no core is set" }
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
Stop-Smoke
