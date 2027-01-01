/** When does the agent write first, and when does it stay quiet? Pure functions, invented data. */

/** lossDay: euros lost each day if nobody acts. */
export interface Signal { id: string; hour: number; text: string; lossDay: number; proposal?: string }
export type Choice = "write now" | "next summary" | "only in the log";

export const SIGNALS: Signal[] = [
  { id: "checkout-down", hour: 3, text: "the payment page gives an error", lossDay: 2400, proposal: "pause the ads until it works" },
  { id: "promo-rival", hour: 9, text: "a competitor started a -10% promotion", lossDay: 60, proposal: "show what is included, keep the price" },
  { id: "image-tired", hour: 10, text: "people saw the same image 4 times, cost is €41, limit is €30", lossDay: 180, proposal: "two new images, budget from €200 to €160" },
  { id: "image-tired", hour: 11, text: "people saw the same image 4 times, cost is €41, limit is €30", lossDay: 180, proposal: "two new images, budget from €200 to €160" },
  { id: "ctr-noise", hour: 15, text: "clicks down 2% since yesterday", lossDay: 0 },
  { id: "stock-low", hour: 23, text: "6 pairs left of the best seller", lossDay: 150, proposal: "move its budget to the next model" },
];
export const RULES = { urgent: 100, emergency: 1000, quietFrom: 22, quietTo: 8 };

/** before: the signals already sent today. */
export function decide(s: Signal, before: Set<string> = new Set()): { choice: Choice; why: string } {
  if (before.has(s.id)) return { choice: "only in the log", why: "already said today" };
  if (!s.proposal || s.lossDay <= 0) return { choice: "only in the log", why: "nothing to decide" };
  const night = s.hour >= RULES.quietFrom || s.hour < RULES.quietTo;
  if (night && s.lossDay < RULES.emergency) return { choice: "next summary", why: "quiet hours, it can wait" };
  if (s.lossDay >= RULES.urgent) return { choice: "write now", why: `about €${s.lossDay} lost each day` };
  return { choice: "next summary", why: "useful, not urgent" };
}
/** One day of signals, in order. */
export function day(signals = SIGNALS) {
  const said = new Set<string>();
  return signals.map((s) => {
    const d = decide(s, said);
    if (d.choice !== "only in the log") said.add(s.id);
    return { ...s, ...d };
  });
}
