# Launch plan

**What is late, and what is it blocking?**

A project plan that shows which delay moves the launch.

## The problem

A launch needs many people: brief, landing page, creatives, checks. Each team has its own sheet. A delay in one sheet is not visible in the others, until the launch moves.

## What the system does

- One timeline from several sheets
- Links between tasks, so you see what a delay blocks
- Late work visible at a glance

## Examples

**What the system writes**

![Launch plan: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/gantt/#demo)**

![Launch plan: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why link the tasks?** A list says what is late. A link says what that delay blocks.

**Why not mark every delay in red?** If everything is red, nothing is urgent. Some delays have free days after them and change nothing.

**Why move people and not the date?** If one task holds the launch, help on that task is worth more than extra hours on the others.

## The result

The team sees which delay matters and which one does not move the launch.

## The code

A small version of the method, in [`code/`](code). It needs Node 22.18 or newer, and nothing to install.

```bash
node launch-plan/code/example.ts
```

It prints:

```text
Creatives late by 0 days: launch ends on day 12
  brief     ###
  landing      ######
  creative     ####
  check              ##
  launch               #
Creatives late by 2 days: launch ends on day 12
  brief     ###
  landing      ######
  creative     ######
  check              ##
  launch               #
Creatives late by 4 days: launch ends on day 14
  brief     ###
  landing      ######
  creative     ########
  check                ##
  launch                 #
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
