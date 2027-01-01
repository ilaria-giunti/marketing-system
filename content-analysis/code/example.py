from rules import GOALS, plan

for goal in GOALS:
    p = plan(goal)
    print(f"Goal: {goal}")
    print(f"  scale: {p.scale.image}, for {p.scale.people} ({p.scale.rate:.2%} of views)")
    print(f"  stop:  {p.stop.image}, for {p.stop.people} ({p.stop.rate:.2%} of views)")
    for c in p.test:
        print(f"  test more: {c.image}, for {c.people}. It looks good, but too few people saw it.")
print("\nThe goal changes the answer. The best image for clicks is not the best one for sales.")
