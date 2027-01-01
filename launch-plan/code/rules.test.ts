import assert from "node:assert/strict";
import test from "node:test";
import { schedule } from "./rules.ts";

test("a small delay is absorbed, a larger one moves the launch", () => {
  const end = (d: number) => schedule(d).at(-1)!.end;
  assert.deepEqual([0, 2, 3, 6].map(end), [12, 12, 13, 16]);
});
