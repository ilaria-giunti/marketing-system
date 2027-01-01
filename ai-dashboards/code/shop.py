"""The shop data in SQLite, and the numbers that can be read from it."""
import json
import sqlite3
import weakref
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).parent
SCHEMA = (HERE / "schema.sql").read_text()
TOTALS = (HERE / "totals.sql").read_text()
DIMS = {
    "channel": ["google", "meta", "email", "direct"],
    "category": ["dresses", "knitwear", "shoes", "bags"],
    "country": ["italy", "germany", "france"],
}
Filter = dict[str, list[str]]  # for example {"country": ["italy", "germany"]}


@dataclass(frozen=True)
class Action:
    """An action the team took on one category in one country."""
    id: str
    category: str
    country: str
    start: int  # week
    weeks: int
    kpi: str  # "value" or "returns"
    expected: float


class Totals(NamedTuple):
    sessions: int
    orders: int
    revenue: int
    returned: int
    spend: int
    paid_orders: int
    paid_revenue: int


class Shop:
    def __init__(self, weeks: int, margin: float, rows: list[tuple], actions: list[Action]):
        """rows: week, positions in DIMS of channel, category and country, then the five numbers of schema.sql."""
        self.weeks, self.margin, self.actions = weeks, margin, actions
        self.db = sqlite3.connect(":memory:")
        weakref.finalize(self, self.db.close)
        self.db.executescript(SCHEMA)
        self.db.executemany("INSERT INTO sales VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (
            (week, DIMS["channel"][ch], DIMS["category"][ca], DIMS["country"][co], *numbers)
            for week, ch, ca, co, *numbers in rows))

    def totals(self, where: Filter, start: int, end: int) -> Totals:
        """Sums from week start to the week before end."""
        tests, values = ["week >= ?", "week < ?"], [start, end]
        for dim, allowed in where.items():
            if dim not in DIMS:  # a column name cannot be a parameter, so it must be a known one
                raise ValueError(f"unknown column: {dim}")
            tests.append(f"{dim} IN ({', '.join('?' * len(allowed))})")
            values += allowed
        return Totals(*self.db.execute(TOTALS.format(where=" AND ".join(tests)), values).fetchone())


def load(path: Path = HERE / "shop.json") -> Shop:
    data = json.loads(path.read_text())
    return Shop(data["weeks"], data["margin"], data["rows"], [Action(**a) for a in data["actions"]])


def metric(t: Totals, name: str) -> float | None:
    """None means "cannot be calculated", for example ad cost for email. Never a silent zero."""
    ratios = {
        "conversion": (t.orders, t.sessions),
        "aov": (t.revenue, t.orders),
        "returns": (t.returned, t.orders),
        "cpo": (t.spend, t.paid_orders),
        "roas": (t.paid_revenue, t.spend),
    }
    if name not in ratios:
        return getattr(t, name)
    a, b = ratios[name]
    return a / b if b else None
