from rules import ORDERS, STEPS, first_break

for row in (["order", *STEPS], *([f"#{i}", *o] for i, o in enumerate(ORDERS, start=1))):
    print("".join(f"{cell:<12}" for cell in row))
at = first_break(ORDERS)
if at is None:
    print("\nThe country is the same at each step.")
else:
    print(f"\nThe country changes between {STEPS[at - 1]} and {STEPS[at]}. Fix this step first.")
    print("Until then, do not decide the budget of each country.")
