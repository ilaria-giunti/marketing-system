import assert from "node:assert/strict";
import test from "node:test";
import { ideas, SAMPLE, share } from "./rules.ts";

test("the sample is corrected to the real number of stars", () => {
  const raw = SAMPLE.filter((r) => r.stars === 1).length / SAMPLE.length;
  assert.equal(raw, 0.2);
  assert.ok(Math.abs(share((r) => r.stars === 1) - 0.06) < 1e-9);
});
test("loved themes go in the ad, complaints are fixed first, rare ones wait", () => {
  const use = Object.fromEntries(ideas().map((i) => [i.theme, i.use]));
  assert.deepEqual(use, { "dry feet": "say it in the ad", comfort: "say it in the ad", size: "fix it first", delivery: "fix it first", price: "wait" });
});
test("every quote is copied word for word from a review", () => {
  for (const i of ideas()) if (i.quote) assert.ok(SAMPLE.some((r) => r.text === i.quote && r.themes.includes(i.theme)));
});
