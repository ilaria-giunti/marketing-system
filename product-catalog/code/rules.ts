/** The rules behind this example. Pure functions, invented data. */

export interface Trip { id: string; price: number; seats: number; rival: number }
export const HOURS: Trip[][] = [
  [{ id: "japan", price: 2400, seats: 6, rival: 2450 }, { id: "iceland", price: 1690, seats: 2, rival: 1700 }, { id: "peru", price: 2190, seats: 9, rival: 2200 }],
  [{ id: "japan", price: 2400, seats: 5, rival: 2450 }, { id: "iceland", price: 1690, seats: 0, rival: 1700 }, { id: "peru", price: 2190, seats: 9, rival: 2200 }],
  [{ id: "japan", price: 2400, seats: 5, rival: 2450 }, { id: "iceland", price: 1690, seats: 0, rival: 1700 }, { id: "peru", price: 2190, seats: 8, rival: 2070 }, { id: "jordan", price: 1490, seats: 12, rival: 1550 }],
  [{ id: "japan", price: 2400, seats: 5, rival: 2450 }, { id: "iceland", price: 1690, seats: 3, rival: 1700 }, { id: "peru", price: 2190, seats: 8, rival: 2070 }, { id: "jordan", price: 1490, seats: 11, rival: 1390 }],
];
export type TripAlert = { id: string; kind: "new" | "soldout" | "back" | "rival"; by: number };
/** What changed between two versions of the catalog. */
export function changes(before: Trip[], after: Trip[]): TripAlert[] {
  return after.flatMap((t): TripAlert[] => {
    const b = before.find((x) => x.id === t.id);
    if (!b) return [{ id: t.id, kind: "new", by: 0 }];
    const out: TripAlert[] = [];
    if (b.seats > 0 && t.seats === 0) out.push({ id: t.id, kind: "soldout", by: 0 });
    if (b.seats === 0 && t.seats > 0) out.push({ id: t.id, kind: "back", by: 0 });
    if (b.rival >= b.price && t.rival < t.price) out.push({ id: t.id, kind: "rival", by: t.price - t.rival });
    return out;
  });
}
