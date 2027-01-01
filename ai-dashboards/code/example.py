from ask import answer, read
from impact import impact
from recommend import recommend
from shop import load

shop = load()
question = "Which country sends back the most shoes?"
print(f"1. ASK: {question}")
for p in answer(shop, read(question, shop.weeks).query).points:
    print(f"   {p.key:<10} {p.value:.1%}")
print("\n2. NEXT ACTIONS: what changed and costs money")
for a in recommend(shop):
    print(f"   {a.kind} in {', '.join(v for values in a.where.values() for v in values)}: €{a.loss:.0f} in 4 weeks")
print("\n3. IMPACT: did the past actions work?")
for action in shop.actions:
    i = impact(shop, action)
    print(f"   {action.id}: {i.verdict}" + ("" if i.verdict == "running" else f", €{i.euros.low} to €{i.euros.high}"))
