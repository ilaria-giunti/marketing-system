# Competitor analysis

**What did a competitor just change, and do we need to answer?**

A system that compares our trips with competitors and sends alerts.

## The problem

Travelers compare the same destination on several sites before they book. Checking competitors by hand takes time and is never complete. A lower price, a smaller deposit or a short offer is noticed when bookings have already dropped.

## What the system does

It reads the offers of competitors, compares similar trips by destination and travel period, and sends an alert when something changes:

| The competitor | What the alert says |
|---|---|
| Starts a promotion | How much, for how many days, and the final price against ours |
| Ends a promotion | That it is over, so we can stop our answer |
| Changes the price | The difference from our price |
| Lowers the deposit | Their first payment against ours |
| Adds a new trip | The price, and if we sell it too |

Each alert has a possible answer. It is not always a lower price.

## Examples

**A competitor starts a promotion**

![Alert: a competitor started a promotion, invented data](screenshots/promo.png)

**A competitor lowers the price and the deposit**

![Competitor analysis: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/rivals/#demo)**

![Competitor analysis: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why not always lower the price?** A lower price costs on every booking, also on those we would win anyway. A smaller deposit can help without touching the margin.

**Why compare only similar trips?** Same place is not enough. Different period, days or services make the comparison false, and a false alarm makes people stop reading.

**Why look at the deposit?** The first payment is the first real obstacle. Two trips at the same price can look very different if one asks €99 and the other €200.

**Is their promotion the cause of our drop?** Not always. The system says “it happened at the same time”, and asks to check before reacting.

## The result

The team sees the change when it happens, and can decide: answer, explain the value, or ignore it.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 competitor-analysis/code/example.py
```

It prints:

```text
Check 1
  japan, promo started: "Spring sale", -10% for 3 days, final price €2205
    answer: €195 under us, but it ends soon: show what is included, do not cut the price
  iceland, deposit: €200 to €99, ours is €200
    answer: test a smaller deposit: it does not touch the margin
Check 2
  japan, promo ended: "Spring sale" is over
    answer: stop the answer to it, and check our bookings in those days
  peru, price: €2200 to €2070, €120 under us
    answer: check dates and services before you answer
  jordan, new trip: on sale at €1390
    answer: we do not sell it: check the demand first
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
