"""Which agent answers, and on which model. In the product a small AI model picks the agent: here it is a word list."""
import re
from typing import NamedTuple

MODELS = {"simple": ("small", 1), "normal": ("medium", 5), "hard": ("large", 20)}  # effort: model, cost
AGENTS = [
    ("Ads agent", re.compile(r"\b(ads?|campaigns?|budget|cpo|roas)\b", re.I)),
    ("Content agent", re.compile(r"\b(post|caption|brief|video|reviews?|personas?)\b", re.I)),
    ("Competitor agent", re.compile(r"\b(competitors?|promo|promotions?|prices?)\b", re.I)),
]
SMALL_TALK = re.compile(r"(hi|hello|hey|thanks|thank you|good morning|bye|[\s!.,])+", re.I)
HARD = re.compile(r"\b(analy[sz]e|analysis|compare|strategy|step by step|audit)\b", re.I)
MESSAGES = [
    "Thanks!",
    "Ok",
    "Write a caption for the rain video",
    "Did a competitor start a promotion?",
    "Analyze the campaigns of the last 3 months and compare them",
]


class Route(NamedTuple):
    agent: str
    effort: str
    model: str
    cost: int


def effort(text: str, files: int = 0) -> str:
    """How hard is it? When unsure: normal. "Ok" is not small talk: it can be the yes to real work."""
    if files >= 3 or len(text) > 1500 or HARD.search(text):
        return "hard"
    return "simple" if files == 0 and SMALL_TALK.fullmatch(text.strip()) else "normal"


def route(text: str, files: int = 0) -> Route:
    level = effort(text, files)
    agent = "General agent"
    if level != "simple":
        agent = next((name for name, words in AGENTS if words.search(text)), agent)
    return Route(agent, level, *MODELS[level])
