"""Does this content speak to this persona? Invented data. In real work an AI model watches the content and lists what it shows."""
from typing import NamedTuple


class Persona(NamedTuple):
    name: str
    wants: tuple[str, ...]
    avoids: tuple[str, ...]


class Content(NamedTuple):
    name: str
    hook: int  # how strong the first two seconds are, from 1 to 3
    shows: tuple[str, ...]


PERSONAS = [
    Persona("Commuter", ("rain", "daily use", "dry feet", "looks good at work"), ("sport language",)),
    Persona("Runner", ("comfort", "running", "sport language", "test or proof"), ("office look",)),
    Persona("Gift buyer", ("delivery date", "easy exchange", "gift box"), ("technical words",)),
]
CONTENT = [
    Content("Video, wet street at 8 a.m.", 3, ("rain", "daily use", "dry feet")),
    Content("Studio photo, white background", 1, ("looks good at work", "technical words")),
    Content("Reel, first 5 km", 2, ("comfort", "running", "sport language")),
]


def fit(c: Content, p: Persona) -> float:
    """From 0 to 1: the part of the wishes that the content answers. Each thing the persona avoids takes one away."""
    shows = set(c.shows)
    return max(0, len(shows.intersection(p.wants)) - len(shows.intersection(p.avoids))) / len(p.wants)


def speaks_to(c: Content, people: list[Persona] = PERSONAS) -> Persona | None:
    """The persona the content speaks to. Under one half, it speaks to nobody."""
    best = max(people, key=lambda p: fit(c, p))
    return best if fit(c, best) >= 0.5 else None


def advice(c: Content, people: list[Persona] = PERSONAS) -> str:
    p = speaks_to(c, people)
    if not p:
        return "speaks to nobody: choose one persona and start from what they want"
    if c.hook == 1:
        return f"right message for {p.name}, weak start: change the first two seconds"
    missing = next((w for w in p.wants if w not in c.shows), None)
    return f"good for {p.name}" + (f'. Next version: add "{missing}"' if missing else "")


def gaps(content: list[Content] = CONTENT, people: list[Persona] = PERSONAS) -> list[Persona]:
    """Personas that no content speaks to: the next thing to create."""
    reached = [speaks_to(c, people) for c in content]
    return [p for p in people if p not in reached]
