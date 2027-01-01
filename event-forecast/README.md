# Event forecast

**Is this night behind, and why?**

A system that warns you when an event sells late, and says why.

## The problem

A club sells tickets for many nights. Each night has its own target, its own audience and a fixed date. When a night looks late, days are already lost. The usual answer is more ads, but the real cause can be the audience, the CRM, the price, the timing or the demand.

## What the system does

- A ticket forecast from targets, saturation and sales curves
- A check of real sales against the curve each night needs
- New and repeat customers, spend and targets in the same view
- A different action for each cause, for example CRM when regulars are missing

## Examples

**What the system writes**

![Event forecast: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/events/#demo)**

![Event forecast: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why look for the cause before the budget?** If the payment page is broken, more ads bring more people to a broken page. Money goes out, tickets do not.

**Why compare with a curve, not with last week?** Tickets do not sell at the same speed every day. Most sell close to the date. Only a night with the same days left is a fair comparison.

**Why split new and regular guests?** The same gap needs a different action. New guests missing: ads. Regular guests missing: a message to them, which costs much less.

**Why show the forecast error?** A forecast without its error looks sure. In the real work it was about 11% one week before, so a small gap is not an alarm. The invented nights in this folder give a different number.

## The result

More than three events beat the previous record of online tickets. The forecast error is measured on past events, not promised.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

The forecast is in [`forecast.py`](code/forecast.py). It is tested only on nights it has not seen. The cause is in [`diagnose.py`](code/diagnose.py), the proposal in [`propose.py`](code/propose.py), and the limits on spend in [`guard.py`](code/guard.py).

```bash
python3 event-forecast/code/example.py
```

It prints:

```text
Story "checkout": 497 tickets sold, 635 expected, 9 days to go
  status: behind, tickets missing: 138
  where:  traffic 8, purchase 130
  action: fix_step (purchase)
  expected: 134 to 385 more tickets
  waiting for a person to approve

Story "traffic": 495 tickets sold, 635 expected, 9 days to go
  status: behind, tickets missing: 140
  where:  traffic 140
  action: shift_budget €235 a day
  expected: 60 to 96 more tickets
  waiting for a person to approve
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
