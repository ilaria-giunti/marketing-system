import unittest

from rules import SAMPLE, ideas, share


class Rules(unittest.TestCase):
    def test_the_sample_is_corrected_to_the_real_number_of_stars(self):
        self.assertEqual(sum(r.stars == 1 for r in SAMPLE) / len(SAMPLE), 0.2)
        self.assertAlmostEqual(share(lambda r: r.stars == 1), 0.06)

    def test_loved_themes_go_in_the_ad_and_complaints_are_fixed_first(self):
        self.assertEqual({i.theme: i.use for i in ideas()}, {
            "dry feet": "say it in the ad", "comfort": "say it in the ad",
            "size": "fix it first", "delivery": "fix it first", "price": "wait",
        })

    def test_every_quote_is_copied_word_for_word(self):
        for i in ideas():
            if i.quote:
                self.assertTrue(any(r.text == i.quote and i.theme in r.themes for r in SAMPLE), i.quote)


if __name__ == "__main__":
    unittest.main()
