import assert from "node:assert/strict";
import test from "node:test";
import { creativePlan } from "./rules.ts";

test("the goal changes the next steps, and small samples are tested, never scaled", () => {
  const at = (x: { r: number; c: number }) => [x.r, x.c];
  const clicks = creativePlan("clicks"), sales = creativePlan("sales");
  assert.deepEqual([at(clicks.scale), at(sales.scale)], [[0, 0], [1, 2]]);
  assert.deepEqual([at(clicks.stop), at(sales.stop)], [[2, 0], [2, 0]]);
  assert.deepEqual(sales.test.map(at), [[2, 2]]);
});
