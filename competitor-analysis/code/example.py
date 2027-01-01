from itertools import pairwise

from rules import CHECKS, moves

for i, (before, after) in enumerate(pairwise(CHECKS), start=1):
    print(f"Check {i}")
    for m in moves(before, after):
        print(f"  {m.trip}, {m.kind}: {m.text}\n    answer: {m.answer}")
