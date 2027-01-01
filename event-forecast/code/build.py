"""Build club.json. Run: python3 event-forecast/code/build.py"""
import json
import random
from pathlib import Path

import forecast
import generate_club as club

SEED = 20270101
OUT = Path(__file__).parent / "club.json"


def build(seed=SEED):
    rng = random.Random(seed)
    past = club.past_events(rng)
    path = forecast.expected_path(past, "headliner", 7)
    sold_out_spend = 235  # euros a day still going to a night with no tickets left
    scenarios = {}
    for offset, name in enumerate(("checkout", "traffic"), start=1):
        live = club.live_event(random.Random(seed + offset), name)
        later = {choice: club.seven_days_later(seed + 10 * offset, live, name, choice == "approve", sold_out_spend)
                 for choice in ("approve", "reject")}
        scenarios[name] = {"curve": live["curve"], "ads": live["ads"], "adsBefore": live["adsBefore"],
                           "channels": live["channels"], "later": later}
    return {
        "synthetic": True, "seed": seed,
        "event": {"id": "night-swim", "name": "Night Swim", "capacity": club.CAPACITY, "lead": 9, "window": club.WINDOW,
                  "ticketPrice": 46, "margin": 0.62, "ticketsPerOrder": club.TICKETS_PER_ORDER},
        "donor": {"id": "velvet-hour", "name": "Velvet Hour", "capacity": club.CAPACITY, "sold": club.CAPACITY,
                  "lead": 5, "dailySpend": sold_out_spend},
        "expected": path, "scenarios": scenarios, "backtest": forecast.backtest(past),
    }


if __name__ == "__main__":
    data = build()
    OUT.write_text(json.dumps(data, indent=1) + "\n")
    b = data["backtest"]
    print(f"{OUT.name}: MAPE {b['mape']:.1%} (naive {b['naiveMape']:.1%}), band coverage {b['coverage80']:.0%}, {b['n']} checks")
