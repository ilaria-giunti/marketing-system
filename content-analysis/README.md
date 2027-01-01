# Content analysis

**Which ads do I scale, and what do I create next?**

A system that reads the ads and writes the next steps and the briefs.

## The problem

A brand publishes paid and organic content for different audiences. Performance, images and audience research live in three different places. So the report says what happened, but nobody says what to do and what to produce next.

## What the system does

- Management steps: what to scale, stop or test more
- Creation steps: a brief with hook, scene, text and audience
- Visual features and customer personas linked to sales
- A wait when the data is too little

## Examples

**What the system writes**

![Content analysis: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/creative/#demo)**

![Content analysis: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why start from the goal?** The image that gets the most clicks is often not the one that sells. Without a goal, “best” means nothing.

**Why not copy the winner?** A copy gets tired with the original. It is better to keep the reason it works and change the scene.

**Why “test more” and not “scale”?** A new image with nine orders can look like the best one only by chance. First more data, then more money.

**Why a brief and not a score?** A score tells a designer nothing. A brief says scene, first two seconds, text and audience.

## The result

The analysis ends with work that can start: a list for the people who manage the ads and a brief for the people who create.

In an A/B test, the ads made from these briefs got 4 times the click rate (CTR), and each click cost a quarter (CPC). Audience, landing page, budget, account and dates were the same for both.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 content-analysis/code/example.py
```

It prints:

```text
Goal: clicks
  scale: Product alone, for Bargain hunters (3.10% of views)
  stop:  Customer review, for Bargain hunters (0.90% of views)
  test more: Customer review, for Runners. It looks good, but too few people saw it.
Goal: sales
  scale: Shoe in use, for Runners (0.27% of views)
  stop:  Customer review, for Bargain hunters (0.03% of views)
  test more: Customer review, for Runners. It looks good, but too few people saw it.

The goal changes the answer. The best image for clicks is not the best one for sales.
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
