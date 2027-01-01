import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import test from "node:test";
import { ACTIONS, makeShop } from "./generate-shop.ts";
import { read, run, type Query } from "./ask.ts";
import { impact } from "./impact.ts";
import { recommend } from "./recommend.ts";
import { metric, sum } from "./shop.ts";

const shop = makeShop(20270102);
const ask = (q: string, before?: Query) => {
  const r = read(q, shop.weeks, before);
  assert.equal(r.kind, "ok", q);
  return (r as { query: Query }).query;
};

test("the published file is the generated one", () => {
  assert.deepEqual(JSON.parse(readFileSync(new URL("./shop.json", import.meta.url), "utf8")), shop);
});

test("parts add up to the total", () => {
  for (const by of ["country", "category", "channel", "week"] as const) {
    const a = run(shop, { metric: "revenue", by, filter: {}, weeks: 4 });
    assert.equal(a.points.reduce((t, p) => t + p.value!, 0), a.total);
  }
});

test("email has no ad cost: no number, not a zero", () => {
  assert.equal(metric(sum(shop.rows, { channel: ["email"] }), "cpo"), null);
  assert.equal(metric(sum(shop.rows, { channel: ["email"] }), "roas"), null);
});

test("a second question continues the first", () => {
  const a = ask("returns by country in the last 4 weeks");
  const b = ask("only shoes", a);
  assert.deepEqual(b, { metric: "returns", by: "country", filter: { category: ["shoes"] }, weeks: 4 });
  assert.equal(ask("e in germania?", b).by, "week"); // one country cannot be split by country
  assert.equal(read("only shoes", shop.weeks).kind, "unclear");
});

test("odd or hostile text gives nothing, or at worst an ordinary chart", () => {
  for (const q of ["", "   ", "🙂", "a".repeat(5000), "<script>alert(1)</script>"]) assert.equal(read(q, 30).kind, "unclear", q.slice(0, 30));
  assert.deepEqual(ask("'; DROP TABLE sales;--"), { metric: "revenue", by: "week", filter: {}, weeks: 13 });
  assert.equal(ask("revenue last 900 weeks").weeks, 30);
});

test("no comparison with a period that is not complete", () => {
  assert.equal(run(shop, { metric: "revenue", by: "country", filter: {}, weeks: 30 }).before, null);
});

test("'why' puts the real cause first", () => {
  const a = run(shop, ask("why are returns up?"));
  assert.equal(a.points[0].key, "shoes/germany");
});

test("advice on 60 shops: finds the three planted problems, stays quiet when all is well", () => {
  const planted = ["returns-shoes-germany", "conversion-bags-france", "cpo-meta-knitwear"];
  assert.equal(recommend(shop).length, 3); // the page says "three things"
  let found = 0, alarms = 0;
  for (let s = 1; s <= 60; s++) {
    const ids = recommend(makeShop(s)).map((x) => x.id);
    found += planted.filter((p) => ids.includes(p)).length;
    if (recommend(makeShop(s, true)).length) alarms++;
  }
  assert.ok(found >= 175, `${found} of 180`);
  assert.ok(alarms <= 3, `${alarms} false alarms`);
});

test("impact: no effect is rarely called a win, a real one is usually seen", () => {
  let wins = 0, seen = 0;
  for (let s = 1; s <= 60; s++) {
    for (const a of ACTIONS.slice(0, 4)) if (["reached", "below"].includes(impact(makeShop(s, true), a).verdict)) wins++;
    if (impact(makeShop(s), ACTIONS[1]).verdict === "reached") seen++;
  }
  assert.ok(wins / 240 < 0.1, `${wins} of 240`);
  assert.ok(seen >= 45, `${seen} of 60`);
});

test("unfinished actions get no verdict", () => assert.equal(impact(shop, ACTIONS[4]).verdict, "running"));

const file = new URL("./questions.json", import.meta.url);
test("questions written by someone who never saw the parser", { skip: !existsSync(file) }, () => {
  const items = JSON.parse(readFileSync(file, "utf8")) as { q: string; want: { kind: string; metric?: string; by?: string; filter?: object; weeks?: number } }[];
  const flat = (f: object = {}) => Object.entries(f).map(([k, v]) => `${k}:${[...v].sort()}`).sort().join(" ");
  const wrong = items.filter(({ q, want }) => {
    const r = read(q, shop.weeks);
    if (r.kind !== want.kind) return true;
    if (r.kind !== "ok") return false;
    return r.query.metric !== want.metric || r.query.by !== want.by || (want.weeks !== undefined && r.query.weeks !== want.weeks) || flat(r.query.filter) !== flat(want.filter);
  });
  assert.equal(wrong.length, 0); // 78 of 80 on the first run, before the two misses were fixed
});
