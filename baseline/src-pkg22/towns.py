"""Town eligibility data (owner feedback #6, 17/12) -- schema uw.towns.v1.

ONE data file drives the live eligibility answer shown right after the address step:
    town -> utility -> program -> rates -> deadline -> source/date
Seeded from the verified records already on the site (cities.py + the checker lists). GG's statewide
matrix (all 351 towns) drops into data/towns-matrix.json in the same shape and overrides/extends the seed.

status:
  verified    figures confirmed on an official source on `verified` -> shown with the town's numbers
  pending     sources conflict or are missing -> NO figures; honest "we confirm your numbers" answer
  unverified  in our lists but not yet checked town by town -> same honest answer, never a figure
Any town not in the file -> the same honest answer ("we'll verify your exact numbers").
"""
import json, pathlib
import facts as F
from cities import CITIES

SCHEMA = "uw.towns.v1"
MATRIX = pathlib.Path(__file__).resolve().parent.parent / "data" / "towns-matrix.json"
GG351 = pathlib.Path(__file__).resolve().parent.parent / "data" / "towns-matrix-351.gg.json"   # GG statewide matrix (sec. 6.2 schema)

def _money(v):
    return None if v in (None, "") else "$" + format(int(v), ",")

def _date(s):
    import datetime
    try: return datetime.date.fromisoformat(s).strftime("%b %-d, %Y")
    except Exception: return None

def _prog(p):
    p = (p or "").lower()
    if p == "connectedsolutions+": return "csplus"
    if p.startswith("connectedsolutions"): return "base"
    if p == "none": return "none"
    if p.startswith("unknown"): return "unknown"
    return "mlp"

def gg351():
    """GG's 351-town matrix -> uw.towns.v1 records. Rules (GG metadata): only verified + publishable records carry
    numbers; needs-live-check -> 'unverified' (honest capture, no figures); do-not-publish -> 'pending' (no figures)."""
    if not GG351.exists():
        return None
    out = {}
    for r in json.loads(GG351.read_text())["towns"]:
        ok = r.get("verified") is True and r.get("publish_status") == "publishable"
        if r["city"].lower() in F.OWNER_HOLD_TOWNS:
            ok = False
        st = "verified" if ok else ("pending" if r.get("publish_status") == "do-not-publish" else "unverified")
        prog = _prog(r.get("program"))
        util = r.get("utility") or None
        mixed = (r.get("eligibility_scope") == "address-dependent") or (util or "").startswith("Mixed")
        if prog == "csplus":
            src = "National Grid ConnectedSolutions+ \u2014 %s" % r["city"]
        elif prog == "base":
            src = "Mass Save ConnectedSolutions (%s)" % util if util and not mixed else "Mass Save ConnectedSolutions"
        else:
            src = util or ""
        out[r["city"].lower()] = _rec(r["city"], None if mixed else util, prog, st,
                                      _money(r.get("upfront_rebate_usd")) if ok else None,
                                      _money(r.get("performance_rate_usd_kw")) if ok else None,
                                      None,                                       # published averages are not shown (owner QA #4)
                                      r.get("interconnection_deadline") if ok else None,
                                      mixed, src, _date(r.get("date_last_verified")) if ok else None)
        out[r["city"].lower()]["url"] = r.get("official_source_url") if ok else None
    return out


def _rec(name, utility, program, status, up=None, rate=None, avg=None, deadline=None, mixed=False, source="", verified=None):
    return {"name": name, "utility": utility, "program": program, "status": status,
            "upfront_max": up, "rate_per_kw": rate, "avg_per_summer": avg,
            "deadline": deadline, "mixed": mixed, "source": source, "verified": verified}

def build():
    T = {}
    for c in CITIES:
        prog = c["program"]
        if prog == "csplus":
            T[c["slug"]] = _rec(c["name"], c["utility"], "csplus", "pending" if c.get("pending") else "verified",
                                c.get("up"), c.get("rate"), c.get("avg"), F.DEADLINE_ISO if c.get("deadline") else None,
                                bool(c.get("mixed")), "National Grid ConnectedSolutions+ — %s" % c["name"], None if c.get("pending") else F.VERIFIED)
        else:
            T[c["slug"]] = _rec(c["name"], c["utility"], "base", "verified", None, F.BASE_RATE, None, None, False,
                                "Mass Save ConnectedSolutions", F.VERIFIED)
    # Checker lists carried over from the previous front end (TOP-15-FOCUS-AREAS.md). Not re-verified town by town
    # on 17/12 -> 'unverified' (no figures) until GG's matrix confirms them.
    for n in ["Palmer", "Ware", "Millbury", "Whitman"]:
        T[n.lower()] = _rec(n, "National Grid", "csplus", "unverified", source="National Grid ConnectedSolutions+")
    T["salem"] = _rec("Salem", "National Grid", "csplus", "pending", source="National Grid ConnectedSolutions+")
    for n in ["Duxbury", "Norwell", "Sudbury", "Wayland", "Hopkinton", "Easton", "Bedford", "Franklin", "Marshfield", "Medway",
              "Andover", "Plymouth", "Acton", "Westborough"]:
        T[n.lower()] = _rec(n, None, "base", "unverified", source="Mass Save ConnectedSolutions")
    for n in ["Wellesley", "Hingham", "Concord", "Belmont", "Shrewsbury", "Marblehead", "Norwood", "Braintree", "Mansfield",
              "Middleborough", "Taunton", "Raynham", "Berkley", "Reading", "Peabody", "Hull", "Danvers", "Wakefield", "Georgetown",
              "Ipswich", "Rowley", "Middleton", "Littleton", "Boxborough", "Hudson", "Stow", "Holden", "Sterling", "West Boylston",
              "Paxton", "Boylston"]:
        T[n.lower()] = _rec(n, "Municipal light plant", "mlp", "verified", source="Town-owned municipal light plant (not part of Mass Save ConnectedSolutions)", verified=F.VERIFIED)
    for n in ["Fitchburg", "Townsend", "Ashby", "Lunenburg"]:
        T[n.lower()] = _rec(n, "Unitil", "none", "verified", source="Unitil (no residential battery incentive we can verify)", verified=F.VERIFIED)
    G = gg351()
    if G:                                    # GG's 351-town matrix is the authority: it replaces the seed entirely
        T = G
    if MATRIX.exists():                      # GG's statewide matrix: same shape, wins over the seed
        m = json.loads(MATRIX.read_text())
        assert m.get("schema") == SCHEMA, "towns-matrix.json must use schema %s" % SCHEMA
        for k, v in m["towns"].items():
            T[k.lower()] = v
    return {"schema": SCHEMA, "base_rate": F.BASE_RATE, "deadline": F.DEADLINE_ISO, "deadline_txt": F.DEADLINE_TXT,
            "verified_default": F.VERIFIED, "towns": T}

if __name__ == "__main__":
    d = build(); print(len(d["towns"]), "towns;", sum(1 for v in d["towns"].values() if v["status"] == "verified"), "verified")
