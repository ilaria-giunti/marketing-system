import type { Diagnosis, Proposal, Range, Snapshot } from "./types.ts";

/**
 * The next euro buys less than the average euro. These factors are an assumption, not a measurement:
 * only an experiment such as a geo test can tell the real one.
 */
export const MARGINAL = { best: 1, likely: 1.25, worst: 1.6 };

const round = (r: Range): Range => ({ low: Math.round(r.low), mid: Math.round(r.mid), high: Math.round(r.high) });
const clamp = (r: Range, max: number): Range => ({ low: Math.min(r.low, max), mid: Math.min(r.mid, max), high: Math.min(r.high, max) });

export function propose(s: Snapshot, d: Diagnosis, donor?: Snapshot): Proposal {
  const days = Math.max(0, Math.min(7, s.lead));
  const base = { eventId: s.id, days };
  const hold = (reason: Extract<Proposal, { kind: "hold" }>["reason"]): Proposal => ({ ...base, kind: "hold", reason });

  if (d.status === "sold_out") return s.dailySpend > 0 ? { ...base, kind: "stop_ads", savedPerDay: s.dailySpend } : hold("no_seats");
  if (d.status === "insufficient_data") return hold("insufficient_data");
  if (d.status !== "behind" || !d.tree || days === 0) return hold("on_track");

  const seats = s.capacity - s.sold;
  const free = donor && donor.id !== s.id && donor.sold >= donor.capacity ? donor.dailySpend : 0;
  const ticketsFor = (euros: number, factor: number) => (euros / (d.tree!.cpo * factor)) * s.ticketsPerOrder;

  if (d.cause === "funnel" && d.bottleneck) {
    const step = d.steps.find((x) => x.step === d.bottleneck)!;
    const normal = step.before || step.low;
    const workingDays = (days - 1) / days; // a fix takes about one day
    const gain = (target: number) => Math.max(0, s.expectedNext7 * (days / 7) * workingDays * ((target - step.value) / normal));
    const full = gain(normal);
    const euros = (free || s.dailySpend * 0.1) * days;
    return {
      ...base, kind: "fix_step", step: step.step,
      extraTickets: round(clamp({ low: Math.min(gain(step.low), full), mid: full, high: full * 1.15 }, seats)),
      pause: free > 0 ? { eventId: donor!.id, perDay: free } : null,
      ifSpentAnyway: { euros: Math.round(euros), tickets: Math.round(Math.min(ticketsFor(euros, MARGINAL.likely), seats)) },
    };
  }
  if (d.cause === "demand") return hold("demand");
  if (free <= 0) return hold("no_budget_to_move");

  const marginalCpo = d.tree.cpo * MARGINAL.likely;
  const maxCpo = d.tree.revenuePerOrder * s.margin;
  if (marginalCpo > maxCpo) return hold("cpo_too_high");
  const euros = free * days;
  return {
    ...base, kind: "shift_budget", fromId: donor!.id, perDay: free, euros, marginalCpo, maxCpo,
    extraTickets: round(clamp({ low: ticketsFor(euros, MARGINAL.worst), mid: ticketsFor(euros, MARGINAL.likely), high: ticketsFor(euros, MARGINAL.best) }, seats)),
  };
}
