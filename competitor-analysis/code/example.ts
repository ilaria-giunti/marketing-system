import { CHECKS, moves } from "./rules.ts";

for (let i = 1; i < CHECKS.length; i++) {
  console.log(`Check ${i}`);
  for (const m of moves(CHECKS[i - 1], CHECKS[i])) console.log(`  ${m.trip}, ${m.kind}: ${m.text}\n    answer: ${m.answer}`);
}
