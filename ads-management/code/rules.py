"""What the agent proposes for each campaign. Pure functions, invented data."""
from dataclasses import dataclass
from math import ceil, inf

TARGET_CPO = 30
MAX_STEP = 20  # percent: a budget never moves more than this at once


@dataclass(frozen=True)
class Campaign:
    name: str
    day: int  # budget a day
    orders: int  # last 7 days
    seen: float  # times each person saw the ad


@dataclass(frozen=True)
class Advice:
    kind: str  # raise, cut, renew, wait or hold
    day: int
    cpo: float


CAMPAIGNS = [
    Campaign("Search, brand and products", day=200, orders=70, seen=1.4),
    Campaign("Visitors who come back", day=150, orders=21, seen=2.1),
    Campaign("New customers", day=120, orders=27, seen=4.3),
    Campaign("New test", day=20, orders=2, seen=1.1),
]


def advise(c: Campaign) -> Advice:
    spent = c.day * 7
    cpo = spent / c.orders if c.orders else inf
    if spent < 5 * TARGET_CPO:
        return Advice("wait", c.day, cpo)
    if c.seen >= 4:
        return Advice("renew", c.day, cpo)
    if cpo <= 0.8 * TARGET_CPO:
        return Advice("raise", c.day * (100 + MAX_STEP) // 100, cpo)
    if cpo >= 1.2 * TARGET_CPO:
        return Advice("cut", ceil(c.day * (100 - MAX_STEP) / 100), cpo)
    return Advice("hold", c.day, cpo)
