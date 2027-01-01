import unittest

from rules import CONTENT, PERSONAS, advice, fit, gaps, speaks_to

VIDEO, COMMUTER = CONTENT[0], PERSONAS[0]


class Rules(unittest.TestCase):
    def test_each_content_goes_to_its_persona_or_to_nobody(self):
        names = [p.name if (p := speaks_to(c)) else None for c in CONTENT]
        self.assertEqual(names, ["Commuter", None, "Runner"])

    def test_what_the_persona_avoids_lowers_the_fit_never_under_zero(self):
        self.assertEqual(fit(VIDEO, COMMUTER), 0.75)
        self.assertEqual(fit(VIDEO._replace(shows=(*VIDEO.shows, "sport language")), COMMUTER), 0.5)
        self.assertEqual(fit(VIDEO._replace(shows=("sport language",)), COMMUTER), 0)

    def test_finds_the_persona_that_nobody_speaks_to(self):
        self.assertEqual([p.name for p in gaps()], ["Gift buyer"])

    def test_right_message_with_a_weak_start(self):
        self.assertIn("first two seconds", advice(VIDEO._replace(hook=1)))


if __name__ == "__main__":
    unittest.main()
