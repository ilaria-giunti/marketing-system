from market import START, TIRES, Promo, decide, others, play, sales

last = play(START, 6)[-1]
print("Tire     Us    Others  Orders  Decision  Ads before  Ads after 6 rounds")
for i, (t, decision) in enumerate(zip(TIRES, decide(START))):
    print(f"{t.name:<8} {f'€{t.price}':<5} {f'€{others(i)}':<7} {t.orders:<7} {decision:<9} {f'€{t.start}':<11} €{last[i]:.0f}")
print(f"\nAd spend a day: €{sum(START):.0f}, then €{sum(last):.0f}")
print(f"Sales a day:    €{sales(START):.0f}, then €{sales(last):.0f}")

promo = Promo(tire=0, cut=0.15)
reacted = play(last, 6, promo)[-1]
print(f"\nA competitor cuts {TIRES[0].name} by 15%.")
print(f"Sales if nobody reacts: €{sales(last, promo):.0f}. With the system: €{sales(reacted, promo):.0f}.")
