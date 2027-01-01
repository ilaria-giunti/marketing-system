"""From a question in plain English or Italian to one safe query, and to its answer."""
import re
import unicodedata
from dataclasses import dataclass, field
from typing import NamedTuple

from shop import DIMS, Filter, Shop, metric


@dataclass(frozen=True)
class Query:
    """The only thing a question can become. No free SQL, no free numbers."""
    metric: str
    by: str  # "week", "segment" or one of DIMS
    weeks: int
    where: Filter = field(default_factory=dict)


class Reading(NamedTuple):
    kind: str  # "ok", "unclear" or "missing" (the data is not there)
    query: Query | None = None
    word: str | None = None


# English and Italian. Order matters: "cost per order" must be read before "order".
METRICS = {name: re.compile(words) for name, words in {
    "roas": r"\broas\b|return on (ad spend|ads?)|ritorno (delle|sulle|della) (ads|pubblicita)",
    "cpo": r"\b(cpo|cpa)\b|cost (per|of an?) order|costo (per|di un) ordine|quanto (mi )?costa un ordine",
    "aov": r"\baov\b|average order( value)?|(average )?basket|scontrino( medio)?|carrello medio|valore medio( dell.ordine)?",
    "conversion": r"\bconv(er\w+)?\b|tasso di conversione",
    "returns": r"\breturn(s|ed)?\b( rate)?|\brefunds?\b|sen(ds?|t) back|\bres[io]\b|rimand\w+|restitu\w+",
    "spend": r"\b(ad )?(spend|spent|spending|budget)\b|\bspes[ao]\b|\bspendiamo\b|\bspendo\b",
    "sessions": r"\b(sessions?|visits?|visitors?|traffic)\b|\b(visite|sessioni|traffico)\b",
    "orders": r"\b(orders?|purchases?)\b|\b(ordini|acquisti)\b",
    "revenue": r"\b(revenue|sales|turnover|sell(s|ing)?|sold)\b|\b(fatturato|vendite|ricavi|incass\w+|vend\w+)\b",
}.items()}
VALUES = {value: re.compile(words) for value, words in {
    "italy": r"\bital(y|ia|ian)\b", "germany": r"\bgerman(y|ia)?\b", "france": r"\b(france|francia|french)\b",
    "dresses": r"\b(dress(es)?|vestit[oi]|abit[oi])\b", "knitwear": r"\b(knitwear|knits?|maglieria|maglie|maglioni)\b",
    "shoes": r"\b(shoes?|scarpe)\b", "bags": r"\b(bags?|bors[ae])\b",
    "google": r"\bgoogle\b", "meta": r"\b(meta|facebook|instagram)\b",
    "email": r"\b(e-?mails?|newsletter)\b", "direct": r"\b(direct|dirett[oa])\b",
}.items()}
DIM_WORDS = {
    "channel": re.compile(r"\b(channels?|sources?|canal[ei]|font[ei])\b"),
    "category": re.compile(r"\b(categor(y|ies|ia|ie)|products?|prodott[oi])\b"),
    "country": re.compile(r"\b(countr(y|ies)|markets?|where|paes[ei]|mercat[oi]|dove|nazion[ei])\b"),
}
MISSING = re.compile(
    r"\b(profit|margins?|stock|inventory|weather|age|gender|cit(y|ies)|customers?|tiktok|pinterest|spain|uk|competitors?"
    r"|mobile|devices?|profitto|margin[ei]|magazzino|scorte|meteo|eta|sesso|citta|client[ei]|spagna|concorrent[ei]"
    r"|telefono|dispositiv[oi])\b")
SPAN = re.compile(
    r"\b(?:last|past|ultim[eoi]|scors[eo])\s+(\d+|[a-z]+)?\s*(weeks?|months?|settiman[ae]|mes[ei])\b"
    r"|\b(?:settimana|mese) scors[ao]\b|\bultim[oa] (?:mese|settimana)\b")
OVER_TIME = re.compile(
    r"\b(trend|over time|weekly|(by|per|each|every) week|andamento|nel tempo|(per|ogni|a) settimana|settimanale)\b")
