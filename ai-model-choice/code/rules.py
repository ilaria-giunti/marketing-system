"""The cheapest AI model that is good enough for a task. Pure functions, invented data."""
from typing import NamedTuple


class Model(NamedTuple):
    name: str
    quality: int
    cost: int
    seconds: int


MODELS = [Model("small", 6, 1, 2), Model("medium", 8, 5, 6), Model("large", 10, 20, 25)]
NEEDS = {"translate": 5, "subject": 7, "contract": 9}


def cheapest(need: int) -> Model:
    """The cheapest model that is good enough. Error if no model is."""
    good = [m for m in MODELS if m.quality >= need]
    if not good:
        raise ValueError(f"no model has quality {need}")
    return min(good, key=lambda m: m.cost)
