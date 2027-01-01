from dataclasses import replace

from rules import DRAFT, checks, status


def show(draft):
    for c in checks(draft):
        print(f"  {'ok  ' if c.ok else 'STOP' if c.stops else 'warn'}  {c.text}")
    print(f"  status: {status(draft)}\n")


print(f"{DRAFT.name}, first check")
show(DRAFT)
fixed = replace(DRAFT, utm=True, ad_price=99, images=frozenset({"feed", "story"}))
print("After the fixes")
show(fixed)
print(f"After a person approves: {status(fixed, 'Ilaria')}")
