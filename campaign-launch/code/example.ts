import { checks, DRAFT, status, type Draft } from "./rules.ts";

const show = (d: Draft, who?: string) => {
  for (const c of checks(d)) console.log(`  ${c.ok ? "ok  " : c.stops ? "STOP" : "warn"}  ${c.text}`);
  console.log(`  status: ${status(d, who)}\n`);
};
console.log(`${DRAFT.name}, first check`);
show(DRAFT);
const fixed: Draft = { ...DRAFT, utm: true, adPrice: 99, images: ["feed", "story"] };
console.log("After the fixes");
show(fixed);
console.log(`After a person approves: ${status(fixed, "Ilaria")}`);
