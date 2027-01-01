"""What a competitor changed since the last check, and a possible answer. Pure functions, invented data."""
from dataclasses import dataclass
from typing import NamedTuple


class Promo(NamedTuple):
    name: str
    percent: int
    days: int


@dataclass(frozen=True)
class Offer:
    trip: str
    price: int
    deposit: int
    promo: Promo | None = None

    @property
    def final_price(self) -> int:
        """What the customer pays, promotion included."""
        return round(self.price * (1 - (self.promo.percent if self.promo else 0) / 100))


class Move(NamedTuple):
    trip: str
    kind: str
    text: str
    answer: str


US = [Offer("japan", 2400, 200), Offer("iceland", 1690, 200), Offer("peru", 2190, 200)]
# The competitor's offers, as read at each check.
CHECKS = [
    [Offer("japan", 2450, 200), Offer("iceland", 1700, 200), Offer("peru", 2200, 200)],
    [Offer("japan", 2450, 200, Promo("Spring sale", 10, 3)), Offer("iceland", 1700, 99), Offer("peru", 2200, 200)],
    [Offer("japan", 2450, 200), Offer("iceland", 1700, 99), Offer("peru", 2070, 200), Offer("jordan", 1390, 99)],
]


def compare(was: Offer | None, now: Offer, ours: Offer | None) -> list[Move]:
    out = []

    def say(kind, text, answer):
        out.append(Move(now.trip, kind, text, answer))

    if not was:
        say("new trip", f"on sale at €{now.final_price}",
            "compare dates and services" if ours else "we do not sell it: check the demand first")
    if not ours:
        return out

    before = was.promo if was else None
    gap = ours.final_price - now.final_price  # always on what the customer pays
    started = now.promo and (not before or now.promo.name != before.name)
    if started or (now.promo and now.promo.percent != before.percent):
        say("promo started" if started else "promo changed",
            f'"{now.promo.name}", -{now.promo.percent}% for {now.promo.days} days, final price €{now.final_price}',
            f"€{gap} under us, but it ends soon: show what is included, do not cut the price" if gap > 0
            else "not under our price: no action")
    if before and not now.promo:
        say("promo ended", f'"{before.name}" is over', "stop the answer to it, and check our bookings in those days")
    if was and now.price != was.price and gap > 0:
        say("price", f"€{was.price} to €{now.price}, €{gap} under us",
            "check dates and services before you answer")
    if was and now.deposit < was.deposit and now.deposit < ours.deposit:
        say("deposit", f"€{was.deposit} to €{now.deposit}, ours is €{ours.deposit}",
            "test a smaller deposit: it does not touch the margin")
    return out


def moves(before: list[Offer], after: list[Offer], us: list[Offer] = US) -> list[Move]:
    was, ours = {o.trip: o for o in before}, {o.trip: o for o in us}
    return [m for now in after for m in compare(was.get(now.trip), now, ours.get(now.trip))]
