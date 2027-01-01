/** From customer reviews to content ideas. Pure functions, invented data. In real work an AI model adds persona and themes to each review. */

export type Theme = "dry feet" | "comfort" | "size" | "delivery" | "price";
export interface Review { stars: 1 | 2 | 3 | 4 | 5; persona: "commuter" | "runner" | "gift buyer"; themes: Theme[]; text: string }

/** How many reviews the page really has, for each number of stars. */
export const REAL: Record<number, number> = { 1: 60, 2: 30, 3: 50, 4: 180, 5: 680 };
/** The sample we read: the same number for each star, so rare complaints are visible too. */
export const SAMPLE: Review[] = [
  { stars: 1, persona: "gift buyer", themes: ["delivery"], text: "It came two days after the birthday." },
  { stars: 1, persona: "runner", themes: ["size"], text: "Too small, and I took my usual size." },
  { stars: 1, persona: "gift buyer", themes: ["delivery", "size"], text: "Late, and the wrong size." },
  { stars: 2, persona: "commuter", themes: ["size"], text: "Nice shoe, but order one size more." },
  { stars: 2, persona: "runner", themes: ["size", "price"], text: "For this price the size guide should be right." },
  { stars: 2, persona: "gift buyer", themes: ["delivery"], text: "Nobody told me where the parcel was." },
  { stars: 3, persona: "commuter", themes: ["price"], text: "Good, but not cheap." },
  { stars: 3, persona: "runner", themes: ["comfort", "size"], text: "Soft, a bit tight." },
  { stars: 3, persona: "commuter", themes: ["price", "dry feet"], text: "Expensive, but my feet stay dry." },
  { stars: 4, persona: "commuter", themes: ["dry feet"], text: "Rain every day this week, dry socks every day." },
  { stars: 4, persona: "runner", themes: ["comfort"], text: "Comfortable from the first run." },
  { stars: 4, persona: "commuter", themes: ["dry feet", "comfort"], text: "I walk to the station and arrive dry." },
  { stars: 5, persona: "commuter", themes: ["dry feet"], text: "At 8 a.m. in the rain, my feet were dry." },
  { stars: 5, persona: "commuter", themes: ["dry feet", "comfort"], text: "I forgot it was raining." },
  { stars: 5, persona: "runner", themes: ["comfort"], text: "Like running on a pillow." },
];

const LOW = (r: Review) => r.stars <= 2, HIGH = (r: Review) => r.stars >= 4;
/** Each review counts as many as it stands for. Without this, one star reviews would look far too common. */
const weight = (r: Review, all: Review[]) => REAL[r.stars] / all.filter((x) => x.stars === r.stars).length;
/** Share of all customers that match, 0 to 1. */
export function share(match: (r: Review) => boolean, all = SAMPLE) {
  const sum = (rows: Review[]) => rows.reduce((s, r) => s + weight(r, all), 0);
  return sum(all.filter(match)) / sum(all);
}

export interface Idea { theme: Theme; use: "say it in the ad" | "fix it first" | "wait"; share: number; persona?: Review["persona"]; quote?: string }
/** What to do with each theme. Fewer than 3 reviews: no decision. */
export function ideas(all = SAMPLE): Idea[] {
  const themes = [...new Set(all.flatMap((r) => r.themes))];
  return themes.map((theme): Idea => {
    const rows = all.filter((r) => r.themes.includes(theme)), good = rows.filter(HIGH), bad = rows.filter(LOW);
    const total = share((r) => r.themes.includes(theme), all);
    const side = good.length >= 3 && good.length > bad.length ? good : bad.length >= 3 && bad.length > good.length ? bad : null;
    if (!side) return { theme, use: "wait", share: total };
    const count = (p: string) => side.filter((r) => r.persona === p).length;
    const first = [...side].sort((a, b) => count(b.persona) - count(a.persona))[0];
    const best = side.filter((r) => r.persona === first.persona).sort((a, b) => (side === good ? b.stars - a.stars : a.stars - b.stars))[0];
    return { theme, use: side === good ? "say it in the ad" : "fix it first", share: total, persona: best.persona, quote: best.text };
  }).sort((a, b) => b.share - a.share);
}
