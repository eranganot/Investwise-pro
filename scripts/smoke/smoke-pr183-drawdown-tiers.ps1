# SMOKE - PR 183: a drawdown warning from 20% and a hard limit above 35% (D167).
#
#   .\scripts\smoke\smoke-pr183-drawdown-tiers.ps1 -Sha <short sha>
#
#   1  the two levels: /plan shows warning 20, limit 35, the guard AT the limit, and the zone the book is in;
#      both are settings with their defaults
#   2  the stored book review: judged by the limit (35) and marked tiered; over the limit only when the
#      worst fall is past 35. A review solved before this build is not shown as a card: a SKIP with its date
#   3  the card on Today: no title says "20% drawdown budget"; in the warning band the why says it is a
#      warning; past the limit the title names the 35% limit
#   4  NOT CHANGED: the day the drawdown is measured from; the goal chance; nothing degraded; SPY in shekels
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 183"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

Sec "1  the two levels"
$p = Api GET "/api/v1/plan" 180
$b = $p.drawdown_budget
if ($b -and [double]$b.pct -eq 20 -and [double]$b.limit_pct -eq 35) { Ok "warning 20%, hard limit 35%" } else { Bad ("levels {0} / {1}" -f $b.pct, $b.limit_pct) }
if ($b -and [double]$b.guard_pct -eq 35) { Ok "the guard fires at the limit (35%)" } else { Bad ("guard at {0}" -f $b.guard_pct) }
$want = if ($null -eq $b.dd_pct) { $null } elseif ([double]$b.dd_pct -gt 35) { 'over' } elseif ([double]$b.dd_pct -gt 20) { 'warning' } else { 'inside' }
if ($b.zone -eq $want) { Ok ("now {0}% below the high since {1}: {2}" -f $b.dd_pct, $b.since, $b.zone) } else { Bad ("zone {0}, expected {1} at {2}%" -f $b.zone, $want, $b.dd_pct) }
if ([double]$p.thresholds_defaults.drawdown_budget_pct -eq 20 -and [double]$p.thresholds_defaults.drawdown_limit_pct -eq 35) { Ok "both levels are settings" } else { Bad "a level is missing from the settings" }

Sec "2  the stored review"
$o = Api GET "/api/v1/plan/optimizer" 180
$rv = $o.review
$tiered = ($rv -and $null -ne $rv.PSObject.Properties['tiered'] -and $rv.tiered)
if ($null -eq $o -or -not $o.ok) { Skip "no optimizer result stored" }
elseif (-not $tiered) { Skip ("the review predates this build (as of {0}); it is not shown until the next solve" -f $o.as_of) }
else {
    if ([double]$rv.drawdown_budget_pct -eq 35 -and [double]$rv.drawdown_warning_pct -eq 20) { Ok "judged by the 35% limit, warning 20%" } else { Bad ("review levels {0} / {1}" -f $rv.drawdown_budget_pct, $rv.drawdown_warning_pct) }
    $fall = $rv.before.worst_fall_at_bar_pct
    $should = ($null -ne $fall -and [double]$fall -gt 35)
    if ([bool]$rv.held_over_budget -eq $should) { Ok ("the book as held: worst fall {0}%, over the limit: {1}" -f $fall, $rv.held_over_budget) } else { Bad "held_over_budget disagrees with the worst fall" }
    $bad = @($rv.options | Where-Object { $null -ne $_.worst_fall_at_bar_pct -and [double]$_.worst_fall_at_bar_pct -gt 35 -and [double]$_.worst_fall_at_bar_pct -gt ([double]$fall + 0.5) })
    if ($bad.Count -eq 0) { Ok ("{0} option(s), none deeper past the limit" -f @($rv.options).Count) } else { Bad ("{0} option(s) break the limit" -f $bad.Count) }
    foreach ($x in @($rv.options)) { Note ("{0} {1}: goal {2}%, worst fall {3}%, ahead of SPY {4}%" -f $x.move, $x.sleeve, $x.p_goal_pct, $x.worst_fall_at_bar_pct, $x.p_beat_benchmark_pct) }
}

Sec "3  the card"
$j = Api GET "/api/v1/recommendations" 300
$all = @(@($j.recommendations) + @($j.more_recommendations) + @($j.ticket.held) + @($j.headsups) | Where-Object { $_ })
$old = @($all | Where-Object { $_.title -match '20% drawdown budget' })
if ($old.Count -eq 0) { Ok "no card says the book is over a 20% budget" } else { Bad ("still shown: {0}" -f $old[0].title) }
$card = @($all | Where-Object { $_.apply.kind -eq 'book_review' -or ($_.meta -and $_.meta.review) })
if ($card.Count -eq 0) { Skip "no book-review card on Today right now" }
else {
    $c = $card[0]
    Note ("{0}: {1}" -f $c.id, $c.title)
    if ($rv.held_over_budget) { if ($c.title -match '35% drawdown limit') { Ok "past the limit: the title names it" } else { Bad "over the limit but the title does not say so" } }
    elseif ($null -ne $fall -and [double]$fall -gt 20) { if ($c.why -match 'warning level' -and $c.title -notmatch 'drawdown') { Ok "in the warning band: said in the why, not the title" } else { Bad "the warning band is not worded as a warning" } }
    else { Ok "inside the warning level" }
}

Sec "4  NOT CHANGED"
if ($b.since -eq '2026-12-07') { Ok "measured from 2026-12-07" } else { Bad ("measured from {0}" -f $b.since) }
if ($p.goal_chance -and $null -ne $p.goal_chance.p_goal_pct) { Ok ("goal chance {0}%" -f $p.goal_chance.p_goal_pct) } else { Skip "no goal chance served right now" }
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
