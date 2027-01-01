/** The rules behind this example. Pure functions, invented data. */

export const TASKS = [
  { id: "brief", days: 3, after: [] as number[] },
  { id: "landing", days: 6, after: [0] },
  { id: "creative", days: 4, after: [0] },
  { id: "check", days: 2, after: [1, 2] },
  { id: "launch", days: 1, after: [3] },
];
/** Start and end day of each task when the creatives are late. */
export function schedule(late: number) {
  const out: { start: number; end: number }[] = [];
  TASKS.forEach((t) => {
    const start = Math.max(0, ...t.after.map((i) => out[i].end));
    out.push({ start, end: start + t.days + (t.id === "creative" ? late : 0) });
  });
  return out;
}
