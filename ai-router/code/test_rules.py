import unittest

from rules import MESSAGES, effort, route


class Rules(unittest.TestCase):
    def test_each_message_gets_its_agent_and_model(self):
        self.assertEqual([(route(m).agent, route(m).model) for m in MESSAGES], [
            ("General agent", "small"), ("General agent", "medium"), ("Content agent", "medium"),
            ("Competitor agent", "medium"), ("Ads agent", "large"),
        ])

    def test_a_yes_is_never_small_talk(self):
        for yes in ("ok", "Yes, go ahead", "approved", "great", "👍"):
            self.assertEqual(effort(yes), "normal", yes)

    def test_files_and_long_texts_need_more(self):
        self.assertEqual(effort("hi", files=1), "normal")
        self.assertEqual(effort("read these", files=3), "hard")
        self.assertEqual(effort("a " * 800), "hard")


if __name__ == "__main__":
    unittest.main()
