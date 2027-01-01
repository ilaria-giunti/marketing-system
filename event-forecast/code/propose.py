"""One proposal for one event. A person decides."""
from dataclasses import dataclass

from diagnose import Diagnosis
from event import Range, Snapshot

# The next euro buys less than the average euro. These factors are an assumption, not a measurement:
# only an experiment such as a geo test can tell the real one.
BEST, LIKELY, WORST = 1, 1.25, 1.6


@dataclass(frozen=True)
class Proposal:
    event_id: str
    days: int

    @property
    def event_change(self) -> int:
        """Change in euros a day for this event."""
        return 0

    @property
    def total_change(self) -> int:
        """Change in euros a day for the whole account."""
        return 0


@dataclass(frozen=True)
class Hold(Proposal):
    reason: str  # on_track, insufficient_data, demand, no_seats, cpo_too_high or no_budget_to_move


@dataclass(frozen=True)
class StopAds(Proposal):
    saved_per_day: int

    @property
    def event_change(self) -> int:
        return -self.saved_per_day

    total_change = event_change


@dataclass(frozen=True)
class FixStep(Proposal):
    step: str
    extra_tickets: Range
    pause_id: str | None  # a sold-out event that still spends
    pause_per_day: int
    spent_anyway_euros: int  # what the same money would buy in ads, before the fix
    spent_anyway_tickets: int

    @property
    def total_change(self) -> int:
        return -self.pause_per_day


@dataclass(frozen=True)
class ShiftBudget(Proposal):
    from_id: str
    per_day: int
    extra_tickets: Range
    marginal_cpo: float
    max_cpo: float

    @property
    def event_change(self) -> int:
        return self.per_day


def up_to(seats: int, low: float, mid: float, high: float) -> Range:
    """Never promise more tickets than there are seats."""
    return Range(*(round(min(x, seats)) for x in (low, mid, high)))


def propose(s: Snapshot, d: Diagnosis, donor: Snapshot | None = None) -> Proposal:
    days = max(0, min(7, s.lead))
    if d.status == "sold_out":
        return StopAds(s.id, days, s.daily_spend) if s.daily_spend else Hold(s.id, days, "no_seats")
    if d.status == "insufficient_data":
        return Hold(s.id, days, "insufficient_data")
    if d.status != "behind" or not days:
        return Hold(s.id, days, "on_track")

    free = donor.daily_spend if donor and donor.id != s.id and donor.sold_out else 0

    def tickets(euros: float, factor: float) -> float:
        return euros / (d.tree.cpo * factor) * s.tickets_per_order

    if d.cause == "funnel":
        step = next(x for x in d.steps if x.name == d.bottleneck)
        # a fix takes about one day
        reachable = s.expected_next_7 * days / 7 * (days - 1) / days

        def gain(target: float) -> float:
            return max(0, reachable * (target - step.value) / step.normal)

        full = gain(step.normal)
        euros = (free or s.daily_spend * 0.1) * days
        return FixStep(
            s.id, days, step.name, up_to(s.seats, min(gain(step.low), full), full, full * 1.15),
            pause_id=donor.id if free else None, pause_per_day=free,
            spent_anyway_euros=round(euros), spent_anyway_tickets=round(min(tickets(euros, LIKELY), s.seats)))
    if d.cause == "demand":
        return Hold(s.id, days, "demand")
    if not free:
        return Hold(s.id, days, "no_budget_to_move")

    marginal_cpo, max_cpo = d.tree.cpo * LIKELY, d.tree.revenue_per_order * s.margin
    if marginal_cpo > max_cpo:
        return Hold(s.id, days, "cpo_too_high")
    extra = up_to(s.seats, *(tickets(free * days, factor) for factor in (WORST, LIKELY, BEST)))
    return ShiftBudget(s.id, days, donor.id, free, extra, marginal_cpo, max_cpo)
