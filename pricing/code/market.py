"""Six invented tires, and the rules that move one ad budget between them."""
from dataclasses import dataclass

# example thresholds
MIN_ORDERS, BAND, STEP = 15, 0.15, 0.2


@dataclass(frozen=True)
class Tire:
    name: str
    size: str
    price: int
    market: int  # what the others ask
    orders: int
    base: float  # sales for each ad euro when our price equals the market price
    start: int  # ad euros a day


@dataclass(frozen=True)
class Promo:
    """A competitor lowers the price of one tire."""
    tire: int
    cut: float


TIRES = [
    Tire("Norvik", "205/55 R16", price=72, market=80, orders=96, base=4.5, start=80),
    Tire("Alta", "195/65 R15", price=61, market=66, orders=64, base=4.4, start=70),
    Tire("Corsa", "225/45 R17", price=94, market=95, orders=71, base=4.5, start=110),
    Tire("Terra", "215/60 R17", price=109, market=99, orders=62, base=4.4, start=150),
    Tire("Lumen", "225/40 R18", price=118, market=104, orders=58, base=4.6, start=190),
    Tire("Passo", "235/35 R19", price=149, market=151, orders=6, base=4.6, start=40),
]
START = [t.start for t in TIRES]


def others(i: int, promo: Promo | None = None) -> float:
    return TIRES[i].market * (1 - promo.cut if promo and promo.tire == i else 1)


def roas(i: int, budget: float, promo: Promo | None = None) -> float:
    """Sales for each ad euro. Assumptions: buyers compare prices, and each extra euro returns a little less."""
    t = TIRES[i]
    return t.base * (others(i, promo) / t.price) ** 4 * (budget / t.start) ** -0.3


def sales(budgets: list[float], promo: Promo | None = None) -> float:
    return sum(b * roas(i, b, promo) for i, b in enumerate(budgets))


def decide(budgets: list[float], promo: Promo | None = None) -> list[str]:
    """One decision for each tire, against the average of all: raise, cut, hold or few (too few orders)."""
    average = sales(budgets, promo) / sum(budgets)
    out = []
    for i, tire in enumerate(TIRES):
        against = roas(i, budgets[i], promo) / average
        if tire.orders < MIN_ORDERS:
            out.append("few")
        elif abs(against - 1) < BAND:
            out.append("hold")
        else:
            out.append("raise" if against > 1 else "cut")
    return out


def next_round(budgets: list[float], promo: Promo | None = None) -> list[float]:
    """What the cuts free is exactly what the raises get, so the total stays the same."""
    decisions = decide(budgets, promo)
    room = {kind: sum(b * STEP for b, d in zip(budgets, decisions) if d == kind) for kind in ("raise", "cut")}
    moved = min(room.values())
    sign = {"raise": 1, "cut": -1}
    return [b + sign[d] * b * STEP * moved / room[d] if d in sign else b for b, d in zip(budgets, decisions)]


def play(budgets: list[float], rounds: int, promo: Promo | None = None) -> list[list[float]]:
    """Budgets after each round, starting from the given ones."""
    out = [budgets]
    for _ in range(rounds):
        out.append(next_round(out[-1], promo))
    return out
