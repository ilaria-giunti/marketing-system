import { readFileSync } from "node:fs";
import { diagnose } from "./diagnose.ts";
import { propose } from "./propose.ts";
import { donorSnapshot, eventSnapshot, type ClubData } from "./scenario.ts";

const data = JSON.parse(readFileSync(new URL("./club.json", import.meta.url), "utf8")) as ClubData;
for (const id of ["checkout", "traffic"] as const) {
  const night = eventSnapshot(data, id), d = diagnose(night), p = propose(night, d, donorSnapshot(data));
  console.log(`Story "${id}": ${night.sold} tickets sold, ${Math.round(night.expected.mid)} expected, ${night.lead} days to go`);
  console.log(`  status: ${d.status}, tickets missing: ${Math.round(d.gap)}`);
  console.log(`  where:  ${Object.entries(d.lost).filter(([, n]) => n > 0).map(([k, n]) => `${k} ${Math.round(n)}`).join(", ")}`);
  console.log(`  action: ${p.kind}${"step" in p ? ` (${p.step})` : ""}${"perDay" in p ? ` €${p.perDay} a day` : ""}`);
  if ("extraTickets" in p) console.log(`  expected: ${Math.round(p.extraTickets.low)} to ${Math.round(p.extraTickets.high)} more tickets`);
  console.log("  waiting for a person to approve\n");
}
