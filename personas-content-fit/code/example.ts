import { advice, CONTENT, fit, gaps, PERSONAS } from "./rules.ts";

for (const c of CONTENT) {
  console.log(c.name);
  console.log(`  fit: ${PERSONAS.map((p) => `${p.name} ${Math.round(fit(c, p) * 100)}%`).join(", ")}`);
  console.log(`  ${advice(c)}`);
}
for (const p of gaps()) console.log(`\nNobody speaks to: ${p.name}. Create one that shows: ${p.wants.join(", ")}`);
