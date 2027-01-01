"""When does the agent write first, and when does it stay quiet? Pure functions, invented data."""
from dataclasses import dataclass
from typing import NamedTuple

URGENT, EMERGENCY = 100, 1000  # euros lost each day
QUIET_FROM, QUIET_TO = 22, 8  # hours
NOW, LATER, LOG = "write now", "next summary", "only in the log"


@dataclass(frozen=True)
class Signal:
    id: str
    hour: int
    text: str
    loss_day: int  # euros lost each day if nobody acts
    proposal: str | None = None


class Decision(NamedTuple):
    choice: str  # NOW, LATER or LOG
    why: str


TIRED = dict(id="image-tired", text="people saw the same image 4 times, cost is €41, limit is €30", loss_day=180,
             proposal="two new images, budget from €200 to €160")
SIGNALS = [
    Signal("checkout-down", 3, "the payment page gives an error", 2400, "pause the ads until it works"),
    Signal("promo-rival", 9, "a competitor started a -10% promotion", 60, "show what is included, keep the price"),
    Signal(hour=10, **TIRED),
    Signal(hour=11, **TIRED),
    Signal("ctr-noise", 15, "clicks down 2% since yesterday", 0),
    Signal("stock-low", 23, "6 pairs left of the best seller", 150, "move its budget to the next model"),
]


def decide(s: Signal, said: dict[str, str] | None = None) -> Decision:
    """said: today's choice for each signal. One that waits for the summary can still become urgent."""
    before = (said or {}).get(s.id)
    d = judge(s)
    if before == NOW or before == d.choice == LATER:
        return Decision(LOG, "already said today")
    return d


def judge(s: Signal) -> Decision:
    if not s.proposal or s.loss_day <= 0:
        return Decision(LOG, "nothing to decide")
    night = s.hour >= QUIET_FROM or s.hour < QUIET_TO
    if night and s.loss_day < EMERGENCY:
        return Decision(LATER, "quiet hours, it can wait")
    if s.loss_day >= URGENT:
        return Decision(NOW, f"about €{s.loss_day} lost each day")
    return Decision(LATER, "useful, not urgent")


def day(signals: list[Signal] = SIGNALS) -> list[tuple[Signal, Decision]]:
    """One day of signals, in order."""
    said, out = {}, []
    for s in signals:
        d = decide(s, said)
        if d.choice != LOG:
            said[s.id] = d.choice
        out.append((s, d))
    return out
