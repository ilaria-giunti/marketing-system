from diagnose import diagnose
from event import donor, load, snapshot
from propose import FixStep, ShiftBudget, propose

club = load()
for story in club["scenarios"]:
    night = snapshot(club, story)
    d = diagnose(night)
    p = propose(night, d, donor(club))
    print(f'Story "{story}": {night.sold} tickets sold, {night.expected.mid} expected, {night.lead} days to go')
    print(f"  status: {d.status}, tickets missing: {d.gap}")
    print("  where:  " + ", ".join(f"{k} {n}" for k, n in d.lost.items() if n))
    if isinstance(p, FixStep):
        print(f"  action: fix_step ({p.step})")
    elif isinstance(p, ShiftBudget):
        print(f"  action: shift_budget €{p.per_day} a day")
    print(f"  expected: {p.extra_tickets.low} to {p.extra_tickets.high} more tickets")
    print("  waiting for a person to approve\n")
