from rules import CONTENT, PERSONAS, advice, fit, gaps

for c in CONTENT:
    print(c.name)
    print("  fit: " + ", ".join(f"{p.name} {fit(c, p):.0%}" for p in PERSONAS))
    print(f"  {advice(c)}")
for p in gaps():
    print(f"\nNobody speaks to: {p.name}. Create one that shows: {', '.join(p.wants)}")
