import { creativePlan, type Cell } from "./rules.ts";

const images = ["Product alone", "Shoe in use", "Customer review"], people = ["Bargain hunters", "Commuters", "Runners"];
const name = (c: Cell) => `${images[c.r]}, for ${people[c.c]}`;
for (const goal of ["clicks", "sales"] as const) {
  const p = creativePlan(goal);
  console.log(`Goal: ${goal}`);
  console.log(`  scale: ${name(p.scale)} (${(p.scale.rate * 100).toFixed(2)}% of views)`);
  console.log(`  stop:  ${name(p.stop)} (${(p.stop.rate * 100).toFixed(2)}% of views)`);
  for (const t of p.test) console.log(`  test more: ${name(t)}. It looks good, but too few people saw it.`);
}
console.log("\nThe goal changes the answer. The best image for clicks is not the best one for sales.");
