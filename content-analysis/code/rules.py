"""What to scale, stop or test more, for one goal at a time. Pure functions, invented data."""
from typing import NamedTuple

IMAGES = ["Product alone", "Shoe in use", "Customer review"]
PEOPLE = ["Bargain hunters", "Commuters", "Runners"]
# (views, clicks, sales) for each image (row) and audience (column)
RESULTS = [
    [(20000, 620, 12), (20000, 380, 34), (20000, 240, 16)],
    [(20000, 260, 18), (20000, 300, 41), (20000, 420, 55)],
    [(20000, 180, 6), (20000, 210, 9), (2000, 70, 9)],
]
ENOUGH = 10000  # views
GOALS = {"clicks": 1, "sales": 2}


class Cell(NamedTuple):
    image: str
    people: str
    views: int
    rate: float


class Plan(NamedTuple):
    scale: Cell
    stop: Cell
    test: list[Cell]


def plan(goal: str) -> Plan:
    """Cells with few views are tested more, even when they look best."""
    column = GOALS[goal]
    cells = [Cell(image, people, result[0], result[column] / result[0])
             for image, row in zip(IMAGES, RESULTS) for people, result in zip(PEOPLE, row)]
    sure = [c for c in cells if c.views >= ENOUGH]
    return Plan(scale=max(sure, key=lambda c: c.rate), stop=min(sure, key=lambda c: c.rate),
                test=[c for c in cells if c.views < ENOUGH])
