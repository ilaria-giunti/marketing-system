# AI model choice

**Which AI model should I use for this?**

One chat with all AI models, that helps you choose the right one.

## The problem

New AI models come out every month, each with its own price and its own strengths. People pay several subscriptions, or use the most expensive model for every job.

## What the system does

- Model choice for each task
- Two or three answers side by side
- One subscription for all models

## Examples

**What the system writes**

![AI model choice: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/asktutti/#demo)**

![AI model choice: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why not always the best model?** For a simple translation, the small one is enough, faster and cheaper. The large one is for the work where an error costs.

**Why compare answers?** A table of scores does not say which model is good for your letter. Two answers side by side do.

**Why show messages and not tokens?** Nobody knows how long a token is. “About 200 messages” is clear.

**Why set credit aside before the answer?** The real cost is known only at the end. So the system keeps a part first, then corrects it. The balance can never go under zero by surprise.

## The result

You see the answers together and choose. The product is online.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 ai-model-choice/code/example.py
```

It prints:

```text
Model    Quality  Cost  Seconds
small    6        1     2
medium   8        5     6
large    10       20    25

The cheapest model that is good enough:
  translate  needs 5  use small
  subject    needs 7  use medium
  contract   needs 9  use large
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
