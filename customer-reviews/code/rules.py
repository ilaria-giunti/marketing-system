"""From customer reviews to content ideas. Invented data. In real work an AI model adds persona and themes to each review."""
from collections import Counter
from collections.abc import Callable
from typing import NamedTuple


class Review(NamedTuple):
    stars: int
    persona: str
    themes: tuple[str, ...]
    text: str


class Idea(NamedTuple):
    theme: str
    use: str  # "say it in the ad", "fix it first" or "wait"
    share: float
    persona: str | None = None
    quote: str | None = None


# How many reviews the page really has, for each number of stars.
REAL = {1: 60, 2: 30, 3: 50, 4: 180, 5: 680}
# The sample we read: the same number for each star, so rare complaints are visible too.
SAMPLE = [
    Review(1, "gift buyer", ("delivery",), "It came two days after the birthday."),
    Review(1, "runner", ("size",), "Too small, and I took my usual size."),
    Review(1, "gift buyer", ("delivery", "size"), "Late, and the wrong size."),
    Review(2, "commuter", ("size",), "Nice shoe, but order one size more."),
    Review(2, "runner", ("size", "price"), "For this price the size guide should be right."),
    Review(2, "gift buyer", ("delivery",), "Nobody told me where the parcel was."),
    Review(3, "commuter", ("price",), "Good, but not cheap."),
    Review(3, "runner", ("comfort", "size"), "Soft, a bit tight."),
    Review(3, "commuter", ("price", "dry feet"), "Expensive, but my feet stay dry."),
    Review(4, "commuter", ("dry feet",), "Rain every day this week, dry socks every day."),
    Review(4, "runner", ("comfort",), "Comfortable from the first run."),
    Review(4, "commuter", ("dry feet", "comfort"), "I walk to the station and arrive dry."),
    Review(5, "commuter", ("dry feet",), "At 8 a.m. in the rain, my feet were dry."),
    Review(5, "commuter", ("dry feet", "comfort"), "I forgot it was raining."),
    Review(5, "runner", ("comfort",), "Like running on a pillow."),
]
ENOUGH = 3  # fewer reviews than this: no decision


def share(match: Callable[[Review], bool], reviews: list[Review] = SAMPLE) -> float:
    """Share of all customers that match, 0 to 1.

    Each review counts as many as it stands for. Without this, one-star reviews would look far too common.
    """
    read = Counter(r.stars for r in reviews)
    weight = [REAL[r.stars] / read[r.stars] for r in reviews]
    return sum(w for w, r in zip(weight, reviews) if match(r)) / sum(weight)


def idea(theme: str, reviews: list[Review]) -> Idea:
    about = [r for r in reviews if theme in r.themes]
    good, bad = [r for r in about if r.stars >= 4], [r for r in about if r.stars <= 2]
    size = share(lambda r: theme in r.themes, reviews)
    if len(good) >= ENOUGH and len(good) > len(bad):
        use, side, strongest = "say it in the ad", good, max
    elif len(bad) >= ENOUGH and len(bad) > len(good):
        use, side, strongest = "fix it first", bad, min
    else:
        return Idea(theme, "wait", size)
    persona = Counter(r.persona for r in side).most_common(1)[0][0]
    quote = strongest((r for r in side if r.persona == persona), key=lambda r: r.stars).text
    return Idea(theme, use, size, persona, quote)


def ideas(reviews: list[Review] = SAMPLE) -> list[Idea]:
    """What to do with each theme, the most common first."""
    themes = dict.fromkeys(t for r in reviews for t in r.themes)
    return sorted((idea(t, reviews) for t in themes), key=lambda i: -i.share)
