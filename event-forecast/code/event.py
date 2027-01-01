"""What is known about one event today, read from club.json."""
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AdsWindow:
    days: int = 0
    spend: float = 0
    impressions: int = 0
    clicks: int = 0
    views: int = 0
    carts: int = 0
    checkouts: int = 0
    orders: int = 0


@dataclass(frozen=True)
class Range:
    low: float
    mid: float
    high: float


@dataclass(frozen=True)
class Channel:
    id: str  # "ads" or "other"
    sold: int
    expected: int


@dataclass(frozen=True)
class Snapshot:
    id: str
    name: str
    capacity: int
    sold: int
    lead: int  # days to go
    expected: Range
    expected_next_7: int  # tickets a normal night sells in the next 7 days
    ticket_price: float
    margin: float  # contribution margin, 0 to 1
    tickets_per_order: float
    daily_spend: int
    ads: AdsWindow
    ads_before: AdsWindow
    channels: tuple[Channel, ...] = ()

    @property
    def seats(self) -> int:
        return self.capacity - self.sold

    @property
    def sold_out(self) -> bool:
        return self.seats <= 0


def load(path: Path = Path(__file__).parent / "club.json") -> dict:
    return json.loads(path.read_text())


def snapshot(club: dict, story: str) -> Snapshot:
    """story: "checkout" (a broken payment step) or "traffic" (too few visits)."""
    event, s = club["event"], club["scenarios"][story]
    path = {p["lead"]: p for p in club["expected"]}
    today, next_week = path[event["lead"]], path[max(0, event["lead"] - 7)]
    ads = AdsWindow(**s["ads"])
    return Snapshot(
        id=event["id"], name=event["name"], capacity=event["capacity"], sold=s["curve"][-1], lead=event["lead"],
        expected=Range(today["low"], today["mid"], today["high"]), expected_next_7=next_week["mid"] - today["mid"],
        ticket_price=event["ticketPrice"], margin=event["margin"], tickets_per_order=event["ticketsPerOrder"],
        daily_spend=round(ads.spend / ads.days), ads=ads, ads_before=AdsWindow(**s["adsBefore"]),
        channels=tuple(Channel(**c) for c in s["channels"]))


def donor(club: dict) -> Snapshot:
    """The sold-out night that still spends on ads."""
    event, d = club["event"], club["donor"]
    return Snapshot(
        id=d["id"], name=d["name"], capacity=d["capacity"], sold=d["sold"], lead=d["lead"],
        expected=Range(0, 0, 0), expected_next_7=0,
        ticket_price=event["ticketPrice"], margin=event["margin"], tickets_per_order=event["ticketsPerOrder"],
        daily_spend=d["dailySpend"], ads=AdsWindow(days=7, spend=d["dailySpend"] * 7), ads_before=AdsWindow())


def pace(s: Snapshot) -> float:
    """Recent sales against a normal night. 1 means normal speed."""
    expected = sum(c.expected for c in s.channels)
    return min(1, sum(c.sold for c in s.channels) / expected) if expected else 1


def if_nothing_changes(s: Snapshot) -> int:
    """Tickets sold in 7 days if nobody acts and sales keep today's speed."""
    return min(s.capacity, round(s.sold + s.expected_next_7 * pace(s)))
