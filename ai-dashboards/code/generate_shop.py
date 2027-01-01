"""Invented sales for a fictional fashion shop. Only this file knows what really happened.

Run it to write shop.json again: python3 ai-dashboards/code/generate_shop.py
"""
import json
from collections.abc import Iterator
from dataclasses import asdict
from math import cos, exp, floor, log, pi, sin, sqrt

from shop import DIMS, HERE, Action, Shop

WEEKS, MARGIN, SEED = 30, 0.38, 20270102
ACTIONS = [
    Action("reviews", "bags", "germany", start=10, weeks=6, kpi="value", expected=0.12),
    Action("sizes", "dresses", "italy", start=12, weeks=6, kpi="returns", expected=-0.22),
    Action("bundle", "knitwear", "france", start=15, weeks=6, kpi="value", expected=0.18),
    Action("welcome", "shoes", "italy", start=17, weeks=6, kpi="value", expected=0.3),
    Action("speed", "dresses", "germany", start=27, weeks=6, kpi="value", expected=0.1),
]
VISITS = {"google": 2600, "meta": 3100, "email": 1100, "direct": 1300}
CONVERTS = {"google": 0.027, "meta": 0.019, "email": 0.041, "direct": 0.034}
CLICK_COST = {"google": 0.62, "meta": 0.44}
PRICE = {"dresses": 118, "knitwear": 96, "shoes": 142, "bags": 171}
SENT_BACK = {"dresses": 0.27, "knitwear": 0.17, "shoes": 0.25, "bags": 0.09}
SIZE = {"italy": 1, "germany": 0.78, "france": 0.62}


def mulberry32(seed: int) -> Iterator[float]:
    """A small random generator that gives the same numbers in every language: the website uses the same data."""
    mask, a = 0xFFFFFFFF, seed
    while True:
        a = (a + 0x6D2B79F5) & mask
        t = (a ^ (a >> 15)) * (1 | a) & mask
        t ^= (t + (t ^ (t >> 7)) * (61 | t)) & mask
        yield (t ^ (t >> 14)) / 2 ** 32


def half_up(x: float) -> int:
    return floor(x + 0.5)


def make_rows(seed: int, quiet: bool = False) -> list[tuple[int, ...]]:
    """quiet: no problems and no effects, to check that the analysis stays silent."""
    numbers = mulberry32(seed)

    def gauss() -> float:
        return sqrt(-2 * log(1 - next(numbers))) * cos(2 * pi * next(numbers))

    def draw(mean: float) -> int:
        return max(0, half_up(mean + sqrt(mean) * gauss()))

    rows = []
    for week in range(WEEKS):
        season = 1 + 0.16 * sin(week / WEEKS * 2 * pi)
        for ca, category in enumerate(DIMS["category"]):
            for co, country in enumerate(DIMS["country"]):
                mood = exp(0.03 * gauss())  # what moves a whole segment in a week
                change = {} if quiet else what_happened(week, category, country)
                for ch, channel in enumerate(DIMS["channel"]):
                    converts = CONVERTS[channel] * mood * change.get("converts", 1)
                    price = PRICE[category] * change.get("price", 1)
                    sent_back = SENT_BACK[category] * (1.25 if country == "germany" else 1) * change.get("sent_back", 1)
                    click = CLICK_COST.get(channel, 0) * (change.get("meta_click", 1) if channel == "meta" else 1)

                    sessions = draw(VISITS[channel] * SIZE[country] * season)
                    orders = min(sessions, draw(sessions * converts))
                    returned = min(orders, draw(orders * sent_back))
                    revenue = half_up(orders * price * (1 + 0.02 * gauss()))
                    rows.append((week, ch, ca, co, sessions, orders, revenue, returned, half_up(sessions * click)))
    return rows


def what_happened(week: int, category: str, country: str) -> dict[str, float]:
    """The truth: effects of the actions, and three problems in the last 4 weeks. "reviews" does nothing on purpose."""
    effects = {
        "sizes": {"sent_back": 0.74},
        "bundle": {"converts": 1.06, "price": 1.15},
        "welcome": {"converts": 1.24, "price": 0.9},
        "speed": {"converts": 1.07},
    }
    out: dict[str, float] = {}
    for a in ACTIONS:
        if (a.category, a.country) == (category, country) and week >= a.start:
            out |= effects.get(a.id, {})
    if week >= WEEKS - 4:
        if (category, country) == ("shoes", "germany"):
            out["sent_back"] = 1.55
        if (category, country) == ("bags", "france"):
            out["converts"] = 0.6
        if category == "knitwear":
            out["meta_click"] = 2.1
    return out


def make_shop(seed: int = SEED, quiet: bool = False) -> Shop:
    return Shop(WEEKS, MARGIN, make_rows(seed, quiet), ACTIONS)


def as_json() -> str:
    data = {"weeks": WEEKS, "margin": MARGIN, "rows": make_rows(SEED), "actions": [asdict(a) for a in ACTIONS]}
    return json.dumps(data, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    (HERE / "shop.json").write_text(as_json())
    print("shop.json written")
