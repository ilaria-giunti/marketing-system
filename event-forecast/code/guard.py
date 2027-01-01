"""The last check before money moves. Plain code, no AI."""
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from event import Snapshot
from propose import Hold, Proposal


@dataclass(frozen=True)
class Policy:
    monthly_cap: float = 24000
    max_daily_increase: float = 0.1  # on total spend
    max_weekly_increase: float = 0.3
    cooldown: timedelta = timedelta(hours=48)
    expiry: timedelta = timedelta(hours=12)
    approvers: frozenset[str] = frozenset({"owner"})


@dataclass(frozen=True)
class State:
    month_spend: float
    total_daily: float  # today, all events
    total_daily_week_ago: float
    stopped: bool = False
    used_proposals: frozenset[str] = frozenset()
    last_budget_change: dict[str, datetime] = field(default_factory=dict)


def guard(p: Proposal, proposal_id: str, created: datetime, s: Snapshot, policy: Policy, state: State,
          now: datetime, approver: str) -> dict[str, bool]:
    """Every check is returned, so a person can see why something was blocked."""
    total = p.total_change
    after = state.total_daily + total
    last = state.last_budget_change.get(s.id)
    # what the seats left can pay back
    event_cap = s.seats * s.ticket_price * s.margin
    return {
        "has_action": not isinstance(p, Hold),
        "running": not state.stopped,
        "approver": approver in policy.approvers,
        "fresh": timedelta(0) <= now - created <= policy.expiry,
        "once": proposal_id not in state.used_proposals,
        "cooldown": p.event_change <= 0 or last is None or now - last >= policy.cooldown,
        "daily": total <= state.total_daily * policy.max_daily_increase,
        "weekly": total <= 0 or after <= state.total_daily_week_ago * (1 + policy.max_weekly_increase),
        # cutting spend is always allowed, even over the cap
        "monthly": total < 0 or state.month_spend + max(0, after) * p.days <= policy.monthly_cap,
        "event_cap": max(0, p.event_change) * p.days <= event_cap,
    }
