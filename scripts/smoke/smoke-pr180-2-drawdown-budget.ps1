# SMOKE - PR 180.2: the drawdown budget beside the goal, from its start; the guard at 75% of it (D163).
#
#   .\scripts\smoke\smoke-pr180-2-drawdown-budget.ps1 -Sha <short sha>
#
#   1  /plan: the budget 20%, the guard at 15%, measured since the day it began (not the 09-28 high),
#      and the book well inside it -- so no urgent de-risk card at once (owner, 2026-12-07)
#   2  the book's guard rule: one, active, level 15, its status reading the high since the budget began;
#      the move recorded in the rule history by the budget
#   3  Today: no drawdown de-risk card while the book is under 15% from that high
#   4  the setting reads on /plan (drawdown_budget_pct = 20)
#   5  NOT CHANGED: the goal chance; nothing degraded; versions; the ticket; SPY in shekels
#
# GETs only. NOTE: the first read of /plan after this deploy records the budget's start, and the first
# Today build moves the book's guard to 15% (recorded in the rule history). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 180.2"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

Sec "1  the budget"
$p = Api GET "/api/v1/plan" 180
$b = $p.drawdown_budget
if ($null -eq $b) { Bad "no drawdown_budget on /plan"; Stop-Smoke }
if ([double]$b.pct -eq 20 -and [double]$b.guard_pct -eq 15) { Ok "budget 20%, guard at 15%" } else { Bad ("budget {0}%, guard {1}%" -f $b.pct, $b.guard_pct) }
if ($b.since -and [string]$b.since -ge '2026-12-07') { Ok ("measured since {0}" -f $b.since) } else { Bad ("the budget's start is {0}" -f $b.since) }
if ($null -ne $b.dd_pct -and [double]$b.dd_pct -lt 15) { Ok ("the book is {0}% below its high since then ({1})" -f $b.dd_pct, $b.peak_on) }
elseif ($null -eq $b.dd_pct) { Skip "no snapshot since the budget began yet" }
else { Bad ("the book is already {0}% below its high since {1}" -f $b.dd_pct, $b.since) }

Sec "2  the book's guard"
$j = Api GET "/api/v1/recommendations" 300
$r = Api GET "/api/v1/rules" 120
$rs = @($r.rules)
if ($rs.Count -eq 0 -and $r -is [array]) { $rs = @($r) }
$g = @($rs | Where-Object { $_.rule_type -eq 'drawdown_guard' -and $_.ticker -eq '__BOOK__' })
if ($g.Count -eq 1 -and [double]$g[0].level -eq 15 -and $g[0].active) { Ok ("one guard, active, 15%: {0}" -f $g[0].status) } else { Bad ("guards: " + (($g | ForEach-Object { "{0}% active {1}" -f $_.level, $_.active }) -join '; ')) }
if ($g.Count -ge 1 -and [string]$g[0].status -match 'since the budget began') { Ok "its status reads the high since the budget began" } elseif ($g.Count -ge 1) { Bad ("status: {0}" -f $g[0].status) }
$ev = Api GET "/api/v1/rules/events?limit=100" 120
$byBudget = @(@($ev.events) | Where-Object { $_.action.by -eq 'budget' -and $_.rule_type -eq 'drawdown_guard' })
if ($byBudget.Count -ge 1) { Ok ("recorded: {0}" -f $byBudget[0].title) } else { Bad "no rule event by the budget" }

Sec "3  no de-risk card at once"
$all = @(@($j.recommendations) + @($j.more_recommendations) + @($j.headsups) + @($j.ticket.held) | Where-Object { $_ })
$dd = @($all | Where-Object { [string]$_.apply.rule_type -eq 'drawdown_guard' -or [string]$_.title -match 'below its peak' })
if ($dd.Count -eq 0) { Ok "no drawdown de-risk card" } elseif ([double]$b.dd_pct -ge 15) { Ok "a de-risk card, and the book is past 15%" } else { Bad ("de-risk card under the guard: " + (($dd | ForEach-Object { $_.id }) -join ', ')) }

Sec "4  setting"
if ([double]$p.thresholds_defaults.drawdown_budget_pct -eq 20 -and $p.thresholds_spec.drawdown_budget_pct) { Ok "drawdown_budget_pct = 20 on the settings sheet" } else { Bad "drawdown_budget_pct missing or not 20" }

Sec "5  NOT CHANGED"
if ($p.goal_chance -and $null -ne $p.goal_chance.p_goal_pct) { Ok ("goal chance {0}%" -f $p.goal_chance.p_goal_pct) } else { Skip "no goal chance served right now" }
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
if ($j.ticket -and $j.ticket.window) { Ok "ticket serves" } else { Bad "no ticket block" }
$v = Api GET "/api/v1/plan/versions" 120
if ($v -and $v.ok) { Ok ("plan versions: {0}" -f @($v.versions).Count) } else { Bad "/plan/versions did not answer" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
