# Personas and content fit

**Who does this content speak to, and who is left out?**

A system that looks at each video, image and text, and checks if it gives each persona what they want.

## The problem

Numbers say that a video worked. They do not say why, or for whom. So teams copy the winner, and some customers never see anything made for them.

## What the system does

- Builds the personas from real comments and reviews: what they want, and what pushes them away
- Reads each content in a qualitative way: first two seconds, message, tone, style, what you see
- Gives a fit from 0 to 100% for each persona
- Says what to change: the start, the message, or the persona
- Finds the persona that no content speaks to

## Example

![Personas and content fit: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/creative/#demo)**

![The demo, invented data](screenshots/demo.png)

## Why it works this way

**Why look at quality and not only at numbers?** Numbers need time and budget. A reading of the content gives a reason on the first day, and the reason is what you can use again.

**Why can a content speak to nobody?** If it tries to please all, it has nothing special for anyone. Under 50% for every persona, the system says so.

**Why is the fit not a forecast of sales?** It says if the message is right for the person. Only a test says if it sells. The two must be read together.

## What you get

Each content has a persona, a reason and a next version. The gaps become the next briefs.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install. In real work an AI model watches the content and lists what it shows. Here the list is already in the data.

```bash
python3 personas-content-fit/code/example.py
```

It prints:

```text
Video, wet street at 8 a.m.
  fit: Commuter 75%, Runner 0%, Gift buyer 0%
  good for Commuter. Next version: add "looks good at work"
Studio photo, white background
  fit: Commuter 25%, Runner 0%, Gift buyer 0%
  speaks to nobody: choose one persona and start from what they want
Reel, first 5 km
  fit: Commuter 0%, Runner 75%, Gift buyer 0%
  good for Runner. Next version: add "test or proof"

Nobody speaks to: Gift buyer. Create one that shows: delivery date, easy exchange, gift box
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
