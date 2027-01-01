/** Which agent answers, and on which model. Pure functions. In the product a small AI model picks the agent: here it is a word list. */

export type Effort = "simple" | "normal" | "hard";
export const MODELS: Record<Effort, { model: string; cost: number }> = {
  simple: { model: "small", cost: 1 }, normal: { model: "medium", cost: 5 }, hard: { model: "large", cost: 20 },
};
const AGENTS: [string, RegExp][] = [
  ["Ads agent", /\b(ads?|campaigns?|budget|cpo|roas)\b/i],
  ["Content agent", /\b(post|caption|brief|video|reviews?|personas?)\b/i],
  ["Competitor agent", /\b(competitors?|promo|promotions?|prices?)\b/i],
];
const SMALL_TALK = /^(hi|hello|hey|thanks|thank you|good morning|bye|great|[\s!.,👍])+$/iu;
const HARD = /\b(analy[sz]e|analysis|compare|strategy|step by step|audit)\b/i;

/** How hard is it? When unsure: normal. "Ok" is not small talk: it can be the yes to real work. */
export function effort(text: string, files = 0): Effort {
  if (files >= 3 || text.length > 1500 || HARD.test(text)) return "hard";
  return files === 0 && SMALL_TALK.test(text.trim()) ? "simple" : "normal";
}
export function route(text: string, files = 0) {
  const e = effort(text, files);
  const agent = e === "simple" ? "General agent" : AGENTS.find(([, words]) => words.test(text))?.[0] ?? "General agent";
  return { agent, effort: e, ...MODELS[e] };
}
export const MESSAGES = [
  "Thanks!",
  "Ok",
  "Write a caption for the rain video",
  "Did a competitor start a promotion?",
  "Analyze the campaigns of the last 3 months and compare them",
];
