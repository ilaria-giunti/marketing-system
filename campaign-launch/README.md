# Campaign launch

**Is this campaign ready to go live?**

An agent that prepares the campaign as a draft, checks it, and goes live only after a person says yes.

## The problem

Many launches lose money in the first hours for small reasons: a broken page, a missing tracking name, an old price in the ad. They are easy to find before, and expensive to find after.

## What the system does

- Prepares campaign, audience, texts and images as a draft
- Checks page, price, budget limit, tracking names and a test purchase
- Blocks the launch if one of these is wrong
- Warns when an image is missing for feed or stories
- Goes live only after a person approves

## Example

![Campaign launch: example of the output, invented data](screenshots/output.png)

## Why it works this way

**Why does a yes not skip the checks?** People approve in a hurry. If the page is broken, the answer is still no.

**Why a test purchase?** If the purchase is not recorded, the campaign looks like a failure even when it sells.

**Why are some checks only a warning?** If everything blocks, people look for a way around. Only what loses money stops the launch.

## What you get

The campaign starts with the page, the price and the tracking already checked. The person decides, instead of preparing.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 campaign-launch/code/example.py
```

It prints:

```text
Rain shoes, commuters, first check
  ok    the page opens
  ok    the test purchase arrived
  ok    budget €120 a day, under the limit
  STOP  the ad says €89, the page says €99
  STOP  the links have no tracking names (UTM)
  warn  image missing for stories
  status: blocked

After the fixes
  ok    the page opens
  ok    the test purchase arrived
  ok    budget €120 a day, under the limit
  ok    same price in the ad and on the page
  ok    the links have their tracking names
  ok    images for feed and stories
  status: waiting for approval

After a person approves: live
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
