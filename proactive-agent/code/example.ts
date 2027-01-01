import { day } from "./rules.ts";

for (const s of day()) {
  console.log(`${String(s.hour).padStart(2, "0")}:00  ${s.choice}: ${s.text}`);
  console.log(`       why: ${s.why}${s.choice === "only in the log" ? "" : `. Proposal: ${s.proposal}`}`);
}
