"""What changed between two versions of the travel catalog. Pure functions, invented data."""
from typing import NamedTuple


class Trip(NamedTuple):
    name: str
    price: int
    seats: int
    rival: int  # the competitor's price


class Change(NamedTuple):
    trip: str
    kind: str  # new, soldout, back, rival or gone
    by: int = 0  # euros a competitor is under us


# The same page, read once an hour.
HOURS = [
    [Trip("japan", 2400, 6, 2450), Trip("iceland", 1690, 2, 1700), Trip("peru", 2190, 9, 2200)],
    [Trip("japan", 2400, 5, 2450), Trip("iceland", 1690, 0, 1700), Trip("peru", 2190, 9, 2200)],
    [Trip("japan", 2400, 5, 2450), Trip("iceland", 1690, 0, 1700), Trip("peru", 2190, 8, 2070), Trip("jordan", 1490, 12, 1550)],
    [Trip("japan", 2400, 5, 2450), Trip("iceland", 1690, 3, 1700), Trip("peru", 2190, 8, 2070), Trip("jordan", 1490, 11, 1390)],
]


def changes(before: list[Trip], after: list[Trip]) -> list[Change]:
    old = {t.name: t for t in before}
    out = []
    for now in after:
        was = old.get(now.name)
        if not was:
            out.append(Change(now.name, "new"))
            if not now.seats:
                out.append(Change(now.name, "soldout"))
            continue
        if was.seats and not now.seats:
            out.append(Change(now.name, "soldout"))
        if now.seats and not was.seats:
            out.append(Change(now.name, "back"))
        if was.rival >= was.price and now.rival < now.price:
            out.append(Change(now.name, "rival", now.price - now.rival))
    here = {t.name for t in after}
    return out + [Change(name, "gone") for name in old if name not in here]
