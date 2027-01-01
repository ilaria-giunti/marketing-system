import type { Snapshot } from "./types.ts";

/** Recent sales against a normal night. 1 means normal speed. */
export function pace(s: Snapshot): number {
  const expected = s.channels.reduce((t, c) => t + c.expected, 0);
  return expected > 0 ? Math.min(1, s.channels.reduce((t, c) => t + c.sold, 0) / expected) : 1;
}

/** Tickets sold in 7 days if nobody acts and sales keep today's speed. */
export function ifNothingChanges(s: Snapshot): number {
  return Math.min(s.capacity, Math.round(s.sold + s.expectedNext7 * pace(s)));
}
