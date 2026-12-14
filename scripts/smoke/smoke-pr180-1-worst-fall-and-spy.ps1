# SMOKE - PR 180.1: every option shows its worst fall and its chance to end ahead of SPY (D162).
#
#   .\scripts\smoke\smoke-pr180-1-worst-fall-and-spy.ps1 -Sha <short sha>
#
#   1  the goal verdict's headline: the worst fall at the goal's bar, SPY's own beside it, and the
#      chance the book ends ahead of SPY (0..100) -- once the verdict was solved by this build
#   2  the book review's options (nightly optimizer): each row carries the same three numbers
#   3  NOT CHANGED: the goal chance is still the rules replay; nothing degraded; versions; SPY in shekels
#
# A verdict or review solved BEFORE this deploy has none of the new keys: that is a SKIP with its
# age, not a FAIL. READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 180.1"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

function Pct([object]$x) { return ($null -ne $x -and [double]$x -ge 0 -and [double]$x -le 100) }

Sec "1  the goal's headline"
$f = Api GET "/api/v1/plan/frontier" 180
if ($null -eq $f -or -not $f.ok) { Bad "/plan/frontier did not answer" }
else {
    $hl = $f.headline
    Note ("verdict age {0}h; goal chance {1}%, basis {2}" -f $f.age_hours, $hl.p_goal_pct, $hl.basis)
    if ($null -eq $hl.PSObject.Properties['worst_fall_at_bar_pct']) { Skip ("the verdict predates this build ({0}h old)" -f $f.age_hours) }
    else {
        if (Pct $hl.worst_fall_at_bar_pct) { Ok ("worst fall up to {0}% (SPY {1}%)" -f $hl.worst_fall_at_bar_pct, $hl.benchmark_worst_fall_at_bar_pct) } else { Bad ("worst fall not a percentage: {0}" -f $hl.worst_fall_at_bar_pct) }
        if ($null -eq $hl.p_beat_benchmark_pct) { Note "no SPY history in this solve: no count (by design)" }
        elseif (Pct $hl.p_beat_benchmark_pct) { Ok ("ends ahead of SPY in {0}% of paths" -f $hl.p_beat_benchmark_pct) }
        else { Bad ("chance to beat SPY out of range: {0}" -f $hl.p_beat_benchmark_pct) }
        if ($f.benchmark -and $f.benchmark.ticker -eq 'SPY' -and (Pct $f.benchmark.worst_fall_at_bar_pct)) { Ok "the SPY row carries its own worst fall" } else { Bad "the benchmark row has no worst fall" }
    }
}

Sec "2  the book review's options"
$o = Api GET "/api/v1/plan/optimizer" 180
if ($null -eq $o -or -not $o.ok) { Skip "no optimizer result stored" }
else {
    $opts = @($o.review.options)
    Note ("optimizer as of {0}; {1} option(s)" -f $o.as_of, $opts.Count)
    $b = $o.review.before
    if ($null -eq $b.PSObject.Properties['worst_fall_at_bar_pct']) { Skip ("the review predates this build (as of {0}); the nightly run (04:10 UTC) fills it" -f $o.as_of) }
    else {
        if (Pct $b.worst_fall_at_bar_pct) { Ok ("the book as held: worst fall {0}%, ahead of SPY in {1}% of paths" -f $b.worst_fall_at_bar_pct, $b.p_beat_benchmark_pct) } else { Bad "the book as held has no worst fall" }
        $bad = @($opts | Where-Object { -not (Pct $_.worst_fall_at_bar_pct) })
        if ($opts.Count -eq 0) { Skip "no option measured" }
        elseif ($bad.Count -eq 0) { Ok "every option carries its worst fall" } else { Bad ("{0} option(s) without a worst fall" -f $bad.Count) }
    }
}

Sec "3  NOT CHANGED"
if ($f -and $f.headline -and ($f.headline.basis -eq 'rules' -or $f.headline.basis -eq 'model_and_history')) { Ok ("the goal chance is still the {0} reading" -f $f.headline.basis) } else { Bad "the goal headline lost its basis" }
$j = Api GET "/api/v1/recommendations" 300
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
$v = Api GET "/api/v1/plan/versions" 120
if ($v -and $v.ok) { Ok ("plan versions: {0}" -f @($v.versions).Count) } else { Bad "/plan/versions did not answer" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
