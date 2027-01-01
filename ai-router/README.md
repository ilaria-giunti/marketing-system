# AI router

**Which agent should answer, and with which model?**

A router that sends each message to the right agent, and to the smallest AI model that can do the work.

## The problem

With many agents, people do not know whom to ask. And if every message goes to the strongest model, a simple “thanks” costs as much as an analysis.

## What the system does

- Chooses the agent: ads, content, competitors, or general
- Measures the effort: simple, normal or hard
- Chooses the model: small, medium or large
- When it is not sure, it uses the middle one
- Shows why it chose that model

## Example

![AI router: example of the output, invented data](screenshots/output.png)

## Why it works this way

**Why is “ok” not a simple message?** “Ok” can be the yes that starts real work. “Thanks” cannot. So “ok” goes to a model that can act.

**Why fixed rules for the effort?** They are instant, free and always give the same answer. Using an AI to save on AI can cost more than it saves.

**Why the middle model when unsure?** A model too small gives a bad answer, and the person asks again. That costs more than the saving.

## What you get

People write in one place and the right agent answers. The strongest model is used only for the work that needs it.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install. In the product a small AI model chooses the agent. Here it is a short word list, so you can read how it works.

```bash
python3 ai-router/code/example.py
```

It prints:

```text
"Thanks!"
  General agent, small model (simple)
"Ok"
  General agent, medium model (normal)
"Write a caption for the rain video"
  Content agent, medium model (normal)
"Did a competitor start a promotion?"
  Competitor agent, medium model (normal)
"Analyze the campaigns of the last 3 months and compare them"
  Ads agent, large model (hard)

Cost: 36. Always on the large model: 100.
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
