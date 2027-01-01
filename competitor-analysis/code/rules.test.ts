import assert from "node:assert/strict";
import test from "node:test";
import { CHECKS, finalPrice, moves } from "./rules.ts";

const kinds = (i: number) => moves(CHECKS[i - 1], CHECKS[i]).map((m) => `${m.trip}: ${m.kind}`);

test("finds promotions, prices, deposits and new trips", () => {
  assert.deepEqual(kinds(1), ["japan: promo started", "iceland: deposit"]);
  assert.deepEqual(kinds(2), ["japan: promo ended", "peru: price", "jordan: new trip"]);
});
test("no change, no alert: a promotion is announced once", () => {
  for (const check of CHECKS) assert.deepEqual(moves(check, check), []);
});
test("a promotion counts on the final price", () => {
  const [japan] = CHECKS[1];
  assert.equal(finalPrice(japan), 2205);
  const small = [{ ...japan, promo: { name: "Small sale", percent: 1, days: 2 } }];
  assert.match(moves(CHECKS[0], small)[0].answer, /no action/);
});
