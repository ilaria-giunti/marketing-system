import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { diagnose, split } from "./diagnose.ts";
import { DEFAULT_POLICY, guard } from "./guard.ts";
import { ifNothingChanges, pace } from "./projection.ts";
import { propose } from "./propose.ts";
import { donorSnapshot, eventSnapshot, startingState, type ClubData } from "./scenario.ts";
import type { GuardState, Proposal, Snapshot } from "./types.ts";

const data = JSON.parse(readFileSync(new URL("./club.json", import.meta.url), "utf8")) as ClubData;
const broken = eventSnapshot(data, "checkout");
const traffic = eventSnapshot(data, "traffic");
const donor = donorSnapshot(data);
const run = (s: Snapshot, d?: Snapshot) => propose(s, diagnose(s), d);
const NOW = 1_800_000_000_000;
const HOUR = 3_600_000;
const check = (p: Proposal, s: Snapshot, patch: Partial<GuardState> = {}, now = NOW, who = "owner") =>
  guard(p, { id: "p1", createdAt: NOW }, s, DEFAULT_POLICY, { ...startingState(data, "traffic"), ...patch }, now, who);
const failed = (r: ReturnType<typeof check>) => r.checks.filter((c) => !c.ok).map((c) => c.id);

test("broken checkout: finds the step and never asks for more spend", () => {
  const d = diagnose(broken);
  assert.equal(d.cause, "funnel");
  assert.equal(d.bottleneck, "purchase");
  const p = run(broken, donor);
  assert.equal(p.kind, "fix_step");
  if (p.kind === "fix_step") assert.ok(p.ifSpentAnyway.tickets < p.extraTickets.low);
});

test("healthy funnel, missing traffic: moves budget and keeps the total flat", () => {
  assert.equal(diagnose(traffic).cause, "traffic");
  const p = run(traffic, donor);
  assert.equal(p.kind, "shift_budget");
  const r = check(p, traffic);
  assert.ok(r.allowed, failed(r).join());
  assert.equal(r.checks.find((c) => c.id === "daily")!.value, 0);
});

test("bottleneck is the step furthest under benchmark, not the lowest rate", () => {
  const d = diagnose(broken);
  const lowest = [...d.steps].sort((a, b) => a.value - b.value)[0];
  const s = { ...broken, ads: { ...broken.ads, clicks: 5000, views: 2300, carts: 230, checkouts: 60, orders: 24 } };
  assert.equal(diagnose(s).bottleneck, "checkout"); // 26% is higher than cart's 10%, but far under 50%
  assert.ok(lowest);
});

test("lost tickets always add up to the gap", () => {
  for (const s of [broken, traffic]) {
    const d = diagnose(s);
    assert.equal(Object.values(d.lost).reduce((a, b) => a + b, 0), d.gap);
    assert.equal(d.gap, s.expected.mid - s.sold);
  }
  const parts = split(100, { traffic: 1, view: 1, cart: 1, checkout: 0, purchase: 0, demand: 0 });
  assert.equal(Object.values(parts).reduce((a, b) => a + b, 0), 100);
});

test("does not spend when the next order costs more than it earns", () => {
  const p = run({ ...traffic, margin: 0.1 }, donor);
  assert.deepEqual([p.kind, p.kind === "hold" && p.reason], ["hold", "cpo_too_high"]);
});

test("inside the normal range is not an alarm", () => {
  const p = run({ ...traffic, sold: traffic.expected.low }, donor);
  assert.deepEqual([p.kind, p.kind === "hold" && p.reason], ["hold", "on_track"]);
});

test("all channels weak with a healthy funnel: demand, so no extra spend", () => {
  const s = { ...traffic, channels: [{ id: "ads" as const, sold: 180, expected: 185 }, { id: "other" as const, sold: 20, expected: 100 }] };
  const p = run(s, donor);
  assert.deepEqual([p.kind, p.kind === "hold" && p.reason], ["hold", "demand"]);
});

test("new event with no data: says so, and never returns NaN", () => {
  const zero = { days: 0, spend: 0, impressions: 0, clicks: 0, views: 0, carts: 0, checkouts: 0, orders: 0 };
  const s = { ...traffic, sold: 0, ads: zero, adsBefore: zero };
  const d = diagnose(s);
  assert.equal(d.status, "insufficient_data");
  assert.ok(!JSON.stringify(d).includes("null,\"before\":null") && d.steps.every((x) => Number.isFinite(x.value)));
  const noHistory = diagnose({ ...broken, adsBefore: zero });
  assert.equal(Object.values(noHistory.lost).reduce((a, b) => a + b, 0), noHistory.gap);
});

test("sold out with ads on: stop them, never raise them", () => {
  const p = run(donor);
  assert.deepEqual([p.kind, p.kind === "stop_ads" && p.savedPerDay], ["stop_ads", data.donor.dailySpend]);
  assert.ok(check(p, donor, { monthSpend: 999_999 }).allowed, "cutting spend must work over the cap too");
});

test("a proposal never promises more tickets than there are seats", () => {
  const p = run({ ...traffic, capacity: traffic.sold + 5 }, donor);
  assert.ok(p.kind === "shift_budget" && p.extraTickets.high <= 5);
});

test("guard blocks: expired, stopped, reused, stranger, cooldown, monthly cap", () => {
  const p = run(traffic, donor);
  assert.deepEqual(failed(check(p, traffic, {}, NOW + 13 * HOUR)), ["fresh"]);
  assert.deepEqual(failed(check(p, traffic, { stopped: true })), ["running"]);
  assert.deepEqual(failed(check(p, traffic, { usedProposals: ["p1"] })), ["once"]);
  assert.deepEqual(failed(check(p, traffic, {}, NOW, "stranger")), ["approver"]);
  assert.deepEqual(failed(check(p, traffic, { lastBudgetChange: { [traffic.id]: NOW - 47 * HOUR } })), ["cooldown"]);
  assert.deepEqual(failed(check(p, traffic, { monthSpend: 23_999 })), ["monthly"]);
});

test("guard blocks moving more money than the seats left can pay back", () => {
  const s = { ...traffic, sold: traffic.capacity - 10 };
  assert.deepEqual(failed(check(run(traffic, donor), s)), ["event_cap"]);
});

test("projection: slower pace gives fewer tickets, never fewer than today or more than capacity", () => {
  for (const s of [broken, traffic]) {
    const p = ifNothingChanges(s);
    assert.ok(p > s.sold && p < s.sold + s.expectedNext7);
  }
  assert.equal(pace({ ...broken, channels: [] }), 1);
  assert.equal(ifNothingChanges({ ...broken, sold: broken.capacity }), broken.capacity);
});
