import assert from "node:assert/strict";
import test from "node:test";
import { advise, CAMPAIGNS } from "./rules.ts";

test("ads advice follows the cost per order, with a limit, and waits when data is little", () => {
  assert.deepEqual(CAMPAIGNS.map((c) => [advise(c).kind, advise(c).day]), [["raise", 240], ["cut", 120], ["renew", 120], ["wait", 20]]);
  assert.equal(advise({ id: "back", day: 100, orders: 0, seen: 1 }).kind, "cut");
  assert.equal(advise({ id: "back", day: 100, orders: 23, seen: 1 }).kind, "hold");
});
