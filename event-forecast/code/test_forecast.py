import ast
import random
import unittest
from pathlib import Path

import build
import forecast
import generate_club as club


class Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build.build()
        cls.past = club.past_events(random.Random(build.SEED))

    def test_same_seed_same_data(self):
        self.assertEqual(self.data, build.build())

    def test_sales_never_fall_or_pass_capacity(self):
        curves = [e["curve"] for e in self.past] + [s["curve"] for s in self.data["scenarios"].values()]
        for c in curves:
            self.assertEqual(c, sorted(c))
            self.assertLessEqual(c[-1], club.CAPACITY)

    def test_funnel_only_narrows(self):
        for s in self.data["scenarios"].values():
            for w in (s["ads"], s["adsBefore"]):
                steps = [w[k] for k in ("impressions", "clicks", "views", "carts", "checkouts", "orders")]
                self.assertEqual(steps, sorted(steps, reverse=True))

    def test_forecast_cannot_see_the_generator(self):
        tree = ast.parse(Path(forecast.__file__).read_text())
        names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        names |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(names, {"statistics"})

    def test_backtest_ignores_the_future(self):
        changed = [dict(e) for e in self.past]
        changed[-1] = {**changed[-1], "curve": [v * 3 for v in changed[-1]["curve"]]}
        last_night = 4  # rows of the final night
        a, b = forecast.backtest(self.past), forecast.backtest(changed)
        self.assertEqual(a["points"][:-1], b["points"][:-1])
        self.assertEqual(a["n"] % last_night, 0)

    def test_backtest_ignores_nights_not_over_yet(self):
        changed = [dict(e) for e in self.past]
        late = changed[44]["curve"]
        changed[44] = {**changed[44], "curve": late[:-7] + [v + 300 for v in late[-7:]]}  # its last week, still in the future
        a, b = forecast.backtest(self.past), forecast.backtest(changed)
        self.assertLess(self.past[45]["day"] - self.past[44]["day"], 14)
        self.assertEqual(a["points"][45 - 26], b["points"][45 - 26])

    def test_forecast_beats_naive_on_many_seeds(self):
        wins, coverage = 0, []
        for seed in range(40):
            b = forecast.backtest(club.past_events(random.Random(seed)))
            wins += b["mape"] < b["naiveMape"]
            coverage.append(b["coverage80"])
        self.assertGreaterEqual(wins, 36)
        self.assertTrue(0.75 <= sum(coverage) / len(coverage) <= 0.85, sum(coverage) / len(coverage))


if __name__ == "__main__":
    unittest.main()
