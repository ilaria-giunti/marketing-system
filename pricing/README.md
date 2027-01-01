# Pricing and ad budget

**Where can an ad euro still win, when others sell for less?**

A system that moves the ad budget to the products that can win on price.

## The problem

A marketplace sells tires of many brands. The media budget is the same as last year or lower, and promotions are few. Many products cost more than at competitors, so ads on them lose money. To know which ones, a person had to check prices, promotions and sites by hand, then compare them with ads and funnel data.

## What the system does

- Daily monitoring of competitor prices and promotions
- Product margins, ads and funnel in one view
- A score that finds the products that can win today, and moves the budget there
- A warning when a competitor promotion matches a drop in our conversion

## Examples

**What the system writes**

![Pricing and ad budget: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/tires/#demo)**

![Pricing and ad budget: the demo, invented data](screenshots/demo.png)

## The result

Orders from Meta ads tripled in two years, and each order costs 46% less. Ad spend grew more slowly than orders. Account work went from about 20 hours a month to 1 or 2, so one person can run it. The system contributed to this result. It was not the only cause.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 pricing/code/example.py
```

It prints:

```text
Tire     Us    Others  Orders  Decision  Ads before  Ads after 6 rounds
Norvik   €72   €80     96      raise     €80         €199
Alta     €61   €66     64      raise     €70         €121
Corsa    €94   €95     71      hold      €110        €110
Terra    €109  €99     62      cut       €150        €75
Lumen    €118  €104    58      cut       €190        €95
Passo    €149  €151    6       few       €40         €40

Ad spend a day: €640, then €640
Sales a day:    €2658, then €2969

A competitor cuts Norvik by 15%.
Sales if nobody reacts: €2473. With the system: €2587.
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
