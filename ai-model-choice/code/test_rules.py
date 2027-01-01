import unittest

from rules import NEEDS, cheapest


class Rules(unittest.TestCase):
    def test_each_task_gets_the_cheapest_good_model(self):
        self.assertEqual([cheapest(n).name for n in NEEDS.values()], ["small", "medium", "large"])

    def test_impossible_need_is_an_error_not_a_bad_model(self):
        with self.assertRaises(ValueError):
            cheapest(11)


if __name__ == "__main__":
    unittest.main()
