# Tracking check

**Can I trust my sales data?**

A check that finds where the sales data breaks, before anyone acts on it.

## The problem

A fashion brand sells in several countries and decides the budget of each one with Google Analytics. Google Analytics gave almost all sales to one country. So a market could look dead while it was selling, and lose its budget.

## What the system does

- A check of the whole path: site, tag manager, Google Analytics
- The point where the country was lost, and the fix
- A count of real orders, to prove that the fix works

## Examples

**What the system writes**

![Tracking check: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/tracking/#demo)**

![Tracking check: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why check the data before the analysis?** A perfect analysis on wrong data gives a wrong decision, with great confidence.

**Why start from real orders?** Orders are the truth: someone paid. Analytics and ad platforms are estimates, and each one counts in its own way.

**Why go step by step?** The value can get lost in the site, in the tag manager or in Analytics. Compare input and output of each step, and only one is guilty.

**Why count again after the fix?** “I changed it” is not proof. 107 orders out of 113 is.

## The result

After the fix, 107 orders out of 113 have the right country. During the fault it was 2%.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 tracking-check/code/example.py
```

It prints:

```text
order       site        tag manager Google Analytics
#1          DE          IT          IT          
#2          FR          IT          IT          
#3          IT          IT          IT          
#4          ES          IT          IT          

The country changes between site and tag manager. Fix this step first.
Until then, do not decide the budget of each country.
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
