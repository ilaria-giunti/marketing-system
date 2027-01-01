from rules import MESSAGES, MODELS, route

cost = 0
for message in MESSAGES:
    r = route(message)
    cost += r.cost
    print(f'"{message}"\n  {r.agent}, {r.model} model ({r.effort})')
print(f"\nCost: {cost}. Always on the large model: {len(MESSAGES) * MODELS['hard'][1]}.")
