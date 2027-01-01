/** What a competitor changed since the last check, and a possible answer. Pure functions, invented data. */

export interface Offer { trip: string; price: number; deposit: number; promo?: { name: string; percent: number; days: number } }
export type Move = { trip: string; kind: "new trip" | "price" | "deposit" | "promo started" | "promo ended"; text: string; answer: string };

export const US: Offer[] = [
  { trip: "japan", price: 2400, deposit: 200 },
  { trip: "iceland", price: 1690, deposit: 200 },
  { trip: "peru", price: 2190, deposit: 200 },
];
/** The competitor's offers, as read at each check. */
export const CHECKS: Offer[][] = [
  [{ trip: "japan", price: 2450, deposit: 200 }, { trip: "iceland", price: 1700, deposit: 200 }, { trip: "peru", price: 2200, deposit: 200 }],
  [{ trip: "japan", price: 2450, deposit: 200, promo: { name: "Spring sale", percent: 10, days: 3 } }, { trip: "iceland", price: 1700, deposit: 99 }, { trip: "peru", price: 2200, deposit: 200 }],
  [{ trip: "japan", price: 2450, deposit: 200 }, { trip: "iceland", price: 1700, deposit: 99 }, { trip: "peru", price: 2070, deposit: 200 }, { trip: "jordan", price: 1390, deposit: 99 }],
];

/** What the customer pays, promotion included. */
export const finalPrice = (o: Offer) => Math.round(o.price * (1 - (o.promo?.percent ?? 0) / 100));

export function moves(before: Offer[], after: Offer[], us: Offer[] = US): Move[] {
  return after.flatMap((now): Move[] => {
    const was = before.find((o) => o.trip === now.trip), our = us.find((o) => o.trip === now.trip);
    const out: Move[] = [];
    const say = (kind: Move["kind"], text: string, answer: string) => out.push({ trip: now.trip, kind, text, answer });
    if (!was) say("new trip", `on sale at €${finalPrice(now)}`, our ? "compare dates and services" : "we do not sell it: check the demand first");
    if (!our) return out;

    const gap = finalPrice(our) - finalPrice(now);
    const started = now.promo && now.promo.name !== was?.promo?.name;
    if (started) say("promo started", `"${now.promo!.name}", -${now.promo!.percent}% for ${now.promo!.days} days, final price €${finalPrice(now)}`,
      gap > 0 ? `€${gap} under us, but it ends soon: show what is included, do not cut the price` : "still above our price: no action");
    if (was?.promo && !now.promo) say("promo ended", `"${was.promo.name}" is over`, "stop the answer to it, and check our bookings in those days");
    if (was && now.price !== was.price && now.price < our.price) say("price", `€${was.price} to €${now.price}, €${our.price - now.price} under us`, "check dates and services before you answer");
    if (was && now.deposit < was.deposit && now.deposit < our.deposit) say("deposit", `€${was.deposit} to €${now.deposit}, ours is €${our.deposit}`, "test a smaller deposit: it does not touch the margin");
    return out;
  });
}
