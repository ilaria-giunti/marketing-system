import { DIMS, sum, type Action, type ShopData, type Sum } from "./shop.ts";

export type Verdict = "reached" | "below" | "unclear" | "worse" | "running";
export interface Impact {
  verdict: Verdict; weeksSeen: number;
  effect: { low: number; mid: number; high: number }; // relative change against the other countries
  euros: { low: number; mid: number; high: number };
  expectedEuros: number;
  series: { week: number; treated: number; control: number }[]; // 100 = level before the action
}
const BEFORE = 8;

/** What moves: money kept per visit, or the share of orders sent back. */
const kpi = (t: Sum, k: Action["kpi"]) => (k === "returns" ? t.returned / t.orders : t.revenue / t.sessions);

/**
 * Before and after is not enough: season moves everything. So the same product in the other countries is the comparison.
 * Assumption: without the action, both would have moved together.
 */
export function impact(data: ShopData, a: Action): Impact {
  const others = DIMS.country.filter((c) => c !== a.country);
  const end = Math.min(a.start + a.weeks, data.weeks), from = Math.max(0, a.start - BEFORE);
  const weeks = Array.from({ length: end - from }, (_, i) => from + i);
  const at = (w: number, country: string[]) => kpi(sum(data.rows, { category: [a.category], country }, w, w + 1), a.kpi);
  const raw = weeks.map((week) => ({ week, treated: at(week, [a.country]), control: at(week, others) }));
  const mean = (v: number[]) => v.reduce((s, x) => s + x, 0) / v.length;
  const variance = (v: number[]) => v.reduce((s, x) => s + (x - mean(v)) ** 2, 0) / Math.max(1, v.length - 1);
  const gap = (after: boolean) => raw.filter((r) => r.week >= a.start === after).map((r) => Math.log(r.treated / r.control));
  const b = gap(false), c = gap(true);
  const level = (k: "treated" | "control") => mean(raw.filter((r) => r.week < a.start).map((r) => r[k]));
  const series = raw.map((r) => ({ week: r.week, treated: (r.treated / level("treated")) * 100, control: (r.control / level("control")) * 100 }));

  const seen = sum(data.rows, { category: [a.category], country: [a.country] }, a.start, end);
  const rel = mean(c) - mean(b);
  const spread = ((b.length - 1) * variance(b) + (c.length - 1) * variance(c)) / Math.max(1, b.length + c.length - 2);
  const half = 1.78 * Math.sqrt(spread * (1 / b.length + 1 / c.length)); // about 90%
  const effect = { low: Math.exp(rel - half) - 1, mid: Math.exp(rel) - 1, high: Math.exp(rel + half) - 1 };
  const aov = seen.revenue / seen.orders;
  const now = kpi(seen, a.kpi);
  const without = now / (1 + effect.mid); // where the number would be with no effect
  const money = (e: number) => Math.round(without * e * (a.kpi === "returns" ? -seen.orders * aov : seen.sessions)); // fewer returns is money kept
  const ends = [money(effect.low), money(effect.high)];
  const euros = { low: Math.min(...ends), mid: money(effect.mid), high: Math.max(...ends) };
  const expectedEuros = money(a.expected);
  const verdict: Verdict = end < a.start + a.weeks ? "running" : euros.high < 0 ? "worse" : euros.low <= 0 ? "unclear" : euros.mid >= 0.8 * expectedEuros ? "reached" : "below";
  return { verdict, weeksSeen: end - a.start, effect, euros, expectedEuros, series };
}
