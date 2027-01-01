"""Did an action work? Before and after is not enough: season moves everything.

So the same product in the other countries is the comparison.
Assumption: without the action, both would have moved together.
"""
from math import exp, log, sqrt
from statistics import mean, variance
from typing import NamedTuple

from shop import DIMS, Action, Shop, Totals

BEFORE = 8  # weeks


class Range(NamedTuple):
    low: float
    mid: float
    high: float


class Impact(NamedTuple):
    verdict: str  # reached, below, unclear, worse or running
    weeks_seen: int
    effect: Range | None = None  # relative change against the other countries
    euros: Range | None = None
    expected_euros: int | None = None


def kpi(t: Totals, name: str) -> float:
    """What moves: the share of orders sent back, or money kept for each visit."""
    a, b = (t.returned, t.orders) if name == "returns" else (t.revenue, t.sessions)
    return a / b if b else 0


def impact(shop: Shop, a: Action) -> Impact:
    others = [c for c in DIMS["country"] if c != a.country]
    end = min(a.start + a.weeks, shop.weeks)

    if a.start >= shop.weeks:
        return Impact("running", 0)

    def gap(week: int) -> float | None:
        """How far the country is from the others, in one week."""
        treated, control = (kpi(shop.totals({"category": [a.category], "country": c}, week, week + 1), a.kpi)
                            for c in ([a.country], others))
        return log(treated / control) if treated and control else None

    before = [gap(w) for w in range(max(0, a.start - BEFORE), a.start)]
    after = [gap(w) for w in range(a.start, end)]
    if not before or None in before + after:  # nothing to compare with
        return Impact("unclear", end - a.start)
    change = mean(after) - mean(before)
    free = len(before) + len(after) - 2
    spread = sum((len(g) - 1) * variance(g) for g in (before, after) if len(g) > 1) / max(1, free)
    half = 1.78 * sqrt(spread * (1 / len(before) + 1 / len(after)))  # about 90%
    effect = Range(*(exp(change + d) - 1 for d in (-half, 0, half)))

    seen = shop.totals({"category": [a.category], "country": [a.country]}, a.start, end)
    without = kpi(seen, a.kpi) / (1 + effect.mid)  # where the number would be with no effect
    # fewer returns is money kept
    size = -seen.revenue if a.kpi == "returns" else seen.sessions
    money = [round(without * e * size) for e in effect]
    euros = Range(min(money), money[1], max(money))
    expected = round(without * a.expected * size)

    if end < a.start + a.weeks:
        verdict = "running"
    elif euros.high < 0:
        verdict = "worse"
    elif euros.low <= 0:
        verdict = "unclear"
    else:
        verdict = "reached" if euros.mid >= 0.8 * expected else "below"
    return Impact(verdict, end - a.start, effect, euros, expected)
