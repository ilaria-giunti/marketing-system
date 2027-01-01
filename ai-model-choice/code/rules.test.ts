import assert from "node:assert/strict";
import test from "node:test";
import { NEEDS, pickModel } from "./rules.ts";

test("model choice", () => {
  assert.deepEqual(Object.values(NEEDS).map((n) => pickModel(n, "value").id), ["small", "medium", "large"]);
  assert.equal(pickModel(5, "best").id, "large");
});
