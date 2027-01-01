# Product catalog

**How do I advertise trips if I have no catalog?**

A program that builds the travel catalog every hour, without an API.

## The problem

A travel company sells trips from a custom CMS. Ads need a product catalog: trip, price, dates, seats. The CMS had no API and could not produce a usable catalog. People made it by hand. So it was soon old: new trips were missing and sold-out trips stayed in the ads.

## What the system does

- A Python program that creates the catalog without an API
- An update every hour
- Detection of new trips, sold-out trips and seats that are free again
- Automatic alerts to marketing and to the other teams

## Examples

**What the system writes**

![Product catalog: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/catalog/#demo)**

![Product catalog: the demo, invented data](screenshots/demo.png)

## Why it works this way

**Why every hour?** A trip can sell out in an afternoon. With an update each day, we would pay for clicks on a trip that nobody can book.

**Why not ask for an API?** The CMS did not have one. Reading the pages gave us a catalog without waiting for one.

**Why keep the old version?** The alert comes from the difference between two versions. Without the one from an hour ago, you see a list, not a change.

**Why send it to other teams too?** A sold-out trip matters to ads, but also to the people who sell and plan new dates.

## The result

The catalog is no longer made by hand. Marketing knows about new and sold-out trips without asking anyone.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install.

```bash
python3 product-catalog/code/example.py
```

It prints:

```text
Update 1, 3 trips read from the site
  iceland: sold out, taken out of the ads
Update 2, 4 trips read from the site
  peru: a competitor is now €120 under us
  jordan: new trip, added to the catalog
Update 3, 4 trips read from the site
  iceland: seats are free again, back in the ads
  jordan: a competitor is now €100 under us

Catalog now
  trip     price   seats  in the ads
  japan    €2400  5      yes
  iceland  €1690  3      yes
  peru     €2190  8      yes
  jordan   €1490  11     yes
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
