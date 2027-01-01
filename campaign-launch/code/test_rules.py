import unittest
from dataclasses import replace

from rules import DRAFT, checks, status

FIXED = replace(DRAFT, utm=True, ad_price=99)


class Rules(unittest.TestCase):
    def test_a_yes_does_not_skip_a_blocking_check(self):
        self.assertEqual(status(DRAFT, "Ilaria"), "blocked")

    def test_with_all_checks_passed_it_still_waits_for_a_person(self):
        self.assertEqual(status(FIXED), "waiting for approval")
        self.assertEqual(status(FIXED, "Ilaria"), "live")

    def test_each_blocking_fault_stops_the_launch(self):
        for fault in ({"page_status": 404}, {"purchase_seen": False}, {"budget_day": 151}, {"ad_price": 89}, {"utm": False}):
            with self.subTest(fault):
                self.assertEqual(status(replace(FIXED, **fault), "Ilaria"), "blocked")

    def test_a_missing_image_is_a_warning(self):
        self.assertEqual([c.stops for c in checks(FIXED) if not c.ok], [False])

    def test_no_images_names_both_places(self):
        self.assertEqual(checks(replace(FIXED, images=frozenset()))[-1].text, "image missing for feed and stories")


if __name__ == "__main__":
    unittest.main()
