"""Is the night behind, and where were the tickets lost?"""
from dataclasses import dataclass, field
from math import floor, log

from event import AdsWindow, Snapshot

# (low, high) for a good funnel. None: no upper limit.
BENCHMARKS = {"view": (0.35, 0.5), "cart": (0.07, 0.15), "checkout": (0.5, 0.7), "purchase": (0.2, None)}
LOSSES = ("traffic", *BENCHMARKS, "demand")
MIN_CLICKS, MIN_CHECKOUTS = 200, 20
NOISE = 0.9  # a step has to lose more than 10% to count as worse


@dataclass(frozen=True)
class Step:
    name: str
    value: float
    before: float
    low: float

    @property
    def normal(self) -> float:
        """With no earlier data, the benchmark is the reference."""
        return self.before or self.low


@dataclass(frozen=True)
class Tree:
    """ROAS = revenue per order / CPO. CPO = CPC / CR. CPC = CPM / (1000 x CTR)."""
    cpm: float
    ctr: float
    cpc: float
    cr: float
    cpo: float
    revenue_per_order: float
    roas: float


@dataclass(frozen=True)
class Diagnosis:
    status: str  # sold_out, insufficient_data, behind, on_track or ahead
    steps: list[Step]
    tree: Tree | None = None
    gap: int = 0  # expected minus sold, never negative
    cause: str | None = None  # funnel, traffic or demand
    bottleneck: str | None = None
    lost: dict[str, int] = field(default_factory=lambda: dict.fromkeys(LOSSES, 0))  # adds up to gap


def ratio(a: float, b: float) -> float:
    return a / b if b > 0 else 0


def rates(w: AdsWindow) -> dict[str, float]:
    return {"view": ratio(w.views, w.clicks), "cart": ratio(w.carts, w.views),
            "checkout": ratio(w.checkouts, w.carts), "purchase": ratio(w.orders, w.checkouts)}


def split(total: int, weights: dict[str, float]) -> dict[str, int]:
    """Split a whole number by weight. The parts always add up to the total."""
    weight = sum(weights.values())
    if weight <= 0 or total <= 0:
        return dict.fromkeys(weights, 0)
    exact = {k: total * w / weight for k, w in weights.items()}
    out = {k: floor(v) for k, v in exact.items()}
    left = total - sum(out.values())
    for k in sorted(exact, key=lambda k: -(exact[k] % 1))[:left]:
        out[k] += 1
    return out


def cost_tree(s: Snapshot) -> Tree:
    a, revenue_per_order = s.ads, s.ticket_price * s.tickets_per_order
    cpo = a.spend / a.orders
    return Tree(cpm=a.spend / a.impressions * 1000, ctr=a.clicks / a.impressions, cpc=a.spend / a.clicks,
                cr=a.orders / a.clicks, cpo=cpo, revenue_per_order=revenue_per_order, roas=revenue_per_order / cpo)


def loss_weights(s: Snapshot, steps: list[Step]) -> dict[str, float]:
    weights, funnel = dict.fromkeys(LOSSES, 0.0), 1.0
    for step in steps:
        change = ratio(step.value, step.normal)
        if change < NOISE:
            funnel *= change
            weights[step.name] = -log(max(change, 0.01))
    expected = sum(c.expected for c in s.channels)
    for c in s.channels:
        # what the channel lost on top of the funnel problem, which every channel shares
        own = ratio(ratio(c.sold, c.expected), funnel)
        if own < NOISE:
            weights["traffic" if c.id == "ads" else "demand"] = -log(max(own, 0.01)) * c.expected / expected
    if not any(weights.values()):
        weights["demand"] = 1  # behind for a reason these data do not show
    return weights


def diagnose(s: Snapshot) -> Diagnosis:
    now, before = rates(s.ads), rates(s.ads_before)
    steps = [Step(name, now[name], before[name], low) for name, (low, _) in BENCHMARKS.items()]
    if s.sold_out:
        return Diagnosis("sold_out", steps)
    if s.ads.clicks < MIN_CLICKS or s.ads.checkouts < MIN_CHECKOUTS or s.ads.orders < 1:
        return Diagnosis("insufficient_data", steps)
    tree = cost_tree(s)
    # Night events sell late, so being under the line is normal. Only leaving the range is a signal.
    if s.sold >= s.expected.low:
        return Diagnosis("ahead" if s.sold > s.expected.high else "on_track", steps, tree)

    gap = s.expected.mid - s.sold
    lost = split(gap, loss_weights(s, steps))
    by_cause = {"funnel": sum(lost[name] for name in BENCHMARKS), "traffic": lost["traffic"], "demand": lost["demand"]}
    cause = max(by_cause, key=by_cause.get)
    bottleneck = None
    if cause == "funnel":
        # Of the steps that lost tickets, the one furthest under its benchmark, not the one with the lowest rate.
        under = [x for x in steps if lost[x.name] and x.value < x.low]
        bottleneck = min(under, key=lambda x: x.value / x.low).name if under else max(BENCHMARKS, key=lost.get)
    return Diagnosis("behind", steps, tree, gap, cause, bottleneck, lost)
