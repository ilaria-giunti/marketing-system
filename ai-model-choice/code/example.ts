import { MODELS, NEEDS, pickModel } from "./rules.ts";

console.log("Model    Quality  Cost  Seconds");
for (const m of MODELS) console.log(`${m.id.padEnd(8)} ${String(m.quality).padEnd(8)} ${String(m.cost).padEnd(5)} ${m.seconds}`);
console.log("\nThe cheapest model that is good enough:");
for (const [job, need] of Object.entries(NEEDS)) console.log(`  ${job.padEnd(10)} needs ${need}  use ${pickModel(need, "value").id}`);
