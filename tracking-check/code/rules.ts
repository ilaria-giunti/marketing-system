/** The rules behind this example. Pure functions, invented data. */

/** The same four orders, as each step of the tracking sees them. */
export const ORDERS = [["DE", "IT", "IT"], ["FR", "IT", "IT"], ["IT", "IT", "IT"], ["ES", "IT", "IT"]];
/** First step whose output differs from its input, or -1. */
export const firstBreak = (rows: string[][]) => {
  const steps = rows[0].length;
  for (let s = 1; s < steps; s++) if (rows.some((r) => r[s] !== r[s - 1])) return s;
  return -1;
};
