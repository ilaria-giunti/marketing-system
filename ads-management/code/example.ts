import { advise, CAMPAIGNS, TARGET_CPO } from "./rules.ts";

const names = { search: "Search, brand and products", back: "Visitors who come back", fresh: "New customers", test: "New test" };
const text = { raise: "raise the budget", cut: "lower the budget", renew: "new images first, people saw these too often", wait: "wait, too little data", hold: "no change" };
console.log(`Limit: €${TARGET_CPO} for each order. A budget never moves more than 20% at once.\n`);
for (const c of CAMPAIGNS) {
  const a = advise(c);
  console.log(`${names[c.id]}: €${c.day} a day, €${a.cpo.toFixed(2)} for each order`);
  console.log(`  proposal: ${text[a.kind]}${a.day !== c.day ? `, €${c.day} to €${a.day}` : ""}${["wait", "hold"].includes(a.kind) ? "" : "   [Approve] [Refuse]"}`);
}
