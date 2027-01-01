/** Six invented tires, and the rules that move one ad budget between them. */

export interface Tire { name: string; size: string; price: number; market: number; orders: number; base: number; start: number }
export type Call = "raise" | "cut" | "hold" | "few";
export interface Promo { tire: number; cut: number }

/** the thresholds of the real method */
export const RULES = { orders: 15, band: 0.15, step: 0.2 };

/** base: sales for each ad euro when our price equals the market price; start: ad euros a day */
export const TIRES: Tire[] = [
  { name: "Norvik", size: "205/55 R16", price: 72, market: 80, orders: 96, base: 4.5, start: 80 },
  { name: "Alta", size: "195/65 R15", price: 61, market: 66, orders: 64, base: 4.4, start: 70 },
  { name: "Corsa", size: "225/45 R17", price: 94, market: 95, orders: 71, base: 4.5, start: 110 },
  { name: "Terra", size: "215/60 R17", price: 109, market: 99, orders: 62, base: 4.4, start: 150 },
  { name: "Lumen", size: "225/40 R18", price: 118, market: 104, orders: 58, base: 4.6, start: 190 },
  { name: "Passo", size: "235/35 R19", price: 149, market: 151, orders: 6, base: 4.6, start: 40 },
];
export const START = TIRES.map((t) => t.start);

/** What the others ask. A promotion lowers it for one tire. */
export const others = (i: number, promo?: Promo) => TIRES[i].market * (promo?.tire === i ? 1 - promo.cut : 1);
/** Sales for each ad euro. Assumptions: buyers compare prices, and each extra euro returns a little less. */
export const roas = (i: number, budget: number, promo?: Promo) => TIRES[i].base * (others(i, promo) / TIRES[i].price) ** 4 * (budget / TIRES[i].start) ** -0.3;

export const spent = (budgets: number[]) => budgets.reduce((t, b) => t + b, 0);
export const sales = (budgets: number[], promo?: Promo) => budgets.reduce((t, b, i) => t + b * roas(i, b, promo), 0);

/** One decision for each tire, against the average of all. */
export function calls(budgets: number[], promo?: Promo): Call[] {
  const average = sales(budgets, promo) / spent(budgets);
  return TIRES.map((t, i) => {
    if (t.orders < RULES.orders) return "few";
    const v = roas(i, budgets[i], promo) / average;
    return Math.abs(v - 1) < RULES.band ? "hold" : v > 1 ? "raise" : "cut";
  });
}

/** One round: what the cuts free is exactly what the raises get, so the total stays the same. */
export function round(budgets: number[], promo?: Promo): number[] {
  const say = calls(budgets, promo);
  const room = (c: Call) => budgets.reduce((t, b, i) => t + (say[i] === c ? b * RULES.step : 0), 0);
  const moved = Math.min(room("raise"), room("cut"));
  return budgets.map((b, i) => (say[i] === "raise" ? b + (b * RULES.step * moved) / room("raise") : say[i] === "cut" ? b - (b * RULES.step * moved) / room("cut") : b));
}

/** Budgets after each round, starting from the given ones. */
export function play(from: number[], rounds: number, promo?: Promo): number[][] {
  const out = [from];
  for (let i = 0; i < rounds; i++) out.push(round(out[i], promo));
  return out;
}
