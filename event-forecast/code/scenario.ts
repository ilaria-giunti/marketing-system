import type { AdsWindow, GuardState, Snapshot } from "./types.ts";

export type ScenarioId = "checkout" | "traffic";
export interface PathPoint { lead: number; low: number; mid: number; high: number }
export interface ClubData {
  synthetic: boolean;
  seed: number;
  event: { id: string; name: string; capacity: number; lead: number; window: number; ticketPrice: number; margin: number; ticketsPerOrder: number };
  donor: { id: string; name: string; capacity: number; sold: number; lead: number; dailySpend: number };
  expected: PathPoint[];
  scenarios: Record<ScenarioId, {
    curve: number[]; ads: AdsWindow; adsBefore: AdsWindow;
    channels: { id: string; sold: number; expected: number }[];
    later: { approve: number[]; reject: number[] };
  }>;
  backtest: {
    n: number; nights: number; mape: number; naiveMape: number; coverage80: number; coverageN: number;
    byLead: { lead: number; mape: number; naiveMape: number }[];
    points: { lead: number; actual: number; predicted: number }[];
  };
}

const at = (d: ClubData, lead: number) => d.expected[d.event.window - lead];

export function eventSnapshot(d: ClubData, id: ScenarioId): Snapshot {
  const s = d.scenarios[id];
  const today = at(d, d.event.lead);
  return {
    ...d.event, sold: s.curve[s.curve.length - 1],
    expected: { low: today.low, mid: today.mid, high: today.high },
    expectedNext7: at(d, Math.max(0, d.event.lead - 7)).mid - today.mid,
    dailySpend: Math.round(s.ads.spend / s.ads.days), ads: s.ads, adsBefore: s.adsBefore,
    channels: s.channels as Snapshot["channels"],
  };
}

/** The sold-out night that still spends on ads. */
export function donorSnapshot(d: ClubData): Snapshot {
  const empty: AdsWindow = { days: 7, spend: d.donor.dailySpend * 7, impressions: 0, clicks: 0, views: 0, carts: 0, checkouts: 0, orders: 0 };
  return { ...d.event, ...d.donor, expected: { low: 0, mid: 0, high: 0 }, expectedNext7: 0, ads: empty, adsBefore: empty, channels: [] };
}

export function startingState(d: ClubData, id: ScenarioId): GuardState {
  const total = eventSnapshot(d, id).dailySpend + d.donor.dailySpend;
  return { stopped: false, usedProposals: [], lastBudgetChange: {}, monthSpend: 14200, totalDaily: total, totalDailyWeekAgo: total };
}
