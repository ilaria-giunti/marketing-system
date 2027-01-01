import math
import unittest
from dataclasses import replace
from datetime import datetime, timedelta

from diagnose import diagnose, split
from event import AdsWindow, Channel, donor, if_nothing_changes, load, pace, snapshot
from guard import Policy, State, guard
from propose import FixStep, Hold, ShiftBudget, StopAds, propose

CLUB = load()
BROKEN, TRAFFIC, DONOR = snapshot(CLUB, "checkout"), snapshot(CLUB, "traffic"), donor(CLUB)
NOW = datetime(2027, 1, 15, 8)
TOTAL = TRAFFIC.daily_spend + DONOR.daily_spend
STATE = State(month_spend=14200, total_daily=TOTAL, total_daily_week_ago=TOTAL)


def run(s, other=None):
    return propose(s, diagnose(s), other)


def failed(p, s, now=NOW, who="owner", **state):
    checks = guard(p, "p1", NOW, s, Policy(), replace(STATE, **state), now, who)
    return [name for name, ok in checks.items() if not ok]


class Diagnose(unittest.TestCase):
    def test_bottleneck_is_the_step_furthest_under_benchmark_not_the_lowest_rate(self):
        # checkout is at 26%, higher than the 10% of cart, but far under its 50%
        ads = replace(BROKEN.ads, clicks=5000, views=2300, carts=230, checkouts=60, orders=24)
        self.assertEqual(diagnose(replace(BROKEN, ads=ads)).bottleneck, "checkout")

    def test_a_step_that_was_always_low_is_not_the_cause(self):
        weak = [replace(w, views=round(w.clicks * 0.34), carts=round(w.clicks * 0.045)) for w in (TRAFFIC.ads, TRAFFIC.ads_before)]
        d = diagnose(replace(TRAFFIC, ads=weak[0], ads_before=weak[1]))
        self.assertEqual((d.cause, d.bottleneck, d.lost["view"]), ("traffic", None, 0))

    def test_lost_tickets_always_add_up_to_the_gap(self):
        for s in (BROKEN, TRAFFIC, replace(BROKEN, ads_before=AdsWindow())):
            d = diagnose(s)
            self.assertEqual(sum(d.lost.values()), d.gap)
            self.assertEqual(d.gap, s.expected.mid - s.sold)
        self.assertEqual(sum(split(100, {"a": 1, "b": 1, "c": 1}).values()), 100)

    def test_a_new_event_with_no_data_says_so(self):
        d = diagnose(replace(TRAFFIC, sold=0, ads=AdsWindow(), ads_before=AdsWindow()))
        self.assertEqual(d.status, "insufficient_data")
        self.assertTrue(all(math.isfinite(x.value) for x in d.steps))


class Propose(unittest.TestCase):
    def test_broken_checkout_finds_the_step_and_never_asks_for_more_spend(self):
        d = diagnose(BROKEN)
        self.assertEqual((d.cause, d.bottleneck), ("funnel", "purchase"))
        p = run(BROKEN, DONOR)
        self.assertIsInstance(p, FixStep)
        self.assertLess(p.spent_anyway_tickets, p.extra_tickets.low)

    def test_missing_traffic_moves_budget_and_keeps_the_total_flat(self):
        self.assertEqual(diagnose(TRAFFIC).cause, "traffic")
        p = run(TRAFFIC, DONOR)
        self.assertIsInstance(p, ShiftBudget)
        self.assertEqual(p.total_change, 0)
        self.assertEqual(failed(p, TRAFFIC), [])

    def test_when_to_change_nothing(self):
        weak = (Channel("ads", 180, 185), Channel("other", 20, 100))
        cases = {
            "cpo_too_high": replace(TRAFFIC, margin=0.1),
            "on_track": replace(TRAFFIC, sold=TRAFFIC.expected.low),
            "demand": replace(TRAFFIC, channels=weak),
        }
        for reason, s in cases.items():
            with self.subTest(reason):
                p = run(s, DONOR)
                self.assertIsInstance(p, Hold)
                self.assertEqual(p.reason, reason)

    def test_sold_out_with_ads_on_stops_them_also_over_the_cap(self):
        p = run(DONOR)
        self.assertIsInstance(p, StopAds)
        self.assertEqual((p.saved_per_day, p.total_change), (DONOR.daily_spend, -DONOR.daily_spend))
        self.assertEqual(failed(p, DONOR, month_spend=999_999), [])

    def test_never_promises_more_tickets_than_seats(self):
        self.assertLessEqual(run(replace(TRAFFIC, capacity=TRAFFIC.sold + 5), DONOR).extra_tickets.high, 5)


class Guard(unittest.TestCase):
    def test_each_rule_blocks_alone(self):
        p, hours = run(TRAFFIC, DONOR), lambda n: timedelta(hours=n)
        self.assertEqual(failed(p, TRAFFIC, now=NOW + hours(13)), ["fresh"])
        self.assertEqual(failed(p, TRAFFIC, who="stranger"), ["approver"])
        self.assertEqual(failed(p, TRAFFIC, stopped=True), ["running"])
        self.assertEqual(failed(p, TRAFFIC, used_proposals=frozenset({"p1"})), ["once"])
        self.assertEqual(failed(p, TRAFFIC, last_budget_change={TRAFFIC.id: NOW - hours(47)}), ["cooldown"])
        self.assertEqual(failed(p, TRAFFIC, month_spend=23_999), ["monthly"])

    def test_blocks_more_money_than_the_seats_left_can_pay_back(self):
        self.assertEqual(failed(run(TRAFFIC, DONOR), replace(TRAFFIC, sold=TRAFFIC.capacity - 10)), ["event_cap"])

    def test_a_hold_is_never_an_action(self):
        self.assertEqual(failed(Hold(TRAFFIC.id, 7, "demand"), TRAFFIC), ["has_action"])


class Projection(unittest.TestCase):
    def test_a_slower_pace_gives_fewer_tickets(self):
        for s in (BROKEN, TRAFFIC):
            self.assertTrue(s.sold < if_nothing_changes(s) < s.sold + s.expected_next_7)
        self.assertEqual(pace(replace(BROKEN, channels=())), 1)

    def test_never_more_than_capacity(self):
        self.assertEqual(if_nothing_changes(replace(BROKEN, sold=BROKEN.capacity)), BROKEN.capacity)


if __name__ == "__main__":
    unittest.main()
