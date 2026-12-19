"""Google Business Profile: PREPARED SLOT, EMPTY BY DESIGN (Drayton, Dec 19).

GG creates the UtiliWatt Google Business Profile from Drayton's Google Workspace account. When Google has verified
it, GG passes the two public links here, copied exactly from the profile:

    PROFILE = {"url": "https://maps.app.goo.gl/....",          # the public profile (Maps) link
               "review_url": "https://g.page/r/..../review"}   # Google's "ask for reviews" link

Fill it only once the profile has its first real reviews: a link to an empty profile hurts trust more than no link.
Until then the site renders NOTHING for it. Even when filled, the site shows links only: never stars, scores,
counts or quoted reviews typed by hand. Real reviews are read on Google, where they live.
"""
import re

PROFILE = None

_OK = r"https://(maps\.app\.goo\.gl|g\.page|www\.google\.com/maps|business\.google\.com|g\.co)/\S+"


def _check():
    if PROFILE is None:
        return
    assert set(PROFILE) <= {"url", "review_url"} and PROFILE.get("url"), "reviews: url is required"
    for k, v in PROFILE.items():
        assert re.fullmatch(_OK, v), "reviews: %s is not a Google profile link" % k


_check()
