import type { AdsWindow, Diagnosis, LossKey, Snapshot, Step } from "./types.ts";

export const BENCHMARKS: Record<Step, { low: number; high: number | null }> = {
  view: { low: 0.35, high: 0.5 },
  cart: { low: 0.07, high: 0.15 },
  checkout: { low: 0.5, high: 0.7 },
  purchase: { low: 0.2, high: null },
};
const STEPS: Step[] = ["view", "cart", "checkout", "purchase"];
const MIN_CLICKS = 200;
const MIN_CHECKOUTS = 20;
const NOISE = 0.9; // a step has to lose more than 10% to count as worse

const ratio = (a: number, b: number) => (b > 0 ? a / b : 0);

export function rates(w: AdsWindow): Record<Step, number> {
  return {
    view: ratio(w.views, w.clicks),
    cart: ratio(w.carts, w.views),
    checkout: ratio(w.checkouts, w.carts),
    purchase: ratio(w.orders, w.checkouts),
  };
}

const emptyLoss = (): Record<LossKey, number> => ({ traffic: 0, view: 0, cart: 0, checkout: 0, purchase: 0, demand: 0 });

/** Split a whole number by weight. The parts always add up to the total. */
export function split(total: number, weights: Record<LossKey, number>): Record<LossKey, number> {
  const keys = Object.keys(weights) as LossKey[];
  const sum = keys.reduce((s, k) => s + weights[k], 0);
  const out = emptyLoss();
  if (sum <= 0 || total <= 0) return out;
  const exact = keys.map((k) => ({ k, v: (total * weights[k]) / sum }));
  for (const { k, v } of exact) out[k] = Math.floor(v);
  let left = total - keys.reduce((s, k) => s + out[k], 0);
  for (const { k } of exact.sort((a, b) => (b.v % 1) - (a.v % 1))) if (left-- > 0) out[k]++;
  return out;
}

export function diagnose(s: Snapshot): Diagnosis {
  const now = rates(s.ads);
  const before = rates(s.adsBefore);
  const steps = STEPS.map((step) => ({ step, value: now[step], before: before[step], ...BENCHMARKS[step] }));
  const base: Diagnosis = { status: "on_track", gap: 0, cause: null, bottleneck: null, tree: null, steps, lost: emptyLoss() };

  if (s.sold >= s.capacity) return { ...base, status: "sold_out" };
  if (s.ads.clicks < MIN_CLICKS || s.ads.checkouts < MIN_CHECKOUTS || s.ads.orders < 1)
    return { ...base, status: "insufficient_data" };

  const revenuePerOrder = s.ticketPrice * s.ticketsPerOrder;
  const cpo = s.ads.spend / s.ads.orders;
  const tree = {
    cpm: (s.ads.spend / s.ads.impressions) * 1000,
    ctr: s.ads.clicks / s.ads.impressions,
    cpc: s.ads.spend / s.ads.clicks,
    cr: s.ads.orders / s.ads.clicks,
    cpo,
    revenuePerOrder,
    roas: revenuePerOrder / cpo,
  };
  // Night events sell late, so being under the line is normal. Only leaving the range is a signal.
  if (s.sold >= s.expected.low) return { ...base, tree, status: s.sold > s.expected.high ? "ahead" : "on_track" };

  const gap = s.expected.mid - s.sold;
  // The bottleneck is the step furthest under its benchmark, not the one with the lowest rate.
  const under = steps.filter((x) => x.value < x.low).sort((a, b) => a.value / a.low - b.value / b.low);
  const bottleneck = under[0]?.step ?? null;

  const weights = emptyLoss();
  let funnelFactor = 1;
  for (const x of steps) {
    // with no earlier data, the benchmark is the reference
    const change = ratio(x.value, x.before || x.low);
    if (change < NOISE) {
      funnelFactor *= change;
      weights[x.step] = -Math.log(Math.max(change, 0.01));
    }
  }
  const totalExpected = s.channels.reduce((t, c) => t + c.expected, 0);
  for (const c of s.channels) {
    // what the channel lost on top of the funnel problem, which every channel shares
    const own = ratio(ratio(c.sold, c.expected), funnelFactor);
    if (own < NOISE) weights[c.id === "ads" ? "traffic" : "demand"] = (-Math.log(Math.max(own, 0.01)) * c.expected) / totalExpected;
  }
  if (Object.values(weights).every((w) => w === 0)) weights.demand = 1; // behind for a reason these data do not show

  const lost = split(gap, weights);
  const funnelLost = STEPS.reduce((t, k) => t + lost[k], 0);
  const biggest = Math.max(funnelLost, lost.traffic, lost.demand);
  const cause = bottleneck || biggest === funnelLost ? "funnel" : biggest === lost.traffic ? "traffic" : "demand";
  const worst = [...STEPS].sort((a, b) => lost[b] - lost[a])[0];
  return { status: "behind", gap, cause, bottleneck: cause === "funnel" ? (bottleneck ?? worst) : null, tree, steps, lost };
}
