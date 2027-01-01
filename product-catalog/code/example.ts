import { changes, HOURS } from "./rules.ts";

const text = { new: "new trip, added to the catalog", soldout: "sold out, taken out of the ads", back: "seats are free again, back in the ads" };
for (let h = 1; h < HOURS.length; h++) {
  console.log(`Update ${h}, ${HOURS[h].length} trips read from the site`);
  const found = changes(HOURS[h - 1], HOURS[h]).filter((a) => a.kind !== "rival");
  for (const a of found) console.log(`  ${a.id}: ${text[a.kind as keyof typeof text]}`);
  if (!found.length) console.log("  nothing to report");
}
console.log("\nCatalog now\n  trip     price   seats  in the ads");
for (const t of HOURS.at(-1)!) console.log(`  ${t.id.padEnd(8)} €${t.price}  ${String(t.seats).padEnd(5)}  ${t.seats ? "yes" : "no"}`);
