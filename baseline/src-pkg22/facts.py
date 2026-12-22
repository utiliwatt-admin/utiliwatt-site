"""ONE source of truth for every shared fact on the site (Drayton 17/12, feedback #8).

Every page reads these values at build time; nothing below may be typed into a page by hand.
tools/uw_sync_check.py reads the SAME module to know what every page must say, then diffs
every page at every width against it.
"""
import os as _os

# ---- Business identity -------------------------------------------------------------------
NAME = "UtiliWatt"
PHONE_TEL = "+17813751507"
PHONE_TXT = "(781) 375-1507"
PHONE_LD = "+1-781-375-1507"
EMAIL = "info@utiliwatt.com"
# Two bases (Drayton 17/12): Dedham confirmed by Drayton in writing. Never edit a page; edit here.
BASES = ["East Bridgewater", "Dedham"]

def _bases():
    b = list(BASES)
    if any(x is None for x in b):
        if _os.environ.get("UW_ALLOW_PENDING_BASE") != "1":
            raise SystemExit("GATE: a base town is not confirmed (facts.BASES). Set it, then rebuild.")
        b = [x or "[SECOND BASE]" for x in b]
    return b
def bases_and():
    """'East Bridgewater and Dedham' -- the one way the bases are written anywhere."""
    b = _bases(); return " and ".join(b) if len(b) < 3 else ", ".join(b[:-1]) + " and " + b[-1]
def bases_schema():
    return [{"@type": "PostalAddress", "addressLocality": t, "addressRegion": "MA", "addressCountry": "US"} for t in _bases()]

# ---- Incentive programs (statewide) ------------------------------------------------------
VERIFIED = "Dec 16, 2026"            # date the incentive figures were checked on official sources
BASE_RATE = "$275"                   # Mass Save ConnectedSolutions, $/kW per summer season
BASE_LOCK_SUMMERS = 5
# Mass Save "Battery storage" page (masssave.com/Rebates-and-Incentives/Batteries), checked Dec 17, 2026:
#   $275/kW for the battery's average contribution in summer events; rate locked for the first 5 years;
#   residential eligibility = electric customers of Cape Light Compact, Eversource or National Grid.
MASSSAVE_VERIFIED = "Dec 17, 2026"
CS_SPONSORS = "National Grid, Eversource or Cape Light Compact"
# Mass Save "Financing" page (masssave.com/Rebates-and-Incentives/financing), checked Dec 17, 2026:
#   HEAT Loan, 0% up to $25,000; "Residential batteries enrolled in ConnectedSolutions" are eligible;
#   participating lenders, subject to loan approval; apply before work begins; participating contractor.
HEAT_MAX = "$25,000"
# Re-checked Dec 20, 2026 (GG + Dot research, reconciled; Mass Save financing page read again the same day):
#   the $25,000 maximum is over the customer's LIFETIME of energy-efficiency upgrades; from January 1, 2027 term limits are
#   7 years for income-verified customers or customers in qualified areas and 5 years for everyone else; before any work:
#   application with a signed contractor proposal -> Authorization Form + a formal commitment from a Participating Lender.
HEAT_VERIFIED = "Dec 20, 2026"
HEAT_SOURCE = "https://www.masssave.com/Rebates-and-Incentives/financing"
HEAT_TERMS_FROM = "January 1, 2027"
HEAT_TERM_QUALIFIED = "7 years"
HEAT_TERM_OTHER = "5 years"
# Gate: the HEAT Loan is shown ONLY when GG confirms UtiliWatt can do HEAT Loan projects (participating
# contractor). None = not confirmed -> not shown anywhere. Set True once confirmed.
HEAT_LOAN_CONFIRMED = "Owner, Dec 22, 2026: UtiliWatt or its installer takes part in the program"
CSPLUS_MAX_UP = "$7,500"             # highest ConnectedSolutions+ upfront rebate (select areas)
CSPLUS_RATE = "$300"                 # ConnectedSolutions+ performance rate, $/kW (select areas)
DEADLINE_ISO = "2026-12-31"          # enhanced-rebate interconnection deadline (select areas)
# Massachusetts seasons by calendar month (owner walkthrough #6: featured season = the real current one).
SEASONS = [("winter", (12, 1, 2)), ("spring", (3, 4, 5)), ("summer", (6, 7, 8)), ("fall", (9, 10, 11))]
DEADLINE_TXT = "December 31, 2026"   # the one way the deadline is written anywhere
# National Grid's "typical average" for the base program ($1,200/yr) is NOT in the verified set (QA #4, 17/12):
# it is not shown anywhere until an official source is attached here.
BASE_AVG = None

# ---- Owner hold (GG gate on pkg14, 17/12) ---------------------------------------------------
# Figures verified in GG's matrix but NOT on the owner's allowed list: held off the site (honest capture,
# no figure) until the owner decides. Removing a town from this dict is the only change needed to publish it.
OWNER_HOLD_TOWNS = {"foxborough": "$400/kW pending owner decision", "nantucket": "$400/kW pending owner decision"}
HELD_FIGURES = {"$400"}

