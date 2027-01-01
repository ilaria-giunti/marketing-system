/** Synthetic sales for a fictional fashion shop. Only this file knows what really happened. Run: node analytics/generate-shop.ts */
import { writeFileSync } from "node:fs";
import { DIMS, type Action, type Row, type ShopData } from "./shop.ts";

export const WEEKS = 30;
export const ACTIONS: Action[] = [
  { id: "reviews", category: "bags", country: "germany", start: 10, weeks: 6, kpi: "value", expected: 0.12 },
  { id: "sizes", category: "dresses", country: "italy", start: 12, weeks: 6, kpi: "returns", expected: -0.22 },
  { id: "bundle", category: "knitwear", country: "france", start: 15, weeks: 6, kpi: "value", expected: 0.18 },
  { id: "welcome", category: "shoes", country: "italy", start: 17, weeks: 6, kpi: "value", expected: 0.3 },
  { id: "speed", category: "dresses", country: "germany", start: 27, weeks: 6, kpi: "value", expected: 0.1 },
];

export function random(seed: number) {
  let a = seed >>> 0;
  return () => { // mulberry32
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** quiet = no problems and no effects, to check that the analysis stays silent. */
export function makeShop(seed: number, quiet = false): ShopData {
  const u = random(seed);
  const gauss = () => Math.sqrt(-2 * Math.log(1 - u())) * Math.cos(2 * Math.PI * u());
  const draw = (mean: number) => Math.max(0, Math.round(mean + Math.sqrt(mean) * gauss()));
  const visits = { google: 2600, meta: 3100, email: 1100, direct: 1300 } as Record<string, number>;
  const converts = { google: 0.027, meta: 0.019, email: 0.041, direct: 0.034 } as Record<string, number>;
  const click = { google: 0.62, meta: 0.44 } as Record<string, number>;
  const price = { dresses: 118, knitwear: 96, shoes: 142, bags: 171 } as Record<string, number>;
  const back = { dresses: 0.27, knitwear: 0.17, shoes: 0.25, bags: 0.09 } as Record<string, number>;
  const size = { italy: 1, germany: 0.78, france: 0.62 } as Record<string, number>;
  const rows: Row[] = [];
  for (let w = 0; w < WEEKS; w++) {
    const season = 1 + 0.16 * Math.sin((w / WEEKS) * 2 * Math.PI);
    DIMS.category.forEach((cat, c) => DIMS.country.forEach((co, k) => {
      const mood = Math.exp(0.03 * gauss()); // what moves a whole segment in a week
      DIMS.channel.forEach((ch, h) => {
        let cr = converts[ch] * mood, aov = price[cat], ret = back[cat] * (co === "germany" ? 1.25 : 1), cpc = click[ch] ?? 0;
        if (!quiet) {
          const on = (id: string) => { const a = ACTIONS.find((x) => x.id === id)!; return a.category === cat && a.country === co && w >= a.start; };
          if (on("sizes")) ret *= 0.74;
          if (on("bundle")) { cr *= 1.06; aov *= 1.15; }
          if (on("welcome")) { cr *= 1.24; aov *= 0.9; }
          if (on("speed")) cr *= 1.07;
          // "reviews" does nothing on purpose
          if (cat === "shoes" && co === "germany" && w >= WEEKS - 4) ret *= 1.55;
          if (cat === "bags" && co === "france" && w >= WEEKS - 4) cr *= 0.6;
          if (ch === "meta" && cat === "knitwear" && w >= WEEKS - 4) cpc *= 2.1;
        }
        const sessions = draw(visits[ch] * size[co] * season);
        const orders = Math.min(sessions, draw(sessions * cr));
        const returned = Math.min(orders, draw(orders * ret));
        rows.push([w, h, c, k, sessions, orders, Math.round(orders * aov * (1 + 0.02 * gauss())), returned, Math.round(sessions * cpc)]);
      });
    }));
  }
  return { weeks: WEEKS, margin: 0.38, rows, actions: ACTIONS };
}

if (import.meta.main) {
  const data = makeShop(20270102);
  writeFileSync(new URL("./shop.json", import.meta.url), JSON.stringify(data) + "\n");
  console.log(`shop.json: ${data.rows.length} rows`);
}
