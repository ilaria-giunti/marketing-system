export type Dim = "channel" | "category" | "country";
export type Metric = "revenue" | "orders" | "sessions" | "conversion" | "aov" | "returns" | "spend" | "cpo" | "roas";
export type Filter = Partial<Record<Dim, string[]>>;

export const DIMS: Record<Dim, string[]> = {
  channel: ["google", "meta", "email", "direct"],
  category: ["dresses", "knitwear", "shoes", "bags"],
  country: ["italy", "germany", "france"],
};
const COLUMN: Record<Dim, number> = { channel: 1, category: 2, country: 3 };

/** week, channel, category, country (as positions in DIMS), sessions, orders, revenue, returned orders, spend */
export type Row = [number, number, number, number, number, number, number, number, number];

/** An action the team took on one category in one country. */
export interface Action { id: string; category: string; country: string; start: number; weeks: number; kpi: "value" | "returns"; expected: number }
export interface ShopData { weeks: number; margin: number; rows: Row[]; actions: Action[] }

export interface Sum { sessions: number; orders: number; revenue: number; returned: number; spend: number; paidOrders: number; paidRevenue: number }

export function sum(rows: Row[], filter: Filter = {}, from = 0, to = Infinity): Sum {
  const tests = (Object.keys(filter) as Dim[]).map((d) => [COLUMN[d], new Set(filter[d]!.map((v) => DIMS[d].indexOf(v)))] as const);
  const t: Sum = { sessions: 0, orders: 0, revenue: 0, returned: 0, spend: 0, paidOrders: 0, paidRevenue: 0 };
  for (const r of rows) {
    if (r[0] < from || r[0] >= to || tests.some(([c, ok]) => !ok.has(r[c]))) continue;
    t.sessions += r[4]; t.orders += r[5]; t.revenue += r[6]; t.returned += r[7]; t.spend += r[8];
    if (r[8] > 0) { t.paidOrders += r[5]; t.paidRevenue += r[6]; }
  }
  return t;
}

/** null means "cannot be calculated", for example ad cost for email. Never a silent zero. */
export function metric(t: Sum, m: Metric): number | null {
  const div = (a: number, b: number) => (b > 0 ? a / b : null);
  switch (m) {
    case "conversion": return div(t.orders, t.sessions);
    case "aov": return div(t.revenue, t.orders);
    case "returns": return div(t.returned, t.orders);
    case "cpo": return t.spend > 0 ? div(t.spend, t.paidOrders) : null;
    case "roas": return div(t.paidRevenue, t.spend);
    default: return t[m];
  }
}
