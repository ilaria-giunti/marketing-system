"""Synthetic sales for a fictional club. Only build.py and the tests import this file.

The generator knows the truth (demand, what broke, what ads really add).
forecast.py never sees it: it only receives the observed sales curves.
"""
import math
import random

CAPACITY = 1600
WINDOW = 45  # days on sale
TIERS = {"headliner": 1330, "known": 1020, "local": 760}
MONTH = {5: 0.90, 6: 1.00, 7: 1.10, 8: 1.14, 9: 0.94}


def poisson(rng, lam):
    if lam > 60:  # normal approximation is enough at this size
        return max(0, round(rng.gauss(lam, math.sqrt(lam))))
    limit, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def daily_demand(rng, final, shape=None):
    """Expected tickets per day, from day 45 to day 0. Sales speed up near the night."""
    scale, power = shape or (rng.gauss(11.5, 1.1), rng.gauss(0.92, 0.05))
    share = [math.exp(-((lead / scale) ** power)) for lead in range(WINDOW, -1, -1)]
    first = rng.randrange(7)
    steps = [share[0]] + [b - a for a, b in zip(share, share[1:])]
    bumps = [s * (1.25 if (i + first) % 7 in (4, 5) else 0.92) for i, s in enumerate(steps)]
    total = sum(bumps)
    return [final * b / total for b in bumps]


def past_events(rng):
    events = []
    for season in (2024, 2025, 2026):
        for n in range(26):
            month = 5 + n * 5 // 26
            tier = rng.choice(list(TIERS))
            final = min(CAPACITY, TIERS[tier] * MONTH[month] * math.exp(rng.gauss(0, 0.11)))
            sold, curve = 0, []
            for lam in daily_demand(rng, final):
                sold = min(CAPACITY, sold + poisson(rng, lam))
                curve.append(sold)
            events.append({"order": len(events), "day": season * 365 + round(n * 153 / 26), "season": season, "month": month, "tier": tier, "curve": curve})
    return events


ADS_SHARE = 0.65        # part of sales that arrives through ads
TICKETS_PER_ORDER = 2.2
HEALTHY = {"ctr": 0.0152, "view": 0.47, "cart": 0.132, "checkout": 0.64, "purchase": 0.37}
CPM = 8.4
# Hidden truth: an extra euro buys less than the platform average suggests.
TRUE_MARGINAL_FACTOR = 1.95
LOST_FOR_GOOD = 0.45    # buyers who hit the broken checkout and never come back


def live_event(rng, scenario, today_lead=9):
    """One headliner night, 9 days out. Same night, two different problems."""
    plan = daily_demand(rng, TIERS["headliner"] * MONTH[7], shape=(11.5, 0.92))
    broke_at = 15 if scenario == "checkout" else 21
    purchase_now = 0.085 if scenario == "checkout" else HEALTHY["purchase"]
    budget_factor = 0.24 if scenario == "traffic" else 1.0
    sold, curve, channels = 0, [], []
    for i, lam in enumerate(plan):
        lead = WINDOW - i
        if lead < today_lead:
            break
        ads, other = lam * ADS_SHARE, lam * (1 - ADS_SHARE)
        if lead < broke_at:
            if scenario == "checkout":  # every channel uses the same checkout
                ads, other = ads * purchase_now / HEALTHY["purchase"], other * purchase_now / HEALTHY["purchase"]
            else:
                ads *= budget_factor
        a, o = poisson(rng, ads), poisson(rng, other)
        sold += a + o
        curve.append(sold)
        channels.append((lead, a, o, lam))

    def window(leads, purchase, factor):
        days = [c for c in channels if c[0] in leads]
        orders = max(1, round(sum(c[1] for c in days) / TICKETS_PER_ORDER))

        def wobble(v):
            return v * (1 + rng.gauss(0, 0.02))

        checkouts = round(orders / wobble(purchase))
        carts = round(checkouts / wobble(HEALTHY["checkout"]))
        views = round(carts / wobble(HEALTHY["cart"]))
        clicks = round(views / wobble(HEALTHY["view"]))
        impressions = round(clicks / wobble(HEALTHY["ctr"]))
        return {"days": len(days), "spend": round(impressions * CPM / 1000), "impressions": impressions,
                "clicks": clicks, "views": views, "carts": carts, "checkouts": checkouts, "orders": orders}

    now = range(today_lead, min(broke_at, today_lead + 7))
    before = range(broke_at, broke_at + 7)
    recent = [c for c in channels if c[0] in now]
    return {
        "curve": curve,
        "ads": window(now, purchase_now, budget_factor),
        "adsBefore": window(before, HEALTHY["purchase"], 1),
        "channels": [
            {"id": "ads", "sold": sum(c[1] for c in recent), "expected": round(sum(c[3] for c in recent) * ADS_SHARE)},
            {"id": "other", "sold": sum(c[2] for c in recent), "expected": round(sum(c[3] for c in recent) * (1 - ADS_SHARE))},
        ],
        "plan": plan,
        "purchaseNow": purchase_now,
        "budgetFactor": budget_factor,
    }


def seven_days_later(seed, live, scenario, approved, daily_shift=0.0, today_lead=9):
    """What really happened. Same random numbers for both choices, so only the choice differs."""
    rng, sold, curve = random.Random(seed), live["curve"][-1], []
    average_cpo = live["adsBefore"]["spend"] / live["adsBefore"]["orders"]
    for lead in range(today_lead - 1, today_lead - 8, -1):
        lam = live["plan"][WINDOW - lead]
        ads, other = lam * ADS_SHARE, lam * (1 - ADS_SHARE)
        noise = rng.gauss(0, 1)
        if scenario == "checkout":
            ratio = live["purchaseNow"] / HEALTHY["purchase"]
            fixed = approved and lead < today_lead - 1  # the fix takes one day
            lam = (ads + other) * (1 if fixed else ratio)
        else:
            lam = ads * live["budgetFactor"] + other
            if approved:
                lam += daily_shift / (average_cpo * TRUE_MARGINAL_FACTOR) * TICKETS_PER_ORDER
        sold = min(CAPACITY, sold + max(0, round(lam + noise * math.sqrt(lam))))
        curve.append(sold)
    return curve
