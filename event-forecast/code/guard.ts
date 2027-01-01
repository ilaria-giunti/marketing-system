import type { Check, GuardResult, GuardState, Policy, Proposal, Snapshot } from "./types.ts";

export const DEFAULT_POLICY: Policy = {
  monthlyCap: 24000, maxDailyIncrease: 0.1, maxWeeklyIncrease: 0.3, cooldownHours: 48, expiryHours: 12, approvers: ["owner"],
};
const HOUR = 3_600_000;

/** Change in euros a day: for the event that receives, and for the whole account. */
export function budgetEffect(p: Proposal): { event: number; total: number } {
  if (p.kind === "shift_budget") return { event: p.perDay, total: 0 };
  if (p.kind === "stop_ads") return { event: -p.savedPerDay, total: -p.savedPerDay };
  if (p.kind === "fix_step") return { event: 0, total: -(p.pause?.perDay ?? 0) };
  return { event: 0, total: 0 };
}

/** Plain code, no AI. Every check is returned, so a person can see why something was blocked. */
export function guard(
  p: Proposal, meta: { id: string; createdAt: number }, s: Snapshot, policy: Policy, state: GuardState, now: number, approver: string,
): GuardResult {
  const effect = budgetEffect(p);
  const after = state.totalDaily + effect.total;
  const last = state.lastBudgetChange[s.id];
  const hoursSince = last === undefined ? Infinity : (now - last) / HOUR;
  const age = (now - meta.createdAt) / HOUR;
  const spendEvent = Math.max(0, effect.event) * p.days;
  const eventCap = ((s.capacity - s.sold) / s.ticketsPerOrder) * s.ticketPrice * s.ticketsPerOrder * s.margin;
  const monthAfter = state.monthSpend + Math.max(0, after) * p.days;
  const checks: Check[] = [
    { id: "running", ok: !state.stopped, value: state.stopped ? 1 : 0, limit: 0 },
    { id: "approver", ok: policy.approvers.includes(approver), value: 0, limit: 0 },
    { id: "fresh", ok: age >= 0 && age <= policy.expiryHours, value: age, limit: policy.expiryHours },
    { id: "once", ok: !state.usedProposals.includes(meta.id), value: 0, limit: 0 },
    { id: "cooldown", ok: effect.event <= 0 || hoursSince >= policy.cooldownHours, value: hoursSince, limit: policy.cooldownHours },
    { id: "daily", ok: effect.total <= state.totalDaily * policy.maxDailyIncrease, value: effect.total, limit: state.totalDaily * policy.maxDailyIncrease },
    { id: "weekly", ok: effect.total <= 0 || after <= state.totalDailyWeekAgo * (1 + policy.maxWeeklyIncrease), value: after, limit: state.totalDailyWeekAgo * (1 + policy.maxWeeklyIncrease) },
    // cutting spend is always allowed, even over the cap
    { id: "monthly", ok: effect.total < 0 || monthAfter <= policy.monthlyCap, value: monthAfter, limit: policy.monthlyCap },
    { id: "event_cap", ok: spendEvent <= eventCap, value: spendEvent, limit: eventCap },
  ];
  return { allowed: p.kind !== "hold" && checks.every((c) => c.ok), checks };
}
