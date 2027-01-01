# AI workspace

**How can people and AI agents work in the same place?**

A workspace where people and AI agents work in the same chat.

## The problem

A team talks in Slack, plans in Asana, writes in Notion and asks an AI in another window. The company pays each tool for each person. And decisions get lost: they start in a chat and never become a task.

## What the system does

- Rooms shared by people and agents
- Projects, files and chat in the same place
- A message becomes a task, with its source
- Limits on credits and permissions, decided by the company

## Examples

**What the system writes**

![AI workspace: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/compagnia/#demo)**

![AI workspace: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why does the agent read with the rights of who asks?** In a shared room there are people with different access. If the agent read everything, one question could reveal a private file.

**Why approvals with no way around?** An email sent to a client cannot be called back. Every action outside the company waits for a yes.

**Why do live messages carry only a number, not the text?** The notice says “there is something new”. The text is read from the database, after a check of the access. So private content does not travel by mistake. Only the live answer of an agent is an exception, and only inside its room.

**Why a daily limit on credits?** An agent can call another agent, and the cost can grow in silence. A limit makes the worst day known in advance.

## The result

Companies use it in place of tools like Slack and Asana, and to keep AI credits under control. Some are in the legal sector, because it works with local AI models on private servers. The saving on subscriptions is a calculation, not a measured result.

## The code

This is a product, so its code is not here.

---

All data in the pictures is invented. No client data, and no client names.
