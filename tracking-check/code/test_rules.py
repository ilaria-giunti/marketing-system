import unittest

from rules import ORDERS, first_break


class Rules(unittest.TestCase):
    def test_finds_the_step_that_changes_the_country(self):
        self.assertEqual(first_break(ORDERS), 1)

    def test_a_later_fault_is_found_at_its_own_step(self):
        self.assertEqual(first_break([("DE", "DE", "IT"), ("IT", "IT", "IT")]), 2)

    def test_no_fault(self):
        self.assertIsNone(first_break([("DE", "DE", "DE"), ("IT", "IT", "IT")]))


if __name__ == "__main__":
    unittest.main()
