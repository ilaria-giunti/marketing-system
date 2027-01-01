/** Checks before a campaign goes live. Pure functions, invented data. */

export interface Draft {
  name: string; budgetDay: number; capDay: number; pageStatus: number; utm: boolean; purchaseSeen: boolean;
  images: ("feed" | "story")[]; adPrice: number; pagePrice: number;
}
export const DRAFT: Draft = {
  name: "Rain shoes, commuters", budgetDay: 120, capDay: 150, pageStatus: 200, utm: false, purchaseSeen: true,
  images: ["feed"], adPrice: 89, pagePrice: 99,
};

export interface Check { ok: boolean; stops: boolean; text: string }
export function checks(d: Draft): Check[] {
  const list: [boolean, boolean, string, string][] = [
    [d.pageStatus === 200, true, "the page opens", `the page does not open (error ${d.pageStatus})`],
    [d.purchaseSeen, true, "the test purchase arrived", "no test purchase arrived: results would be invisible"],
    [d.budgetDay <= d.capDay, true, `budget €${d.budgetDay} a day, under the limit`, `budget €${d.budgetDay} a day, over the limit of €${d.capDay}`],
    [d.adPrice === d.pagePrice, true, "same price in the ad and on the page", `the ad says €${d.adPrice}, the page says €${d.pagePrice}`],
    [d.utm, true, "the links have their tracking names", "the links have no tracking names (UTM)"],
    [d.images.includes("feed") && d.images.includes("story"), false, "images for feed and stories", `image missing for ${d.images.includes("feed") ? "stories" : "feed"}`],
  ];
  return list.map(([ok, stops, good, bad]) => ({ ok, stops, text: ok ? good : bad }));
}
/** A campaign stays a draft until every blocking check passes AND a person approves. */
export function status(d: Draft, approvedBy?: string): "blocked" | "waiting for approval" | "live" {
  if (checks(d).some((c) => !c.ok && c.stops)) return "blocked";
  return approvedBy ? "live" : "waiting for approval";
}