WHY = re.compile(r"\b(why|perche|come mai)\b")
NOT = re.compile(r"\b(not|no|except|excluding|without|non|tranne|eccetto|esclus[oaie]|senza)\b")
NUMBERS = {word: n for n, words in enumerate((
    "one un una", "two due", "three tre", "four quattro", "five cinque", "six sei", "seven sette", "eight otto",
    "nine nove", "ten dieci", "eleven undici", "twelve dodici"), start=1) for word in words.split()}


def plain(text: str) -> str:
    """Lower case, no accents, no apostrophes."""
    letters = unicodedata.normalize("NFD", text.lower())
    return re.sub("[’']", " ", "".join(c for c in letters if not unicodedata.combining(c)))


def read_weeks(span: re.Match, max_weeks: int) -> int | None:
    """None: the text has a number word that we do not know, for example "few"."""
    word = span[1] or "one"
    n = int(word[:4]) if word.isdecimal() else NUMBERS.get(word)
    if n is None:
        return None
    return min(max(1, n * 4 if re.search("mont|mes", span[0]) else n), max_weeks)


def read(text: str, max_weeks: int, before: Query | None = None) -> Reading:
    """before: the previous question, so "only shoes" can continue it."""
    t = f" {plain(text)} "
    if missing := MISSING.search(t):
        return Reading("missing", word=missing[0])
    if NOT.search(t):  # "without shoes" must never become "only shoes"
        return Reading("unclear")

    weeks = None
    if span := SPAN.search(t):
        weeks = read_weeks(span, max_weeks)
        if weeks is None:
            return Reading("unclear")
        t = t.replace(span[0], " ", 1)
    over_time = OVER_TIME.search(t)
    t = OVER_TIME.sub(" ", t, count=1)

    found = next((name for name, words in METRICS.items() if words.search(t)), None)
    if found:
        t = METRICS[found].sub(" ", t, count=1)

    where: Filter = {}
    by = None
    for dim, values in DIMS.items():
        named = [v for v in values if VALUES[v].search(t)]
        if named:
            where[dim] = named
        if len(named) > 1:  # "Italy vs Germany" is a comparison
            by = dim
    for dim, words in DIM_WORDS.items():
        if words.search(t):
            by = dim
    if over_time:
        by = "week"
    if WHY.search(t):
        by = "segment"

    # a question without the name of a number continues the previous one
    start = before if not found else None
    if not found and not (start and (by or weeks or where)):
        return Reading("unclear")
    if start:
        where = {**start.where, **where}
    by = by or (start.by if start else "week")
    if len(where.get(by, [])) == 1:  # do not split by something that has just been fixed to one value
        by = "week"
    weeks = weeks or (start.weeks if start else 13 if by == "week" else 4)
    return Reading("ok", Query(found or start.metric, by, weeks, where))


class Point(NamedTuple):
    key: str
    value: float | None
    before: float | None

    @property
    def change(self) -> float:
        return (self.value or 0) - (self.before or 0)


class Answer(NamedTuple):
    total: float | None
    before: float | None
    points: list[Point]


def answer(shop: Shop, q: Query) -> Answer:
    end, start = shop.weeks, shop.weeks - q.weeks
    previous = start - q.weeks

    def value(where: Filter, a: int, b: int) -> float | None:
        return metric(shop.totals(where, a, b), q.metric)

    def point(key: str, where: Filter) -> Point:
        # compare only with a full period
        return Point(key, value(where, start, end), value(where, previous, start) if previous >= 0 else None)

    def only(dim: str) -> list[str]:
        return q.where.get(dim, DIMS[dim])

    if q.by == "week":
        points = [Point(str(w), value(q.where, w, w + 1), None) for w in range(start, end)]
    elif q.by == "segment":
        points = [point(f"{ca}/{co}", {**q.where, "category": [ca], "country": [co]})
                  for ca in only("category") for co in only("country")]
        points = sorted(points, key=lambda p: -abs(p.change))[:5]
    else:
        points = [point(v, {**q.where, q.by: [v]}) for v in only(q.by)]
        points.sort(key=lambda p: -1 if p.value is None else p.value, reverse=True)
    total = point("total", q.where)
    return Answer(total.value, total.before, points)
