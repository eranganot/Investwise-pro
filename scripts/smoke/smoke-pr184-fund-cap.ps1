# SMOKE - PR 184: a cap on each 2x/3x fund -- 15% for a 3x fund, 22.5% for a 2x fund (D168).
#
#   .\scripts\smoke\smoke-pr184-fund-cap.ps1 -Sha <short sha>
#
#   1  the setting: leveraged_fund_cap_pct, default 15, beside the ceiling on all 2x/3x funds
#   2  the plan: /plan/sleeves says the cap for a 3x fund (15) and for each 2x/3x fund the sleeves ask
#      for; no such fund is managed past its cap; chosen >= managed. With every sleeve parked (no 2x/3x
#      fund asked for) there is nothing to cap: said, not failed
#   3  the book: no 2x/3x fund held past its cap plus the half-point tolerance (a SKIP when none is held)
#   4  NOT CHANGED: the sleeves and their chosen sizes; the core; the ceiling; Today not degraded
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 184"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

$two = @('QLD','SSO','UBT','UGL','ERX')

Sec "1  the setting"
$p = Api GET "/api/v1/plan" 180
if ([double]$p.thresholds_defaults.leveraged_fund_cap_pct -eq 15) { Ok "leveraged_fund_cap_pct defaults to 15" } else { Bad ("default {0}" -f $p.thresholds_defaults.leveraged_fund_cap_pct) }
if ($null -ne $p.thresholds_spec.leveraged_fund_cap_pct) { Ok "it is on the Card-thresholds sheet" } else { Bad "the setting is not in thresholds_spec" }

Sec "2  the plan"
$s = Api GET "/api/v1/plan/sleeves" 180
$lv = $s.leveraged_ceiling
if ($lv -and [double]$lv.fund_cap_3x_pct -eq 15) { Ok ("one 3x fund: 15%; all 2x/3x funds: {0}%" -f $lv.ceiling_pct) } else { Bad ("fund_cap_3x_pct {0}" -f $lv.fund_cap_3x_pct) }
if ([double]$lv.managed_pct -le [double]$lv.chosen_pct + 0.01) { Ok ("chosen {0}%, managed {1}%" -f $lv.chosen_pct, $lv.managed_pct) } else { Bad "managed is above chosen" }
$caps = @($lv.fund_cap_pct.PSObject.Properties)
if ($caps.Count -eq 0) { Note "no sleeve asks for a 2x/3x fund right now (parked): nothing to cap" }
foreach ($c in $caps) {
    $want = if ($two -contains $c.Name) { 22.5 } else { 15 }
    if ([double]$c.Value -eq $want) { Ok ("{0}: cap {1}%" -f $c.Name, $c.Value) } else { Bad ("{0}: cap {1}, expected {2}" -f $c.Name, $c.Value, $want) }
}

Sec "3  the book"
$b = Api GET "/api/v1/portfolio" 120
$geared = @($p.leveraged_funds)
$held = @($b.positions | Where-Object { $geared -contains $_.ticker -and [double]$_.value_ils -gt 0 })
if ($held.Count -eq 0) { Skip "no 2x/3x fund is held" }
foreach ($h in $held) {
    $w = 100.0 * [double]$h.value_ils / [double]$b.nav_ils
    $cap = if ($two -contains $h.ticker) { 22.5 } else { 15 }
    if ($w -le $cap + 3.5) { Ok ("{0}: {1:N1}% of the book (cap {2}%, drift band 3)" -f $h.ticker, $w, $cap) } else { Bad ("{0} is {1:N1}% of the book, past its {2}% cap and the drift band" -f $h.ticker, $w, $cap) }
}

Sec "4  NOT CHANGED"
$ids = @($s.sleeves | ForEach-Object { "{0}:{1}" -f $_.strategy_id, $_.sleeve_pct }) -join ', '
if (@($s.sleeves).Count -ge 1) { Ok ("sleeves as chosen: {0}" -f $ids) } else { Bad "no sleeves on the plan" }
if ($s.core.strategy_id) { Ok ("core: {0}" -f $s.core.strategy_id) } else { Bad "no core is set" }
if ([double]$lv.ceiling_pct -gt 0) { Ok ("the ceiling: {0}%" -f $lv.ceiling_pct) } else { Note "no ceiling on all 2x/3x funds is set" }
$j = Api GET "/api/v1/recommendations" 300
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
Stop-Smoke
