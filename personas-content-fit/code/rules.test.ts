import assert from "node:assert/strict";
import test from "node:test";
import { advice, CONTENT, fit, gaps, PERSONAS, speaksTo } from "./rules.ts";

test("each content goes to the persona it speaks to, or to nobody", () => {
  assert.deepEqual(CONTENT.map((c) => speaksTo(c)?.name ?? null), ["Commuter", null, "Runner"]);
});
test("something the persona avoids lowers the fit, never under zero", () => {
  const [commuter] = PERSONAS, [video] = CONTENT;
  assert.equal(fit(video, commuter), 0.75);
  assert.equal(fit({ ...video, shows: [...video.shows, "sport language"] }, commuter), 0.5);
  assert.equal(fit({ ...video, shows: ["sport language"] }, commuter), 0);
});
test("finds the persona that nobody speaks to", () => assert.deepEqual(gaps().map((p) => p.name), ["Gift buyer"]));
test("right message with a weak start: change the start, not the message", () => assert.match(advice({ ...CONTENT[0], hook: 1 }), /first two seconds/));
