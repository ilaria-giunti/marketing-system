import assert from "node:assert/strict";
import test from "node:test";
import { calls, play, round, sales, spent, START, TIRES } from "./market.ts";

const after = play(START, 6);

test("the budget stays the same, and sales grow", () => {
  for (const b of after) assert.ok(Math.abs(spent(b) - spent(START)) < 1e-6);
  assert.ok(sales(after[6]) > sales(START));
});
test("each tire gets the decision that its price suggests", () => {
  assert.deepEqual(calls(START), ["raise", "raise", "hold", "cut", "cut", "few"]);
});
test("a tire with few orders is never touched, and one round moves at most 20%", () => {
  assert.equal(after[6][5], START[5]);
  round(START).forEach((b, i) => assert.ok(Math.abs(b / START[i] - 1) <= 0.2 + 1e-9));
});
test("after any competitor price cut, reacting never sells less than waiting", () => {
  TIRES.forEach((_, tire) => [0.05, 0.1, 0.15, 0.2, 0.25].forEach((cut) => {
    const promo = { tire, cut };
    assert.ok(sales(play(after[6], 6, promo)[6], promo) >= sales(after[6], promo) - 1e-6, `${tire} ${cut}`);
  }));
});
