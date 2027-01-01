import { schedule, TASKS } from "./rules.ts";

for (const late of [0, 2, 4]) {
  const plan = schedule(late);
  console.log(`Creatives late by ${late} days: launch ends on day ${plan.at(-1)!.end}`);
  plan.forEach((t, i) => console.log(`  ${TASKS[i].id.padEnd(9)} ${" ".repeat(t.start)}${"#".repeat(t.end - t.start)}`));
}
