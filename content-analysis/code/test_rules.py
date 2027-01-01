import unittest

from rules import plan


class Rules(unittest.TestCase):
    def test_the_goal_changes_what_to_scale(self):
        self.assertEqual(plan("clicks").scale[:2], ("Product alone", "Bargain hunters"))
        self.assertEqual(plan("sales").scale[:2], ("Shoe in use", "Runners"))

    def test_the_worst_is_stopped(self):
        for goal in ("clicks", "sales"):
            self.assertEqual(plan(goal).stop[:2], ("Customer review", "Bargain hunters"))

    def test_small_samples_are_tested_never_scaled(self):
        self.assertEqual([c[:2] for c in plan("sales").test], [("Customer review", "Runners")])


if __name__ == "__main__":
    unittest.main()
