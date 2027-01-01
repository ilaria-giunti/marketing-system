from rules import LOG, day

for s, d in day():
    print(f"{s.hour:02}:00  {d.choice}: {s.text}")
    print(f"       why: {d.why}" + ("" if d.choice == LOG else f". Proposal: {s.proposal}"))
