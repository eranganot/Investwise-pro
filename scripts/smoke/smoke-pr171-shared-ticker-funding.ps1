# SMOKE - PR 171: a fund_plan card buys what it claims when two sleeves share
# a ticker.
#
#   .\scripts\smoke\smoke-pr171-shared-ticker-funding.ps1 -Sha <short sha>
#
#   1  every Today card whose action is fund_plan: its whole-plan funding DRY RUN
#      buys within 10% (or one minimum trade) of the amount the card claims
#   2  NOT CHANGED: a sleeve no other sleeve shares still reads as held at its
#      target; Today builds with no degraded agent
#
# Live 2026-12-01 (679e88b): "BIL has drifted to 35% of a 55% sleeve: add about
# 3,890 of BIL" (est_amount 3889.51); its action's dry run: "Nothing to fund".
#
# READ-ONLY except one DRY-RUN POST (/plan/sleeves/fund?dry_run=true), which
# records nothing -- the route refuses dry_run=false. ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 171"
Assert-Build -Sha $Sha -Schema '0030_card_sightings' -Why "(no migration in this change)"

$r = Api GET "/api/v1/recommendations" 180
if ($null -eq $r) { Bad "Today did not build"; Stop-Smoke }
$cards = @(@($r.recommendations) + @($r.more_recommendations) | Where-Object { $_ -and $_.apply -and $_.apply.kind -eq 'fund_plan' })

Sec "1  a fund_plan card buys what it claims"
$fp = Api POST "/api/v1/plan/sleeves/fund?dry_run=true" 180
if ($null -eq $fp) { Bad "the whole-plan funding dry run did not answer" }
else {
    # Only what is FUNDED is bought: a "skipped" sleeve carries the amount it
    # needed, not an amount it buys. The first version summed every status and
    # reported PASS on 80d6218 for a card claiming 3,890 whose action bought 1,414.
    $buy = 0.0
    foreach ($s in @($fp.sleeves)) { if ("$($s.status)" -eq 'funded') { $buy += [double]$s.amount_ils } }
    Note ("dry run buys {0:N0}: {1}" -f $buy, ((@($fp.sleeves) | ForEach-Object { "$($_.strategy_id) $([math]::Round([double]$_.amount_ils)) ($($_.status))" }) -join '; '))
    if ($cards.Count -eq 0) { Skip "no fund_plan card on Today right now -- nothing to hold to its claim" }
    foreach ($c in $cards) {
        $claim = [double]$c.est_amount
        $tol = [math]::Max(0.10 * $claim, 250.0)
        if ([math]::Abs($buy - $claim) -le $tol) { Ok ("'{0}' claims {1:N0}; its action buys {2:N0}" -f $c.title, $claim, $buy) }
        else { Bad ("'{0}' claims {1:N0} but its action buys {2:N0}" -f $c.title, $claim, $buy) }
    }
}

Sec "2  NOT CHANGED"
if ($null -ne $fp) {
    $solo = @(@($fp.sleeves) | Where-Object { $_.strategy_id -eq 'btm_trend_tqqq' })
    if ($solo.Count -and "$($solo[0].status)" -eq 'nothing_to_do') { Ok "Lev. Nasdaq (QQQ, shared with no sleeve) still reads as held" }
    elseif ($solo.Count) { Note ("Lev. Nasdaq status {0} ({1})" -f $solo[0].status, $solo[0].reason) }
    else { Skip "Lev. Nasdaq is not on this book" }
}
if (@($r.degraded).Count -eq 0) { Ok "Today builds; no degraded agent" } else { Bad ("degraded: {0}" -f (@($r.degraded) -join ', ')) }

Stop-Smoke
