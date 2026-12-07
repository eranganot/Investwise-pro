# SMOKE - PR 179.1: every version of the plan, one change a month, and what a switch costs (D160).
#
#   .\scripts\smoke\smoke-pr179-1-plan-versions.ps1 -Sha <short sha>
#
#   1  /plan/versions answers: a 30-day minimum, at least one version, the newest is current
#   2  the current version IS the plan: its objective and sleeves match /plan and /plan/sleeves
#   3  Today: a plan-change card carries its switching cost and the current plan's record; inside the
#      30 days it waits under the ticket with reason "reshape"; no other card is held for it
#   4  the setting reads on /plan (reshape_min_days = 30)
#   5  NOT CHANGED: nothing degraded; the ticket and its budget; the scorecard; SPY in shekels
#
# GETs only. NOTE: the first read of /plan/versions (or of Today) after this deploy records the
# baseline version -- the plan as it already is. Nothing about the plan or the book changes. ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 179.1"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

Sec "1  plan versions"
$v = Api GET "/api/v1/plan/versions" 180
if ($null -eq $v -or -not $v.ok) { Bad "/plan/versions did not answer"; Stop-Smoke }
$rows = @($v.versions)
if ([int]$v.min_days -eq 30) { Ok "one change every 30 days" } else { Bad ("min_days is {0}, not 30" -f $v.min_days) }
if ($rows.Count -ge 1 -and $rows[0].current) { Ok ("{0} version(s); newest from {1} ({2})" -f $rows.Count, $rows[0].at, $rows[0].source) } else { Bad "no current version" }
$cd = $v.cooldown
Note ("cooldown: active {0}, last {1}, next free {2}" -f $cd.active, $cd.last_at, $cd.next_at)
if ($rows.Count -eq 1 -and $rows[0].source -eq 'baseline' -and -not $cd.active) { Ok "only the baseline: the first change is free" }
elseif ($rows.Count -gt 1) { Note ("history: " + (($rows | ForEach-Object { $_.source }) -join ' <- ')) }

Sec "2  the current version is the plan"
$p = Api GET "/api/v1/plan" 120
$s = Api GET "/api/v1/plan/sleeves" 120
$i = $rows[0].intent
if ($p -and $i.objective -eq $p.objective) { Ok ("objective {0}" -f $i.objective) } else { Bad ("objective: version {0}, plan {1}" -f $i.objective, $p.objective) }
$mine = @{}
foreach ($x in @($s.sleeves)) { if ($x.strategy_id) { $mine[[string]$x.strategy_id] = [double]$x.sleeve_pct } }
$vs = @{}
if ($i.sleeves) { foreach ($k in $i.sleeves.PSObject.Properties) { $vs[[string]$k.Name] = [double]$k.Value } }
$diff = @($mine.Keys + $vs.Keys | Sort-Object -Unique | Where-Object { -not $mine.ContainsKey($_) -or -not $vs.ContainsKey($_) -or [math]::Abs($mine[$_] - $vs[$_]) -gt 0.01 })
if ($diff.Count -eq 0) { Ok ("sleeves match ({0})" -f $vs.Count) } else { Bad ("sleeves differ: " + ($diff -join ', ')) }
if ($rows[0].record) { Note ("record since {0}: book {1}% vs SPY {2}%" -f $rows[0].record.from, $rows[0].record.book_pct, $rows[0].record.spy_pct) } else { Note "no record yet (one day of history)" }

Sec "3  plan cards on Today"
$j = Api GET "/api/v1/recommendations" 300
if ($null -eq $j) { Bad "Today did not build"; Stop-Smoke }
$planKinds = @('frontier_core','frontier_resize','sleeve_move','set_objective_and_rebalance','book_review')
$all = @(@($j.recommendations) + @($j.more_recommendations) + @($j.ticket.held) | Where-Object { $_ })
$pc = @($all | Where-Object { $planKinds -contains [string]$_.apply.kind })
if ($pc.Count -eq 0) { Skip "no plan-change card on Today right now" }
else {
    foreach ($c in $pc) { Note ("{0} {1}: switch cost {2}, record {3}, hold {4}" -f $c.id, $c.apply.kind, $c.switch_cost.total_ils, ($null -ne $c.plan_record), $c.ticket_hold.reason) }
    $noRec = @($pc | Where-Object { $null -eq $_.plan_record })
    if ($noRec.Count -eq 0) { Ok "every plan card shows the current plan's record" } else { Bad "a plan card without the record" }
    if ($cd.active) {
        $free = @($pc | Where-Object { $_.ticket_hold.reason -ne 'reshape' })
        if ($free.Count -eq 0) { Ok "inside the 30 days every plan card waits" } else { Bad ("plan card not waiting: " + (($free | ForEach-Object { $_.id }) -join ', ')) }
    }
}
$wrong = @(@($j.ticket.held) | Where-Object { $_ -and $_.ticket_hold.reason -eq 'reshape' -and ($planKinds -notcontains [string]$_.apply.kind) -and [string]$_.apply.kind -ne 'set_plan' })
if ($wrong.Count -eq 0) { Ok "no other card is held for a plan change" } else { Bad ("held for reshape but not a plan card: " + (($wrong | ForEach-Object { $_.id }) -join ', ')) }

Sec "4  setting"
if ([double]$p.thresholds_defaults.reshape_min_days -eq 30 -and $p.thresholds_spec.reshape_min_days) { Ok "reshape_min_days = 30 on the settings sheet" } else { Bad "reshape_min_days missing or not 30" }

Sec "5  NOT CHANGED"
if (@($j.degraded).Count -eq 0) { Ok "degraded: none" } else { Bad ("degraded: " + (@($j.degraded) -join ', ')) }
if ($j.ticket -and $j.ticket.window -and $null -ne $j.ticket.budget) { Ok ("ticket serves (budget over: {0})" -f $j.ticket.budget.over) } else { Bad "no ticket block" }
$sc = Api GET "/api/v1/decisions/scorecard?days=90" 120
if ($sc -and $sc.families) { Ok ("scorecard: {0} decisions" -f [int]$sc.total.count) } else { Bad "the scorecard did not answer" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
Stop-Smoke
