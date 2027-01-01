from rules import CAMPAIGNS, TARGET_CPO, advise

TEXT = {
    "raise": "raise the budget",
    "cut": "lower the budget",
    "renew": "new images first, people saw these too often",
    "wait": "wait, too little data",
    "hold": "no change",
}

print(f"Limit: €{TARGET_CPO} for each order. A budget never moves more than 20% at once.\n")
for c in CAMPAIGNS:
    a = advise(c)
    change = f", €{c.day} to €{a.day}" if a.day != c.day else ""
    buttons = "" if a.kind in ("wait", "hold") else "   [Approve] [Refuse]"
    print(f"{c.name}: €{c.day} a day, €{a.cpo:.2f} for each order")
    print(f"  proposal: {TEXT[a.kind]}{change}{buttons}")
