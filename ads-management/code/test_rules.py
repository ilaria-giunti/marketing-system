import unittest

from rules import CAMPAIGNS, Campaign, advise


class Rules(unittest.TestCase):
    def test_advice_follows_cost_per_order_with_a_limit(self):
        got = [(advise(c).kind, advise(c).day) for c in CAMPAIGNS]
        self.assertEqual(got, [("raise", 240), ("cut", 120), ("renew", 120), ("wait", 20)])

    def test_no_orders_after_enough_spend_is_a_cut(self):
        self.assertEqual(advise(Campaign("x", day=100, orders=0, seen=1)).kind, "cut")

    def test_near_the_target_nothing_changes(self):
        self.assertEqual(advise(Campaign("x", day=100, orders=23, seen=1)).kind, "hold")


    def test_rounding_never_passes_the_limit(self):
        for day in range(22, 500):
            for orders in (1, day):
                moved = advise(Campaign("x", day=day, orders=orders, seen=1)).day
                self.assertLessEqual(abs(moved - day) * 100, 20 * day, day)


if __name__ == "__main__":
    unittest.main()
