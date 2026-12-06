"""Every sell leg an Accept writes carries its signed gain (PR 176.1).

The year's tax account (`tax_account.settle`) nets losses against gains; a sale
whose leg has no `gain_ils` is read back from its tax, which is right for a gain
and ZERO for a loss -- so a loss written without its gain silently stops
offsetting. Twelve handlers build sell legs by hand; this reads them all.

A sell leg is a dict literal in `app/services` with the keys "ticker",
"shares" and "tax_ils" (a card estimate has no "shares"+"tax_ils" pair).
"""
import ast
from pathlib import Path

ROOT = Path("app/services")


def _keys(node: ast.Dict) -> set:
    return {k.value for k in node.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)}


def test_every_sell_leg_literal_has_gain_ils():
    missing = []
    for path in sorted(ROOT.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                ks = _keys(node)
                # `**leg` spreads (the rebalance plan) keep the spread's keys.
                if {"shares", "tax_ils"} <= ks and ("ticker" in ks or None in node.keys) \
                        and "gain_ils" not in ks:
                    missing.append(f"{path}:{node.lineno}")
    assert not missing, "sell legs without gain_ils: " + ", ".join(missing)


def test_the_guard_sees_a_leg_without_a_gain():
    leg = ast.parse('x = {"ticker": "V", "shares": 1.0, "tax_ils": 2.0}').body[0].value
    assert {"shares", "tax_ils"} <= _keys(leg) and "gain_ils" not in _keys(leg)
