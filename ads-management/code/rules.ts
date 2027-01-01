/** The rules behind this example. Pure functions, invented data. */

export interface Campaign { id: "search" | "back" | "fresh" | "test"; day: number; orders: number; seen: number }
/** day = budget a day, orders = last 7 days, seen = times each person saw the ad */
export const CAMPAIGNS: Campaign[] = [
  { id: "search", day: 200, orders: 70, seen: 1.4 },
  { id: "back", day: 150, orders: 21, seen: 2.1 },
  { id: "fresh", day: 120, orders: 27, seen: 4.3 },
  { id: "test", day: 20, orders: 2, seen: 1.1 },
];
export const TARGET_CPO = 30;
/** What the agent proposes. A budget never moves more than 20% at once. */
export function advise(c: Campaign): { kind: "raise" | "cut" | "renew" | "wait" | "hold"; day: number; cpo: number } {
  const spent = c.day * 7, cpo = c.orders ? spent / c.orders : Infinity;
  const say = (kind: "raise" | "cut" | "renew" | "wait" | "hold", day = c.day) => ({ kind, day, cpo });
  if (spent < 5 * TARGET_CPO) return say("wait");
  if (c.seen >= 4) return say("renew");
  if (cpo <= 0.8 * TARGET_CPO) return say("raise", Math.round(c.day * 1.2));
  if (cpo >= 1.2 * TARGET_CPO) return say("cut", Math.round(c.day * 0.8));
  return say("hold");
}
