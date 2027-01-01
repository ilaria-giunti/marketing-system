import unittest
from itertools import pairwise

from rules import HOURS, changes


class Rules(unittest.TestCase):
    def test_each_hour_reports_only_what_changed(self):
        self.assertEqual([changes(a, b) for a, b in pairwise(HOURS)], [
            [("iceland", "soldout", 0)],
            [("peru", "rival", 120), ("jordan", "new", 0)],
            [("iceland", "back", 0), ("jordan", "rival", 100)],
        ])

    def test_no_change_no_alert(self):
        self.assertEqual(changes(HOURS[0], HOURS[0]), [])


    def test_a_trip_that_leaves_the_site_leaves_the_ads(self):
        self.assertEqual(changes(HOURS[0], HOURS[0][:2]), [("peru", "gone", 0)])

    def test_a_new_trip_can_already_be_sold_out(self):
        full = HOURS[0][0]._replace(seats=0)
        self.assertEqual([c.kind for c in changes([], [full])], ["new", "soldout"])


if __name__ == "__main__":
    unittest.main()
