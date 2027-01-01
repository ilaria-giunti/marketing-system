import assert from "node:assert/strict";
import test from "node:test";
import { checks, DRAFT, status } from "./rules.ts";

const fixed = { ...DRAFT, utm: true, adPrice: 99 };
test("a yes from a person does not skip a blocking check", () => assert.equal(status(DRAFT, "Ilaria"), "blocked"));
test("with all checks passed, it still waits for a person", () => {
  assert.equal(status(fixed), "waiting for approval");
  assert.equal(status(fixed, "Ilaria"), "live");
});
test("each blocking fault stops the launch", () => {
  for (const fault of [{ pageStatus: 404 }, { purchaseSeen: false }, { budgetDay: 151 }, { adPrice: 89 }, { utm: false }])
    assert.equal(status({ ...fixed, ...fault }, "Ilaria"), "blocked", JSON.stringify(fault));
});
test("a missing image is a warning, not a stop", () => assert.deepEqual(checks(fixed).filter((c) => !c.ok).map((c) => c.stops), [false]));
