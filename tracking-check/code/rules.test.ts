import assert from "node:assert/strict";
import test from "node:test";
import { firstBreak, ORDERS } from "./rules.ts";

test("tracking fault is found at the step that changes the country", () => {
  assert.equal(firstBreak(ORDERS), 1);
  assert.equal(firstBreak(ORDERS.map((r) => [r[0], r[0], r[0]])), -1);
});
