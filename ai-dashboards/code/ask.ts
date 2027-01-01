import { DIMS, metric, sum, type Dim, type Filter, type Metric, type ShopData } from "./shop.ts";

/** The only thing a question can become. No free SQL, no free numbers. */
export interface Query { metric: Metric; by: Dim | "week" | "segment"; filter: Filter; weeks: number }
export type Reading = { kind: "ok"; query: Query } | { kind: "unclear" } | { kind: "missing"; word: string };

// English and Italian. Order matters: "cost per order" must be read before "order".
const METRICS: [Metric, RegExp][] = [
  ["roas", /\broas\b|return on (ad spend|ads?)|ritorno (delle|sulle|della) (ads|pubblicita)/],
  ["cpo", /\b(cpo|cpa)\b|cost (per|of an?) order|costo (per|di un) ordine|quanto (mi )?costa un ordine/],
  ["aov", /\baov\b|average order( value)?|(average )?basket|scontrino( medio)?|carrello medio|valore medio( dell.ordine)?/],
  ["conversion", /\bconv(er\w+)?\b|tasso di conversione/],
  ["returns", /\breturn(s|ed)?\b( rate)?|\brefunds?\b|sen(ds?|t) back|\bres[io]\b|rimand\w+|restitu\w+/],
  ["spend", /\b(ad )?(spend|spent|spending|budget)\b|\bspes[ao]\b|\bspendiamo\b|\bspendo\b/],
  ["sessions", /\b(sessions?|visits?|visitors?|traffic)\b|\b(visite|sessioni|traffico)\b/],
  ["orders", /\b(orders?|purchases?)\b|\b(ordini|acquisti)\b/],
  ["revenue", /\b(revenue|sales|turnover|sell(s|ing)?|sold)\b|\b(fatturato|vendite|ricavi|incass\w+|vend\w+)\b/],
];
const VALUES: Record<Dim, Record<string, RegExp>> = {
  country: { italy: /\bital(y|ia|ian)\b/, germany: /\bgerman(y|ia)?\b/, france: /\b(france|francia|french)\b/ },
  category: { dresses: /\b(dress(es)?|vestit[oi]|abit[oi])\b/, knitwear: /\b(knitwear|knits?|maglieria|maglie|maglioni)\b/, shoes: /\b(shoes?|scarpe)\b/, bags: /\b(bags?|bors[ae])\b/ },
  channel: { google: /\bgoogle\b/, meta: /\b(meta|facebook|instagram)\b/, email: /\b(e-?mails?|newsletter)\b/, direct: /\b(direct|dirett[oa])\b/ },
};
const DIM_WORDS: Record<Dim, RegExp> = {
  country: /\b(countr(y|ies)|markets?|where|paes[ei]|mercat[oi]|dove|nazion[ei])\b/,
  category: /\b(categor(y|ies|ia|ie)|products?|prodott[oi])\b/,
  channel: /\b(channels?|sources?|canal[ei]|font[ei])\b/,
};
const MISSING = /\b(profit|margins?|stock|inventory|weather|age|gender|cit(y|ies)|customers?|tiktok|pinterest|spain|uk|competitors?|mobile|devices?|profitto|margin[ei]|magazzino|scorte|meteo|eta|sesso|citta|client[ei]|spagna|concorrent[ei]|telefono|dispositiv[oi])\b/;
const WORD_NUMBERS: Record<string, number> = { two: 2, three: 3, four: 4, six: 6, eight: 8, twelve: 12, due: 2, tre: 3, quattro: 4, sei: 6, otto: 8, dodici: 12 };

const plain = (s: string) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[’']/g, " ");

export function read(text: string, maxWeeks: number, before?: Query): Reading {
  let t = ` ${plain(text)} `;
  const missing = t.match(MISSING);
  if (missing) return { kind: "missing", word: missing[0] };

  let weeks: number | undefined;
  const span = t.match(/\b(?:last|past|ultim[eoi]|scors[eo])\s+(\d+|[a-z]+)?\s*(weeks?|months?|settiman[ae]|mes[ei])\b|\b(?:settimana|mese) scors[ao]\b|\bultim[oa] (?:mese|settimana)\b/);
  if (span) {
    const n = Number(span[1]) || WORD_NUMBERS[span[1]] || 1;
    weeks = Math.min(Math.max(1, /mont|mes/.test(span[0]) ? n * 4 : n), maxWeeks);
    t = t.replace(span[0], " ");
  }
  const over = /\b(trend|over time|weekly|(by|per|each|every) week|andamento|nel tempo|(per|ogni|a) settimana|settimanale)\b/;
  const time = over.test(t);
  t = t.replace(over, " ");

  let found: Metric | undefined;
  for (const [m, re] of METRICS) if (!found && re.test(t)) { found = m; t = t.replace(re, " "); }

  const filter: Filter = {};
  let by: Query["by"] | undefined;
  for (const d of Object.keys(DIMS) as Dim[]) {
    const hit = DIMS[d].filter((v) => VALUES[d][v].test(t));
    if (hit.length) filter[d] = hit;
    if (hit.length > 1) by = d; // "Italy vs Germany" is a comparison
  }
  for (const d of Object.keys(DIMS) as Dim[]) if (DIM_WORDS[d].test(t)) by = d;
  if (time) by = "week";
  if (/\b(why|perche|come mai)\b/.test(t)) by = "segment";

  const changed = by || weeks || Object.keys(filter).length;
  if (!found && !(before && changed)) return { kind: "unclear" };
  // a question without a number name continues the previous one
  const start = !found && before ? before : undefined;
  const nextFilter = { ...start?.filter, ...filter };
  const nextBy = by ?? start?.by ?? "week";
  // do not split by something that has just been fixed to one value
  const stuck = nextBy !== "week" && nextBy !== "segment" && nextFilter[nextBy]?.length === 1;
  const finalBy = stuck ? "week" : nextBy;
  return { kind: "ok", query: { metric: found ?? start!.metric, by: finalBy, filter: nextFilter, weeks: weeks ?? start?.weeks ?? (finalBy === "week" ? 13 : 4) } };
}

export interface Point { key: string; value: number | null; before: number | null }
export interface Answer { query: Query; total: number | null; before: number | null; points: Point[] }

const change = (p: Point) => (p.value ?? 0) - (p.before ?? 0);

export function run(data: ShopData, q: Query): Answer {
  const end = data.weeks, from = end - q.weeks, prev = Math.max(0, from - q.weeks);
  const comparable = from - prev === q.weeks; // compare only with a full period
  const value = (f: Filter, a: number, b: number) => metric(sum(data.rows, f, a, b), q.metric);
  const point = (key: string, f: Filter): Point => ({ key, value: value(f, from, end), before: comparable ? value(f, prev, from) : null });
  const only = (d: Dim) => q.filter[d] ?? DIMS[d];
  let points: Point[];
  if (q.by === "week") points = Array.from({ length: q.weeks }, (_, i) => ({ key: String(from + i), value: value(q.filter, from + i, from + i + 1), before: null }));
  else if (q.by === "segment") {
    points = only("category").flatMap((c) => only("country").map((k) => point(`${c}/${k}`, { ...q.filter, category: [c], country: [k] })));
    points.sort((a, b) => Math.abs(change(b)) - Math.abs(change(a)));
    points = points.slice(0, 5);
  } else {
    const d = q.by;
    points = only(d).map((v) => point(v, { ...q.filter, [d]: [v] })).sort((a, b) => (b.value ?? -1) - (a.value ?? -1));
  }
  return { query: q, total: value(q.filter, from, end), before: comparable ? value(q.filter, prev, from) : null, points };
}