def figures_allowed():
    """Every dollar figure a page may show. Anything else on a page fails uw-sync-check."""
    from cities import CITIES
    s = {BASE_RATE, CSPLUS_MAX_UP, CSPLUS_RATE}
    for c in CITIES:
        if c.get("pending"):
            continue
        for k in ("up", "rate", "avg"):
            if c.get(k): s.add(c[k])
    return s

# ---- Social profiles (GG verdict 17/12) ---------------------------------------------------
# Only profiles that are LIVE, complete and presentable. Footer + contact section only, never the hero.
# Add a network here the moment GG verifies it complete; nothing else on the site changes.
# Not linked yet: LinkedIn (OWNER RULING 17/12: NEVER, profile exists but stays off the site),
# Google Business (unverified), Nextdoor (parked by owner).
SOCIAL = [
    ("Facebook", "https://www.facebook.com/utiliwatt"),
    ("TikTok", "https://www.tiktok.com/@utiliwatt"),
    ("Instagram", "https://www.instagram.com/utiliwatt"),   # GG live audit 17/12: public business account
    ("Threads", "https://www.threads.com/@utiliwatt"),     # GG live audit 17/12: public, active
    ("YouTube", "https://www.youtube.com/@utiliwatt"),     # owner Dec 19; GG verified 200, channel "UtiliWatt" (@tvwatch is NOT ours)
]

# ---- Reviews (GG ruling 17/12: "everything real") ------------------------------------------
# UtiliWatt has no customers yet, so there are NO reviews. The section stays OUT of the page until BOTH
# a verified public Google Business Profile URL and real Google reviews exist. Never placeholders.
GOOGLE_PROFILE_URL = None
REVIEWS = []   # each: dict(name="First L.", stars=5, text="their exact words", date="YYYY-MM-DD")

# ---- Ownership: the ONE plain statement (QA #3) ---------------------------------------------
OWN_SHORT = "Yours from day 1"
OWN_LINE = "You buy your system, and it belongs to you from the day it's installed. No rental, no lease, no buyout."

# ---- kW vs kWh, in plain arithmetic (QA #5) -------------------------------------------------
# Illustration only (not a quote): average kW delivered during summer events x the per-kW rate.
EXAMPLE_KW = 5
def example_line():
    r = int(BASE_RATE.strip("$").replace(",", ""))
    return ("Payments are per kW, not per kWh. kW is how much power the battery delivers at once; kWh is how much energy it stores. "
            "Example: a battery that averages %d kW during summer events &times; %s/kW = $%s for that summer. Illustration only; your plan shows your own numbers."
            % (EXAMPLE_KW, BASE_RATE, format(EXAMPLE_KW * r, ",")))
def example_figures():
    r = int(BASE_RATE.strip("$").replace(",", "")); return {"$" + format(EXAMPLE_KW * r, ",")}

# ---- Privacy: what the site says must match the Privacy Policy (QA #7) -----------------------
# The Policy (s.4) shares data with installers, service providers and utilities; so the site never says "we don't share".
PRIVACY_SHORT = "We never sell your information."
PRIVACY_FAQ = ("We use it to prepare your plan and contact you about it. We never sell it. We share it only as our Privacy Policy describes, "
               "for example with the independent licensed contractor who installs your system, or with your utility when we enroll you in a program.")
# GG Dec 18: "licensed" may describe only the independent installing contractor, never UtiliWatt itself (no company license yet).

# ---- Address lookup (owner #2/#5) ----------------------------------------------------------
# Key-free provider (no sign-up, no billing). Typed address text is sent to it to fetch suggestions:
# the Privacy Policy must name this (flagged to the council/legal review).
GEO = {"provider": "photon", "search": "https://photon.komoot.io/api/", "reverse": "https://photon.komoot.io/reverse",
       "bbox": "-73.51,41.23,-69.92,42.89",   # Massachusetts
       # GG functional test 17/12 #2: Photon often lacks Massachusetts house numbers and returned other streets.
       # Primary source is now the Commonwealth's own statewide address geocoder (MassGIS, key-free, CORS-open);
       # Photon stays as the fallback. Typed address text goes to both: the Privacy Policy must name them.
       "mg_suggest": "https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MassGISStatewideGeocodeService/GeocodeServer/suggest",
       "mg_find": "https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MassGISStatewideGeocodeService/GeocodeServer/findAddressCandidates",
       "mg_reverse": "https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MassGISStatewideGeocodeService/GeocodeServer/reverseGeocode"}


def heat_faq():
    if HEAT_LOAN_CONFIRMED:
        return ("Yes. A battery enrolled in ConnectedSolutions can qualify for the Mass Save HEAT Loan: 0%% financing up to %s, "
                "through participating lenders and subject to loan approval. The application goes in before any work starts, and we "
                "walk you through it. A loan keeps the battery yours." % HEAT_MAX)
    return "Ask us. We'll explain your options honestly, including what any loan means for ownership."


# Service areas framing (owner direction, Dec 17, 2026): the 15 towns are a SHOWCASE SAMPLE, never the
# complete or exclusive area. The live address check (town data) decides whether a home qualifies.
AREAS_HEADING = "Some of the communities we serve"      # owner, Dec 20, 2026: sentence case like every other heading
AREAS_CTA = "Don't see yours? Check your address"     # one linked line under the grid -> address check
FOOTER_AREAS_HEADING = AREAS_HEADING
