# Ads management

**Which campaign needs a change today?**

Agents that watch the campaigns and propose the fix, you approve.

## The problem

Consumer brands run many Meta campaigns at once. Budgets, images and results change faster than a person can check. Problems are found at the weekly report, when the money is spent. And existing AI tools could not launch a complete ad: for example, they did not allow one image in the feed and another in stories.

## What the system does

- Agents that check campaigns and propose an action before you ask
- Each proposal has a reason, a number and a limit
- Nothing changes until a person approves
- Custom functions on the Meta API: different images for feed and stories, several texts and headlines

## Examples

**What the system writes**

![Ads management: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/meta/#demo)**

![Ads management: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why does a person approve?** An error on a budget costs real money in a few hours. The agent prepares everything, the person only decides.

**Why at most 20% at a time?** After a large jump the ad platform starts to learn again. A small step can also be undone.

**Why wait for data?** With two orders, one more order changes everything. The last seven days are also incomplete: some purchases arrive later.

**Why write on the API and not use a ready tool?** The ready tool could not use one image for the feed and one for stories. A limit of the tool must not become a limit of the brand.

## The result

The agent goes from analysis to a complete campaign within brand guidelines. The person decides, instead of preparing.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 ads-management/code/example.py
```

It prints:

```text
Limit: €30 for each order. A budget never moves more than 20% at once.

Search, brand and products: €200 a day, €20.00 for each order
  proposal: raise the budget, €200 to €240   [Approve] [Refuse]
Visitors who come back: €150 a day, €50.00 for each order
  proposal: lower the budget, €150 to €120   [Approve] [Refuse]
New customers: €120 a day, €31.11 for each order
  proposal: new images first, people saw these too often   [Approve] [Refuse]
New test: €20 a day, €70.00 for each order
  proposal: wait, too little data
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
