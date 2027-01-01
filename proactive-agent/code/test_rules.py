import unittest
from dataclasses import replace

from rules import SIGNALS, Signal, day, decide


class Rules(unittest.TestCase):
    def test_a_day_has_two_messages_and_two_lines_in_the_summary(self):
        self.assertEqual([d.choice for _, d in day()], [
            "write now", "next summary", "write now", "only in the log", "only in the log", "next summary"])

    def test_at_night_only_an_emergency_wakes_you(self):
        night = replace(SIGNALS[2], hour=2)
        self.assertEqual(decide(night).choice, "next summary")
        self.assertEqual(decide(replace(night, loss_day=1000)).choice, "write now")

    def test_no_proposal_no_message(self):
        self.assertEqual(decide(Signal("x", hour=10, text="", loss_day=500)).choice, "only in the log")


    def test_a_signal_that_waits_for_the_summary_can_become_urgent(self):
        tired = SIGNALS[2]
        signals = [replace(tired, hour=2), replace(tired, hour=3), replace(tired, hour=12, loss_day=5000)]
        self.assertEqual([d.choice for _, d in day(signals)], ["next summary", "only in the log", "write now"])


if __name__ == "__main__":
    unittest.main()
