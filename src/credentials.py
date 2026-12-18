"""Company credentials: PREPARED SLOTS, EMPTY BY DESIGN.

Owner note (Dec 18): UtiliWatt is not registered yet and holds no license or
documents. Registration comes last. Until the documents exist, every value
below stays None and the site renders NOTHING for them: no label, no
placeholder, no "pending" text, no structured data.

When the owner hands the documents to GG and GG passes them on, fill a slot by
copying the value exactly as printed on the document, plus where it came from:

    "hic": {"value": "123456", "doc": "MA OCABR HIC registration certificate",   # value = the document number
            "issued": "2027-01-15", "expires": "2029-01-15"},

Nothing else in the build needs to change: the slots below drop into the trust
block, the footer and the structured data, and the build guard checks that.
"""
import re

# Drayton's credentials rule (via GG, Dec 18):
#  1. No "Safety & Credentials" section is created now; it is created only when the company documents exist.
#     Safety content stays inside Installation.
#  2. When a credential is displayed, ONLY the document number is shown: no label, no icon, no other words.
#  3. Every prepared slot that is still empty carries the internal tag "awaiting document". It is a build
#     reminder (printed by build.py), never public copy; the build guard fails if the phrase reaches a served file.
AWAITING = "awaiting document"

# key -> (internal name, where it renders, pattern a real document NUMBER would match).
# The internal name is for this file, the build log and the structured data only; it is never displayed on the page.
# legal_name is not a document number, so it is never displayed: structured data only.
SLOTS = {
    "legal_name": ("Legal name", ("ld",), r"[A-Za-z0-9 .,&'-]{2,80}"),
    "sos_id":     ("Massachusetts business ID", ("footer", "ld"), r"[0-9]{6,12}"),
    "hic":        ("Massachusetts Home Improvement Contractor Reg.", ("trust", "footer", "ld"), r"[0-9]{4,8}"),
    "csl":        ("Construction Supervisor License", ("trust", "footer"), r"(?:CS-)?[0-9]{4,8}"),
    "electrical": ("Massachusetts electrical license", ("trust", "footer"), r"[A-Z]{1,2}-?[0-9]{4,8}"),
    "insurance":  ("General liability policy number", ("trust",), r"[A-Z0-9][A-Z0-9-]{3,29}"),
}

# All empty until the documents exist. Do not fill from memory, examples or the web.
CREDS = {k: None for k in SLOTS}


def _check():
    for k, v in CREDS.items():
        assert k in SLOTS, "unknown credential slot: " + k
        if v is None:
            continue
        assert set(v) >= {"value", "doc", "issued"}, "credential %s needs value, doc and issued date" % k
        assert re.fullmatch(SLOTS[k][2], v["value"]), "credential %s does not look like a real document value" % k
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", v["issued"]), k
        if v.get("expires"):
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", v["expires"]), k


_check()


def filled(place):
    """[(key, label, value)] for the slots that hold a real document value and render in `place`."""
    return [(k, SLOTS[k][0], v["value"]) for k, v in CREDS.items() if v and place in SLOTS[k][1]]


def status():
    """Internal build reminder: {slot: "awaiting document" | "filled"}. Never rendered."""
    return {k: ("filled" if CREDS[k] else AWAITING) for k in SLOTS}


def any_filled():
    return any(CREDS.values())


# Words that would claim a credential. While a slot is empty none may appear in served copy.
CLAIM_PATTERNS = {
    "hic": r"(?i)\bHIC\b|home improvement contractor",
    "csl": r"(?i)construction supervisor",
    "sos_id": r"(?i)business ID|secretary of (?:the )?commonwealth",
    "electrical": r"(?i)\b(?:master|journeyman) electrician|electrical license|\bLic(?:ense)?\.?\s*#",
    "insurance": r"(?i)\b(?:fully )?insured\b|liability insurance|\bbonded\b",
    "legal_name": r"\b(?:LLC|L\.L\.C\.|Inc\.|Corp\.)",
}
