import assert from "node:assert/strict";
import test from "node:test";
import { day, decide, SIGNALS } from "./rules.ts";

test("a day: two messages, two lines in the summary, the rest stays quiet", () => {
  assert.deepEqual(day().map((s) => s.choice), ["write now", "next summary", "write now", "only in the log", "only in the log", "next summary"]);
});
test("at night only an emergency wakes you", () => {
  const night = { ...SIGNALS[2], hour: 2 };
  assert.equal(decide(night).choice, "next summary");
  assert.equal(decide({ ...night, lossDay: 1000 }).choice, "write now");
});
test("no proposal, no message", () => assert.equal(decide({ id: "x", hour: 10, text: "", lossDay: 500 }).choice, "only in the log"));
