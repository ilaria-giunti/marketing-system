import assert from "node:assert/strict";
import test from "node:test";
import { changes, HOURS } from "./rules.ts";

test("catalog alerts", () => {
  const kinds = HOURS.slice(1).map((h, i) => changes(HOURS[i], h).map((x) => `${x.id}:${x.kind}:${x.by}`));
  assert.deepEqual(kinds, [["iceland:soldout:0"], ["peru:rival:120", "jordan:new:0"], ["iceland:back:0", "jordan:rival:100"]]);
  assert.deepEqual(changes(HOURS[0], HOURS[0]), []);
});
