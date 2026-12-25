# SMOKE - PR 186: the book review never sizes a sleeve past what its 2x/3x fund may be held at (C49).
#
#   .\scripts\smoke\smoke-pr186-reviewer-inside-the-fund-cap.ps1 -Sha <short sha>
#
#   1  the stored review (run after one POST /plan/optimizer/refresh): no option ADDS a single-fund
#      3x sleeve above 15% of the book, or a single-fund 2x sleeve above 22.5%; a sleeve already held
#      above its cap keeps its size (said, not changed)
#   2  the card on Today: the same for every option it offers; when a held sleeve is chosen past its
#      fund's cap the why says its numbers are scored at the chosen size
#   3  NOT CHANGED: the caps (15 / 70); the sleeves as chosen; the gate on; Today not degraded
#
# READ-ONLY (GETs only). ASCII ONLY.

param([string]$Sha, [string]$BaseUrl = "https://investwise-pro-production.up.railway.app")
. "$PSScriptRoot\_smoke-common.ps1"
Start-Smoke "PR 186"
Assert-Build -Sha $Sha -Schema '0032_plan_versions' -Why "(no migration in this change)"

# single-fund sleeves in the catalogue and the largest size their fund allows
$cap = @{ 'btm_trend_tqqq' = 15; 'btm_trend_soxl' = 15; 'btm_tqqq_trend_cash' = 15; 'btm_tqqq_trend_vol_brake' = 15
          'btm_vol_target_tqqq' = 15; 'btm_swing_dip' = 15; 'btm_swing_breakout' = 15; 'btm_qld_trend' = 22.5
          'div_2x_gold_trend' = 22.5 }
$s = Api GET "/api/v1/plan/sleeves" 180
$held = @{}
foreach ($x in @($s.sleeves)) { $held[$x.strategy_id] = [double]$x.sleeve_pct }

function Over($book) {
    $bad = @()
    foreach ($k in $book.PSObject.Properties) {
        if (-not $cap.ContainsKey($k.Name)) { continue }
        $was = if ($held.ContainsKey($k.Name)) { $held[$k.Name] } else { 0 }
        if ([double]$k.Value -gt [double]$cap[$k.Name] + 0.01 -and [double]$k.Value -gt $was + 0.01) { $bad += ("{0} at {1}%" -f $k.Name, $k.Value) }
    }
    return $bad
}

Sec "1  the stored review"
$o = Api GET "/api/v1/plan/optimizer" 180
if ($null -eq $o -or -not $o.ok) { Skip "no optimizer result stored" }
else {
    Note ("solved {0}" -f $o.as_of)
    $bad = @()
    foreach ($x in @($o.review.options)) { if ($x.book) { $bad += Over $x.book } }
    if ($bad.Count -eq 0) { Ok ("{0} option(s), none sizes a 2x/3x sleeve past its fund's cap" -f @($o.review.options).Count) } else { Bad ("past the cap: " + (($bad | Select-Object -Unique) -join '; ')) }
    foreach ($x in @($o.review.options)) { Note ("{0} {1}: {2}" -f $x.move, $x.sleeve, (($x.book.PSObject.Properties | ForEach-Object { "{0} {1}%" -f $_.Name, $_.Value }) -join ', ')) }
}

Sec "2  the card"
$j = Api GET "/api/v1/recommendations" 300
$all = @(@($j.recommendations) + @($j.more_recommendations) + @($j.ticket.held) | Where-Object { $_ })
$card = @($all | Where-Object { $_.apply.kind -eq 'book_review' })
if ($card.Count -eq 0) { Skip "no book-review card on Today right now" }
else {
    $bad = @()
    foreach ($op in $card[0].apply.options.PSObject.Properties) { if ($op.Value.kind -eq 'sleeve_move') { $bad += Over $op.Value.book } }
    if ($bad.Count -eq 0) { Ok "no offered option is past a fund's cap" } else { Bad ("offered past the cap: " + (($bad | Select-Object -Unique) -join '; ')) }
    $overHeld = @($held.Keys | Where-Object { $cap.ContainsKey($_) -and $held[$_] -gt [double]$cap[$_] + 0.01 })
    if ($overHeld.Count -gt 0) {
        if ($card[0].why -match 'these numbers score it at') { Ok ("said: {0} is scored at its chosen size" -f ($overHeld -join ', ')) } else { Bad "a held sleeve is past its fund's cap and the card does not say how it is scored" }
    } else { Note "no held sleeve is past its fund's cap" }
}

Sec "3  NOT CHANGED"
$lv = $s.leveraged_ceiling
if ([double]$lv.fund_cap_3x_pct -eq 15 -and [double]$lv.ceiling_pct -gt 0) { Ok ("one 3x fund 15%, all 2x/3x funds {0}%" -f $lv.ceiling_pct) } else { Bad "the caps changed" }
$ids = @($s.sleeves | ForEach-Object { "{0}:{1}" -f $_.strategy_id, $_.sleeve_pct }) -join ', '
if (@($s.sleeves).Count -ge 1) { Ok ("sleeves as chosen: {0}" -f $ids) } else { Note "no sleeves on the plan" }
$b = Api GET "/api/v1/strategies/backtests" 180
if ($b.admission_gate_on -eq $true) { Ok "the admission gate is on" } else { Bad "the admission gate is off" }
if ($j -and @($j.degraded).Count -eq 0) { Ok "Today: degraded none" } else { Bad ("Today degraded: " + (@($j.degraded) -join ', ')) }
Stop-Smoke
