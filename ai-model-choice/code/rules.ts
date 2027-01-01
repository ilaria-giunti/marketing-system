/** The rules behind this example. Pure functions, invented data. */

export interface Model { id: "small" | "medium" | "large"; quality: number; cost: number; seconds: number }
export const MODELS: Model[] = [
  { id: "small", quality: 6, cost: 1, seconds: 2 },
  { id: "medium", quality: 8, cost: 5, seconds: 6 },
  { id: "large", quality: 10, cost: 20, seconds: 25 },
];
export const NEEDS = { translate: 5, subject: 7, contract: 9 };
/** Cheapest model that is good enough, or simply the best one. */
export const pickModel = (need: number, aim: "value" | "best") =>
  aim === "best" ? MODELS.reduce((a, b) => (b.quality > a.quality ? b : a)) : MODELS.filter((m) => m.quality >= need).reduce((a, b) => (b.cost < a.cost ? b : a));
