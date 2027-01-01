# Customer reviews

**What do customers say, and which words belong in the ads?**

A system that reads everything customers write about you, on Trustpilot, Amazon, Reddit and in comments, and turns it into content ideas and fixes.

## The problem

The best words for an ad are often already written by customers. But reviews are spread over many sites, nobody has time to read thousands of them, and a few angry ones can look like the majority.

## What the system does

- Collects reviews and comments from many sources in one table
- Reads each one: who is speaking, about what, and how they feel
- Corrects the sample to the real number of stars, so complaints do not look more common than they are
- Splits the themes: say it in the ad, fix it first, or wait for more data
- Keeps the exact words, with a link to the source

## Example

![Customer reviews: example of the output, invented data](screenshots/output.png)

**[Try the interactive demo](https://ilaria-giunti-portfolio.vercel.app/work/reviews/#demo)**

![The demo, invented data](screenshots/demo.png)

## Why it works this way

**Why correct the sample?** To understand complaints you read many bad reviews. But if you then count them as they are, unhappy customers look like 40% here, when they are 9%.

**Why exact quotes?** An AI can write a quote that sounds right and that nobody said. So a check compares every quote with the original text.

**Why “fix it first”?** If people say the size is wrong, a better ad brings more returns. First the size guide, then the ad.

## What you get

The team gets words that customers really use, for each persona, and a list of problems to fix before spending on ads.

## The code

A small version of the method, in [`code/`](code). It needs Python 3.10 or newer, and nothing to install. In real work an AI model reads each review and adds persona and themes. Here they are already in the data.

```bash
python3 customer-reviews/code/example.py
```

It prints:

```text
15 reviews read, corrected to the real number of stars

comfort: in 59% of reviews. say it in the ad
  runner: "Like running on a pillow."
dry feet: in 59% of reviews. say it in the ad
  commuter: "At 8 a.m. in the rain, my feet were dry."
size: in 8% of reviews. fix it first
  runner: "Too small, and I took my usual size."
delivery: in 5% of reviews. fix it first
  gift buyer: "It came two days after the birthday."
price: in 4% of reviews. wait
```

---

All data here is invented. No client data, and no client names. This code was written for this portfolio. It is not the client's code.
