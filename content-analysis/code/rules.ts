/** The rules behind this example. Pure functions, invented data. */

/** [views, clicks, sales] for image (row) and audience (column). */
export const CREATIVE = [
  [[20000, 620, 12], [20000, 380, 34], [20000, 240, 16]],
  [[20000, 260, 18], [20000, 300, 41], [20000, 420, 55]],
  [[20000, 180, 6], [20000, 210, 9], [2000, 70, 9]],
];
export const ENOUGH = 10000;
export type Cell = { r: number; c: number; rate: number };
/** Next steps for a goal. Cells with few views are tested more, even when they look best. */
export function creativePlan(goal: "clicks" | "sales"): { scale: Cell; stop: Cell; test: Cell[] } {
  const k = goal === "clicks" ? 1 : 2;
  const cells = CREATIVE.flatMap((row, r) => row.map((x, c) => ({ r, c, rate: x[k] / x[0], views: x[0] })));
  const sure = cells.filter((x) => x.views >= ENOUGH).sort((a, b) => b.rate - a.rate);
  return { scale: sure[0], stop: sure.at(-1)!, test: cells.filter((x) => x.views < ENOUGH) };
}
