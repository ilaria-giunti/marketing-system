import { firstBreak, ORDERS } from "./rules.ts";

const steps = ["site", "tag manager", "Google Analytics"];
console.log(["order", ...steps].map((s) => s.padEnd(12)).join(""));
ORDERS.forEach((o, i) => console.log([`#${i + 1}`, ...o].map((s) => s.padEnd(12)).join("")));
const at = firstBreak(ORDERS);
console.log(at < 0 ? "\nThe country is the same at each step." : `\nThe country changes between ${steps[at - 1]} and ${steps[at]}. Fix this step first.`);
console.log("Until then, do not decide the budget of each country.");
