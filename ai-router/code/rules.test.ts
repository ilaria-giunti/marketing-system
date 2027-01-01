import assert from "node:assert/strict";
import test from "node:test";
import { effort, MESSAGES, route } from "./rules.ts";

test("each message gets its agent and its model", () => {
  assert.deepEqual(MESSAGES.map((m) => `${route(m).agent}, ${route(m).model}`), [
    "General agent, small", "General agent, medium", "Content agent, medium", "Competitor agent, medium", "Ads agent, large",
  ]);
});
test("a yes is never small talk, because it can start real work", () => {
  for (const yes of ["ok", "Yes, go ahead", "approved"]) assert.equal(effort(yes), "normal");
});
test("files and long texts need more", () => {
  assert.equal(effort("hi", 1), "normal");
  assert.equal(effort("read these", 3), "hard");
  assert.equal(effort("a ".repeat(800)), "hard");
});
