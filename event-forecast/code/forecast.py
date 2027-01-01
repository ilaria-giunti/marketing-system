"""Ticket forecast from observed curves only. Must never import the generator."""
from statistics import mean, median

WINDOW = 45
LEADS = (7, 14, 21, 28)


def quantile(values, q):
    v = sorted(values)
    pos = (len(v) - 1) * q
    low = int(pos)
    high = min(low + 1, len(v) - 1)
    return v[low] + (v[high] - v[low]) * (pos - low)


def shares(past, lead):
    return [e["curve"][WINDOW - lead] / e["curve"][-1] for e in past]


def similar_final(past, tier, month):
    """Average final of the same tier, adjusted by how strong the month usually is."""
    overall = mean(e["curve"][-1] for e in past)
    same_month = [e["curve"][-1] for e in past if e["month"] == month]
    same_tier = [e["curve"][-1] for e in past if e["tier"] == tier] or [overall]
    # shrink the month effect when there are few nights behind it
    strength = len(same_month) / (len(same_month) + 6)
    effect = 1 + strength * ((mean(same_month) / overall if same_month else 1) - 1)
    return mean(same_tier) * effect


def predict(past, tier, month, lead, sold):
    pace = sold / median(shares(past, lead))
    trust_pace = 1 / (1 + lead / 14)  # the closer the night, the more current sales count
    return trust_pace * pace + (1 - trust_pace) * similar_final(past, tier, month)


def over(events, event, lead):
    """Nights already finished on the day of the forecast, which is `lead` days before this night."""
    return [e for e in events if e["day"] <= event["day"] - lead]


def normal(past, tier, month, lead):
    """Tickets a normal night like this has sold by now."""
    return similar_final(past, tier, month) * median(shares(past, lead))


def surprises(events, lead, start=20):
    """How far each past night was from its own normal, judged only with the nights before it."""
    return [e["curve"][WINDOW - lead] / normal(over(events, e, lead), e["tier"], e["month"], lead) for i, e in enumerate(events) if i >= start]


def backtest(events, start=26):
    """Walk forward: every night is predicted only from nights that were already over."""
    rows, misses = [], {lead: surprises(events, lead) for lead in LEADS}
    for i in range(start, len(events)):
        event = events[i]
        final = event["curve"][-1]
        for lead in LEADS:
            past = over(events, event, lead)
            naive = mean(e["curve"][-1] for e in past if e["tier"] == event["tier"])
            guess = predict(past, event["tier"], event["month"], lead, event["curve"][WINDOW - lead])
            seen = misses[lead][:max(0, i - 20)]  # only nights before this one
            usual = normal(past, event["tier"], event["month"], lead)
            sold = event["curve"][WINDOW - lead]
            band = (usual * quantile(seen, 0.1), usual * quantile(seen, 0.9)) if len(seen) >= 20 else None
            rows.append({"lead": lead, "actual": final, "predicted": round(guess), "error": abs(guess - final) / final,
                         "naiveError": abs(naive - final) / final, "inBand": None if band is None else band[0] <= sold <= band[1]})
    judged = [r["inBand"] for r in rows if r["inBand"] is not None]
    return {
        "n": len(rows), "nights": len(events) - start,
        "mape": mean(r["error"] for r in rows), "naiveMape": mean(r["naiveError"] for r in rows),
        "coverage80": sum(judged) / len(judged), "coverageN": len(judged),
        "byLead": [{"lead": d, "mape": mean(r["error"] for r in rows if r["lead"] == d),
                    "naiveMape": mean(r["naiveError"] for r in rows if r["lead"] == d)} for d in LEADS],
        "points": [{"lead": r["lead"], "actual": r["actual"], "predicted": r["predicted"]} for r in rows if r["lead"] == 14],
    }


def expected_path(past, tier, month):
    """Normal path for a night like this, with the range where 8 nights out of 10 fall."""
    path = []
    for lead in range(WINDOW, -1, -1):
        mid, seen = normal(past, tier, month, lead), surprises(past, lead)
        path.append({"lead": lead, "low": round(mid * quantile(seen, 0.1)), "mid": round(mid), "high": round(mid * quantile(seen, 0.9))})
    return path
