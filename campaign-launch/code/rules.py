"""Checks before a campaign goes live. Pure functions, invented data."""
from dataclasses import dataclass
from typing import NamedTuple


@dataclass(frozen=True)
class Draft:
    name: str
    budget_day: int
    cap_day: int
    page_status: int
    utm: bool
    purchase_seen: bool
    images: frozenset[str]  # "feed", "story"
    ad_price: int
    page_price: int


class Check(NamedTuple):
    ok: bool
    stops: bool  # False: only a warning
    text: str


DRAFT = Draft("Rain shoes, commuters", budget_day=120, cap_day=150, page_status=200, utm=False,
              purchase_seen=True, images=frozenset({"feed"}), ad_price=89, page_price=99)


def checks(d: Draft) -> list[Check]:
    missing = [label for image, label in (("feed", "feed"), ("story", "stories")) if image not in d.images]
    rows = [  # ok, stops, text when ok, text when not
        (d.page_status == 200, True, "the page opens", f"the page does not open (error {d.page_status})"),
        (d.purchase_seen, True, "the test purchase arrived", "no test purchase arrived: results would be invisible"),
        (d.budget_day <= d.cap_day, True, f"budget €{d.budget_day} a day, under the limit",
         f"budget €{d.budget_day} a day, over the limit of €{d.cap_day}"),
        (d.ad_price == d.page_price, True, "same price in the ad and on the page",
         f"the ad says €{d.ad_price}, the page says €{d.page_price}"),
        (d.utm, True, "the links have their tracking names", "the links have no tracking names (UTM)"),
        (not missing, False, "images for feed and stories", f"image missing for {' and '.join(missing)}"),
    ]
    return [Check(ok, stops, good if ok else bad) for ok, stops, good, bad in rows]


def status(d: Draft, approved_by: str | None = None) -> str:
    """A campaign stays a draft until every blocking check passes AND a person approves."""
    if any(c.stops and not c.ok for c in checks(d)):
        return "blocked"
    return "live" if approved_by else "waiting for approval"
