"""Looks everywhere, returns only what is large, unlikely to be chance, and worth money."""
from dataclasses import dataclass
from math import log, sqrt

from shop import DIMS, Filter, Shop, metric

NOW, BASE, PLAN = 4, 8, 6  # weeks: the recent ones, the ones before, the ones to plan
Z = 3.5  # 32 comparisons at once: a low bar would invent problems
MIN_ORDERS = 50
# Share of the loss an action usually wins back. An assumption: impact.py is where it gets checked.
RECOVERY = {"low": 0.3, "mid": 0.5, "high": 0.7}
# 6% extra spread per week: real shops move more than pure chance
EXTRA = 0.06 ** 2 * (1 / NOW + 1 / BASE)


@dataclass(frozen=True)
class Advice:
    kind: str  # returns, conversion or cpo
    where: Filter
    now: float
    before: float
    loss: float  # euros of margin lost in the last 4 weeks against the earlier level

    @property
    def id(self) -> str:
        return "-".join([self.kind, *(v for values in self.where.values() for v in values)])

    @property
    def gain(self) -> dict[str, int]:
        """Euros an action can win back over the next 6 weeks."""
        return {level: round(self.loss * part * PLAN / NOW) for level, part in RECOVERY.items()}


def drift(a: int, n: int, b: int, m: int) -> float:
    """How unusual is a/n against b/m, in standard errors."""
    p = (a + b) / (n + m)
    if p in (0, 1):  # all or none, in both periods: nothing moved
        return 0
    return (a / n - b / m) / sqrt(p * (1 - p) * (1 / n + 1 / m) + p ** 2 * EXTRA)


def recommend(shop: Shop) -> list[Advice]:
    """Largest loss first."""
    end, mid = shop.weeks, shop.weeks - NOW
    out = []

    def periods(where: Filter):
        return shop.totals(where, mid, end), shop.totals(where, mid - BASE, mid)

    for category in DIMS["category"]:
        for country in DIMS["country"]:
            where = {"category": [category], "country": [country]}
            a, b = periods(where)
            if min(a.orders, b.orders) < MIN_ORDERS:
                continue
            earned = a.revenue / a.orders * shop.margin  # margin, so lost sales and ad costs can be compared
            now, before = a.returned / a.orders, b.returned / b.orders
            if drift(a.returned, a.orders, b.returned, b.orders) > Z:
                out.append(Advice("returns", where, now, before, (now - before) * a.orders * earned))
            now, before = a.orders / a.sessions, b.orders / b.sessions
            if drift(a.orders, a.sessions, b.orders, b.sessions) < -Z:
                out.append(Advice("conversion", where, now, before, (before - now) * a.sessions * earned))

    for channel in ("google", "meta"):
        for category in DIMS["category"]:
            where = {"channel": [channel], "category": [category]}
            a, b = periods(where)
            now, before = metric(a, "cpo"), metric(b, "cpo")
            if now is None or before is None or a.orders < MIN_ORDERS:
                continue
            z = log(now / before) / sqrt(1 / a.orders + 1 / b.orders + EXTRA)
            if z > Z and now > a.revenue / a.orders * shop.margin:  # over the break-even cost
                out.append(Advice("cpo", where, now, before, a.spend - a.orders * before))
    return sorted(out, key=lambda x: -x.loss)
