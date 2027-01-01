import { ideas, SAMPLE } from "./rules.ts";

console.log(`${SAMPLE.length} reviews read, corrected to the real number of stars\n`);
for (const i of ideas()) {
  console.log(`${i.theme}: in ${Math.round(i.share * 100)}% of reviews. ${i.use}`);
  if (i.quote) console.log(`  ${i.persona}: "${i.quote}"`);
}
