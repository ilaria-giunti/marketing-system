import { MESSAGES, MODELS, route } from "./rules.ts";

let cost = 0;
for (const m of MESSAGES) {
  const r = route(m);
  cost += r.cost;
  console.log(`"${m}"\n  ${r.agent}, ${r.model} model (${r.effort})`);
}
console.log(`\nCost: ${cost}. Always on the large model: ${MESSAGES.length * MODELS.hard.cost}.`);
