import json
import unittest
from dataclasses import replace

from ask import Query, answer, read
from generate_shop import ACTIONS, MARGIN, SEED, as_json, make_rows, make_shop
from impact import impact
from recommend import recommend
from shop import HERE, Shop, metric

SHOP = make_shop()
SEEDS = range(1, 61)


def ask(question, before=None):
    r = read(question, SHOP.weeks, before)
    assert r.kind == "ok", question
    return r.query


class Data(unittest.TestCase):
    def test_the_published_file_is_the_generated_one(self):
        self.assertEqual(json.loads((HERE / "shop.json").read_text()), json.loads(as_json()))

    def test_parts_add_up_to_the_total(self):
        for by in ("country", "category", "channel", "week"):
            a = answer(SHOP, Query("revenue", by, weeks=4))
            self.assertEqual(sum(p.value for p in a.points), a.total)

    def test_email_has_no_ad_cost_so_no_number_and_not_a_zero(self):
        email = SHOP.totals({"channel": ["email"]}, 0, SHOP.weeks)
        self.assertIsNone(metric(email, "cpo"))
        self.assertIsNone(metric(email, "roas"))

    def test_sql_takes_only_known_columns_and_values_are_parameters(self):
        with self.assertRaises(ValueError):
            SHOP.totals({"1=1; DROP TABLE sales; --": ["x"]}, 0, 30)
        self.assertEqual(SHOP.totals({"country": ["x') OR 1=1 --"]}, 0, 30).orders, 0)


class Questions(unittest.TestCase):
    def test_a_second_question_continues_the_first(self):
        first = ask("returns by country in the last 4 weeks")
        second = ask("only shoes", first)
        self.assertEqual(second, Query("returns", "country", 4, {"category": ["shoes"]}))
        self.assertEqual(ask("e in germania?", second).by, "week")  # one country cannot be split by country
        self.assertEqual(read("only shoes", SHOP.weeks).kind, "unclear")

    def test_odd_or_hostile_text_gives_nothing_or_an_ordinary_chart(self):
        for q in ("", "   ", "🙂", "a" * 5000, "<script>alert(1)</script>"):
            self.assertEqual(read(q, 30).kind, "unclear", q[:30])
        self.assertEqual(ask("'; DROP TABLE sales;--"), Query("revenue", "week", 13))
        self.assertEqual(ask("revenue last 900 weeks").weeks, 30)
        self.assertEqual(ask(f"revenue last {'9' * 5000} weeks").weeks, 30)

    def test_says_unclear_instead_of_guessing(self):
        for q in ("returns excluding shoes", "revenue not in italy", "fatturato senza scarpe", "sales last few weeks"):
            self.assertEqual(read(q, 30).kind, "unclear", q)
        self.assertEqual(ask("revenue last ten weeks").weeks, 10)

    def test_no_comparison_with_a_period_that_is_not_complete(self):
        self.assertIsNone(answer(SHOP, Query("revenue", "country", weeks=30)).before)

    def test_why_puts_the_real_cause_first(self):
        self.assertEqual(answer(SHOP, ask("why are returns up?")).points[0].key, "shoes/germany")

    def test_80_questions_written_by_someone_who_never_saw_the_parser(self):
        # 78 of 80 on the first run, before the two misses were fixed
        for item in json.loads((HERE / "questions.json").read_text()):
            want = item["want"]
            with self.subTest(item["q"]):
                r = read(item["q"], SHOP.weeks)
                self.assertEqual(r.kind, want["kind"])
                if r.kind != "ok":
                    continue
                self.assertEqual((r.query.metric, r.query.by), (want["metric"], want["by"]))
                self.assertEqual(r.query.weeks, want.get("weeks", r.query.weeks))
                self.assertEqual({k: sorted(v) for k, v in r.query.where.items()},
                                 {k: sorted(v) for k, v in want.get("filter", {}).items()})


class Analysis(unittest.TestCase):
    def test_advice_finds_the_planted_problems_and_stays_quiet_when_all_is_well(self):
        planted = {"returns-shoes-germany", "conversion-bags-france", "cpo-meta-knitwear"}
        self.assertEqual({a.id for a in recommend(SHOP)}, planted)
        found = sum(len(planted & {a.id for a in recommend(make_shop(s))}) for s in SEEDS)
        alarms = sum(bool(recommend(make_shop(s, quiet=True))) for s in SEEDS)
        self.assertGreaterEqual(found, 175)  # of 180
        self.assertLessEqual(alarms, 3)  # of 60

    def test_no_effect_is_rarely_called_a_win_and_a_real_one_is_usually_seen(self):
        wins = seen = 0
        for s in SEEDS:
            quiet = make_shop(s, quiet=True)
            wins += sum(impact(quiet, a).verdict in ("reached", "below") for a in ACTIONS[:4])
            seen += impact(make_shop(s), ACTIONS[1]).verdict == "reached"
        self.assertLess(wins / 240, 0.1)
        self.assertGreaterEqual(seen, 45)  # of 60

    def test_unfinished_actions_get_no_verdict(self):
        self.assertEqual(impact(SHOP, ACTIONS[4]).verdict, "running")
        self.assertEqual(impact(SHOP, replace(ACTIONS[0], start=SHOP.weeks)).verdict, "running")

    def test_zeros_and_missing_history_do_not_break_the_analysis(self):
        no_returns = Shop(SHOP.weeks, MARGIN, [(*row[:7], 0, row[8]) for row in make_rows(SEED)], ACTIONS)
        self.assertNotIn("returns", {a.kind for a in recommend(no_returns)})
        self.assertEqual(impact(no_returns, ACTIONS[1]).verdict, "unclear")
        self.assertEqual(impact(SHOP, replace(ACTIONS[0], start=0)).verdict, "unclear")


if __name__ == "__main__":
    unittest.main()
