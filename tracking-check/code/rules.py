"""Where the tracking breaks. Pure functions, invented data."""
from itertools import pairwise

STEPS = ["site", "tag manager", "Google Analytics"]
# The country of the same four orders, as each step of the tracking sees it.
ORDERS = [("DE", "IT", "IT"), ("FR", "IT", "IT"), ("IT", "IT", "IT"), ("ES", "IT", "IT")]


def first_break(orders: list[tuple[str, ...]]) -> int | None:
    """First step whose output differs from its input, or None."""
    by_step = list(zip(*orders))
    return next((i for i, (before, after) in enumerate(pairwise(by_step), start=1) if before != after), None)
