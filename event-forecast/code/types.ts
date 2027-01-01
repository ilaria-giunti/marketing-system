export type Step = "view" | "cart" | "checkout" | "purchase";
export type LossKey = "traffic" | Step | "demand";

export interface AdsWindow {
  days: number;
  spend: number;
  impressions: number;
  clicks: number;
  views: number;
  carts: number;
  checkouts: number;
  orders: number;
}

/** What is known about one event today. */
export interface Snapshot {
  id: string;
  name: string;
  capacity: number;
  sold: number;
  lead: number; // days to go
  expected: { low: number; mid: number; high: number };
  expectedNext7: number; // tickets a normal night sells in the next 7 days
  ticketPrice: number;
  margin: number; // contribution margin, 0 to 1
  ticketsPerOrder: number;
  dailySpend: number;
  ads: AdsWindow;
  adsBefore: AdsWindow;
  channels: { id: "ads" | "other"; sold: number; expected: number }[];
}

export type Status = "sold_out" | "insufficient_data" | "behind" | "on_track" | "ahead";

export interface Diagnosis {
  status: Status;
  gap: number; // expected minus sold, never negative
  cause: "funnel" | "traffic" | "demand" | null;
  bottleneck: Step | null;
  tree: { cpm: number; ctr: number; cpc: number; cr: number; cpo: number; revenuePerOrder: number; roas: number } | null;
  steps: { step: Step; value: number; before: number; low: number; high: number | null }[];
  lost: Record<LossKey, number>; // adds up to gap
}

export interface Range { low: number; mid: number; high: number }

export type HoldReason = "on_track" | "insufficient_data" | "demand" | "no_seats" | "cpo_too_high" | "no_budget_to_move";

interface Base { eventId: string; days: number }
export type Proposal =
  | (Base & { kind: "hold"; reason: HoldReason })
  | (Base & { kind: "stop_ads"; savedPerDay: number })
  | (Base & {
      kind: "fix_step"; step: Step; extraTickets: Range;
      pause: { eventId: string; perDay: number } | null;
      ifSpentAnyway: { euros: number; tickets: number };
    })
  | (Base & {
      kind: "shift_budget"; fromId: string; perDay: number; euros: number; extraTickets: Range;
      marginalCpo: number; maxCpo: number;
    });

export interface Policy {
  monthlyCap: number;
  maxDailyIncrease: number; // on total spend, 0.1 = +10%
  maxWeeklyIncrease: number;
  cooldownHours: number;
  expiryHours: number;
  approvers: string[];
}

export interface GuardState {
  stopped: boolean;
  usedProposals: string[];
  lastBudgetChange: Record<string, number>;
  monthSpend: number;
  totalDaily: number; // today, all events
  totalDailyWeekAgo: number;
}

export type CheckId =
  | "running" | "approver" | "fresh" | "once" | "cooldown" | "daily" | "weekly" | "monthly" | "event_cap";
export interface Check { id: CheckId; ok: boolean; value: number; limit: number }
export interface GuardResult { allowed: boolean; checks: Check[] }
