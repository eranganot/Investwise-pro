# SMOKE - PR 181: the losses 2026's earlier sells never recorded, and the tax they refund (D165).
#
#   .\scripts\smoke\smoke-pr181-tax-loss-baseline.ps1 -Sha <short sha>
#
#   1  the preview (GET /portfolio/tax/loss-baseline): BEFORE the correction it says the loss, the refund
#      and NAV / cash before and after, and the refund is never more than the tax charged; AFTER it, it
#      says the year is already recorded. Either state passes; the smoke says which one it saw.
#   2  the ledger: at most ONE tax_loss_baseline row; when there is one it carries a loss, no value and
#      no tax, and a tax_offset refund follows it
#   3  NOT CHANGED: the preview wrote nothing; no money moved in or out (flows 0); positions; Today
#      not degraded; SPY in shekels
#
# READ-ONLY (GETs only). The correction itself is a POST with confirm=true, made once, by the owner's word.
# ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 181"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

$l0 = Api GET "/api/v1/portfolio/ledger?limit=2000" 120
$p0 = Api GET "/api/v1/portfolio" 120

Sec "1  the preview"
$t = Api GET "/api/v1/portfolio/tax/loss-baseline" 120
if ($null -eq $t) { Bad "no answer from /portfolio/tax/loss-baseline" }
elseif ($t.ok -and -not $t.applied) {
    Note ("BEFORE the correction: {0} sells without a gain" -f $t.sells_without_a_gain)
    Note ("account net gain {0}, true net gain {1}, unrecorded loss {2}" -f $t.account_net_gain_ils, $t.true_net_gain_ils, $t.unrecorded_loss_ils)
    Note ("charged {0}, owed after {1}, refund {2}; NAV {3} -> {4}" -f $t.charged_ils, $t.owed_after_ils, $t.refund_ils, $t.nav_before_ils, $t.nav_after_ils)
    if ([double]$t.unrecorded_loss_ils -lt 0) { Ok "a loss, never a gain" } else { Bad "the unrecorded amount is not a loss" }
    if ([double]$t.refund_ils -gt 0 -and [double]$t.refund_ils -le ([double]$t.charged_ils + 0.01)) { Ok "the refund is positive and not more than the tax charged" } else { Bad ("refund {0} against charged {1}" -f $t.refund_ils, $t.charged_ils) }
    $want = [math]::Round([double]$t.charged_ils - [double]$t.owed_after_ils, 2)
    if ([math]::Abs($want - [double]$t.refund_ils) -le 0.02) { Ok "refund = charged - owed" } else { Bad ("refund {0}, charged - owed {1}" -f $t.refund_ils, $want) }
    if ([math]::Abs(([double]$t.nav_after_ils - [double]$t.nav_before_ils) - [double]$t.refund_ils) -le 0.02) { Ok "NAV after = NAV before + the refund" } else { Bad "NAV before / after do not differ by the refund" }
    $id = [double]$t.inputs.cost_basis_ils - [double]$t.inputs.contributed_ils
    if ($null -eq $t.inputs.basis_baseline_ils -and [math]::Abs($id - [double]$t.inputs.realised_after_tax_ils) -le 0.05) { Ok "realised = cost basis - money put in" } else { Note "an accepted basis baseline is part of the realised figure" }
}
elseif ($t.reason -match 'already recorded') { Ok "AFTER the correction: the year is already recorded, nothing to do" }
else { Bad ("unexpected: {0}" -f $t.reason) }

Sec "2  the ledger"
$base = @($l0.entries | Where-Object { $_.source -eq 'tax_loss_baseline' })
if ($base.Count -eq 0) { Skip "no tax_loss_baseline row yet (the correction has not been made)" }
elseif ($base.Count -gt 1) { Bad ("{0} baseline rows; there may be one a year" -f $base.Count) }
else {
    $b = $base[0]
    Note ("{0}: {1}" -f $b.at, $b.note)
    if ([double]$b.gain_ils -lt 0 -and [double]$b.value_ils -eq 0 -and [double]$b.tax_ils -eq 0) { Ok ("one row: loss {0}, value 0, tax 0" -f $b.gain_ils) } else { Bad "the baseline row carries a value, a tax or no loss" }
    $off = @($l0.entries | Where-Object { $_.source -eq 'tax_offset' -and $_.at -ge $b.at -and [double]$_.tax_ils -lt 0 })
    if ($off.Count -ge 1) { Ok ("the refund followed it: {0}" -f $off[-1].tax_ils) } else { Bad "no refund after the baseline row" }
}

Sec "3  NOT CHANGED"
$l1 = Api GET "/api/v1/portfolio/ledger?limit=2000" 120
if ($l0 -and $l1 -and $l0.count -eq $l1.count) { Ok ("the preview wrote nothing ({0} ledger rows)" -f $l1.count) } else { Bad "the ledger changed during a read-only smoke" }
$p1 = Api GET "/api/v1/portfolio" 120
if ($p0 -and $p1 -and $p0.count -eq $p1.count -and [math]::Abs([double]$p0.cash_ils - [double]$p1.cash_ils) -le 0.01) { Ok ("positions {0}, cash {1}" -f $p1.count, $p1.cash_ils) } else { Bad "positions or cash moved during the smoke" }
$h = Api GET "/api/v1/portfolio/nav-history?range=1M" 120
if ($h -and [math]::Abs([double]$h.flow_total_ils) -le 0.01) { Ok "no money in or out in the last month (a refund is not a deposit)" } else { Bad ("flows {0}" -f $h.flow_total_ils) }
if ($h -and $h.benchmark -and $h.benchmark.basis -eq 'ILS') { Ok "SPY line basis ILS" } else { Bad "the SPY line is not in shekels" }
$j = Api GET "/api/v1/recommendations" 300
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
Stop-Smoke
