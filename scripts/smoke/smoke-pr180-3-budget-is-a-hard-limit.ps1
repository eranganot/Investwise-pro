# SMOKE - PR 180.3: the optimiser treats the drawdown budget as a hard limit and shows what breaking it buys (D164).
#
#   .\scripts\smoke\smoke-pr180-3-budget-is-a-hard-limit.ps1 -Sha <short sha>
#
#   1  the stored book review (nightly 04:10 UTC, or a refresh): it carries the budget; when the book is
#      over it, says so; no option is over the budget AND deeper than the book as held
#   2  the review card on Today: the title names the budget when the book is over it; every option shows
#      its worst fall; what breaking the budget would buy is said, not offered
#   3  NOT CHANGED: the goal chance; the guard at 15%; nothing degraded; SPY in shekels
#
# A review solved before this build carries no budget: a SKIP with its date, not a FAIL.
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 180.3"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

Sec "1  the stored review"
$o = Api GET "/api/v1/plan/optimizer" 180
$rv = $o.review
if ($null -eq $o -or -not $o.ok) { Skip "no optimizer result stored" }
elseif ($null -eq $rv.PSObject.Properties['drawdown_budget_pct']) { Skip ("the review predates this build (as of {0})" -f $o.as_of) }
else {
    $b = $rv.before
    if ([double]$rv.drawdown_budget_pct -eq 20) { Ok ("budget 20%; the book as held: worst fall {0}%, over: {1}" -f $b.worst_fall_at_bar_pct, $rv.held_over_budget) } else { Bad ("budget {0}" -f $rv.drawdown_budget_pct) }
    $should = ($null -ne $b.worst_fall_at_bar_pct -and [double]$b.worst_fall_at_bar_pct -gt 20)
    if ([bool]$rv.held_over_budget -eq $should) { Ok "held_over_budget matches the book's worst fall" } else { Bad "held_over_budget disagrees with the worst fall" }
    $opts = @($rv.options)
    $bad = @($opts | Where-Object { $null -ne $_.worst_fall_at_bar_pct -and [double]$_.worst_fall_at_bar_pct -gt 20 -and [double]$_.worst_fall_at_bar_pct -gt ([double]$b.worst_fall_at_bar_pct + 0.5) })
    if ($bad.Count -eq 0) { Ok ("{0} option(s), none deeper past the budget" -f $opts.Count) } else { Bad ("{0} option(s) break the budget" -f $bad.Count) }
    foreach ($x in $opts) { Note ("{0} {1}: goal {2}%, worst fall {3}%, ahead of SPY {4}%" -f $x.move, $x.sleeve, $x.p_goal_pct, $x.worst_fall_at_bar_pct, $x.p_beat_benchmark_pct) }
    foreach ($x in @($rv.over_budget)) { Note ("not offered: {0} {1} would add {2} pts at a worst fall of {3}%" -f $x.move, $x.sleeve, $x.goal_pts, $x.worst_fall_at_bar_pct) }
}

Sec "2  the card"
$j = Api GET "/api/v1/recommendations" 300
$all = @(@($j.recommendations) + @($j.more_recommendations) + @($j.ticket.held) | Where-Object { $_ })
$card = @($all | Where-Object { $_.apply.kind -eq 'book_review' -or ($_.meta -and $_.meta.review) })
if ($card.Count -eq 0) { Skip "no book-review card on Today right now" }
else {
    $c = $card[0]
    Note ("{0}: {1}" -f $c.id, $c.title)
    if ($rv -and $rv.held_over_budget) {
        if ($c.title -match 'drawdown budget') { Ok "the title names the budget" } else { Bad "the book is over budget but the title does not say so" }
    }
    $ranked = @($c.apply.ranked)
    $noFall = @($ranked | Where-Object { $null -eq $_.worst_fall_at_bar_pct })
    if ($ranked.Count -eq 0) { Note "no ranked option (said, not offered)" } elseif ($noFall.Count -eq 0) { Ok "every option shows its worst fall" } else { Bad "an option without its worst fall" }
    if (@($rv.over_budget).Count -gt 0) {
        if ($c.why -match 'break the budget') { Ok "what breaking the budget buys is said" } else { Bad "the over-budget options are not said" }
    }
}

Sec "3  NOT CHANGED"
$p = Api GET "/api/v1/plan" 180
if ($p.goal_chance -and $null -ne $p.goal_chance.p_goal_pct) { Ok ("goal chance {0}%" -f $p.goal_chance.p_goal_pct) } else { Skip "no goal chance served right now" }
if ($p.drawdown_budget -and [double]$p.drawdown_budget.guard_pct -eq 15) { Ok "the guard at 15%" } else { Bad "the drawdown budget block changed" }
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
