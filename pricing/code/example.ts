import { calls, others, play, sales, spent, START, TIRES } from "./market.ts";

const say = calls(START), rounds = play(START, 6), last = rounds[6];
console.log("Tire     Us    Others  Orders  Decision  Ads before  Ads after 6 rounds");
TIRES.forEach((t, i) => console.log([t.name.padEnd(8), `€${t.price}`.padEnd(5), `€${others(i)}`.padEnd(7), String(t.orders).padEnd(7), say[i].padEnd(9), `€${START[i]}`.padEnd(11), `€${Math.round(last[i])}`].join(" ")));
console.log(`\nAd spend a day: €${Math.round(spent(START))}, then €${Math.round(spent(last))}`);
console.log(`Sales a day:    €${Math.round(sales(START))}, then €${Math.round(sales(last))}`);

const promo = { tire: 0, cut: 0.15 }, reacted = play(last, 6, promo)[6];
console.log(`\nA competitor cuts ${TIRES[0].name} by 15%.`);
console.log(`Sales if nobody reacts: €${Math.round(sales(last, promo))}. With the system: €${Math.round(sales(reacted, promo))}.`);
