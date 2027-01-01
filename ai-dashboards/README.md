# AI dashboards

**What is happening, and what do I do now?**

Dashboards that build themselves from a question, with the next action.

## The problem

Companies already have their data in one place, and many dashboards. Someone still has to read them, find what matters and decide. Each channel is read alone, so the links between CRO, email, Google and Meta are lost.

## What the system does

- Dashboards created from a question in plain words
- Insights ordered by business goal, across all channels
- Next actions in a plan, with their impact measured after
- My part: the AI and recommendation layer. The data pipeline already existed

## Examples

**What the system writes**

![AI dashboards: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/dashboards/#demo)**

![AI dashboards: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why does the AI not calculate?** A language model can write a wrong number in a perfect sentence. So code calculates, and the AI explains.

**Why refuse an answer without a source?** An answer that sounds right but has no data behind it is worse than silence. Each sentence must point to a real number.

**Why order by goal and not by size?** The largest change is not always the most important. If the goal is profit, a small rise in returns can count more than a large rise in visits.

**Why measure after the action?** Without this, every action looks like a success. The system compares with what would have happened anyway, and can say “not clear”.

## The result

The product does not stop at “what happened”. It gives a ranked list of problems, the reason for each one, and the next action.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

The sales are in a SQL database (SQLite). A question can only become a known metric, known filters and a number of weeks. It can never write its own SQL. The table is in [`schema.sql`](code/schema.sql), and the query is in [`totals.sql`](code/totals.sql).

```bash
python3 ai-dashboards/code/example.py
```

It prints:

```text
1. ASK: Which country sends back the most shoes?
   germany    47.6%
   france     26.0%
   italy      25.8%

2. NEXT ACTIONS: what changed and costs money
   cpo in meta, knitwear: €13387 in 4 weeks
   conversion in bags, france: €11701 in 4 weeks
   returns in shoes, germany: €5334 in 4 weeks

3. IMPACT: did the past actions work?
   reviews: unclear, €-11964 to €35025
   sizes: reached, €8189 to €16574
   bundle: reached, €5771 to €24284
   welcome: below, €17141 to €43169
   speed: running
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
