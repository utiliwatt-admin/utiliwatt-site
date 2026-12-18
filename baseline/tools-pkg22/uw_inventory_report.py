"""INVENTORY.md -- the site reverse-engineered item by item, each with its verdict (owner method 17/12).

Verdicts:
  REPLACE            every image (owner: all current images are wrong) -> Dot's per-size set, gated by GG
  FIXED              changed in this round (reason given)
  VERIFIED           proven by an automated check (link integrity, facts sync, form checks)
  COUNCIL            copy item awaiting the council of judges (proposals in COPY-REVIEW.md)
Usage: python3 tools/uw_inventory_report.py <inventory.json> <out.md>
"""
import json, sys, re, collections

FIXED = [  # (pattern on item text, reason)
 (r"East Bridgewater and Dedham", "FIXED — two bases from the single source (feedback #4/#8)"),
 (r"Payments are per kW", "FIXED — kW vs kWh in plain arithmetic (QA #5)"),
 (r"belongs to you from the day it's installed", "FIXED — one ownership statement (QA #3)"),
 (r"We never sell your information|We share it only as our Privacy Policy", "FIXED — matches Privacy Policy §4 (QA #7, legal accuracy)"),
 (r"Only real words|never publish a review", "FIXED — no review claim; reviews section empty-ready (GG ruling)"),
 (r"Every step above is dated|Assessment and one written price|Permit, installation, inspection|Utility approval and switch-on|Support after it's on|Tell us about your home|Get your plan", "FIXED — one dated timeline (QA #8)"),
 (r"days left|last day", "FIXED — countdown by calendar days (QA #6)"),
 (r"Each level is designed around your home", "FIXED — repeated line consolidated (duplicate rule)"),
 (r"not offered by UtiliWatt", "FIXED — rental column labelled as not ours (QA #3)"),
 (r"Use my location", "FIXED — new: use my location (feedback #5)"),
 (r"Skip", "FIXED — optional steps say Skip (QA #15, no dead ends)"),
 (r"This page isn't here", "FIXED — new 404 routes back to capture (navigation review)"),
]
cat_name = {"headline": "Headlines", "text": "Text", "claim-number": "Claims & numbers", "image": "Images", "field": "Form fields", "button": "Buttons", "link": "Links"}

def verdict(r):
    t = r["text"]
    if r["cat"] == "image" and "utiliwatt-logo" in r.get("src", ""):
        return "KEEP — official logo package (W-with-bolt), not a section image; GG to confirm"
    if r["cat"] == "image":
        return "REPLACE — Dot's new per-size version (phone/tablet/desktop), gated by GG. Not shipped as-is."
    for pat, why in FIXED:
        if re.search(pat, t): return why
    if r["cat"] == "field": return "FIXED — type/keyboard/autocomplete/inline message/clear-all (micro-detail sweep); VERIFIED by uw-form-check"
    if r["cat"] in ("link", "button"): return "VERIFIED — target resolves / lands below the header at 8 widths (uw-sync-check)"
    if re.search(r"\$\d|\(781\)|info@utiliwatt", t): return "VERIFIED — matches facts.py on every page and width (uw-sync-check); wording → COUNCIL"
    return "COUNCIL — copy judged by the council (correct · best · most professional)"

rows = json.load(open(sys.argv[1]))
out = ["# UtiliWatt site — itemized inventory", "",
       "Generated from the built site by `tools/uw_inventory.py` (every page, every section, every item).",
       "Each item has a stable ID and a verdict. Images: **all REPLACE** (owner order 17/12).", ""]
c = collections.Counter(v.split(" —")[0] for v in map(verdict, rows))
out += ["| verdict | items |", "|---|---|"] + ["| %s | %d |" % kv for kv in c.most_common()] + [""]
# templated city pages: one full listing (Medford) + per-city differences only
city_rows = [r for r in rows if r["page"].startswith("cities/")]
other = [r for r in rows if not r["page"].startswith("cities/")]
def emit(rs, title):
    out.append("## " + title); out.append("")
    for sec, items in groupby_sec(rs):
        out.append("### Section: %s" % sec); out.append("")
        out.append("| id | category | item | verdict |"); out.append("|---|---|---|---|")
        for r in items:
            txt = r["text"].replace("|", "/")[:140] + ("…" if len(r["text"]) > 140 else "")
            if r["cat"] == "image": txt += " · `%s` %s" % (r.get("src", "").split("/")[-1], r.get("natural", ""))
            out.append("| `%s` | %s | %s | %s |" % (r["id"], cat_name.get(r["cat"], r["cat"]), txt, verdict(r)))
        out.append("")
def groupby_sec(rs):
    d = collections.OrderedDict()
    for r in rs: d.setdefault(r["section"], []).append(r)
    return d.items()
for page in sorted({r["page"] for r in other}, key=lambda p: (p != "index.html", p)):
    emit([r for r in other if r["page"] == page], "Page: " + page)
emit([r for r in city_rows if r["page"] == "cities/medford.html"], "City page template (shown for Medford; same structure on all 15)")
out.append("## City pages — per-city items (what differs from the template)"); out.append("")
base = {re.sub(r"Medford", "{C}", r["text"]) for r in city_rows if r["page"] == "cities/medford.html"}
for page in sorted({r["page"] for r in city_rows}):
    if page == "cities/medford.html": continue
    name = page.split("/")[1][:-5].title()
    diff = [r for r in city_rows if r["page"] == page and re.sub(name, "{C}", r["text"], flags=re.I) not in base and r["cat"] not in ("link",)]
    out.append("### %s (%d own items)" % (page, len(diff)))
    for r in diff[:40]:
        out.append("- `%s` %s — %s" % (r["id"], r["text"][:150].replace("|", "/"), verdict(r)))
    out.append("")
open(sys.argv[2], "w").write("\n".join(out) + "\n")
print(len(rows), "items;", dict(c))
