from itertools import pairwise

from rules import HOURS, changes

TEXT = {
    "new": "new trip, added to the catalog",
    "soldout": "sold out, taken out of the ads",
    "back": "seats are free again, back in the ads",
    "rival": "a competitor is now €{by} under us",
    "gone": "no longer on the site, taken out of the ads",
}

for hour, (before, after) in enumerate(pairwise(HOURS), start=1):
    print(f"Update {hour}, {len(after)} trips read from the site")
    found = changes(before, after)
    for c in found:
        print(f"  {c.trip}: {TEXT[c.kind].format(by=c.by)}")
    if not found:
        print("  nothing to report")
print("\nCatalog now\n  trip     price   seats  in the ads")
for t in HOURS[-1]:
    print(f"  {t.name:<8} €{t.price}  {t.seats:<5}  {'yes' if t.seats else 'no'}")
