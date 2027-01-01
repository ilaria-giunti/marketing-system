import unittest
from dataclasses import replace

from rules import CHECKS, Promo, moves


def kinds(i):
    return [(m.trip, m.kind) for m in moves(CHECKS[i - 1], CHECKS[i])]


class Rules(unittest.TestCase):
    def test_finds_promotions_prices_deposits_and_new_trips(self):
        self.assertEqual(kinds(1), [("japan", "promo started"), ("iceland", "deposit")])
        self.assertEqual(kinds(2), [("japan", "promo ended"), ("peru", "price"), ("jordan", "new trip")])

    def test_a_promotion_is_announced_once(self):
        for check in CHECKS:
            self.assertEqual(moves(check, check), [])

    def test_a_promotion_counts_on_the_final_price(self):
        japan = CHECKS[1][0]
        self.assertEqual(japan.final_price, 2205)
        small = [replace(japan, promo=Promo("Small sale", 1, 2))]
        self.assertIn("no action", moves(CHECKS[0], small)[0].answer)


    def test_sees_a_larger_discount_and_a_price_cut_during_a_promotion(self):
        japan = CHECKS[1][0]
        larger = replace(japan, promo=Promo("Spring sale", 30, 3))
        self.assertEqual([m.kind for m in moves([japan], [larger])], ["promo changed"])
        self.assertEqual([m.kind for m in moves([japan], [replace(japan, price=2410)])], ["price"])


if __name__ == "__main__":
    unittest.main()
