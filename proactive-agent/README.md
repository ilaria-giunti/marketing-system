# Proactive agent

**When should the agent write first, and when should it stay quiet?**

An agent that watches the business all day, and writes to you only when there is something to decide.

## The problem

An agent that waits for questions misses the problems that nobody asks about. An agent that reports everything becomes noise, and people turn it off.

## What the system does

- Watches campaigns, competitors, stock and the site, also when nobody asks
- Counts how much is lost each day if nobody acts
- Chooses: write now, put it in the next summary, or only in the log
- Never says the same thing twice in a day, and respects quiet hours
- Always brings a proposal, to approve or refuse

## Example

![Proactive agent: example of the output, invented data](screenshots/output.png)

## Why it works this way

**Why decide by money lost?** “Urgent” means something different to each person. Euros lost each day is the same for all.

**Why stay quiet?** Each useless message makes the next one less read. Silence is part of the product.

**Why always a proposal?** A problem without a proposal is only more work for the person who reads it.

## What you get

The person gets few messages, each one with a reason, a number and a choice. The rest is in the log, for those who want to check.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 proactive-agent/code/example.py
```

It prints:

```text
03:00  write now: the payment page gives an error
       why: about €2400 lost each day. Proposal: pause the ads until it works
09:00  next summary: a competitor started a -10% promotion
       why: useful, not urgent. Proposal: show what is included, keep the price
10:00  write now: people saw the same image 4 times, cost is €41, limit is €30
       why: about €180 lost each day. Proposal: two new images, budget from €200 to €160
11:00  only in the log: people saw the same image 4 times, cost is €41, limit is €30
       why: already said today
15:00  only in the log: clicks down 2% since yesterday
       why: nothing to decide
23:00  next summary: 6 pairs left of the best seller
       why: quiet hours, it can wait. Proposal: move its budget to the next model
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
