from rules import MODELS, NEEDS, cheapest

print("Model    Quality  Cost  Seconds")
for m in MODELS:
    print(f"{m.name:<8} {m.quality:<8} {m.cost:<5} {m.seconds}")
print("\nThe cheapest model that is good enough:")
for job, need in NEEDS.items():
    print(f"  {job:<10} needs {need}  use {cheapest(need).name}")
