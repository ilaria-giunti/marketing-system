import { DIMS, metric, sum, type Filter, type ShopData } from "./shop.ts";

export interface Advice {
  id: string; kind: "returns" | "conversion" | "cpo"; filter: Filter;
  now: number; before: number;
  loss: number; // euros of margin lost in the last 4 weeks against the earlier level
  gain: { low: number; mid: number; high: number }; // over 6 weeks
}
const NOW = 4, BASE = 8, PLAN = 6;
const Z = 3.5; // 32 comparisons at once: a low bar would invent problems
/** Share of the loss an action usually wins back. An assumption: the impact page is where it gets checked. */
export const RECOVERY = { low: 0.3, mid: 0.5, high: 0.7 };

const drift = (a: number, n: number, b: number, m: number) => {
  const p = (a + b) / (n + m);
  // 6% extra spread per week: real shops move more than pure chance
  return (a / n - b / m) / Math.sqrt(p * (1 - p) * (1 / n + 1 / m) + (0.06 * p) ** 2 * (1 / NOW + 1 / BASE));
};

/** Looks everywhere, returns only what is large, unlikely to be chance, and worth money. Largest loss first. */
export function recommend(data: ShopData): Advice[] {
  const end = data.weeks, mid = end - NOW, start = mid - BASE;
  const out: Advice[] = [];
  const add = (kind: Advice["kind"], filter: Filter, now: number, before: number, loss: number) => {
    const g = (r: number) => Math.round((loss * r * PLAN) / NOW);
    out.push({ id: `${kind}-${Object.values(filter).flat().join("-")}`, kind, filter, now, before, loss: Math.round(loss), gain: { low: g(RECOVERY.low), mid: g(RECOVERY.mid), high: g(RECOVERY.high) } });
  };
  for (const category of DIMS.category)
    for (const country of DIMS.country) {
      const f: Filter = { category: [category], country: [country] };
      const a = sum(data.rows, f, mid, end), b = sum(data.rows, f, start, mid);
      if (a.orders < 50 || b.orders < 50) continue;
      const gain = (a.revenue / a.orders) * data.margin; // margin, so lost sales and ad costs can be compared
      const r1 = a.returned / a.orders, r0 = b.returned / b.orders, c1 = a.orders / a.sessions, c0 = b.orders / b.sessions;
      if (drift(a.returned, a.orders, b.returned, b.orders) > Z) add("returns", f, r1, r0, (r1 - r0) * a.orders * gain);
      if (drift(a.orders, a.sessions, b.orders, b.sessions) < -Z) add("conversion", f, c1, c0, (c0 - c1) * a.sessions * gain);
    }
  for (const channel of ["google", "meta"])
    for (const category of DIMS.category) {
      const f: Filter = { channel: [channel], category: [category] };
      const a = sum(data.rows, f, mid, end), b = sum(data.rows, f, start, mid);
      const now = metric(a, "cpo"), before = metric(b, "cpo");
      if (now === null || before === null || a.orders < 50) continue;
      const z = Math.log(now / before) / Math.sqrt(1 / a.orders + 1 / b.orders + 0.06 ** 2 * (1 / NOW + 1 / BASE));
      const breakeven = (a.revenue / a.orders) * data.margin;
      if (z > Z && now > breakeven) add("cpo", f, now, before, a.spend - a.orders * before);
    }
  return out.sort((x, y) => y.loss - x.loss);
}
