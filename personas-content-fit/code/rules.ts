/** Does this content speak to this persona? Pure functions, invented data. In real work an AI model watches the content and lists what it shows. */

export interface Persona { name: string; wants: string[]; avoids: string[] }
export interface Content { name: string; hook: 1 | 2 | 3; shows: string[] }

export const PERSONAS: Persona[] = [
  { name: "Commuter", wants: ["rain", "daily use", "dry feet", "looks good at work"], avoids: ["sport language"] },
  { name: "Runner", wants: ["comfort", "running", "sport language", "test or proof"], avoids: ["office look"] },
  { name: "Gift buyer", wants: ["delivery date", "easy exchange", "gift box"], avoids: ["technical words"] },
];
/** hook: how strong the first two seconds are, from 1 to 3. */
export const CONTENT: Content[] = [
  { name: "Video, wet street at 8 a.m.", hook: 3, shows: ["rain", "daily use", "dry feet"] },
  { name: "Studio photo, white background", hook: 1, shows: ["looks good at work", "technical words"] },
  { name: "Reel, first 5 km", hook: 2, shows: ["comfort", "running", "sport language"] },
];

/** From 0 to 1: the part of the wishes that the content answers. Each thing the persona avoids takes one away. */
export function fit(c: Content, p: Persona) {
  const yes = p.wants.filter((w) => c.shows.includes(w)).length, no = p.avoids.filter((a) => c.shows.includes(a)).length;
  return Math.max(0, (yes - no) / p.wants.length);
}
/** The persona the content speaks to, or null. Under one half, it speaks to nobody. */
export function speaksTo(c: Content, people = PERSONAS) {
  const best = [...people].sort((a, b) => fit(c, b) - fit(c, a))[0];
  return fit(c, best) >= 0.5 ? best : null;
}
export function advice(c: Content, people = PERSONAS): string {
  const p = speaksTo(c, people);
  if (!p) return "speaks to nobody: choose one persona and start from what they want";
  if (c.hook === 1) return `right message for ${p.name}, weak start: change the first two seconds`;
  const missing = p.wants.find((w) => !c.shows.includes(w));
  return `good for ${p.name}` + (missing ? `. Next version: add "${missing}"` : "");
}
/** Personas that no content speaks to: the next thing to create. */
export const gaps = (all = CONTENT, people = PERSONAS) => people.filter((p) => !all.some((c) => speaksTo(c, people) === p));
