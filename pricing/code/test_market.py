import unittest

from market import START, TIRES, Promo, decide, next_round, play, sales

AFTER = play(START, 6)


class Market(unittest.TestCase):
    def test_the_budget_stays_the_same_and_sales_grow(self):
        for budgets in AFTER:
            self.assertAlmostEqual(sum(budgets), sum(START), places=6)
        self.assertGreater(sales(AFTER[-1]), sales(START))

    def test_each_tire_gets_the_decision_its_price_suggests(self):
        self.assertEqual(decide(START), ["raise", "raise", "hold", "cut", "cut", "few"])

    def test_few_orders_are_never_touched(self):
        self.assertEqual(AFTER[-1][5], START[5])

    def test_one_round_moves_at_most_20_percent(self):
        for before, after in zip(START, next_round(START)):
            self.assertLessEqual(abs(after / before - 1), 0.2 + 1e-9)

    def test_reacting_to_a_price_cut_never_sells_less_than_waiting(self):
        for tire in range(len(TIRES)):
            for cut in (0.05, 0.1, 0.15, 0.2, 0.25):
                with self.subTest(tire=TIRES[tire].name, cut=cut):
                    promo = Promo(tire, cut)
                    reacted = play(AFTER[-1], 6, promo)[-1]
                    self.assertGreaterEqual(sales(reacted, promo), sales(AFTER[-1], promo) - 1e-6)


if __name__ == "__main__":
    unittest.main()
