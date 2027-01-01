from rules import SAMPLE, ideas

print(f"{len(SAMPLE)} reviews read, corrected to the real number of stars\n")
for i in ideas():
    print(f"{i.theme}: in {i.share:.0%} of reviews. {i.use}")
    if i.quote:
        print(f'  {i.persona}: "{i.quote}"')
