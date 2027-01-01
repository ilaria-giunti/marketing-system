import { readFileSync } from "node:fs";
import { read, run } from "./ask.ts";
import { impact } from "./impact.ts";
import { recommend } from "./recommend.ts";
import type { ShopData } from "./shop.ts";

const data = JSON.parse(readFileSync(new URL("./shop.json", import.meta.url), "utf8")) as ShopData;
const question = "Which country sends back the most shoes?", r = read(question, data.weeks);
console.log(`1. ASK: ${question}`);
if (r.kind === "ok") for (const p of run(data, r.query).points) console.log(`   ${p.key.padEnd(10)} ${((p.value ?? 0) * 100).toFixed(1)}%`);
console.log("\n2. NEXT ACTIONS: what changed and costs money");
for (const a of recommend(data)) console.log(`   ${a.kind} in ${Object.values(a.filter).flat().join(", ")}: €${a.loss} in 4 weeks`);
console.log("\n3. IMPACT: did the past actions work?");
for (const a of data.actions) {
  const i = impact(data, a);
  console.log(`   ${a.id}: ${i.verdict}${i.verdict === "running" ? "" : `, €${Math.round(i.euros.low)} to €${Math.round(i.euros.high)}`}`);
}
