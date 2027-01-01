"""UtiliWatt v2 homepage prototype (staging). usage: python3 build.py [staging|production]

staging     -> out/staging/   fixtures bundled, noindex, 'STAGING · SYNTHETIC DATA' ribbon, API mode = fixture
production  -> out/production/ refuses to build unless UW_API_BASE (https, Codex) is set; no fixtures copied,
               API mode = live. (Nothing is deployed from here: GG publishes.)

Facts come from the baseline single sources (baseline/src-pkg22: facts, cities, equipment). Nothing factual is typed here."""
import os, sys, re, json, html, shutil, pathlib, hashlib, datetime, zoneinfo
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BASE_SRC = ROOT / "baseline" / "src-pkg22"
sys.path.insert(0, str(BASE_SRC))
os.environ.setdefault("UW_EQUIPMENT", str(pathlib.Path("/tmp/claude-0/s/313363064073/scratchpad/site/data/equipment-database.gg.json")))
import facts as F            # noqa: E402  (baseline single source)
from cities import CITIES    # noqa: E402
assert (ROOT / "baseline" / "data" / "towns-matrix-351.gg.json").exists(), "GG 351-town matrix missing: city data would build without sources"
assert all(c.get("src_date") for c in CITIES), "city overlay from GG's matrix did not apply"


def _base_towns():
    """Dec 19 (competitor review): our two bases get their own pages. Status, utility, source and date come only from
    GG's 351-town matrix: Dedham is verified (Eversource, ConnectedSolutions, whole town); East Bridgewater is not
    (its electricity is National Grid's, said by the owner on Dec 24), so its page carries no figure and sends visitors to the address check."""
    raw = {r["city"].lower(): r for r in json.loads((ROOT / "baseline" / "data" / "towns-matrix-351.gg.json").read_text())["towns"]}
    have = {c["slug"] for c in CITIES}
    rows = [
        dict(slug="dedham", name="Dedham", region="southwest of Boston",
             intro="Dedham is home to one of our two bases. Every address in town is served by Eversource and can take part in Mass Save's ConnectedSolutions program.",
             local="Planning a battery here starts with the same address check as anywhere else: it confirms your utility and program before any numbers.",
             reasons=["Every address in town is served by Eversource.", "ConnectedSolutions is open across the whole town.", "Your address check confirms the program before any figure."],
             nearby=["needham", "dover", "newton"]),
        dict(slug="east-bridgewater", name="East Bridgewater", region="on the South Shore", grid="National Grid",
             intro="East Bridgewater is home to one of our two bases. National Grid supplies the electricity here. We confirm the programs for your home before showing any amount.",
             local="The programs open to you depend on your home and your battery, so the address check comes first.",
             reasons=["National Grid supplies the electricity here.", "We confirm your program before any figure."],
             nearby=["bridgewater", "cohasset", "plainville"]),
    ]
    for d in rows:
        r = raw.get(d["name"].lower())
        assert r, "base town missing from GG's matrix: " + d["name"]
        if d["slug"] in have:
            continue
        ok = bool(r.get("verified")) and r.get("publish_status") == "publishable"
        if ok:
            assert r["program"] == "ConnectedSolutions" and r["performance_rate_usd_kw"] == 275 and not r["upfront_rebate_usd"], "base town changed in GG's matrix: " + d["name"]
        d.update(utility=r["utility"] if ok else d.get("grid") or "Confirmed by address", program="base", up=None, rate="$275" if ok else None,
                 deadline=False, deadline_quoted=False, facts=[], pending=not ok, hold=False,
                 src_url=r.get("official_source_url"), src_date=r.get("date_last_verified"), scope=r.get("eligibility_scope"))
        assert all(n in have for n in d["nearby"]), d["slug"]
        CITIES.append(d)


import json   # noqa: E402
_base_towns()
import equipment as EQ       # noqa: E402
sys.path.insert(0, str(HERE))
import content as C          # noqa: E402
import reviews as RV         # noqa: E402
import guides as G           # noqa: E402  (Guides content, Dec 19)
from icons import sprite, icon   # noqa: E402
import diagram as D          # noqa: E402
import credentials as CR     # noqa: E402  (prepared slots, empty until the company documents exist)

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
MODE = (ARGS[0] if ARGS else "staging")
assert MODE in ("staging", "production"), MODE
CITY_MODE = OPTS.get("cities", "v2")   # pkg21 = keep the live city pages untouched; v2 = new pattern (after owner approval)
assert CITY_MODE in ("pkg21", "v2"), CITY_MODE
API_BASE = os.environ.get("UW_API_BASE", "")
FLOW = OPTS.get("flow", "short")   # "short": five steps, no estimate screen (owner, Dec 19: go live on the minimum backend)
assert FLOW in ("full", "short"), "flow must be full or short"
OFFLINE = OPTS.get("api") == "none"
PEND = "Verification pending. Call or text us for the current terms." if OFFLINE else "Verification pending. Check your address for the current terms."   # owner, Dec 19: publish the front-end now; the form runs contact-only until Codex's API is live
if MODE == "production" and not OFFLINE:
    if not API_BASE.startswith("https://"):
        raise SystemExit("production build refused: UW_API_BASE (Codex, https) is not set. Fixtures never ship.")
OUT = pathlib.Path(OPTS["out"]).resolve() if "out" in OPTS else ROOT / "out" / MODE
IMG_SRC = pathlib.Path("/tmp/claude-0/s/313363064073/scratchpad/official/v3")
LIVE = ROOT / "baseline" / "pkg21-live"
# Privacy Policy v2 (public records + data providers): approved by Drayton; counsel review pending (Drayton takes it to the lawyer).
# v3 (Dec 20): adds Careers, form-step tracking, unsent-request deletion, anti-abuse counts, providers and a retention table;
# approved by Drayton; counsel review pending. --privacy=v2 or --privacy=live build the older texts.
PRIVACY = OPTS.get("privacy", "v3")
if PRIVACY == "v2-draft": PRIVACY = "v2"   # old flag name
assert PRIVACY in ("live", "v2", "v3"), PRIVACY
PRIVACY_DIR = {"v2": "privacy-v2-draft", "v3": "privacy-v3"}
e = html.escape
YEAR = datetime.date.today().year
# Speed (Dec 20 audit): one cached, fingerprinted stylesheet instead of ~200 KB inlined on every page.
# Linked in <head> (render-blocking, so no unstyled flash); the name changes whenever the CSS changes.
def _css_min(s):
    s = re.sub(r"(?s)/\*.*?\*/", "", s)
    return re.sub(r"\n\s*", "\n", s).strip() + "\n"
# Privacy + speed (Dec 20 audit): Manrope is self-hosted (latin + latin-ext), so no visitor request goes to Google Fonts.
CSS_TEXT = _css_min((pathlib.Path(__file__).resolve().parent / "vendor" / "fonts" / "manrope.css").read_text()
                    + (pathlib.Path(__file__).resolve().parent / "style.css").read_text())
OG_IMG = "og-social-1200x630.jpg"
CSS_FILE = "style.%s.css" % hashlib.sha256(CSS_TEXT.encode()).hexdigest()[:10]


def phone_link(cls="", label=None):
    return '<a class="%s" href="tel:%s">%s</a>' % (cls, F.PHONE_TEL, label or F.PHONE_TXT)


# ---------------------------------------------------------------- images (responsive, Dot's three formats)
IMAGES = {  # key -> (source stem, alt)
    "hero": ("UtiliWatt_Hero_v6_2", "A New England shingle home at dusk by the water, the family relaxing inside, with a UtiliWatt battery on the side wall"),
}
WIDTHS = {"mobile": (941, [480, 720, 941]), "tablet": (1448, [1024, 1448]), "desktop": (1672, [1280, 1672])}


HERO_SRC = IMG_SRC.parent / "heroV62"  # Hero V6.2 Panorama, FINAL APPROVED (Drayton, Dec 18); WebP from GG's verified package
HERO_FILES = {"mobile": ("UtiliWatt_Hero_Mobile_941x1364_v6_2_panorama", 941, 1364),
              "tablet": ("UtiliWatt_Hero_Tablet_1448x801_v6_2_panorama", 1448, 801),
              "desktop": ("UtiliWatt_Hero_Desktop_1962x801_v6_2_panorama", 1962, 801)}
HERO_SHA = {  # UtiliWatt_Hero_V6_2_Panorama_SHA256SUMS.txt (GG: 28/28 OK)
    "UtiliWatt_Hero_Desktop_1962x801_v6_2_panorama.webp": "5f2d8ff127aee7b06937c23c393d87198217c5878c1f9337a4668133e2ee6f01",
    "UtiliWatt_Hero_Mobile_941x1364_v6_2_panorama.webp": "55fa860b0b38bffd5882f7262247bea438cb034a042d70db1177abc773da47ba",
    "UtiliWatt_Hero_Tablet_1448x801_v6_2_panorama.webp": "ade78c54ed76b8dc7bac9722824d407aadca27c22b1735770a307f3666a0e0fe",
}
# Battery bounding box in each master, as fractions of width/height. Used by tools/hero_proof.py and city_check.py.
HERO_BATTERY = {"mobile": (0.819, 0.494, 0.894, 0.600), "tablet": (0.863, 0.412, 0.915, 0.602),
                "desktop": (0.900, 0.412, 0.937, 0.602)}


def copy_hero_masters(d):
    """Hero = Dot's exact files, byte for byte (no resize, no re-encode). Refuses any file whose SHA-256 differs."""
    import hashlib
    proof = {}
    for name, want in HERO_SHA.items():
        got = hashlib.sha256((HERO_SRC / name).read_bytes()).hexdigest()
        assert got == want, "hero master hash mismatch: " + name
        shutil.copyfile(HERO_SRC / name, d / name)
        proof[name] = got
    return proof


C03 = IMG_SRC.parent / "c03"
INSTALL_VIEW = {"wall": "Exterior", "garage": "Garage", "technical": "Technical"}
INSTALL_SIZES = {"Mobile": (941, 1672), "Tablet": (1448, 1086), "Desktop": (1672, 941)}


def copy_c03(d):
    import csv
    want = {r["path"].split("/")[-1]: r["sha256"] for r in csv.DictReader(open(C03 / "Manifest.csv")) if r["path"].startswith("WebP/")}
    assert len(want) == 9, want
    alt = {}
    for r in csv.DictReader(open(C03 / "Placement.csv", encoding="utf-8")):
        alt[r["file"].split("_")[1]] = r["alt"]
    for name, h in want.items():
        got = hashlib.sha256((C03 / name).read_bytes()).hexdigest()
        assert got == h, "C_03 hash mismatch: " + name
        if any("_%s_%s_" % (INSTALL_VIEW[k], dev) in name for k in C.INSTALL for dev in ("Tablet", "Desktop")):   # serve only what the page uses
            shutil.copyfile(C03 / name, d / name)
    return alt


def install_picture(k, alt):
    v = INSTALL_VIEW[k]
    f = lambda dev: "UtiliWatt_%s_%s_%dx%d.webp" % ((v, dev) + INSTALL_SIZES[dev])
    out = ['<picture class="in-img">']
    for dev, media in (("Tablet", "(max-width: 1099px)"),):   # cp9: the 4:3 view serves phone and tablet cards (no tall portrait frame)
        out.append('<source media="%s" type="image/webp" srcset="assets/img/%s" width="%d" height="%d">' % ((media, f(dev)) + INSTALL_SIZES[dev]))
    out.append('<img src="assets/img/%s" width="1672" height="941" alt="%s" loading="lazy" decoding="async">' % (f("Desktop"), e(alt)))
    out.append("</picture>")
    return "".join(out)


def build_images():
    from PIL import Image
    d = OUT / "assets" / "img"; d.mkdir(parents=True, exist_ok=True)
    made = {"_hero_proof": copy_hero_masters(d), "_c03_alt": copy_c03(d), "_brands": brand_photos(d), "_models": model_photos(d), "_logos": brand_logos(d)}
    for key, (stem, _) in IMAGES.items():
        if key == "hero":
            continue
        made[key] = {}
        for fmt, (full, ws) in WIDTHS.items():
            src = IMG_SRC / ("%s-%s.webp" % (stem, fmt))
            if not src.exists():
                continue
            im = Image.open(src).convert("RGB")
            made[key][fmt] = []
            for w in ws:
                h = round(im.height * w / im.width)
                name = "%s-%s-%d.webp" % (key, fmt, w)
                (im if w == im.width else im.resize((w, h), Image.LANCZOS)).save(d / name, "WEBP", quality=72 if key == "hero" else 66, method=6)
                made[key][fmt].append((name, w, h))
    return made


def hero_picture():
    """Hero V6.2 Panorama: Dot's three WebP crops, byte for byte."""
    alt = IMAGES["hero"][1]
    out = ['<picture class="hero-img">']
    for fmt, media in (("mobile", "(max-width: 599px)"), ("tablet", "(max-width: 1279px)")):
        stem, w, h = HERO_FILES[fmt]
        out.append('<source media="%s" type="image/webp" srcset="assets/img/%s.webp" width="%d" height="%d">' % (media, stem, w, h))
    stem, w, h = HERO_FILES["desktop"]
    out.append('<img src="assets/img/%s.webp" width="%d" height="%d" alt="%s" fetchpriority="high" decoding="async">' % (stem, w, h, e(alt)))
    out.append("</picture>")
    return "".join(out)


def picture(made, key, cls, eager=False, phone_ratio=True):
    alt = IMAGES[key][1]
    m = made[key]
    srcset = lambda fmt: ", ".join("assets/img/%s %dw" % (n, w) for n, w, _ in m[fmt])
    out = ['<picture class="%s">' % cls]
    if phone_ratio and "mobile" in m:
        out.append('<source media="(max-width: 599px)" srcset="%s" sizes="100vw">' % srcset("mobile"))
    if "tablet" in m:
        out.append('<source media="(max-width: 1099px)" srcset="%s" sizes="100vw">' % srcset("tablet"))
    n, w, h = m["desktop"][-1]
    out.append('<img src="assets/img/%s" srcset="%s" sizes="(max-width: 1279px) 100vw, 1280px" width="%d" height="%d" alt="%s"%s>'
               % (m["desktop"][0][0], srcset("desktop"), w, h, e(alt),
                  ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"'))
    out.append("</picture>")
    return "".join(out)


# ---------------------------------------------------------------- blocks
def pend(note="GG approval"):
    """Staging-only marker beside an operational promise awaiting GG's approval. Removed from production markup."""
    return ''  # GG gate cp1: no staging marks in markup; approvals are tracked in the checkpoint report


def b01(made, h1="Power goes out. Your life goes on.",
        lead="Automatic home battery backup for Massachusetts homeowners. Keep the essentials running, with or without solar."):
    ben = "".join('<li>%s<span><strong>%s</strong></span></li>' % (icon(i), e(t)) for i, t in C.BENEFITS)
    return f"""<section class="hero" id="top-hero" aria-labelledby="h1">
{hero_picture()}
<div class="wrap hero-in">
 <div class="hero-copy">
  <h1 id="h1">{e(h1).replace(". ", '.<br><span class="h1-g">', 1) + ("</span>" if ". " in h1 else "")}</h1>
  <p class="lead">{e(lead)}</p>
 </div>
 <div class="wz" id="check" tabindex="-1" aria-labelledby="wz-h">
  <h2 class="sr" id="wz-h">Check My Incentives</h2>
  <form id="uwf" class="wz-form" novalidate autocomplete="on">
   <div class="hpf" aria-hidden="true"><label for="uw-cw">Company website</label><input id="uw-cw" name="company_website" type="text" tabindex="-1" autocomplete="off"></div>
   <div class="wz-top" hidden>
    <ol class="prog" aria-label="Progress"></ol>
    <button type="button" class="wz-x" data-act="close" aria-label="Close the form" aria-controls="wz-leave" aria-expanded="false">{icon("close")}</button>
    <p class="wz-step" id="wz-step" aria-live="polite"></p>
   </div>
   <div class="wz-leave" id="wz-leave" role="alertdialog" aria-labelledby="wz-leave-t" hidden>
    <p id="wz-leave-t"><strong>Leave the form?</strong> Your answers are not sent.</p>
    <div class="wz-leave-b"><button type="button" class="btn ghost" data-act="stay">Keep going</button><button type="button" class="btn primary" data-act="leave">Leave</button></div>
   </div>
   <div class="wz-body" id="wz-body">{wizard_step1()}</div>
   <p class="wz-status" id="wz-status" role="status" aria-live="polite"></p>
   <div class="wz-nav" hidden>
    <button type="button" class="btn ghost" data-act="back">Back</button>
    <button type="submit" class="btn primary" data-act="next">Continue</button>
   </div>
  </form>
  <p class="hero-meta">{icon("phone")}<span>Prefer to talk? <a class="tel" href="tel:{F.PHONE_TEL}">Call</a> or <a class="tel" href="sms:{F.PHONE_TEL}">text</a> <a class="tel" href="tel:{F.PHONE_TEL}">{F.PHONE_TXT}</a></span></p>
 </div>
</div>
<div class="wrap"><ul class="benefits" aria-label="Why UtiliWatt">{ben}</ul></div>
</section>"""


def wizard_step1():
    # Server-rendered step 1 (works before JS hydrates). app.js owns every later step in the same <form>.
    return f"""<div class="st st1" data-step="1">
 <div class="st1-h"><label class="lbl" for="addr">Your home address</label>
 <button type="button" class="geo" id="geo">{icon("locate")}<span>Use my location</span></button></div>
 <div class="cb" id="cb">
  <input id="addr" name="address" type="text" inputmode="text" autocomplete="street-address" spellcheck="false"
   role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="sug" aria-describedby="addr-hint geo-msg"
   placeholder="Street address, town" required>
  <ul class="sug" id="sug" role="listbox" aria-label="Address suggestions" hidden></ul>
 </div>
 <p class="hint" id="addr-hint">See your results before giving us a phone number. Your address is used for the program check and a property review (<a href="privacy-policy.html">Privacy Policy</a>). We contact you only if you send the form.</p>
 <div class="row1">
  <button type="submit" class="btn primary cta-main" data-act="next">Check My Incentives</button>
 </div>
 <p class="geo-msg" id="geo-msg" aria-live="polite" hidden></p>
</div>"""


def b02():
    t = "".join(f'<li><button type="button" class="tg" data-load="{k}" aria-pressed="false">{icon(ic)}<span class="tg-l">{lab}</span><span class="tg-s" aria-hidden="true"><svg class="ic ck"><use href="#i-check"/></svg></span></button></li>'
                for k, ic, lab in C.LOADS)
    return f"""<section class="blk" id="protect" aria-labelledby="h-protect">
<div class="wrap">
 <div class="pr-h"><div class="sh"><h2 id="h-protect">Plan around what you rely on</h2>
 <p class="sub">Choose the equipment you rely on during an outage. You can change your choices later.</p></div>
 <div class="pr-a"><p class="tg-count" id="tg-count" aria-live="polite">Nothing selected yet.</p>
 <a class="btn primary to-wz" href="#check" data-cta>Plan my backup</a></div></div>
 <ul class="tgs" aria-label="What should stay on">{t}</ul>
 <p class="msg warn pr-med" data-med hidden>{icon("medical")}<span>{e(C.MEDICAL)}</span></p>
</div></section>"""


def b03():
    """How it works (Dot's final copy, Dec 18): two control groups, one inline energy-light.svg, the active caption as the
    sole explanation. No separate outage list. The solar qualifier shows only in the solar states, beneath the drawing."""
    return f"""<section class="blk alt" id="how-it-works" aria-labelledby="h-how">
<div class="wrap how">
 <div class="how-h"><h2 id="h-how">How home backup works</h2></div>
 {D.controls()}
 {D.caption_only()}
 <div class="dg-box">{D.svg()}{D.cards()}<div class="dg-ft"><p class="fine how-f" id="dg-q" hidden>{e(D.QUALIFIER)}</p><button type="button" class="dg-play" aria-pressed="true" hidden><span class="dg-pi" aria-hidden="true"></span><span class="dg-pl">Pause tour</span></button></div></div>
</div></section>"""

BRANDS = ["FranklinWH", "Enphase", "EG4", "Sol-Ark", "Tesla"]
BRAND_PHOTOS = HERE / "vendor" / "brand-cards"   # Dot's UtiliWatt_5_Brand_Cards package, vendored byte for byte (SHA256SUMS)
# Owner decision (Drayton via GG, Dec 18): publish the five manufacturer cards WITH these photos as built; no placeholders,
# no holding the cards back. If removal is ever required, it happens then. Dot's own production rules still apply: one card
# per brand, the image never links off-site, no affiliation claimed, images not to scale (systems fine print).
# Dot's S04 corrected set (Dec 18): Sol-Ark now isolates the 15K (no battery bank shown), so no bank caption is needed.
BRAND_FILES = {"FranklinWH": "brand-franklinwh.webp", "Enphase": "brand-enphase.webp", "EG4": "brand-eg4.webp", "Sol-Ark": "brand-solark.webp",
               "Tesla": "brand-tesla.webp"}
CARD_TEXT = {  # (what is shown, image description) from Dot's cards.patch / Manifest.csv
    "FranklinWH": ("aPower 2 with aGate", "White storage unit beside its matching gateway."),
    "Enphase": ("IQ Battery 10C (left) or 5P (right)", "Two alternative enclosures, one wide and one narrow."),
    "EG4": ("WallMount 314Ah All Weather shown", "Front view of the outdoor-rated model with its circular display."),
    "Sol-Ark": ("15K inverter shown", "White inverter with a central screen and side switches."),
    "Tesla": ("Powerwall 3", "White storage unit with a narrow side profile.")}


def _span(vals):
    """'5 kWh','10 kWh' -> '5–10 kWh'; identical tails merge; otherwise the distinct values joined."""
    u = list(dict.fromkeys(vals))
    if len(u) == 1:
        return u[0]
    m = [re.match(r"^([\d.]+)(\s.*)$", v) for v in u]
    if all(m) and len({x.group(2) for x in m}) == 1:
        n = sorted(float(x.group(1)) for x in m)
        f = lambda x: ("%g" % x)
        return "%s\u2013%s%s" % (f(n[0]), f(n[-1]), m[0].group(2))
    return " \u00b7 ".join(u)


def brand_photos(copy_to=None):
    """All five, always (owner decision, Dec 18). Each file must match Dot's SHA256SUMS; served byte for byte (no re-encode).
    A missing photo stops the build: the cards are never published without them."""
    from PIL import Image
    sums = {}
    if (BRAND_PHOTOS / "SHA256SUMS").exists():
        for ln in (BRAND_PHOTOS / "SHA256SUMS").read_text().splitlines():
            if ln.strip():
                h, n = ln.split(None, 1); sums[n.strip().lstrip("*").split("/")[-1]] = h
    have = {}
    for b, n in BRAND_FILES.items():
        p = BRAND_PHOTOS / "WebP" / n
        assert p.exists(), "brand photo missing (owner decision: the cards ship WITH the photos): " + n
        assert sums.get(n) == hashlib.sha256(p.read_bytes()).hexdigest(), "brand photo hash mismatch: " + n
        have[b] = (p, Image.open(p).size)
    assert len({v[1] for v in have.values()}) == 1, "brand photos must share one size"
    if copy_to:
        for b, (p, _) in have.items():
            shutil.copyfile(p, copy_to / ("brand-%s.webp" % b.lower().replace("-", "")))
    return have


LOGO_DIR = HERE / "vendor" / "brand-logos"   # GG's official brand-assets package (Dec 19), byte for byte, SHA256SUMS + SOURCES.md
LOGOS = {"FranklinWH": "logo-franklinwh.png", "Enphase": "logo-enphase.svg", "EG4": "logo-eg4.png", "Sol-Ark": "logo-solark.jpg", "Tesla": "logo-tesla.svg"}
def brand_logos(copy_to=None):
    """Official manufacturer logos (never redrawn or recolored). A missing or altered file stops the build."""
    from PIL import Image
    sums = dict((n.strip().lstrip("*"), h) for h, n in (ln.split(None, 1) for ln in (LOGO_DIR / "SHA256SUMS").read_text().splitlines() if ln.strip()))
    out = {}
    for b, n in LOGOS.items():
        p = LOGO_DIR / n
        assert sums.get(n) == hashlib.sha256(p.read_bytes()).hexdigest(), "brand logo hash mismatch: " + n
        if n.endswith(".svg"):
            t = p.read_text(); assert not re.search(r"<script|\bon[a-z]+=|<foreignObject|https?://(?!www\.w3\.org|www\.inkscape\.org|sodipodi|inkscape|creativecommons|purl\.org)", t, re.I), "unsafe svg: " + n
            m = re.search(r'viewBox="([\d.\s-]+)"', t); vb = [float(x) for x in m.group(1).split()]; out[b] = (n, vb[2], vb[3])
        else:
            w, h = Image.open(p).size; out[b] = (n, w, h)
        if copy_to: shutil.copyfile(p, copy_to / n)
    return out


MODEL_PHOTOS = BRAND_PHOTOS / "models"   # Dot's per-model photos (ALT set, Dec 18), byte for byte, checked against models/SHA256SUMS
def model_photos(copy_to=None):
    """Dec 19 (Drayton): small official photos beside each model, on all five brands (single-model brands reuse their card photo).
    Shown for a brand only when EVERY one of its models has its own verified photo (no stand-ins, no partial lists)."""
    have = {}
    if (MODEL_PHOTOS / "SHA256SUMS").exists():
        for ln in (MODEL_PHOTOS / "SHA256SUMS").read_text().splitlines():
            if not ln.strip(): continue
            h, n = ln.split(None, 1); n = n.strip().lstrip("*"); p = MODEL_PHOTOS / n
            assert hashlib.sha256(p.read_bytes()).hexdigest() == h, "model photo hash mismatch: " + n
            have[n] = p
            if copy_to: shutil.copyfile(p, copy_to / n)
    return have
def model_slug(brand, model):
    return "model-%s-%s.webp" % (brand.lower().replace("-", ""), re.sub(r"[^a-z0-9]+", "-", model.lower()).strip("-"))


def b04():
    """cp9: one card per brand with Dot's verified photo; the card itself expands in place to list its models."""
    rows = EQ.comparison()
    by = {b: [r for r in rows if r["brand"] == b] for b in BRANDS}
    order_ok = {"FranklinWH": ["aPower 2"], "Enphase": ["IQ Battery 10C", "IQ Battery 5P"],
                "EG4": ["WallMount 314Ah Indoor", "WallMount 314Ah All Weather", "WallMount All Weather 280Ah"],
                "Sol-Ark": ["15K-2P Limitless", "12K-2P-LL Limitless"], "Tesla": ["Powerwall 3"]}
    photos = brand_photos()
    lg = brand_logos()
    short = lambda v: re.split(r" at | on |, ", v)[0]   # the brand card keeps the headline figure; compare carries the full wording
    cards = []
    for i, b in enumerate(BRANDS):
        items = sorted(by[b], key=lambda r: order_ok[b].index(r["model"]))
        assert [r["model"] for r in items] == order_ok[b], (b, [r["model"] for r in items])
        cat = "Inverter only \u00b7 Separate battery bank required" if b == "Sol-Ark" else ("Battery only \u00b7 Hybrid inverter required" if b == "EG4" else "Battery system")
        named = b in ("Sol-Ark", "EG4")   # the tag already names the required component: the list adds only model details
        common = len({r["needs"] for r in items}) == 1
        models = []
        mph = model_photos()
        thumbs = len(items) >= 1 and all(model_slug(b, r["model"]) in mph for r in items)
        for r in items:
            name = "%s %s" % (r["brand"], r["model"])
            kw = r["kw"] if "(" in r["kw"] else short(r["kw"])
            needs = "" if (common or named) else f'<p class="eq-n">Also needs {e(r["needs"])}</p>'
            th = f'<img class="eq-th" src="assets/img/{model_slug(b, r["model"])}" alt="" width="1200" height="900" loading="lazy" decoding="async">' if thumbs else ""
            models.append(f"""<li class="eq{' has-th' if thumbs else ''}">{th}<div class="eq-r"><h4>{e(r["model"])}</h4>
 <label class="cmp"><input type="checkbox" data-cmp="{r["id"]}" data-name="{e(name)}"><span>Compare</span></label></div>
 <p class="eq-s"><span>{e(short(r["kwh"]))}</span><span>{e(kw)}</span></p>{needs}
 <script type="application/json" class="eq-j">{json.dumps({"id": r["id"], "name": name, "brand": r["brand"], "model": r["model"], "kwh": r["kwh"], "kw": r["kw"], "warranty": r["warranty"], "needs": r["needs"], "solar": r["solar"], "cat": cat})}</script>
</li>""")
        if common and not named:
            models.append(f'<li class="eq-c">Also needs {e(items[0]["needs"])}</li>')
        n = len(items)
        slug = b.lower().replace("-", "")
        w, h = photos[b][1] if photos else (0, 0)
        shown, desc = CARD_TEXT[b]
        photo = f'<div class="br-f"><img class="br-p" src="assets/img/brand-{slug}.webp" alt="{e(desc)}" width="{w}" height="{h}" loading="lazy" decoding="async"></div>'
        key = ("Power", short(_span([r["kw"] for r in items]))) if b == "Sol-Ark" else ("Stored energy", short(_span([r["kwh"] for r in items])))
        ti = "b-inverter" if b == "Sol-Ark" else ("b-battery" if b == "EG4" else "b-system")   # category tag icon
        cards.append(f"""<li class="br" id="br-{i}">{photo}
 <div class="br-h"><h3 class="br-lg" data-brand="{slug}"><span class="sr">{e(b)}</span><img src="assets/img/{lg[b][0]}" alt="" width="{round(lg[b][1])}" height="{round(lg[b][2])}" decoding="async"></h3><p class="br-shown">{e(shown)}</p><span class="tag">{icon(ti, "ic br-ti")}<span>{cat}</span></span></div>
 <dl class="br-k">
  <div><dt>{icon("b-power" if key[0] == "Power" else "b-energy", "ic br-ki")}{key[0]}</dt><dd>{e(key[1])}</dd></div>
  <div><dt>{icon("b-warranty", "ic br-ki")}Warranty</dt><dd>{e(short(_span([r["warranty"] for r in items])))}</dd></div>
 </dl>
 <button type="button" class="br-x" aria-expanded="false" aria-controls="brm-{i}"><span>{"See the model" if n == 1 else "See all %d models" % n}</span>{icon("chev-d")}</button>
 <div class="br-m" id="brm-{i}" role="region" aria-label="{e(b)} {"model" if n == 1 else "models"}" hidden><ul class="eqs">{"".join(models)}</ul></div>
</li>""")
    return f"""<section class="blk" id="systems" aria-labelledby="h-sys">
<div class="wrap">
 <div class="sh"><h2 id="h-sys">Explore battery systems</h2>
 <p class="sub">kW measures power at a given moment. kWh measures stored energy.</p></div>
 {rail("brands", "Five manufacturers", "".join(cards), "br-g")}
 <div class="cmpbox" id="cmpbox" role="region" aria-labelledby="h-cmp" hidden>
  <div class="cmp-hd"><span class="cmp-hi">{icon("b-system")}</span><div><h3 id="h-cmp">Side by side</h3><p class="cmp-note" id="cmp-note" aria-live="polite"></p></div>
  <button type="button" class="cmp-clr" id="cmp-clear">{icon("restart")}<span>Clear all</span></button></div>
  <div class="cmpt" id="cmpt"></div>
  <p class="cmp-ft">{icon("info")}<span>Manufacturer figures. A crown marks the highest figure in that row among the systems you picked, not the best fit for your home. Your local team confirms the right system on site.</span></p>
 </div>
 <p class="fine">Manufacturer specifications, checked {e(EQ.CHECKED)}; some battery figures are usable energy at the stated depth of discharge. Equipment images are not to scale.</p>
</div></section>"""


def rail(key, label, items, cls, shuffle=False, tag="ul", fit=False):
    """Phone/tablet: a user-controlled carousel (native swipe with snap, edges that softly dissolve, a slim
    position bar; arrows only for a mouse). Nothing moves by itself. Desktop (>=900px): the same list is a grid."""
    return (f'<div class="rail-w" data-rail="{key}"><{tag} class="rail {cls}" id="rail-{key}" aria-label="{e(label)}"'
            f'{" data-shuffle" if shuffle else ""}{" data-fit" if fit else ""}>{items}</{tag}>'
            f'<div class="rail-n"><span class="rail-p" aria-hidden="true"><i></i></span><span class="rail-c" aria-live="polite"></span>'
            f'<button type="button" class="rail-b" data-dir="-1" aria-label="Previous" aria-controls="rail-{key}">{icon("chev")}</button>'
            f'<button type="button" class="rail-b" data-dir="1" aria-label="Next" aria-controls="rail-{key}">{icon("chev")}</button></div></div>')


SEASONS_DIR = HERE / "vendor" / "seasons"   # Dot's UtiliWatt_C04_Seasonal_Illustrations_Final (SHA256SUMS verified at build)


def seasons_files():
    sums = dict((n.strip(), h) for h, n in (ln.split(None, 1) for ln in (SEASONS_DIR / "SHA256SUMS").read_text().splitlines() if ln.strip()))
    for n, h in sums.items():
        assert hashlib.sha256((SEASONS_DIR / n).read_bytes()).hexdigest() == h, "seasons package hash mismatch: " + n
    return sorted(n for n in sums if n.startswith("assets/img/seasons/"))


def b05(made):
    """S05: Dot's seasons.html verbatim (heading, tabs, copy, image descriptions, Illustration label); keys in date order."""
    htm = (SEASONS_DIR / "seasons.html").read_text().strip()
    assert re.findall(r'data-sea="(\w+)"', htm) == C.SEASON_KEYS
    assert len(seasons_files()) == 12
    # Dec 19 (Drayton): an icon on each season tab, in Dot's 48-grid grammar; her file stays verbatim, the icon is added here
    htm, n = re.subn(r'(role="tab" id="st-(winter|spring|summer|fall)"[^>]*>)(Winter|Spring|Summer|Fall)<',
                     lambda m: '%s%s<span>%s</span><' % (m.group(1), icon("sea-" + m.group(2), "ic sea-i"), m.group(3)), htm)
    assert n == 4, n
    # Dec 19 (Drayton: "dá para melhorar muito"): each season gets its months, the weather it usually brings to
    # Massachusetts and the loads worth planning for, with Dot's 48-grid icons. Dot's sentence stays verbatim.
    # phones stack the scene above the copy, so they use the 4:3 scene instead of the tall portrait crop
    htm, n = re.subn(r'\s*<source media="\(min-width:380px\) and \(max-width:599px\)"[^>]*>', '', htm)
    assert n == 4, n
    def copy(m):
        k, attrs, body = m.group(1), m.group(2), m.group(3)
        mo, risk, loads = SEA_X[k]
        li = "".join('<li>%s<span>%s</span></li>' % (icon(ic, "ic"), e(t)) for ic, t in loads)
        body = body.replace('<span class="now-t">This season</span>',
            '<p class="sea-k"><span class="now-t">This season</span><span class="sea-m">%s<i aria-hidden="true">\u00b7</i>%s</span></p>'
            '<h3 class="sea-h">%s</h3>' % (k.capitalize(), mo.replace(" \u2013 ", "\u2013"), e(risk)), 1)
        body = body.replace('<small>Illustration</small>',
            '<div class="sea-l"><h4>%s<span>Loads to plan for</span></h4><ul>%s</ul></div>'
            '<div class="sea-ft"><a class="sea-go" href="#check" data-cta>Choose what stays on%s</a><small>Illustration</small></div>'
            % (icon("clipboard", "ic"), li, icon("chev")), 1)
        return '<div id="sea-%s"%s<div class="season-copy">%s</div>' % (k, attrs, body)
    htm, n = re.subn(r'<div id="sea-(winter|spring|summer|fall)"(.*?)<div class="season-copy">(.*?)</div>',
                     copy, htm, flags=re.S)
    assert n == 4, n
    return htm


SEA_X = {   # months (meteorological seasons), the weather it usually brings, loads to plan for (icon, label)
    "winter": ("Dec \u2013 Feb", "Nor\u2019easters, ice and heavy snow", [("heat", "Furnace blower and heating controls"), ("well", "Well pump, if you have one"), ("fridge", "Refrigerator and freezer")]),
    "spring": ("Mar \u2013 May", "Heavy rain and spring storms", [("sump", "Sump pump"), ("fridge", "Refrigerator"), ("wifi", "Internet and phone charging")]),
    "summer": ("Jun \u2013 Aug", "Thunderstorms and heat waves", [("fridge", "Refrigerator and freezer"), ("medical", "Medical equipment"), ("wifi", "Internet and phone charging")]),
    "fall": ("Sep \u2013 Nov", "High winds and falling branches", [("bulb", "Lights"), ("fridge", "Refrigerator"), ("sump", "Sump pump")]),
}


INSTALL_ICON = ["wrench", "car", "door", "drop"]   # same order as content.INSTALL_POINTS


def b06(made):
    """cp9: the two placements as image cards (phone: a carousel) beside one checklist; no tabs, nothing hidden."""
    alt = made["_c03_alt"]
    assert len(C.INSTALL_POINTS) == len(INSTALL_ICON)
    def card(k):
        t, d = C.INSTALL[k]
        return f'<li class="ip" id="ip-{k}"><div class="in-media">{install_picture(k, alt[INSTALL_VIEW[k]])}<span class="ill">Illustrative scene</span></div><div class="ip-t"><h3>{icon({"garage": "garage"}.get(k, "home"), "ic ip-i")}<span>{t}</span></h3><p>{d}</p></div></li>'
    pts = "".join("<li>%s<span>%s</span></li>" % (icon(ic, "ic ib"), e(p)) for ic, p in zip(INSTALL_ICON, C.INSTALL_POINTS))
    return f"""<section class="blk" id="installation" aria-labelledby="h-inst">
<div class="wrap inst">
 <div class="sh"><h2 id="h-inst">Where the battery goes</h2></div>
 <div class="inst-g">
  {rail("install", "Installation locations", "".join(card(k) for k in C.INSTALL), "ips")}
  <div class="inst-t"><h3>{icon("clipboard", "ic ip-i")}<span>What we check on site</span></h3><ul class="ichk">{pts}</ul><p class="inst-n">{e(C.INSTALL_NOTE)}</p></div>
 </div>
</div></section>"""


def b07():
    """Ownership (Drayton rework, Dec 18): three equal level cards, none emphasized over the others. Each card: a tier
    glyph, the level, a one-line promise and the loads it typically covers (Dot's C_01 icons). Below, one ownership band
    of four points was removed (Dec 18): every point is stated once elsewhere. Phone: the cards move sideways (fit rail)."""
    cards = []
    PRIO = ("essentials", "most", "whole")   # Drayton, Dec 19: a card opens the address check with "What matters most?" preset
    assert len(C.LEVELS) == len(PRIO)
    for i, (t, copy) in enumerate(C.LEVELS, 1):   # Dot: the tier marks are decorative (not battery count or runtime)
        cards.append(f'<li class="lv" id="lv-{i}"><div class="lv-h"><span class="lv-i" aria-hidden="true">{icon("tier-%d" % i)}</span></div>'
                     f'<h3>{e(t)}</h3><p class="lv-p">{e(copy)}</p>'
                     f'<a class="lv-go" href="#check" data-cta data-prio="{PRIO[i - 1]}">Choose {e(t)}{icon("chev")}</a></li>')
    return f"""<section class="blk alt" id="ownership" aria-labelledby="h-own">
<div class="wrap">
 <h2 id="h-own">How much of your home needs backup?</h2>
 {rail("levels", "Backup options", "".join(cards), "lvs")}
</div></section>"""


def b08():
    s = "".join(f'<li><span class="n" aria-hidden="true">{i}</span><p class="who">{e(w)}</p><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, w, d) in enumerate(C.STEPS, 1))   # owner above its title
    return f"""<section class="blk" id="steps" aria-labelledby="h-steps">
<div class="wrap">
 <div class="sh"><h2 id="h-steps">From your address to a working battery</h2></div>
 {rail("steps", "Six steps", s, "steps", tag="ol")}
 <p class="fine">{e(C.STEPS_NOTE)}</p>
</div></section>"""


def programs():
    """Approved program records rendered at build; server copy (GET /v1/content/programs) controls expiry at runtime."""
    return [
        {"id": "csplus", "name": "ConnectedSolutions+", "amount": "%s/kW per summer in most areas, plus an installation rebate in some" % F.CSPLUS_RATE,
         "geo": "Selected National Grid areas", "basis": "The rebate follows program terms. Summer payments follow the average power your battery delivers during events.",
         "verified": F.VERIFIED, "source": "https://www.nationalgrid.com/us/ma/connectedsolutionsplus", "src_label": "National Grid",
         "expires": None},   # owner, Dec 18: the year-end deadline is not published; expiry is server-controlled
        {"id": "cs", "name": "ConnectedSolutions", "amount": "%s/kW per summer, rate locked for the first %d summers for eligible new residential installations" % (F.BASE_RATE, F.BASE_LOCK_SUMMERS),
         "geo": "Electric customers of %s" % F.CS_SPONSORS, "basis": "Average power your battery delivers during summer events.",
         "verified": F.VERIFIED, "source": "https://www.masssave.com/Rebates-and-Incentives/Batteries", "src_label": "Mass Save",
         # Dec 19 (competitor review): the card names three sponsors, so it cites all three (GG 351-town matrix sources)
         "more_src": [("https://www.nationalgrid.com/us/ma/electric/home/ways-to-save/energy-saving-programs/connectedsolutions/battery-program", "National Grid"),
                     ("https://www.eversource.com/residential/save-money-energy/energy-efficiency-programs/demand-response/battery-storage-demand-response/ema", "Eversource"),
                      ("https://www.capelightcompact.org/wp-content/uploads/2025/02/ma_resi_battery_program_materials-2-28-26.pdf", "Cape Light Compact")],
         "expires": None},
    ]


INC_SUB = "These offers cannot be combined. Your utility and the program administrator confirm eligibility."


INC_ALL = "Homeowners across Massachusetts may qualify through their electric utility. Check your address to see what applies to your home."   # owner, Dec 19: include every town


INC_CHECKS = ROOT / "data" / "incentive-checks.json"


TOWN_CHECKS = ROOT / "data" / "town-checks.json"   # owner, Dec 19: every town has its own day of the week


def town_checked(c):
    """The date this town's incentive terms were last checked (tools/incentive_check.py, one group of towns a day)."""
    return json.loads(TOWN_CHECKS.read_text())[c["name"]]["checked"]


def inc_checked(c=None):
    """Owner, Dec 19: every incentives box says when its sources were last checked. Home: the older of the automated
    check and the person's check of National Grid (whose site blocks automated reading). City page: that town's date."""
    d = json.loads(INC_CHECKS.read_text())
    day = town_checked(c) if c else min(d["auto_checked"], d["manual_checked"])
    return '<p class="fine inc-chk">Incentives last checked %s. Programs can change; your address check confirms the current terms.</p>' % _date(day)

INC_HOME_SUB = "Your address and electric utility determine which incentives may apply."   # Dot, Dec 19


def srcs(p):
    links = [(p["source"], p["src_label"])] + p.get("more_src", [])
    return ", ".join(f'<a href="{e(u)}" rel="noopener" target="_blank">{e(l)}<span class="sr"> (opens in a new tab)</span></a>' for u, l in links)


def until(c):
    """The last day a home can start this town's rebate program (None: no last day). app.js takes the amount out after it."""
    from towns import build as _towns
    return ((_towns()["towns"].get(c["name"].lower()) or {}).get("deadline")) if c["program"] == "csplus" and c.get("up") else None


ONE_TIME_TO = "2026-12-31"  # last day a new home can start the one-time rebate, where the town page has that footnote
SUMMER_TO = "2030-03-31"   # last day of the select-area program on every town page (read by hand Dec 24, 2026): the summer pay goes on after the one-time rebate


def ended(day):
    return bool(day) and day < datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).date().isoformat()


def dated(now, day, after=""):
    """Text that is right up to a day, and what stands in for it afterwards (app.js, data-until and data-after)."""
    if ended(day):                                              # the page is built after that day: only what is true now is written
        return after
    return '<span data-until="%s">%s</span>%s' % (day, now, '<span data-after="%s" hidden>%s</span>' % (day, after) if after else "") if day else now


def inc_tiers():
    """Owner, Dec 19: the best-case figures large, without town names (towns live in the carousel and the city pages).
    Amounts come only from the verified city records; the first must be the headline figure."""
    amts = sorted({c["up"] for c in CITIES if c["program"] == "csplus" and c.get("up") and not (c.get("pending") or c.get("hold"))},
                  key=lambda a: -int(re.sub(r"\D", "", a)))
    assert amts and amts[0] == F.CSPLUS_MAX_UP, "the headline figure must be the highest verified town amount"
    labels = ["Highest installation rebate", "In other select areas"]
    # the highest amount is dated: after its last day the best amount without one takes its place, and the second figure goes
    top = [c for c in CITIES if c["program"] == "csplus" and c.get("up") == amts[0]]
    day = min((until(c) or "" for c in top), default="") or None
    rest = [c["up"] for c in CITIES if c["program"] == "csplus" and c.get("up") and not until(c) and not (c.get("pending") or c.get("hold"))]
    best = max(rest, key=lambda a: int(re.sub(r"\D", "", a)), default="")
    tiers = "".join(f'<div class="inc-t inc-t{i + 1}"{(chr(32) + "data-until=" + chr(34) + day + chr(34)) if day and i else ""}><span class="inc-up">Up to</span>'
                    f'<span class="inc-n">{dated(e(a), None if i else day, e(best))}</span><span class="inc-l">{labels[min(i, 1)]}</span></div>'
                    for i, a in enumerate(amts[:2]) if not (i and ended(day)))
    return f'<div class="inc-fig inc-tiers">{tiers}</div>'


def inc_where():
    """Dot, Dec 19: the qualification under the figure, generated from the verified city records (no town left out)."""
    by = {}
    for c in CITIES:
        if c["program"] == "csplus" and c.get("up") and not (c.get("pending") or c.get("hold")):
            by.setdefault(c["up"], []).append(c["name"])
    def names(n):
        n = sorted(n)
        return n[0] if len(n) == 1 else ", ".join(n[:-1]) + " and " + n[-1]
    amts = sorted(by, key=lambda a: -int(re.sub(r"\D", "", a)))
    assert amts and amts[0] == F.CSPLUS_MAX_UP, "the headline figure must be the highest verified town amount"
    parts = ["%s in select areas of %s" % (a, names(by[a])) for a in amts]
    return "Up to " + parts[0] + "".join(", and up to " + p for p in parts[1:]) + "."


def b09():
    """Home: one honest best-case figure, both programs side by side (neither favored), and the address check.
    Owner, Dec 19: generalize with true figures, show the best case, stress that each town differs."""
    def amt(p):   # the $ cap is shown once, in the feature panel; the card names what the program pays
        return dated("Installation rebate in many areas, plus %s/kW per summer in most areas" % F.CSPLUS_RATE, ONE_TIME_TO,
                     "%s/kW per summer in most areas, plus an installation rebate in some" % F.CSPLUS_RATE) if p["id"] == "csplus" else e(p["amount"])
    cards = "".join(f"""<li class="pg unv" data-prog="{p["id"]}"{(' data-expires="%s"' % p["expires"]) if p["expires"] else ""}>
 <h3>{e(p["name"])}</h3><p class="amt">{amt(p)}</p>
 <dl><div><dt>Where</dt><dd>{e(p["geo"])}</dd></div><div><dt>Based on</dt><dd>{e(p["basis"])}</dd></div>
 <div><dt>Source</dt><dd>{srcs(p)}, verified {e(p["verified"])}</dd></div></dl>
 <p class="pg-pend" hidden>{PEND}</p>
</li>""" for p in programs())
    pts = "".join("<li>%s<span>%s</span></li>" % (icon("check"), e(t)) for t in (
        "Amounts vary by town, utility and program.",
        "The two programs cannot be combined.",
        "Your utility and the program administrator confirm eligibility."))
    return f"""<section class="blk" id="incentives" aria-labelledby="h-inc">
<div class="wrap">
 <h2 id="h-inc">Massachusetts battery incentives</h2>
 <p class="sub">{INC_HOME_SUB}</p>
 <div class="inc-g">
  <div class="inc-hl unv" data-prog-hl="csplus">
   <p class="inc-k">Highest rebate available</p>
   {inc_tiers()}
   <p class="inc-cap">{icon("bolt")}<span>ConnectedSolutions+ installation rebate in select National Grid areas</span></p>
   <p class="inc-q inc-all">{icon("pin")}<span><strong>{e(INC_ALL.split(" may ")[0])}</strong> may {e(INC_ALL.split(" may ", 1)[1])}</span></p>
   <ul class="inc-pts">{pts}</ul>
   <a class="btn primary to-wz" href="#check" data-cta>Check My Incentives</a>
  </div>
  {rail("programs", "Programs", cards, "pgs")}
 </div>
 {inc_checked()}
</div></section>"""


def b09o():
    """Own it or lease it (Genie suggestion, Drayton go, GG reconciled verdicts Dec 20). A neutral comparison.
    Own: the Mass Save HEAT Loan, facts from facts.py with its source and date, plus what the owner
    confirmed on Dec 22: projects can use it through a participating contractor. The lender makes the loan, never UtiliWatt. Lease: shown as NOT YET AVAILABLE
    through UtiliWatt; no provider, no price, nothing about who receives incentive payments under a lease."""
    assert F.HEAT_LOAN_CONFIRMED, "HEAT participation not confirmed: this section says projects can use it"
    own = (("You own the battery from installation day.", "check"),
           ("Pay up front or with a loan. A loan keeps the battery yours.", "check"),
           ("You enroll in the programs your address qualifies for.", "check"))
    lease = (("A third-party company owns the system. You pay it to use the battery.", "info"),
             ("The lease contract sets the terms. Read it in full before you sign.", "info"))
    li = lambda rows: "".join('<li>%s<span>%s</span></li>' % (icon(ic), e(t)) for t, ic in rows)
    heat = (f'<details class="ol-heat"><summary><span class="ol-hk">{icon("doc")}<span>Mass Save HEAT Loan</span></span>'
            f'<span class="ol-ha">0% financing up to {e(F.HEAT_MAX)}</span><span class="ol-yes">Available for UtiliWatt projects</span><span class="ol-more">How it works</span></summary>'
            f'<ul class="ol-hl">'
            f'<li>Residential batteries enrolled in ConnectedSolutions are eligible.</li>'
            f'<li>The {e(F.HEAT_MAX)} maximum is per customer, over their lifetime.</li>'
            f'<li>Through participating lenders, subject to loan approval.</li>'
            f'<li>We prepare the signed proposal from a participating contractor that your application needs.</li>'
            f'<li>Before any work: program authorization and a lender commitment.</li>'
            f'<li>From {e(F.HEAT_TERMS_FROM)}: terms up to {e(F.HEAT_TERM_QUALIFIED)} for income-verified customers or qualified areas, up to {e(F.HEAT_TERM_OTHER)} for everyone else.</li>'
            f'</ul>'
            f'<p class="ol-src">The loan comes from a participating lender, not from UtiliWatt. Source: '
            f'<a href="{F.HEAT_SOURCE}" rel="noopener">Mass Save</a>, verified {e(F.HEAT_VERIFIED)}.</p></details>')
    return f"""<section class="blk alt" id="own-or-lease" aria-labelledby="h-ol">
<div class="wrap">
 <div class="sh"><h2 id="h-ol">Own it or lease it</h2>
 <p class="sub">Two ways homeowners pay for a battery. Here is how they differ.</p></div>
 <input class="ol-r" type="radio" name="ol-t" id="ol-t1" checked><input class="ol-r" type="radio" name="ol-t" id="ol-t2">
 <div class="ol-tabs" aria-hidden="true"><label for="ol-t1">Own it</label><label for="ol-t2">Lease it</label></div>
 <div class="ol-g">
  <article class="ol-c ol-own" aria-labelledby="h-ol-own">
   <p class="ol-k">{icon("t-own")}<span>Own it</span></p>
   <h3 id="h-ol-own">The battery is yours</h3>
   <ul class="ol-l">{li(own)}</ul>
   {heat}
  </article>
  <article class="ol-c ol-alt" aria-labelledby="h-ol-alt">
   <p class="ol-k">{icon("doc")}<span>Lease it</span></p>
   <p class="ol-na">Not yet available through UtiliWatt</p>
   <h3 id="h-ol-alt">Someone else owns the system</h3>
   <ul class="ol-l">{li(lease)}</ul>
  </article>
 </div>
 <p class="chip-cta"><a href="#check" data-cta>Check what your address qualifies for</a></p>
</div></section>"""


def b10r():
    """Google reviews shell: hidden, empty markup. app.js fills it only from real Google data (GET /content/reviews)."""
    return """<section class="blk" id="reviews" aria-labelledby="h-rv" hidden>
<div class="wrap">
 <div class="rv-h"><div class="sh"><h2 id="h-rv">What homeowners say</h2><p class="rv-sum"></p></div><p class="rv-g">Reviews from Google</p></div>
 <ul class="rv-l" aria-label="Google reviews"></ul>
 <div class="rv-acts"></div>
</div></section>"""


def badge_sr(c, badge):
    day = until(c)
    if ended(day):
        return '<span class="tw-b sr">Summer pay: </span>'
    return '<span class="tw-b sr"%s>%s: </span>%s' % (' data-until="%s"' % day if day else "", e(badge), '<span class="tw-b sr" data-after="%s" hidden>Summer pay: </span>' % day if day else "")


def town_card(c, top=False):
    """One town in the live towns carousel (owner, Dec 19). Only verified figures; held or unverified towns get no
    figure, only a positive invitation to check the address. The card opens the town's own page."""
    util = c["utility"].split(" (")[0]
    if c.get("pending") or c.get("hold"):
        badge, fig, prog = "We check for you", "Check your address", util if util != "Confirmed by address" else "Utility confirmed by address"
    elif c["program"] == "csplus" and c.get("up"):
        badge, fig, prog = "Top rebate", "Up to %s" % c["up"], "ConnectedSolutions+ &middot; select %s areas" % e(util)
    else:
        badge, fig, prog = "Incentives", "%s/kW per summer" % F.BASE_RATE, "ConnectedSolutions &middot; %s" % e(util)
    return (f'<a class="tw{" tw-top" if top else ""}" href="cities/{c["slug"]}.html" data-town="{e(c["name"].lower())}">'
            f'{badge_sr(c, badge)}<span class="tw-n">{e(c["name"])}</span>'
            f'<span class="tw-f">{dated(e(fig), until(c), "%s/kW per summer" % e(c["rate"]) if c.get("rate") else "Check your address")}</span></a>')


def towns_live():
    """Home: three rows of towns drifting slowly in alternating directions, best rebates on the top row, a search that
    lights up the matching towns as you type. New city pages join the rows automatically (owner, Dec 19)."""
    def rank(c):
        return -int(re.sub(r"\D", "", c["up"])) if c["program"] == "csplus" and c.get("up") and not (c.get("pending") or c.get("hold")) else 0
    pool = sorted(CITIES, key=lambda c: (rank(c), c["name"]))
    top = [c for c in pool if rank(c)]
    rest = [c for c in pool if not rank(c)]
    rows = [(top, True), (rest[0::2], False), (rest[1::2], False)]
    def row(cs, is_top, k):
        cards = [town_card(c, is_top) for c in cs]
        reps = max(1, -(-12 // max(1, len(cards))))          # fill a wide screen before the loop point
        hide = lambda h: re.sub(r'<a class="tw', '<a tabindex="-1" class="tw', h)
        # a11y (Dec 20 audit): each town is reachable once; the visual repeats are hidden from screen readers and Tab
        one = "".join(cards) + ('<span class="tw-rep" aria-hidden="true">%s</span>' % hide("".join(cards * (reps - 1))) if reps > 1 else "")
        dup = hide(one)
        return (f'<div class="tw-row{" tw-r-top" if is_top else ""}" data-dir="{"l" if k % 2 == 0 else "r"}" style="--dur:{[150, 190, 175][k]}s">'
                f'<div class="tw-track"><div class="tw-set">{one}</div><div class="tw-set" aria-hidden="true">{dup}</div></div></div>')
    pages = {c["name"]: c["slug"] for c in CITIES}
    allt = json.loads((ROOT / "baseline" / "data" / "towns-matrix-351.gg.json").read_text())["towns"]
    idx = json.dumps([[t["city"], pages.get(t["city"], "")] for t in sorted(allt, key=lambda r: r["city"])], separators=(",", ":"))
    return f"""<section class="blk tw-sec" id="communities" aria-labelledby="h-com">
<div class="wrap">
 <div class="tw-h">
  <div><p class="tw-k">By town</p><h2 id="h-com">{e(F.AREAS_HEADING)}</h2>
  <p class="sub">Tap a town to see its incentives.</p></div>
  <div class="tw-s" role="search">
   <label for="tw-q" class="sr">Find your town</label>
   <span class="tw-s-ic" aria-hidden="true">{icon("pin")}</span>
   <input id="tw-q" type="search" placeholder="Find your town" autocomplete="off" spellcheck="false" enterkeyhint="search">
   <ul class="tw-res" id="tw-res" hidden></ul>
   <p class="sr" id="tw-live" aria-live="polite"></p>
  </div>
 </div>
</div>
<div class="wrap">
 <div class="tw-rows">{"".join(row(cs, t, k) for k, (cs, t) in enumerate(rows))}</div>
 <p class="chip-cta tw-cta"><a href="#check" data-cta>Don&rsquo;t see your town? Check your address</a></p>
</div>
<script type="application/json" id="tw-idx">{idx}</script>
</section>
""" + faq_block()


def b11(city=None):
    if city is None:
        return towns_live()
    pool = [c for c in CITIES if city is None or c["slug"] in city["nearby"]]
    pre = "" if city is None else "../cities/"
    chips = "".join(f'<li><a class="cc" href="{pre if city else "cities/"}{c["slug"]}.html"><span class="cc-n">{e(c["name"])}</span>'
                    f'<span class="cc-u">{e(c["utility"].split(" (")[0])}</span></a></li>' for c in pool)
    allc = '<p class="chip-cta"><a href="../#communities">All communities</a></p>' if city else ""
    seeall = '<button type="button" class="more cc-all" aria-expanded="false" aria-controls="rail-cities">%s<span>See all cities</span></button>' % icon("plus") if len(pool) > 3 else ""
    return f"""<section class="blk alt" id="communities" aria-labelledby="h-com">
<div class="wrap">
 <h2 id="h-com">{e(F.AREAS_HEADING) if city is None else "Nearby communities"}</h2>
 {rail("cities", "Communities we serve", chips, "cc-g" + (" cc-3" if len(pool) > 6 else ""), shuffle=True)}{seeall}{allc}
 <p class="chip-cta"><a href="#check" data-cta>Don&rsquo;t see yours? Check your address</a></p>
</div></section>
""" + faq_block()


# FAQ topics (Drayton, Dec 19: the list was too long and not premium). Grouped by topic, one topic shown at a time;
# every one of Dot's fifteen answers stays, word for word, in exactly one topic.
FAQ_TOPICS = [("cost", "Cost", "t-cost", [1, 7, 12, 13]),
              ("backup", "Backup", "t-backup", [2, 3, 4, 5, 6]),
              ("install", "Installation", "t-install", [8, 9, 14]),
              ("own", "Ownership", "t-own", [10, 11, 15])]   # short one-word labels with an icon (Drayton, Dec 19)


def faq_block():
    """Dot's fifteen answers (Dec 18) under four topic tabs. A related section is linked by name, never copied.
    Desktop: the topic's questions in two fixed columns (an opened answer only pushes its own column); phone and
    tablet: one list. Tabs scroll sideways on the phone."""
    assert sorted(n for _, _, _, ns in FAQ_TOPICS for n in ns) == list(range(1, len(C.FAQ) + 1))
    def item(n):
        i = n - 1; q, a, dest = C.FAQ[i]
        if dest == "privacy-policy.html":   # "Privacy Policy" linked once, inside the answer
            body = e(a).replace("Privacy Policy", '<a href="privacy-policy.html">Privacy Policy</a>', 1)
        elif dest:
            body = f'{e(a)}<span class="qa-rel">Related: <a class="qa-to" href="{dest}">{e(C.FAQ_LINKS[dest])}</a></span>'
        else:
            body = e(a)
        return (f'<div class="qa" id="q-{n}"><h3><button type="button" aria-expanded="false" aria-controls="qa-{i}" id="qb-{i}"><span class="qa-q">{e(q)}</span>{icon("plus")}</button></h3>'
                f'<div class="qa-a" id="qa-{i}" role="region" aria-labelledby="qb-{i}"><p>{body}</p></div></div>')
    tabs, panels = [], []
    for k, (key, label, ic, ns) in enumerate(FAQ_TOPICS):
        on = k == 0
        tabs.append(f'<button type="button" role="tab" class="faq-tab" id="ft-{key}" aria-controls="fp-{key}" aria-selected="{str(on).lower()}" tabindex="{0 if on else -1}">{icon(ic, "ic faq-i")}<span class="faq-l">{e(label)}</span><span class="faq-c-n" aria-hidden="true">{len(ns)}</span></button>')
        h = (len(ns) + 1) // 2
        cols = "".join(item(n) for n in ns[:h]), "".join(item(n) for n in ns[h:])
        panels.append(f'<div class="faq-p" role="tabpanel" id="fp-{key}" aria-labelledby="ft-{key}"{"" if on else " hidden"}><div class="faq-c">{cols[0]}</div><div class="faq-c">{cols[1]}</div></div>')
    return f"""<section class="blk" id="faq" aria-labelledby="h-faq">
<div class="wrap faq-g">
 <div class="faq-h"><p class="faq-k">FAQ</p><h2 id="h-faq">Straight answers</h2>
 <div class="faq-t" role="tablist" aria-label="Question topics">{"".join(tabs)}</div></div>
 <div class="faq" id="faq-l">{"".join(panels)}</div>
</div></section>"""


QR = json.loads((HERE / "vendor" / "contact-qr.json").read_text())


def cred_line(place, cls):
    """Prepared credential slot. Renders nothing at all until a real document is filled in credentials.py; then ONLY the
    document number(s), nothing else (Drayton's rule, Dec 18): no label, no icon, no words."""
    got = CR.filled(place)
    if not got:
        return ""
    return '<p class="%s">%s</p>' % (cls, " · ".join(e(val) for _, _, val in got))


def vcard():
    """The one vCard: what the QR encodes and what 'Add our contact' downloads (same bytes)."""
    v = vcard_text()
    assert v == QR["payload"], "contact QR is stale: run tools/qr_encode.py, then tools/qr_verify.py and tools/qr_render_check.py"
    return v


def vcard_text():
    soc = dict((n.lower(), u) for n, u in F.SOCIAL)
    lines = ["BEGIN:VCARD", "VERSION:3.0", "N:;;;;", "FN:UtiliWatt", "ORG:UtiliWatt", "X-ABShowAs:COMPANY",
             "TEL;TYPE=WORK,VOICE:" + F.PHONE_TEL, "EMAIL;TYPE=WORK:" + F.EMAIL, "URL:https://utiliwatt.com"]
    lines += ["X-SOCIALPROFILE;TYPE=%s:%s" % (k, soc[k]) for k in ("facebook", "instagram", "threads", "tiktok", "youtube")]
    return "\r\n".join(lines + ["END:VCARD"]) + "\r\n"


def qr_svg():
    m, n, q = QR["modules"], QR["size"], 4
    # Speed (Dec 20): each dark run is one stroked line, written with relative moves; same modules, about half the bytes.
    d, cx, cy = [], 0, 0.5
    for y, row in enumerate(m):
        x = 0
        while x < n:
            if row[x] == "1":
                k = x
                while k < n and row[k] == "1":
                    k += 1
                tx, ty = x + q, y + q + 0.5
                d.append(("M%d %s" % (tx, ty) if not d else "m%d %s" % (tx - cx, ("%g" % (ty - cy)))) + "h%d" % (k - x))
                cx, cy = tx + (k - x), ty; x = k
            else:
                x += 1
    d = "".join(d)
    # Drayton's final spec (Dec 18): ECL H with the official UtiliWatt logo in the middle of the code, on a white badge.
    # The badge size is pinned with the matrix (logo_w, in modules) and gated by tools/qr_verify.py + qr_render_check.py.
    lw = QR["logo_w"]
    lh = round(lw * LOGO_VB[3] / LOGO_VB[2])
    bw, bh = lw + 2, lh + 2
    bx, by = q + (n - bw) // 2, q + (n - bh) // 2
    logo = (f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="1.6" fill="#fff"/>'
            f'<svg x="{bx + 1}" y="{by + 1}" width="{lw}" height="{lh}" viewBox="{" ".join(map(str, LOGO_VB))}" shape-rendering="geometricPrecision">{LOGO_INNER}</svg>')
    return (f'<svg class="qr" viewBox="0 0 {n + 2 * q} {n + 2 * q}" role="img" aria-label="QR code that adds UtiliWatt to your contacts">'
            f'<rect width="100%" height="100%" fill="#fff"/><path fill="none" stroke="#09283E" stroke-width="1" shape-rendering="crispEdges" d="{d}"/>{logo}</svg>')


# the official logo (same file the header uses), inlined into the QR; its clip id is namespaced for the page
_LOGO_SVG = (BASE_SRC.parent / "pkg21-live" / "assets" / "brand" / "utiliwatt-logo.svg").read_text()
LOGO_VB = [int(v) for v in re.search(r'viewBox="([^"]+)"', _LOGO_SVG).group(1).split()]
LOGO_INNER = re.sub(r"<title>.*?</title>", "", re.search(r"(?s)<svg[^>]*>(.*)</svg>", _LOGO_SVG).group(1)).replace('id="w-shape"', 'id="qr-w-shape"').replace("url(#w-shape)", "url(#qr-w-shape)")
assert LOGO_INNER.count("<path") == 5 and "qr-w-shape" in LOGO_INNER, "official logo changed shape: review the QR badge"


SOCIAL_ORDER = ["Facebook", "Instagram", "Threads", "TikTok", "YouTube"]


def social_icons(cls):
    s = sorted(F.SOCIAL, key=lambda x: SOCIAL_ORDER.index(x[0]))
    return f'<ul class="{cls}" aria-label="UtiliWatt on social media">' + "".join(
        f'<li><a href="{e(u)}" rel="noopener" target="_blank" aria-label="UtiliWatt on {n} (opens in a new tab)" title="{n}">{icon(n.lower())}</a></li>' for n, u in s) + "</ul>"


def reviews_links():
    """Google profile links once GG fills src/reviews.py; links only, never stars or counts typed by hand."""
    p = RV.PROFILE
    if not p:
        return ""
    w = f'<a href="{e(p["review_url"])}" rel="noopener" target="_blank">Leave a review<span class="sr"> (opens in a new tab)</span></a>' if p.get("review_url") else ""
    return (f'<p class="vc-rv">{icon("star")}<a href="{e(p["url"])}" rel="noopener" target="_blank">Our reviews on Google'
            f'<span class="sr"> (opens in a new tab)</span></a>{w}</p>')


def b12(home="#"):
    vcard()
    return f"""<section class="close" id="contact" aria-labelledby="h-close">
<div class="wrap">
 <div class="vc">
  <div class="vc-t"><h2 id="h-close">Talk to our local team</h2>
  <p class="sub">Questions about your home, your utility or a program? Call, text or email us.</p>
  <a class="btn primary to-wz" href="#check" data-cta>Check My Incentives</a></div>
  <div class="vc-b" aria-label="UtiliWatt contact details">
   <ul class="vx">
    <li><a class="vx-a" href="tel:{F.PHONE_TEL}"><span class="vx-i">{icon("phone")}</span><span class="vx-t"><b>Call</b><span>{F.PHONE_TXT}</span></span></a></li>
    <li><a class="vx-a" href="sms:{F.PHONE_TEL}"><span class="vx-i">{icon("text")}</span><span class="vx-t"><b>Text</b><span>Same number, by text</span></span></a></li>
    <li><a class="vx-a" href="mailto:{F.EMAIL}"><span class="vx-i">{icon("mail")}</span><span class="vx-t"><b>Email</b><span>{F.EMAIL}</span></span></a></li>
   </ul>
   <p class="vx-base">{icon("pin")}<span>Based in {F.bases_and()}, MA</span></p>
   {social_icons("soc")}{reviews_links()}
  </div>
  <div class="vc-qr"><div class="qr-f">{qr_svg()}</div>
   <p class="qr-l">Add our contact</p>
   <a class="btn ghost sm vc-add" href="assets/utiliwatt.vcf" download="UtiliWatt.vcf" type="text/vcard">{icon("user-plus")}Save contact</a></div>
 </div>
</div></section>
{site_footer(home)}"""


def site_footer(home="#"):
    return f"""<footer class="ft"><div class="wrap ft-g">
 <div class="ft-b"><img src="assets/brand/utiliwatt-logo.svg" alt="UtiliWatt" width="132" height="32" loading="lazy">
</div>
 <nav aria-label="Footer"><ul class="ft-l">{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV(home))}<li><a href="{'../' if home.startswith('../') else ''}guides/">Guides</a></li><li><a href="careers.html">Careers</a></li></ul></nav>
</div>
<div class="wrap ft-fine"><p class="ft-legal"><a href="privacy-policy.html">{icon("t-own")}Privacy Policy</a><a href="terms.html">{icon("doc")}Terms &amp; Conditions</a></p><p class="ft-na">Not affiliated with National Grid, Eversource, Cape Light Compact or Mass Save.</p>
{cred_line("footer", "ft-cred")}<p>&copy; <span id="yr">{YEAR}</span> UtiliWatt. All rights reserved.</p></div>
</footer>
<a class="totop" id="totop" href="#main" aria-label="Back to top" title="Back to top">{icon("chev-u")}</a>"""

# ---------------------------------------------------------------- support pages (Privacy, Terms, 404) on the site's own template
# Dec 19 (Drayton): the legal pages carried the old site's header, nav and CTA. The legal WORDS are kept verbatim from the
# approved live documents (pkg21-live); only the layout changes: title band, date chips, a sticky contents list, numbered sections.
LEGAL_DOCS = {"privacy-policy.html": ("Privacy Policy", "t-own"), "terms.html": ("Terms & Conditions", "doc")}
# Careers (Genie suggestion, Drayton go, GG verdict Dec 20): a separate page, footer link only. No openings, no form,
# no invented team or benefits; an honest note on how installation work is done (independent contractors as partners).
CAREERS_DESC = "Careers at UtiliWatt. No current openings: join our talent network and we will reach out if a role that fits opens."


def _support_chrome(htm):
    """Header and footer point back to the home page's sections; the menu keeps no 'Start over' (no answers live here)."""
    htm = re.sub(r'(<a [^>]*?href=")#(?!main")', r'\1index.html#', htm)
    out = htm.replace('<button type="button" class="btn ghost restart" data-restart><span class="ri">%s</span><span>Start over</span></button>' % icon("restart"), "")
    assert "data-restart" not in out, "support pages carry no Start over"
    return out


def _legal_words(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).replace("← Back to home", "").strip()


def legal_main(fn):
    src = ((ROOT / "baseline" / PRIVACY_DIR[PRIVACY]) if (fn == "privacy-policy.html" and PRIVACY in PRIVACY_DIR) else LIVE).joinpath(fn).read_text()
    m = re.search(r"(?s)<main[^>]*>(.*)</main>", src).group(1)
    m = re.sub(r'<a href="(tel:[^"]+)"><a href="\1">(.*?)</a></a>', r'<a href="\1">\2</a>', m)   # nested link in the live file (markup fix, same words)
    title, ic = LEGAL_DOCS[fn]
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", m).group(1)
    assert e(title) == h1, "legal title changed: " + fn
    eff, upd = re.search(r"Effective date: ([^&<]+?) &nbsp;\|&nbsp; Last updated: ([^<]+?)</p>", m).groups()
    toc = re.findall(r'<li><a href="#([^"]+)">(\d+)\. (.*?)</a></li>', re.search(r"(?s)<nav class=\"toc\".*?</nav>", m).group(0))
    body = m.split("</nav>", 2)[2].split('<a class="back"')[0]
    intro, rest = body.split("<h2", 1)
    parts = re.split(r'(?=<h2 id=")', "<h2" + rest)
    secs = []
    for p in [x for x in parts if x.strip()]:
        hid, num, ht, inner = re.match(r'(?s)<h2 id="([^"]+)">(\d+)\. (.*?)</h2>(.*)', p.strip()).groups()
        # the closing address block reads as a contact card (same lines, same labels)
        inner = re.sub(r'(?s)<p>\s*UtiliWatt<br>\s*(.*?)<br>\s*Email: (.*?)<br>\s*Phone: (.*?)<br>\s*Website: (.*?)\s*</p>',
                       lambda c: ('<ul class="lg-ct"><li class="lg-ct-n">%s<span><b>UtiliWatt</b>%s</span></li>'
                                  '<li>%s<span><small>Email</small>%s</span></li><li>%s<span><small>Phone</small>%s</span></li>'
                                  '<li>%s<span><small>Website</small>%s</span></li></ul>') % (icon("pin"), c.group(1), icon("mail"), c.group(2), icon("phone"), c.group(3), icon("home"), c.group(4)), inner)
        inner = inner.replace('<div class="box">', '<div class="lg-box">')
        # Dec 20 (owner: nothing makes a page long): each section is a title that opens on tap; contents links open it too
        secs.append(f'<details class="lg-s" id="{hid}"><summary><h2 id="{hid}-h"><span class="lg-n" aria-hidden="true">{int(num):02d}</span><span><span class="sr">{num}. </span>{ht}</span></h2>{icon("chev-d", "ic lg-chev")}</summary><div class="lg-in">{inner.strip()}</div></details>')
    assert len(secs) == len(toc), "legal sections vs contents: " + fn
    other = [(f, t) for f, (t, _) in LEGAL_DOCS.items() if f != fn][0]
    tocl = "".join(f'<li><a href="#{a}"><span class="lg-tn">{int(n):02d}</span>{t}</a></li>' for a, n, t in toc)
    out = f"""<div class="lg-hero"><div class="wrap">
 <nav class="crumb" aria-label="Breadcrumb"><a href="./">Home</a>{icon("chev")}<span aria-current="page">{e(title)}</span></nav>
 <div class="lg-ht"><span class="lg-ic" aria-hidden="true">{icon(ic)}</span><h1>{e(title)}</h1></div>
 <ul class="lg-dates"><li>{icon("calendar")}<span>Effective date</span><b>{eff}</b></li><li>{icon("clock")}<span>Last updated</span><b>{upd}</b></li></ul>
 <nav class="lg-sw" aria-label="Legal documents"><a href="{fn}" aria-current="page">{e(title)}</a><a href="{other[0]}">{e(other[1])}</a></nav>
</div></div>
<div class="wrap lg-g">
 <aside class="lg-side"><nav class="lg-toc" aria-label="On this page"><h2>On this page</h2><ol>{tocl}</ol></nav></aside>
 <article class="lg-doc">
  <div class="lg-intro">{intro.strip().replace('<div class="box">', '<div class="lg-box">')}</div>
  {"".join(secs)}
  <p class="lg-back"><a class="btn ghost sm" href="./">{icon("chev", "ic flip")}Back to home</a></p>
 </article>
</div>"""
    a = _legal_words(body)
    b = _legal_words(out.split('<article class="lg-doc">')[1])
    b = re.sub(r"\b\d\d (?=\d+\. )", "", b).replace(" Back to home", "")
    for lab in ("Email", "Phone", "Website"):
        a = a.replace(lab + ": ", lab + " ")
    assert a.split() == b.split(), "legal words must stay verbatim: " + fn + "\n" + str([(x, y) for x, y in zip(a.split(), b.split()) if x != y][:5])
    return out


def nf_main():
    return f"""<div class="lg-hero nf"><div class="wrap">
 <p class="eyebrow">Page not found</p><h1>This page isn’t here.</h1>
 <p class="lede">The link may be old or mistyped. Here’s where to go next.</p>
 <p class="nf-go"><a class="btn primary" href="index.html#check" data-cta>Check My Incentives</a><a class="btn ghost" href="tel:{F.PHONE_TEL}">{icon("phone")}{F.PHONE_TXT}</a></p>
 <ul class="nf-l">{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV("index.html#"))}<li><a href="privacy-policy.html">Privacy Policy</a></li></ul>
</div></div>"""


CAREERS_AREAS = (("advisor", "people", "Energy advisor"), ("install", "wrench", "Installation & electrical"),
                 ("operations", "clipboard", "Operations & office"), ("other", "plus", "Other"))
CAREERS_EXP = (("0-1", "Under 1"), ("1-3", "1–3"), ("3-5", "3–5"), ("5-10", "5–10"), ("10+", "10+"))
CAREERS_CONSENT = "UtiliWatt may contact me by phone, text or email about job opportunities."


def careers_main():
    """Owner, Dec 20 ("Fazer Carreiras premium", then "dá para ficar mais premium ainda"): talent-network form in two
    short steps over a brand hero. Still truthful: no openings, no invented roles, team, pay or benefits."""
    api = "" if OFFLINE else (API_BASE or "/v1")
    mode = "fixture" if MODE == "staging" else "live"
    areas = "".join(f'<label class="ca-tile"><input type="radio" name="area" value="{v}" required><span class="ca-ti">{icon(ic)}</span><span class="ca-tt">{t}</span><span class="ca-tk" aria-hidden="true">{icon("check")}</span></label>'
                    for v, ic, t in CAREERS_AREAS)
    exp = "".join(f'<label class="ca-pill"><input type="radio" name="experience" value="{v}" required><span>{t}</span></label>' for v, t in CAREERS_EXP)
    fl = lambda i, n, lab, extra="": f'<div class="ca-f ca-fl"><input id="ca-{i}" name="{n}" placeholder=" " {extra} required><label for="ca-{i}">{lab}</label></div>'
    return f"""<div class="ca-hero"><div class="wrap">
 <nav class="crumb" aria-label="Breadcrumb"><a href="./">Home</a>{icon("chev")}<span aria-current="page">Careers</span></nav>
 <p class="ca-eye">{icon("user-plus")}<span>Careers at UtiliWatt</span></p>
 <h1>Build the future of home backup power.</h1>
 <p class="ca-lede">Join our talent network. Leave your details and we will reach out if a role that fits opens.</p>
 <p class="cr-st">{icon("info")}<span>No current openings</span></p>
</div></div>
<div class="wrap ca-g">
 <section class="ca-card" aria-labelledby="ca-h">
  <div class="ca-head">
   <div><h2 id="ca-h">Join the talent network</h2><p id="ca-sub">Step 1 of 2 · Your contact</p></div>
   <ol class="ca-dots" aria-hidden="true"><li class="on">1</li><li>2</li></ol>
  </div>
  <div class="ca-bar" aria-hidden="true"><span></span></div>
  <form id="ca-form" class="ca-form" novalidate data-api="{api}" data-mode="{mode}">
   <div class="ca-step" data-step="1">
    <div class="ca-row">{fl("fn", "first_name", "First name", 'autocomplete="given-name" maxlength="60"')}{fl("ln", "last_name", "Last name", 'autocomplete="family-name" maxlength="60"')}</div>
    {fl("em", "email", "Email", 'type="email" autocomplete="email" maxlength="120"')}
    <div class="ca-row">{fl("mo", "mobile", "Mobile", 'type="tel" autocomplete="tel-national" inputmode="tel" maxlength="20"')}{fl("tw", "town", "Town", 'autocomplete="address-level2" maxlength="60"')}</div>
    <p class="ca-err" id="ca-err1" role="alert" hidden></p>
    <button class="btn primary ca-next" type="button">Continue{icon("chev")}</button>
    <p class="ca-note">{icon("shield")}<span>About 1 minute. Kept 12 months, then deleted. Never sold. <a href="privacy-policy.html">Privacy Policy</a></span></p>
   </div>
   <div class="ca-step" data-step="2" hidden>
    <fieldset class="ca-f ca-areas"><legend>What interests you?</legend><div class="ca-tiles">{areas}</div></fieldset>
    <fieldset class="ca-f ca-lic" hidden><legend>Do you hold a Massachusetts electrician’s license?</legend>
     <div class="ca-yn"><label><input type="radio" name="ma_elec" value="yes"><span>Yes</span></label><label><input type="radio" name="ma_elec" value="no"><span>No</span></label></div></fieldset>
    <fieldset class="ca-f ca-exp"><legend>Experience, in years</legend><div class="ca-pills">{exp}</div></fieldset>
    <div class="ca-opt">
     <details class="ca-more"><summary>{icon("text")}<span class="ca-file-t"><b>Message</b><small>optional</small></span></summary>
      <div class="ca-f"><label for="ca-msg" class="sr">Message</label><textarea id="ca-msg" name="message" rows="3" maxlength="600" placeholder="What you do and what you are looking for"></textarea><p class="ca-cnt"><span id="ca-n">0</span>/600</p></div></details>
     <label class="ca-file" for="ca-cv">{icon("doc")}<span class="ca-file-t"><b>Resume</b><small>optional · PDF or Word, up to 5 MB</small></span><span class="ca-file-n" id="ca-cv-n"></span>
      <input id="ca-cv" name="resume" type="file" accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document"></label>
    </div>
    <div class="ca-hp" aria-hidden="true"><label for="ca-web">Website</label><input id="ca-web" name="website" tabindex="-1" autocomplete="off"></div>
    <label class="ca-ok"><input type="checkbox" name="consent" value="yes" required><span>{CAREERS_CONSENT}</span></label>
    <p class="ca-err" id="ca-err" role="alert" hidden></p>
    <div class="ca-nav"><button class="btn ghost ca-back" type="button">{icon("chev", "ic flip")}<span class="sr">Back</span></button><button class="btn primary ca-go" type="submit">{icon("check")}<span>Send my details</span></button></div>
    <p class="ca-note">{icon("shield")}<span>Kept 12 months, then deleted. Never sold. <a href="privacy-policy.html">Privacy Policy</a></span></p>
   </div>
  </form>
  <div class="ca-done" id="ca-done" hidden tabindex="-1">
   <span class="ca-done-ic">{icon("check")}</span><h2>Thank you</h2>
   <p class="ca-ref">Reference <b id="ca-ref"></b></p>
   <p id="ca-done-m">We received your details. There are no open positions right now; if a role that fits opens, we will contact you.</p>
  </div>
 </section>
 <aside class="ca-side" aria-label="About working with UtiliWatt">
  <div class="ca-info">
   <details class="ca-acc"><summary><span class="ca-ai">{icon("home")}</span><span>How we work</span></summary>
    <p>UtiliWatt helps Massachusetts homeowners plan home battery backup: what to keep running, which system fits and which incentives their address qualifies for.</p>
    <p>Installation is done by independent electrical contractors who work with us as partners. They are separate businesses, not UtiliWatt employees.</p></details>
   <details class="ca-acc"><summary><span class="ca-ai">{icon("handshake")}</span><span>Installation contractors</span></summary>
    <p>Independent electricians and installers who want to talk about partnering can email <a href="mailto:{F.EMAIL}">{F.EMAIL}</a>.</p></details>
   <details class="ca-acc"><summary><span class="ca-ai">{icon("info")}</span><span>Openings</span></summary>
    <p>There are no open positions right now. When a role opens, it will be listed on this page.</p></details>
  </div>
  <p class="ca-ct"><a href="mailto:{F.EMAIL}">{icon("mail")}{F.EMAIL}</a><a href="tel:{F.PHONE_TEL}">{icon("phone")}{F.PHONE_TXT}</a></p>
 </aside>
</div>"""


CAREERS_JS = r"""(function(){var f=document.getElementById('ca-form');if(!f)return;var t0=Date.now(),api=f.getAttribute('data-api'),mode=f.getAttribute('data-mode'),
err=document.getElementById('ca-err'),done=document.getElementById('ca-done'),lc=f.querySelector('.ca-lic'),cv=document.getElementById('ca-cv'),cvn=document.getElementById('ca-cv-n'),
msg=document.getElementById('ca-msg'),n=document.getElementById('ca-n'),go=f.querySelector('.ca-go'),MAX=5*1024*1024;
var S1=['first_name','last_name','email','mobile','town'],sub=document.getElementById('ca-sub'),card=f.closest('.ca-card');
function step(i){f.querySelectorAll('.ca-step').forEach(function(x){x.hidden=x.getAttribute('data-step')!==String(i);});card.setAttribute('data-step',i);
 card.querySelectorAll('.ca-dots li').forEach(function(d,k){d.classList.toggle('on',k<i);d.classList.toggle('done',k<i-1);});
 sub.textContent=i===1?'Step 1 of 2 · Your contact':'Step 2 of 2 · Your interest';var q=f.querySelector('.ca-step[data-step="'+i+'"] input:not([type=hidden])');
 if(card.getBoundingClientRect().top<0)card.scrollIntoView({block:'start',behavior:'auto'});if(q&&i===2)q.focus({preventScroll:true});}
step(1);
f.querySelector('.ca-next').addEventListener('click',function(){f.querySelectorAll('.bad').forEach(function(b){b.classList.remove('bad');});f.querySelectorAll('[aria-invalid]').forEach(function(x){x.removeAttribute('aria-invalid');});var bad=check().filter(function(k){return S1.indexOf(k)>=0;});
 var e1=document.getElementById('ca-err1');if(bad.length){bad.forEach(function(k){mark(k,true);});e1.textContent='Please check: '+names(bad)+'.';e1.hidden=false;var fi=f.querySelector('.bad input');if(fi)fi.focus();return;}e1.hidden=true;e1.textContent='';step(2);});
f.querySelector('.ca-back').addEventListener('click',function(){show('');step(1);});
f.querySelector('.ca-step[data-step="1"]').addEventListener('keydown',function(e){if(e.key==='Enter'&&e.target.tagName==='INPUT'){e.preventDefault();f.querySelector('.ca-next').click();}});
function area(){var a=f.querySelector('input[name=area]:checked');return a?a.value:'';}
f.addEventListener('change',function(e){if(e.target.name==='area'){var on=area()==='install';lc.hidden=!on;if(!on)f.querySelectorAll('input[name=ma_elec]').forEach(function(r){r.checked=false;});}
 var fl=e.target.closest('.ca-f,.ca-ok,.ca-q,fieldset');if(fl)fl.classList.remove('bad');if(e.target.name)mark(e.target.name,false);if(!f.querySelector('[aria-invalid=true]')){show('');var e1=document.getElementById('ca-err1');if(e1)e1.hidden=true;}});
f.addEventListener('input',function(e){if(e.target.name&&e.target.getAttribute('aria-invalid')){mark(e.target.name,false);if(!f.querySelector('[aria-invalid=true]')){show('');var e1=document.getElementById('ca-err1');if(e1)e1.hidden=true;}}});
msg.addEventListener('input',function(){n.textContent=msg.value.length;});
cv.addEventListener('change',function(){var x=cv.files[0];cvn.textContent=x?x.name:'';cv.closest('.ca-file').classList.toggle('has',!!x);cv.closest('.ca-file').classList.remove('bad');});
function mark(name,on){if(/^lic/.test(name))name='ma_elec';var el=f.querySelector('[name='+name+']');if(!el)return;var w=el.closest('.ca-file,.ca-ok,.ca-f');if(w)w.classList.toggle('bad',on);f.querySelectorAll('[name='+name+']').forEach(function(x){if(on)x.setAttribute('aria-invalid','true');else x.removeAttribute('aria-invalid');});}
function show(m,foc){err.textContent=m;err.hidden=!m;if(m&&foc){err.setAttribute('tabindex','-1');err.focus();}}
var FN={first_name:'First name',last_name:'Last name',town:'Town',email:'Email',mobile:'Mobile',experience:'Experience',area:'Area',ma_elec:'Electrical work question',consent:'Consent',resume:'Resume'};
var ORD=['first_name','last_name','email','mobile','town','area','ma_elec','experience','resume','consent'];function names(b){return b.slice().sort(function(a,c){return ORD.indexOf(a)-ORD.indexOf(c);}).map(function(k){return FN[k]||k;}).join(', ');}
function check(){var bad=[],v=function(k){return (f.elements[k].value||'').trim();};
 ['first_name','last_name','town'].forEach(function(k){if(!v(k))bad.push(k);});
 if(!/^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/.test(v('email')))bad.push('email');
 var d=v('mobile').replace(/\D/g,'');if(d.length===11&&d[0]==='1')d=d.slice(1);if(d.length!==10)bad.push('mobile');
 if(!v('experience'))bad.push('experience');if(!area())bad.push('area');
 if(area()==='install'&&!f.querySelector('input[name=ma_elec]:checked'))bad.push('ma_elec');
 if(!f.elements.consent.checked)bad.push('consent');
 var x=cv.files[0];if(x&&(x.size>MAX||!/\.(pdf|docx?)$/i.test(x.name)))bad.push('resume');
 return bad;}
function fin(ref,m){f.hidden=true;document.getElementById('ca-ref').textContent=ref;if(m)document.getElementById('ca-done-m').textContent=m;done.hidden=false;done.focus();
 done.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});}
f.addEventListener('submit',function(e){e.preventDefault();f.querySelectorAll('.bad').forEach(function(b){b.classList.remove('bad');});
 var bad=check();if(bad.length){if(bad.some(function(k){return S1.indexOf(k)>=0;}))step(1);bad.forEach(function(k){mark(k,true);});show(bad.indexOf('resume')>=0&&bad.length===1?'Attach a PDF or Word file up to 5 MB, or remove it.':'Please check: '+names(bad)+'.');
  var first=f.querySelector('.bad input,.bad select,.bad textarea');if(first)first.focus();return;}
 show('');var fd=new FormData(f);fd.set('t',String(Date.now()-t0));fd.set('consent_text','"""+CAREERS_CONSENT.replace("'", "\\'")+r"""');fd.set('page','careers');
 if(!cv.files[0])fd.delete('resume');go.disabled=true;go.classList.add('busy');
 /*STAGE*/
 fetch(api+'/careers/apply',{method:'POST',body:fd,credentials:'omit'}).then(function(r){return r.json().then(function(j){return {s:r.status,j:j};});}).then(function(o){
  if(o.s===201&&o.j.reference){fin(o.j.reference,o.j.message);return;}
  var er=(o.j&&o.j.error)||{};if(er.fields)Object.keys(er.fields).forEach(function(k){mark(k,true);});go.disabled=false;go.classList.remove('busy');show(er.message||'Something went wrong. Please email info@utiliwatt.com.',true);}).catch(function(){go.disabled=false;go.classList.remove('busy');show('We could not send your details. Please try again or email info@utiliwatt.com.',true);});});})();"""


def careers_js():
    stub = "if(mode==='fixture'||!api){setTimeout(function(){fin('CA-STAGE1','Staging preview: nothing was sent.');},500);return;}"
    return CAREERS_JS.replace("/*STAGE*/", stub if MODE == "staging" or OFFLINE else "")


def _support_social(fn, title, desc):
    """SEO (Dec 20 audit): share tags and basic structured data for Careers, Privacy and Terms. Marked so guide pages,
    which reuse this head, can swap in their own."""
    url = "https://utiliwatt.com/%s" % fn
    img = "https://utiliwatt.com/assets/img/%s" % OG_IMG
    name = title.split(" — ")[0]
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": name, "description": desc, "url": url,
           "isPartOf": {"@type": "WebSite", "name": "UtiliWatt", "url": "https://utiliwatt.com/"},
           "publisher": {"@type": "Organization", "name": "UtiliWatt", "url": "https://utiliwatt.com/", "telephone": F.PHONE_TEL, "email": F.EMAIL}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://utiliwatt.com/"},
              {"@type": "ListItem", "position": 2, "name": name, "item": url}]}]
    return ('<!--sup-social--><meta property="og:type" content="website"><meta property="og:site_name" content="UtiliWatt">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">'
            '<meta property="og:image" content="%s"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="%s">%s<!--/sup-social-->'
            % (e(title), e(desc), url, img, img, "".join('<script type="application/ld+json">%s</script>' % json.dumps(x) for x in ld)))


def support_page(fn):
    css = (HERE / "style.css").read_text()
    robots = '<meta name="robots" content="noindex,nofollow">' if MODE == "staging" or fn == "404.html" else ""
    ribbon = '<div class="ribbon" role="note">STAGING · SYNTHETIC DATA · not for customers</div>' if MODE == "staging" else ""
    if fn == "404.html":
        title, desc, main, root = "Page not found — UtiliWatt", "This page isn’t here.", nf_main(), "/"
    elif fn == "careers.html":
        title, desc, main, root = "Careers — UtiliWatt", CAREERS_DESC, careers_main(), ""
    else:
        t = LEGAL_DOCS[fn][0]
        title = "%s — UtiliWatt" % t
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', (LIVE / fn).read_text()).group(1))
        main, root = legal_main(fn), ""
    hdr, ft = _support_chrome(header()), _support_chrome(site_footer())
    htm = f"""<!doctype html>
<html lang="en" class="{MODE} sup">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{desc}">
{'<link rel="canonical" href="https://utiliwatt.com/%s">' % fn if fn != "404.html" else ""}
{_support_social(fn, title, desc) if fn != "404.html" else ""}
{robots}
<meta name="theme-color" content="#09283E">
<link rel="icon" href="{root}favicon.ico" sizes="any"><link rel="icon" href="{root}assets/brand/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<link rel="manifest" href="{root}site.webmanifest">
<link rel="preload" as="font" type="font/woff2" href="{root}assets/fonts/manrope-latin.woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/{CSS_FILE}">
</head>
<body>
{sprite()}
{ribbon}
{hdr}
<main id="main" tabindex="-1" class="lg">
{main}
</main>
{ft}
{('<script>' + careers_js() + '</script>') if fn == "careers.html" else ""}
<script>(function(){{var b=document.getElementById('menu-b'),m=document.getElementById('menu');if(!b||!m)return;function ib(on){{[].forEach.call(document.body.children,function(x){{if(x.id!=='hd'&&!x.contains(b)&&x.tagName!=='SCRIPT')x.inert=on;}});}}function c(r){{if(m.hidden)return;ib(false);m.hidden=true;b.setAttribute('aria-expanded','false');b.querySelector('span').textContent='Menu';if(r)b.focus();}}
b.addEventListener('click',function(){{var o=m.hidden;m.hidden=!o;b.setAttribute('aria-expanded',String(o));b.querySelector('span').textContent=o?'Close':'Menu';ib(o);if(o)m.querySelector('a').focus();}});
m.addEventListener('click',function(e){{if(e.target.closest('a'))c(false);}});document.addEventListener('click',function(e){{if(!m.hidden&&!e.target.closest('#hd')){{e.preventDefault();e.stopPropagation();c(false);}}}},true);document.addEventListener('keydown',function(e){{if(e.key==='Escape')c(true);}});
var y=document.getElementById('yr');if(y)y.textContent=new Date().getFullYear();
var lgo=function(){{var h=location.hash.slice(1),d=h&&document.getElementById(h);if(d&&d.tagName==='DETAILS'){{d.open=true;d.scrollIntoView();}}}};addEventListener('hashchange',lgo);lgo();
var T=[document.getElementById('totop'),document.getElementById('totop-h')].filter(Boolean);if(T.length){{var f=function(){{var on=scrollY>innerHeight*1.2;T.forEach(function(t){{t.classList.toggle('on',on);if(t.id==='totop-h'){{t.tabIndex=on?0:-1;t.setAttribute('aria-hidden',on?'false':'true');}}}});}};addEventListener('scroll',f,{{passive:true}});f();
T.forEach(function(t){{t.addEventListener('click',function(e){{e.preventDefault();scrollTo({{top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}});var mn=document.getElementById('main');if(mn)mn.focus({{preventScroll:true}});}});}});}}
var bb=null;if(bb){{var K='a,button,input,select,textarea,label,summary,legend,[role=tab],[role=button],h1,h2,h3,h4,h5,p,dt,dd,figcaption,img,svg,picture,video,canvas,iframe,small,strong,blockquote',st=0,rq=0;
var blk=function(){{if(innerWidth>=900)return false;var h=bb.offsetHeight||64,W=innerWidth,H=innerHeight,ys=[H-h-2,H-h/2,H-3];for(var a=0;a<3;a++)for(var k=0;k<=10;k++){{var s=document.elementsFromPoint(4+(W-8)*k/10,ys[a]);for(var i=0;i<s.length;i++){{if(bb.contains(s[i]))continue;if(s[i].closest(K))return true;break;}}}}return false;}};
var clr=function(){{var H=innerHeight,tp=H-(bb.offsetHeight||64)-1,W=innerWidth,E=document.querySelectorAll(K);for(var i=0;i<E.length;i++){{var el=E[i];if(bb.contains(el))continue;var r=el.getBoundingClientRect();if(r.width<1||r.height<1||r.bottom<=tp||r.top>=H||r.right<=0||r.left>=W)continue;if(getComputedStyle(el).visibility==='hidden')continue;return false;}}return true;}};var off=function(o){{bb.classList.toggle('off',o);}};var chk=function(){{rq=0;clearTimeout(st);if(blk())off(true);else st=setTimeout(function(){{if(!blk()&&clr())off(false);else off(true);}},220);}};var q=function(){{if(!rq)rq=requestAnimationFrame(chk);}};
addEventListener('scroll',q,{{passive:true}});addEventListener('resize',q);document.addEventListener('click',function(){{setTimeout(q,350);}},true);off(true);setTimeout(q,60);addEventListener('load',q);}}}})();</script>
</body></html>"""
    if fn == "404.html":   # served from any depth: every local URL from the root
        htm = re.sub(r'(?:(?<=href=")|(?<=src="))(?!https?:|#|/|tel:|sms:|mailto:|data:)(\./)?', "/", htm)
        ids = set(re.findall(r'\sid="([^"]+)"', htm))   # Dec 19 nav audit: a section link the 404 page lacks goes to the home page
        htm = re.sub(r'href="#([\w-]+)"', lambda m: m.group(0) if m.group(1) in ids else 'href="/index.html#%s"' % m.group(1), htm)
    return htm


# ---------------------------------------------------------------- Guides (blog), Dec 19 (Drayton: "o nosso blog melhor do que todos os outros")
# One article template on the support-page chrome: title band, key points first, a sticky contents list with the
# address check beside it on desktop, dated sources, related sections and the other guides. Pages live in guides/.
GUIDE_LINKS = {"#communities": "Communities we serve", "#faq": "Straight answers (FAQ)", "#how-it-works": "How home backup works",
               "#incentives": "Massachusetts battery incentives", "#installation": "Where the battery goes", "#ownership": "How much of your home needs backup",
               "#protect": "Plan around what you rely on", "#seasons": "Backup through the seasons", "#systems": "Explore battery systems"}
GUIDE_IC = {"Sizing": "ruler", "Incentives": "tag", "Backup options": "bolt", "Storm prep": "storm", "Solar + storage": "sun", "Equipment": "battery"}


def _slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:48]


def _gic(g):
    return GUIDE_IC.get(g["kicker"], "doc")


GXREF = (("Our ConnectedSolutions guide", "connectedsolutions-massachusetts-explained.html"),
         ("Our kW vs. kWh guide", "kw-vs-kwh-home-battery-sizing.html"),
         ("Our guide to adding a battery to existing solar", "adding-a-battery-to-existing-solar.html"))


def gxref(s):
    """Audit Dec 20: a guide that names another guide links to it (pages share the guides/ folder)."""
    for k, href in GXREF:
        s = s.replace(k, f'<a href="{href}">{k}</a>', 1)
    return s


def guide_card(g, pre=""):
    return (f'<li><a class="gd-c" href="{pre}{g["slug"]}.html"><span class="gd-ic" aria-hidden="true">{icon(_gic(g))}</span>'
            f'<span class="gd-k">{e(g["kicker"])}</span><span class="gd-t">{e(g["title"])}</span><span class="gd-d">{e(g["description"])}</span>'
            f'<span class="gd-m">{icon("clock")}{g["minutes"]} min read<span class="gd-go">Read guide{icon("chev")}</span></span></a></li>')


def guide_main(g):
    secs, toc = [], []
    for i, s in enumerate(g["sections"], 1):
        sid = _slug(s["h"])
        toc.append(f'<li><a href="#{sid}"><span class="lg-tn">{i:02d}</span>{e(s["h"])}</a></li>')
        inner = "".join(f"<p>{gxref(e(p))}</p>" for p in s.get("p", []))
        if s.get("list"):
            inner += "<ul>" + "".join(f"<li>{e(x)}</li>" for x in s["list"]) + "</ul>"
        if s.get("note"):
            inner += f'<div class="lg-box gd-note">{icon("info")}<p>{e(s["note"])}</p></div>'
        secs.append(f'<section class="lg-s" id="{sid}" aria-labelledby="{sid}-h"><h2 id="{sid}-h"><span class="lg-n" aria-hidden="true">{i:02d}</span><span>{e(s["h"])}</span></h2>{inner}</section>')
    keys = "".join(f"<li>{icon('check')}<span>{e(t)}</span></li>" for t in g["takeaways"])
    src = "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{e(l)}</a></li>' for l, u in g["sources"])
    rel = "".join(f'<li><a href="../index.html{a}">{e(GUIDE_LINKS[a])}{icon("chev")}</a></li>' for a in g["related"])
    more = [x for x in G.GUIDES if x["slug"] != g["slug"]]
    i = [x["slug"] for x in G.GUIDES].index(g["slug"])
    more = (more[i:] + more[:i])[:3]   # the next guides in order, wrapping
    cta = (f'<div class="gd-cta"><span class="gd-cta-ic" aria-hidden="true">{icon("pin")}</span><h2>Check your address</h2>'
           f'<p>See which programs may apply to your home and utility. No phone number needed to see results.</p>'
           f'<a class="btn primary" href="../index.html#check" data-cta>Check My Incentives</a>'
           f'<a class="btn ghost" href="tel:{F.PHONE_TEL}">{icon("phone")}{F.PHONE_TXT}</a></div>')
    return f"""<div class="lg-hero gd-hero"><div class="wrap">
 <nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a>{icon("chev")}<a href="index.html">Guides</a>{icon("chev")}<span aria-current="page">{e(g["kicker"])}</span></nav>
 <p class="gd-kick">{icon(_gic(g))}<span>{e(g["kicker"])}</span></p>
 <h1>{e(g["title"])}</h1>
 <p class="gd-lede">{e(g["lede"])}</p>
 <ul class="lg-dates"><li>{icon("calendar")}<span>Updated</span><b>{_date(G.UPDATED)}</b></li><li>{icon("clock")}<b>{g["minutes"]} min read</b></li><li>{icon("doc")}<b>{len(g["sources"])} official sources</b></li></ul>
</div></div>
<div class="wrap lg-g gd-g">
 <aside class="lg-side"><div class="gd-side"><nav class="lg-toc" aria-label="On this page"><h2>On this page</h2><ol>{"".join(toc)}</ol></nav>{cta}</div></aside>
 <article class="lg-doc gd-doc">
  <section class="gd-keys" aria-labelledby="gd-keys-h"><h2 id="gd-keys-h">Key points</h2><ul>{keys}</ul></section>
  {"".join(secs)}
  <section class="lg-s gd-src" aria-labelledby="gd-src-h"><h2 id="gd-src-h"><span class="lg-n" aria-hidden="true">{icon("doc")}</span><span>Sources</span></h2>
   <p>Official program and manufacturer pages, reviewed {_date(G.UPDATED)}. Programs and specifications change; your utility and the program administrator confirm eligibility.</p><ul>{src}</ul></section>
  <section class="lg-s gd-rel" aria-labelledby="gd-rel-h"><h2 id="gd-rel-h"><span class="lg-n" aria-hidden="true">{icon("home")}</span><span>On our home page</span></h2><ul>{rel}</ul></section>
  <div class="gd-cta gd-cta-end">{cta.split('>', 1)[1]}
 </article>
</div>
<section class="blk alt gd-more" aria-labelledby="gd-more-h"><div class="wrap"><div class="sh"><h2 id="gd-more-h">More guides</h2></div>
 <ul class="gd-l">{"".join(guide_card(x) for x in more)}</ul><p class="chip-cta"><a href="index.html">All guides</a></p></div></section>"""


def guides_index_main():
    return f"""<div class="lg-hero gd-hero"><div class="wrap">
 <nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a>{icon("chev")}<span aria-current="page">Guides</span></nav>
 <p class="gd-kick">{icon("doc")}<span>Guides</span></p>
 <h1>Home battery guides for Massachusetts</h1>
 <p class="gd-lede">Plain answers on sizing, incentives, storms, solar and equipment, written for Massachusetts homes and checked against official sources.</p>
 <ul class="lg-dates"><li>{icon("calendar")}<span>Updated</span><b>{_date(G.UPDATED)}</b></li><li>{icon("doc")}<b>{len(G.GUIDES)} guides</b></li></ul>
</div></div>
<section class="blk gd-idx"><div class="wrap"><ul class="gd-l">{"".join(guide_card(g) for g in G.GUIDES)}</ul></div></section>"""


def b10g():
    """Home teaser: three guides and a link to all of them."""
    return f"""<section class="blk gd-home" id="guides" aria-labelledby="h-gd">
<div class="wrap"><div class="sh"><h2 id="h-gd">Guides for Massachusetts homeowners</h2>
 <p class="sub">Clear answers on sizing, incentives and storm prep, checked against official sources.</p></div>
 {rail("guides", "Guides", "".join(guide_card(g, "guides/") for g in G.GUIDES[:3]), "gd-l")}
 <p class="chip-cta"><a href="guides/">See all {len(G.GUIDES)} guides</a></p>
</div></section>"""


def guide_page(g=None):
    css = (HERE / "style.css").read_text()
    robots = '<meta name="robots" content="noindex,nofollow">' if MODE == "staging" else ""
    ribbon = '<div class="ribbon" role="note">STAGING · SYNTHETIC DATA · not for customers</div>' if MODE == "staging" else ""
    if g:
        title, desc, main = "%s — UtiliWatt" % g["title"], g["description"], guide_main(g)
        url = "https://utiliwatt.com/guides/%s.html" % g["slug"]
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["description"],
               "dateModified": G.UPDATED, "mainEntityOfPage": url, "author": {"@type": "Organization", "name": "UtiliWatt"},
               "publisher": {"@type": "Organization", "name": "UtiliWatt", "logo": {"@type": "ImageObject", "url": "https://utiliwatt.com/assets/brand/utiliwatt-logo.svg"}},
               "image": "https://utiliwatt.com/assets/img/" + OG_IMG, "citation": [u for _, u in g["sources"]]},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://utiliwatt.com/"},
                  {"@type": "ListItem", "position": 2, "name": "Guides", "item": "https://utiliwatt.com/guides/"},
                  {"@type": "ListItem", "position": 3, "name": g["title"], "item": url}]}]
    else:
        title, desc, main = "Home Battery Guides for Massachusetts — UtiliWatt", "Plain answers on home battery sizing, incentives, storms, solar and equipment for Massachusetts homes.", guides_index_main()
        url = "https://utiliwatt.com/guides/"
        ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Home battery guides for Massachusetts", "url": url,
               "hasPart": [{"@type": "Article", "headline": x["title"], "url": "https://utiliwatt.com/guides/%s.html" % x["slug"]} for x in G.GUIDES]}]
    hdr = _support_chrome(header()).replace('href="index.html#', 'href="../index.html#')
    ft = _support_chrome(site_footer()).replace('href="index.html#', 'href="../index.html#')
    htm = support_page("terms.html")   # same head, scripts and chrome as the support pages
    head, rest = htm.split("<title>", 1)
    rest = rest.split("</title>", 1)[1]
    rest = re.sub(r"(?s)<!--sup-social-->.*?<!--/sup-social-->", "", rest, 1)   # guides carry their own share tags
    rest = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % e(desc), rest, 1)
    rest = rest.replace('<link rel="canonical" href="https://utiliwatt.com/terms.html">',
                        '<link rel="canonical" href="%s">\n<meta property="og:type" content="article"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="https://utiliwatt.com/assets/img/%s">' % (url, e(title), e(desc), url, OG_IMG))
    rest = rest.replace("</head>", "".join('<script type="application/ld+json">%s</script>' % json.dumps(x) for x in ld) + "\n</head>", 1)
    rest = re.sub(r'(?s)<main id="main" tabindex="-1" class="lg">.*</main>', lambda _: '<main id="main" tabindex="-1" class="lg gd">\n%s\n</main>' % main, rest, 1)
    rest = re.sub(r'(?s)<nav class="bbar".*?</nav>\s*', "", rest)
    rest = re.sub(r"(?s)<header .*?</header>", lambda _: hdr.split('<a class="skip"', 1)[1].split("</a>", 1)[1].strip(), rest, 1)
    rest = re.sub(r'(?s)<footer class="ft">.*?</footer>\s*<a class="totop"[^>]*>.*?</a>', lambda _: ft, rest, 1)
    out = head + "<title>%s</title>" % e(title) + rest
    out = relink_city(out).replace('href="index.html#', 'href="../index.html#').replace('href="../../index.html#', 'href="../index.html#')
    out = re.sub(r'(?<=href=")(?=privacy-policy\.html|terms\.html|careers\.html)', "../", out).replace('href="../../', 'href="../').replace('href="guides/"', 'href="./"')
    return out


def NAV(home):
    # V2.1 anchors: Home Backup / How It Works / Incentives / Service Areas / FAQ
    return [(home + "systems", "Home Backup"), ("#how-it-works", "How It Works"), ("#incentives", "Incentives"), ("#communities", "Service Areas"), ("#faq", "FAQ")]


def header(home="#"):
    nav = NAV(home)
    links = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in nav)
    MI = {"Home Backup": "battery", "How It Works": "bolt", "Incentives": "tag", "Service Areas": "pin", "FAQ": "info"}   # Dec 19: phone menu rows carry Dot's icons
    MI["Contact"] = "phone"
    mlinks = "".join(f'<li><a href="{h}">{icon(MI[t], "ic mi")}<span>{t}</span></a></li>' for h, t in nav + [(("#contact" if home in ("#", "../#") else home + "contact"), "Contact")])   # audit Dec 20: city pages have their own #contact
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="hd" id="hd"><div class="wrap hd-in">
 <a class="logo" href="./" aria-label="UtiliWatt home"><img src="assets/brand/utiliwatt-logo.svg" alt="UtiliWatt" width="132" height="32"></a>
 <nav class="dnav" aria-label="Main"><ul>{links}</ul></nav>
 <div class="dact"><a class="btn primary sm" href="#check" data-cta>Check My Incentives</a><a class="btn ghost sm" href="tel:{F.PHONE_TEL}">{icon("phone")}{F.PHONE_TXT}</a></div>
 <button type="button" class="menu-b" id="menu-b" aria-expanded="false" aria-controls="menu"><span class="sr">Menu</span><i class="mb-l" aria-hidden="true"><b></b><b></b></i></button>
</div>
<div class="menu" id="menu" hidden><nav aria-label="Menu"><ul>{mlinks}</ul></nav>
<button type="button" class="btn ghost restart" data-restart><span class="ri">{icon("restart")}</span><span>Start over</span></button></div>
</header>
<nav class="bbar" aria-label="Quick actions">
 <a class="bb-main" href="#check" data-cta>{icon("bolt")}<span>Check My Incentives</span></a>
 <a href="tel:{F.PHONE_TEL}">{icon("phone")}<span>Call</span></a>
 <a href="sms:{F.PHONE_TEL}">{icon("text")}<span>Text</span></a>
</nav>"""


def _date(iso):
    y, m, d = map(int, iso.split("-"))
    return datetime.date(y, m, d).strftime("%b %-d, %Y")


SAID_ELSEWHERE = ("simplest place", "ConnectedSolutions", "selected areas", "your street", "Eversource", "National Grid", "Cape Light", "Municipal", "municipal", "summer performance", "current rate", "current figures")   # said by Installation, the utility fact or the incentives cards (Dec 18: no duplicates)


def _unsaid(text, vals=()):
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
    return [x for x in sents if not any(v in x for v in vals) and not any(k in x for k in SAID_ELSEWHERE)]


REASON_ICON = [   # first match wins: a 48-grid icon for each local reason (Dec 19, Drayton: icons on the city pages)
    (r"seasonal|away", "home"), (r"\bnor.?easter|\bstorm|\bice\b|\bwinter|\bwinds?\b|branch|outage", "storm"), (r"well", "well"), (r"solar", "sun"),
    (r"heat pump|central air|electric heat", "heat"), (r"office|router|wi-?fi", "wifi"), (r"generator", "bolt"),
    (r"panel", "wrench"), (r"garage|wall|placement|water", "garage"), (r"undersea|cable|island", "grid"),
    (r"ferry|timing", "calendar"), (r"size|sized|loads|whole-home|capacity", "battery"),
    (r"building|unit|single|famil|households|homes", "home"), (r"heat|fridge", "fridge"),
    (r"address|qualif|check|numbers|plan|written", "clipboard")]


def _words(t):
    return {w for w in re.findall(r"[a-z']+", t.lower()) if len(w) > 3}


def _reasons(c, said, vals=()):
    """The city's own reasons, minus any that repeat the intro, the local paragraph, a listed fact or another block."""
    out, seen = [], [_words(x) for x in said]
    for r in c.get("reasons", []):
        if not _unsaid(r) or any(re.sub(r"\D", "", v)[:3] and re.sub(r"\D", "", v)[:3] in re.sub(r"\D", "", r) for v in vals):
            continue                  # names a program, a utility, another block's point or a listed figure
        w = _words(r)
        if any(len(w & x) >= max(2, 0.5 * len(w)) for x in seen):
            continue
        seen.append(w)
        ic = next((i for pat, i in REASON_ICON if re.search(pat, r, re.I)), "check")
        out.append((ic, r))
    return out


def _place(region):
    r = re.sub(r"^(in|on the|on) ", "", region)
    if "our base" in r:
        return "Next door to our East Bridgewater base"
    return r[:1].upper() + r[1:]


def city_local(c):
    """Dec 19 premium: the town's story on the left (intro, the local paragraph, its own reasons with icons) and an
    at-a-glance card on the right (utility, where it is, recorded facts). Nothing here repeats another block."""
    facts = c.get("facts", [])
    vals = [v.replace("about ", "") for _, v in facts]
    keep = _unsaid(c["local"], vals)
    local = " ".join(keep)
    intro = " ".join(_unsaid(c["intro"])) or re.split(r"(?<=[.!?])\s+", c["intro"])[0]
    # the opening sentence may have been dropped (it named the utility or the program): the next must still stand alone
    intro = re.sub(r"^It\u2019s |^It's ", c["name"] + " is ", intro)
    intro = re.sub(r"^Most are ", "Most homes in %s are " % c["name"], intro)
    rs = _reasons(c, [intro, local] + [k + " " + v for k, v in facts], [v for _, v in facts])
    tips = ([(next((i for pat, i in REASON_ICON if re.search(pat, local, re.I)), "check"), local)] if local else []) + rs
    rl = "".join(f'<li><span class="lc-ri">{icon(ic)}</span><span>{e(t)}</span></li>' for ic, t in tips)
    why = f'<div class="lc-why"><h3>Good to know in {e(c["name"])}</h3><ul>{rl}</ul></div>' if tips else ""
    fi = {"Owner-occupied homes (Census)": "home", "Households (Census)": "people", "Home solar systems on record (MA SMART list)": "sun"}
    rows = [("bolt", "Electric utility", c["utility"]), ("pin", "Location", _place(c["region"]))] + [(fi.get(k, "info"), k, v) for k, v in facts]
    gl = "".join(f'<div><dt><span class="lc-gi">{icon(ic)}</span>{e(k)}</dt><dd>{e(v)}</dd></div>' for ic, k, v in rows)
    return f"""<section class="blk" id="local" aria-labelledby="h-local">
<div class="wrap">
 <div class="lc">
  <div class="lc-m">
   <p class="lc-k">{icon("pin")}<span>{e(c["name"])}, Massachusetts</span></p>
   <h2 id="h-local">About {e(c["name"])}</h2>
   <p class="sub">{e(intro)}</p>
   {why}
  </div>
  <aside class="lc-g" aria-label="{e(c["name"])} at a glance">
   <h3>At a glance</h3>
   <dl>{gl}</dl>
   <a class="btn primary lc-cta" href="#check" data-cta>Check your address</a>
  </aside>
 </div>
</div></section>"""


def city_programs(c):
    """The city's program cards, from the city record (GG 351-town matrix overlay). Held or unverified: no figure."""
    src = c.get("src_url"); vd = _date(c["src_date"]) if c.get("src_date") else F.VERIFIED
    util = c["utility"].split(" (")[0]
    base = programs()[1]
    cards = []
    if c["program"] == "csplus":
        if c.get("pending") or c.get("hold") or not c.get("up"):
            amt, basis = "Rate confirmed during your address check", "Summer performance payments; we confirm the current terms before any numbers"
        else:
            amt = "Up to %s rebate, plus %s/kW per summer" % (c["up"], c["rate"])
            basis = "The rebate follows program terms. Summer payments follow the average power your battery delivers during events."
            amt = dated(e(amt), until(c), "%s/kW per summer" % e(c["rate"]))              # the one-time part ends on its own day, the summer pay stays
            basis = dated("The rebate follows program terms. ", until(c)) + "Summer payments follow the average power your battery delivers during events."
        dl = ""   # owner decision Dec 18: no deadline notice on the public site
        cards.append(dict(id="csplus", name="ConnectedSolutions+", amt=amt, geo="Selected %s areas of %s" % (util, c["name"]), basis=basis, dl=dl,
                          src=src, lab=util, vd=vd, exp=SUMMER_TO, html=True, nosrc=bool(c.get("pending") or c.get("hold"))))
        geo2 = "%s addresses outside the selected areas" % c["name"]
        if c.get("hold") or not c.get("pending"):   # GG, Dec 20: hold towns (no CS+ figure) still show the base program outside the selected areas
          cards.append(dict(id="cs", name=base["name"], amt=base["amount"], geo=geo2, basis=base["basis"], dl="", src=base["source"], lab=base["src_label"], vd=base["verified"], exp=None))
    elif c.get("pending") or c.get("hold"):   # unverified town (GG matrix): the program by name, no figure, the address decides
        cards.append(dict(id="cs", name=base["name"], amt="Program and amount confirmed for your address", geo=("%s electric customers in %s" % (c["grid"], c["name"])) if c.get("grid") else "Depends on the utility at your address in %s" % c["name"],
                          basis="Your utility and the program administrator confirm eligibility", dl="", src=base["source"], lab=base["src_label"], vd=base["verified"], exp=None, nosrc=True))
    else:
        cards.append(dict(id="cs", name=base["name"], amt=base["amount"], geo="%s electric customers in %s" % (util, c["name"]), basis=base["basis"], dl="",
                          src=src or base["source"], lab=util, vd=vd, exp=None))
    li = "".join(f"""<li class="pg unv" data-prog="{p["id"]}"{(' data-expires="%s"' % p["exp"]) if p["exp"] else ""}>
 <h3>{e(p["name"])}</h3><p class="amt">{p["amt"] if p.get("html") else e(p["amt"])}</p>
 <dl><div><dt>Where</dt><dd>{e(p["geo"])}</dd></div><div><dt>Based on</dt><dd>{p["basis"] if p.get("html") else e(p["basis"])}</dd></div>{p["dl"]}
 {"" if p.get("nosrc") else f'<div><dt>Source</dt><dd><a href="{e(p["src"])}" rel="noopener" target="_blank">{e(p["lab"])}<span class="sr"> (opens in a new tab)</span></a>, verified {e(p["vd"])}</dd></div>'}</dl>
 <p class="pg-pend" hidden>{PEND}</p>
</li>""" for p in cards)
    return f"""<section class="blk" id="incentives" aria-labelledby="h-inc">
<div class="wrap">
 <h2 id="h-inc">Battery incentives in {e(c["name"])}</h2>
 <p class="sub">{INC_SUB if len(cards) > 1 else INC_SUB.split(". ", 1)[1]}</p>
 {rail("programs", "Programs", li, "pgs" + (" pgs-1" if len(cards) == 1 else ""))}
 {inc_checked(c)}
</div></section>"""


def relink_city(htm):
    """City pages live one folder down: point shared files at the site root. An FAQ link to a section the city page
    does not carry goes to that section on the home page (Dot, Dec 18)."""
    htm = re.sub(r'class="qa-to" href="#([\w-]+)"', lambda m: m.group(0) if ('id="%s"' % m.group(1)) in htm else 'class="qa-to" href="../#%s"' % m.group(1), htm)
    htm = re.sub(r'(?<=["\s,])(assets/|favicon\.ico|apple-touch-icon\.png|site\.webmanifest|privacy-policy\.html|terms\.html|careers\.html)', r"../\1", htm)
    return htm.replace('href="./"', 'href="../"')


def page(made, city=None):
    css = (HERE / "style.css").read_text()
    js_cfg = {"mode": "fixture" if MODE == "staging" else "live", "api": "" if OFFLINE else (API_BASE or "/v1"), "offline": OFFLINE, "build": MODE, "root": "../" if city else "",
              "loads": [[k, lab, ic] for k, ic, lab in C.LOADS], "medical": C.MEDICAL, "dg": D.states_json(), "seasons": C.SEASON_KEYS,
              "contact": {"tel": F.PHONE_TEL, "txt": F.PHONE_TXT, "email": F.EMAIL}, "flow": FLOW}
    robots = '<meta name="robots" content="noindex,nofollow">' if MODE == "staging" else ""
    ribbon = '<div class="ribbon" role="note">STAGING · SYNTHETIC DATA · not for customers</div>' if MODE == "staging" else ""
    url = "https://utiliwatt.com/" + ("cities/%s.html" % city["slug"] if city else "")
    ld = {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": "https://utiliwatt.com/#business", "name": "UtiliWatt", "url": "https://utiliwatt.com/",
          "telephone": F.PHONE_LD, "email": F.EMAIL, "address": F.bases_schema(),
          "areaServed": ({"@type": "City", "name": city["name"] + ", MA"} if city else "Massachusetts"),
          "sameAs": [u for _, u in F.SOCIAL] + ([RV.PROFILE["url"]] if RV.PROFILE else [])}
    for k, lbl, val in CR.filled("ld"):   # prepared slots; nothing is added until the documents exist
        if k == "legal_name":
            ld["legalName"] = val
        else:
            ld.setdefault("identifier", []).append({"@type": "PropertyValue", "name": lbl, "value": val})
    if city:
        title = "Home Battery Backup in %s, MA — UtiliWatt" % city["name"]
        desc = "Home battery backup for %s homes. Check the incentives for your address and keep the essentials running in an outage. Call %s." % (city["name"], F.PHONE_TXT)
        ogd = desc
        body = "\n".join([b01(made, h1="Home battery backup in %s." % city["name"],
                                lead="Power goes out. Your life goes on. Automatic battery backup for %s homes, with or without solar." % city["name"]),
                           city_local(city), b03(), city_programs(city), b08(), b11(city)])
        foot, hdr = b12(home="../#"), header(home="../#")
    else:
        title = "UtiliWatt — Home Battery Backup in Massachusetts"
        desc = "Automatic home battery backup for Massachusetts homeowners. Keep the essentials running, with or without solar. Check the incentives for your address."
        ogd = "Power goes out. Your life goes on. Automatic home battery backup for Massachusetts homeowners."
        body = "\n".join([b01(made), b02(), b03(), b04(), b05(made), b06(made), b07(), b08(), b09(), b09o(), b10r(), b10g(), b11()])
        foot, hdr = b12(), header()
    htm = f"""<!doctype html>
<html lang="en" class="{MODE}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{robots}
<meta property="og:type" content="website"><meta property="og:site_name" content="UtiliWatt">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(ogd)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://utiliwatt.com/assets/img/{OG_IMG}">
<meta name="theme-color" content="#09283E">
<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" href="assets/brand/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" as="image" type="image/webp" href="assets/img/{HERO_FILES["mobile"][0]}.webp" media="(max-width: 599px)" fetchpriority="high">
<link rel="preload" as="font" type="font/woff2" href="assets/fonts/manrope-latin.woff2" crossorigin>
<link rel="stylesheet" href="assets/{CSS_FILE}">
<script type="application/ld+json">{json.dumps(ld)}</script>
</head>
<body>
{sprite()}
{ribbon}
{hdr}
<main id="main" tabindex="-1">
{body}
</main>
{foot}
<div class="dlg" id="dlg-restart" role="alertdialog" aria-modal="true" aria-labelledby="dlg-t" aria-describedby="dlg-d" hidden>
 <div class="dlg-in"><h2 id="dlg-t">Start over?</h2><p id="dlg-d">This clears your address and answers on this device. You can’t undo it.</p>
 <div class="row1"><button type="button" class="btn ghost" data-dlg="no">Keep my answers</button><button type="button" class="btn danger" data-dlg="yes">Start over</button></div></div>
</div>
<script>window.UW={json.dumps(js_cfg)};window.UW.programs={json.dumps(programs())};</script>
<script src="assets/app.js" defer></script>
</body></html>"""
    return relink_city(htm) if city else htm


def finish_heads():
    """SEO audit (Dec 20): every indexable page carries the same share block (site name, image size and alt, Twitter
    card), and structured data writes the phone one way."""
    alt = "UtiliWatt home battery backup for Massachusetts homeowners"
    for f in OUT.rglob("*.html"):
        if "fixtures" in f.parts: continue
        h = f.read_text(); o = h
        m = re.search(r'<meta property="og:image" content="([^"]+)">', h)
        if m:
            add = ""
            if 'og:site_name' not in h: add += '<meta property="og:site_name" content="UtiliWatt">'
            if 'og:image:width' not in h: add += '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            if 'og:image:alt' not in h: add += '<meta property="og:image:alt" content="%s">' % alt
            if 'twitter:card' not in h: add += '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="%s">' % m.group(1)
            h = h.replace(m.group(0), m.group(0) + add, 1)
        h = re.sub(r'(?s)(<script type="application/ld\+json">)(.*?)(</script>)', lambda x: x.group(1) + x.group(2).replace("+1-781-375-1507", "+17813751507") + x.group(3), h)
        if MODE == "production":   # no internal notes or names in shipped markup
            h = re.sub(r"(?s)(<style[^>]*>)(.*?)(</style>)", lambda x: x.group(1) + re.sub(r"(?s)/\*.*?\*/", "", x.group(2)) + x.group(3), h)
            h = re.sub(r"(?s)<!--(?!\[).*?-->", "", h)
        if h != o: f.write_text(h)


def _with_css(htm):
    m = re.search(r'<link rel="stylesheet" href="[^"]*%s">' % re.escape(CSS_FILE), htm)
    return htm.replace(m.group(0), "<style>%s</style>" % CSS_TEXT, 1) if m else htm


def guard_text(htm, label):
    """Copy and claim rules shared by every public page (landing, city, guides)."""
    htm = _with_css(htm)   # the stylesheet is now a linked file: gate the page as it renders, CSS included
    EQ.leak_guard(htm)
    txt = re.sub(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]+", "data:", htm)   # embedded art bytes are not copy
    for bad in ("857", "BYD", "LinkedIn", "tvwatch", "TVWatch", "Nextdoor", "$400"):   # Dec 19: YouTube @utiliwatt approved; @tvwatch is not ours
        assert bad not in txt, "banned content in %s: %s" % (label, bad)
    assert not re.search(r"(?i)\b(authori[sz]ed|certified|official) (dealer|partner|installer|reseller)\b", re.sub(r"<[^>]+>", " ", htm)), "no manufacturer affiliation claimed: " + label
    assert not re.search(r"(?i)\b(?:dec(?:ember)?\.?\s*31|12/31)\b|2026-12-31", txt), "owner decision: no year-end deadline on the public site: " + label
    ol = re.search(r'(?s)<section[^>]*id="own-or-lease".*?</section>', htm)
    rest = htm.replace(ol.group(0), "") if ol else htm
    rest = re.sub(r'<a class="qa-to" href="(?:\.\./|index\.html)?#own-or-lease">Own it or lease it</a>', "", rest)   # the FAQ's link to the section, by name
    lease_hits = re.findall(r"(?i)\b(?:rent|rental|rentals|renting|lease|leases|leased|leasing|lessee|lessor|escalator)\b", re.sub(r"<[^>]+>", " ", rest))
    assert not lease_hits, "owner directive: lease wording only inside Own it or lease it (%s): %s" % (label, lease_hits)
    if ol:   # GG verdicts, Dec 20: lease shown as not available; no provider, price or incentive-recipient claim; HEAT educational
        olt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", ol.group(0)))
        assert "Not yet available through UtiliWatt" in olt and "not from UtiliWatt" in olt and "subject to loan approval" in olt, "own-or-lease disclaimers: " + label
        assert not re.search(r"(?i)palmetto|lightreach|sunrun|tesla lease|per month|/mo\b|\$\d[\d,]*\s*(?:a|per)\s*month|escalator|\\brent\\b", olt), "own-or-lease: no provider or lease price: " + label
        assert not re.search(r"(?i)(?:receives?|keeps?|gets?|paid to)\b[^.]*\b(?:incentive|ConnectedSolutions|payment)[^.]*\blease", olt), "own-or-lease: who receives incentives under a lease is unverified: " + label
        assert F.HEAT_TERM_OTHER in olt and F.HEAT_SOURCE in ol.group(0), "HEAT: both terms and the source, never a universal 7-year term: " + label
        assert not re.search(r"(?i)\b(?:we|UtiliWatt) (?:offer|provide|arrange)s? (?:the )?HEAT", olt), "the lender makes the HEAT Loan, not UtiliWatt: " + label
    assert "HEAT" not in re.sub(r"<[^>]+>", " ", rest), "HEAT Loan mentioned outside Own it or lease it: " + label
    new_hits = re.findall(r"(?i)\b(?:newly|brand[- ]new|launch(?:ed|ing)?|(?:a|our|young|small) start-?up|start-?up (?:company|business|team)|just (?:opened|started|launched)|recently (?:founded|opened|started)|(?:founded|established|since) (?:in )?(?:19|20)\d\d|new (?:company|business|team|installer|crew|venture|to (?:this|the (?:industry|area|business)))|first (?:year|project|install(?:ation)?|customers?|clients?)|getting started|grand opening)\b", re.sub(r"<[^>]+>", " ", htm))
    assert not new_hits, "owner directive: never present UtiliWatt as new (%s): %s" % (label, new_hits)
    any_home = re.findall(r"(?i)\bany (?:homes?|houses?)\b|\bevery home\b(?! batter)|\ball (?:homes|houses)\b", re.sub(r"<[^>]+>", " ", htm))
    assert not any_home, "owner, Dec 19: with or without solar, but only where the home can take a battery; never 'any home' (%s): %s" % (label, any_home)
    vis = re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(style|script)[^>]*>.*?</\1>", " ", txt))
    for k, pat in CR.CLAIM_PATTERNS.items():   # owner: invent nothing until the company documents exist
        if not CR.CREDS[k]:
            assert not re.search(pat, vis), "credential claimed without a document (%s) in %s" % (k, label)
    assert CR.AWAITING not in htm.lower(), "the 'awaiting document' tag is an internal build reminder, never public copy: " + label
    assert not re.search(r'(?i)<section[^>]*id="[^"]*(?:safety|credential)', htm) and not re.search(r"(?i)<h2[^>]*>[^<]*(?:safety|credential)", htm), "no standalone Safety & Credentials section until the documents exist: " + label
    if not CR.any_filled():
        assert "ft-cred" not in htm.split("</style>")[-1] and "legalName" not in htm and '"identifier"' not in htm, "empty credential slots must render nothing: " + label
    for m in re.finditer(r"(?i)licens", re.sub(r"<[^>]+>", " ", re.sub(r'<p class="ft-cred">.*?</p>', "", htm, flags=re.S))):   # GG Dec 18: only the independent installer may be called licensed
        ctx = re.sub(r"<[^>]+>", " ", re.sub(r'<p class="ft-cred">.*?</p>', "", htm, flags=re.S))[max(0, m.start() - 40):m.start()]
        assert ("independent" in ctx or "electrician\u2019s" in ctx) and "UtiliWatt" not in ctx and "we " not in ctx.lower() and "our " not in ctx.lower(), "GATE: 'licensed' must describe only the independent installing contractor: ..." + ctx
    if MODE == "production":
        assert "fixtures/" not in htm and "STAGING" not in htm, label


def guard_guide(htm, label):
    guard_text(htm, label)
    body = re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(style|script)[^>]*>.*?</\1>", " ", htm))
    amounts = {a.rstrip(",") for a in re.findall(r"\$[\d,]+", body)}
    assert amounts <= {F.BASE_RATE, F.CSPLUS_RATE, F.CSPLUS_MAX_UP}, "guides: only the approved program figures (%s): %s" % (label, amounts)
    assert not re.search(r"(?i)\b25D\b|30\s?%|tax credit", body), "guides: no federal tax-credit claim until an IRS source is captured: " + label
    assert not re.search(r"(?i)\b(SolarEdge|Generac|LG Chem)\b", body), "guides: the five brands only: " + label
    assert "fixtures/" not in htm and "app.js" not in htm, "guides carry no form or fixtures: " + label


def guard(htm, label):
    htm = _with_css(htm)   # the stylesheet is now a linked file: gate the page as it renders, CSS included
    EQ.leak_guard(htm)
    txt = re.sub(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]+", "data:", htm)   # embedded art bytes are not copy
    for bad in ("857", "BYD", "LinkedIn", "tvwatch", "TVWatch", "Nextdoor", "$400"):   # Dec 19: YouTube @utiliwatt approved; @tvwatch is not ours
        assert bad not in txt, "banned content in %s: %s" % (label, bad)
    assert 'class="pend"' not in htm and "GG approval" not in htm, "staging approval marks must not be in markup: " + label
    for stem, _, _ in HERO_FILES.values():
        assert "assets/img/%s.webp" % stem in htm, label
    assert not re.search(r"UtiliWatt_Hero_\w+_v2\.", htm), "superseded hero V2 must not be served: " + label
    assert "section-" not in htm and "sea-img" not in htm, "withdrawn season photos must not be served: " + label
    assert "hero-night-comfort" not in htm, "superseded hero set must not be served: " + label
    assert "garage-" not in htm and "install-garage" not in htm, "withdrawn garage scene must not be served: " + label
    assert "install-exterior-v2" not in htm and "plan-box" not in htm, "superseded installation art must not be served: " + label
    assert htm.count('id="dg"') == 1 and 'class="dg"' not in htm and htm.count("@keyframes dg-run") == 1 and "uw-current" not in htm, "exactly one animated energy graphic (Dec 19 premium scene): " + label
    assert "RealWinter" not in htm and "Winter_" not in htm, "failed winter scene must not be served: " + label
    assert htm.count('class="br"') in (0, 5) and 'target="_blank"' not in htm.split('id="systems"')[-1].split("</section>")[0], "brand cards: five, no click-out: " + label
    assert htm.count("<form") == 1, "one form per landing document: " + label
    hero = re.search(r'(?s)<section class="hero" id="top-hero".*?</section>', htm)
    assert htm.count('autocomplete="street-address"') == 1 and hero and 'autocomplete="street-address"' in hero.group(0) and "<form" in hero.group(0), \
        "Drayton, Dec 18: the hero form is the ONLY address check; elsewhere only slim buttons back to it: " + label
    assert not re.search(r"(?i)find out what your home qualifies", htm), "the repeated check block must not return: " + label
    # Drayton, Dec 19: the Commitments section stays OUT for good (it adds obligations, not value). Dot's S09 copy is not used.
    assert not re.search(r"(?i)what you can expect from us|id=\"commitments\"|class=\"cm[- ]", htm), "owner decision: no Commitments section: " + label
    if 'id="systems"' in htm:   # owner decision (Dec 18): the five manufacturer cards ship with their photos, Dot's rules kept
        sysm = re.search(r'(?s)<section[^>]*id="systems".*?</section>', htm).group(0)
        assert sysm.count('class="br-p"') == 5, "five brand cards, each with its photo: " + label
        assert not re.search(r'(?s)<a\b[^>]*>(?:(?!</a>).)*class="br-p"', sysm), "brand photos never link off-site: " + label
        assert not re.search(r"(?i)\b(authori[sz]ed|certified|official) (dealer|partner|installer|reseller)\b", re.sub(r"<[^>]+>", " ", htm)), "no manufacturer affiliation claimed: " + label
    assert not re.search(r"(?i)\b(?:dec(?:ember)?\.?\s*31|12/31)\b|2026-12-31", txt), "owner decision: no year-end deadline on the public site: " + label
    guard_text(htm, label)   # shared copy rules, incl. lease wording scoped to Own it or lease it (Dec 20)
    new_hits = re.findall(r"(?i)\b(?:newly|brand[- ]new|launch(?:ed|ing)?|(?:a|our|young|small) start-?up|start-?up (?:company|business|team)|just (?:opened|started|launched)|recently (?:founded|opened|started)|(?:founded|established|since) (?:in )?(?:19|20)\d\d|new (?:company|business|team|installer|crew|venture|to (?:this|the (?:industry|area|business)))|first (?:year|project|install(?:ation)?|customers?|clients?)|getting started|grand opening)\b", re.sub(r"<[^>]+>", " ", htm))
    assert not new_hits, "owner directive: never present UtiliWatt as new (%s): %s" % (label, new_hits)
    any_home = re.findall(r"(?i)\bany (?:homes?|houses?)\b|\bevery home\b(?! batter)|\ball (?:homes|houses)\b", re.sub(r"<[^>]+>", " ", htm))
    assert not any_home, "owner, Dec 19: with or without solar, but only where the home can take a battery; never 'any home' (%s): %s" % (label, any_home)
    vis = re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(style|script)[^>]*>.*?</\1>", " ", txt))
    for k, pat in CR.CLAIM_PATTERNS.items():   # owner: invent nothing until the company documents exist
        if not CR.CREDS[k]:
            assert not re.search(pat, vis), "credential claimed without a document (%s) in %s" % (k, label)
    assert CR.AWAITING not in htm.lower(), "the 'awaiting document' tag is an internal build reminder, never public copy: " + label
    assert not re.search(r'(?i)<section[^>]*id="[^"]*(?:safety|credential)', htm) and not re.search(r"(?i)<h2[^>]*>[^<]*(?:safety|credential)", htm), "no standalone Safety & Credentials section until the documents exist: " + label
    if not CR.any_filled():
        assert "ft-cred" not in htm.split("</style>")[-1] and "legalName" not in htm and '"identifier"' not in htm, "empty credential slots must render nothing: " + label
    for m in re.finditer(r"(?i)licens", re.sub(r"<[^>]+>", " ", re.sub(r'<p class="ft-cred">.*?</p>', "", htm, flags=re.S))):   # GG Dec 18: only the independent installer may be called licensed
        ctx = re.sub(r"<[^>]+>", " ", re.sub(r'<p class="ft-cred">.*?</p>', "", htm, flags=re.S))[max(0, m.start() - 40):m.start()]
        assert ("independent" in ctx or "electrician\u2019s" in ctx) and "UtiliWatt" not in ctx and "we " not in ctx.lower() and "our " not in ctx.lower(), "GATE: 'licensed' must describe only the independent installing contractor: ..." + ctx
    assert "mask-image" in htm and "setInterval" not in htm and "autoplay" not in htm.lower(), "carousels: dissolving edges, user-controlled only: " + label
    if MODE == "production":
        assert "fixtures/" not in htm and "STAGING" not in htm, label


def manifest(root):
    """The one web app manifest. `root` is the path from the manifest's folder back to the site root, so both copies
    describe the same app (same id, start_url and scope) with icons that resolve next to them."""
    icons = [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
             {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
             {"src": "icon-maskable-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
             {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]
    return json.dumps({"id": root or "./", "name": "UtiliWatt", "short_name": "UtiliWatt",
                       "description": "Home battery backup for Massachusetts homes.",
                       "start_url": root or "./", "scope": root or "./", "display": "standalone",
                       "theme_color": "#09283E", "background_color": "#FFFFFF", "lang": "en-US", "dir": "ltr",
                       "icons": icons}, indent=1) + "\n"


# Service worker: makes the app installable everywhere and keeps the last pages readable offline. Same-origin GET
# only, network first; it never caches API calls, fixtures, form posts or anything with a query string (no personal data).
SW = """/* UtiliWatt service worker, cache __V__ */
'use strict';
var CACHE = 'uw-__V__';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (ev) {
  ev.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (ev) {
  var r = ev.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== self.location.origin || u.search || /\/(api|fixtures)\//.test(u.pathname)) return;
  ev.respondWith(fetch(r).then(function (res) {
    if (res.ok && res.type === 'basic') { var c = res.clone(); caches.open(CACHE).then(function (k) { k.put(r, c); }); }
    return res;
  }, function () {
    return caches.match(r).then(function (hit) { return hit || (r.mode === 'navigate' ? caches.match(new URL('./', self.registration.scope).href) : Response.error()); });
  }));
});
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets" / "img").mkdir(parents=True)
    # Preserve baseline routes untouched (15 city URLs, support documents) until the pattern is approved for propagation.
    for p in (["cities"] if CITY_MODE == "pkg21" else []) + ["favicon.ico", "favicon.svg", "apple-touch-icon.png",
              "icon-192.png", "icon-512.png", "site.webmanifest", "assets/brand", "assets/img/og-social-1200x630.png"]:
        s = LIVE / p
        (shutil.copytree if s.is_dir() else shutil.copy2)(s, OUT / p)
    # favicon rework (GG review, Dec 18): thinner W, legible at 16/32px; generated by tools/favicon_make.py into src/brand
    FAV = HERE / "brand"
    for n in ("favicon.ico", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "icon-maskable-192.png", "icon-maskable-512.png", "favicon.svg"):
        shutil.copy2(FAV / n, OUT / n)
    for n in ("favicon.ico", "favicon.svg", "apple-touch-icon.png", "favicon-16.png", "favicon-32.png", "favicon-48.png", "icon-192.png", "icon-512.png",
              "icon-maskable-192.png", "icon-maskable-512.png"):
        shutil.copy2(FAV / n, OUT / "assets" / "brand" / n)
    # installable web app (GG, Dec 18: like the previous version, which Drayton installed on his phone)
    shutil.copytree(HERE / "vendor" / "fonts", OUT / "assets" / "fonts", ignore=shutil.ignore_patterns("*.css"))
    (OUT / "site.webmanifest").write_text(manifest(""))
    (OUT / "assets" / "brand" / "site.webmanifest").write_text(manifest("../../"))   # privacy, terms and 404 link this one
    (OUT / "sw.js").write_text(SW.replace("__V__", hashlib.sha256((HERE / "app.js").read_bytes() + (HERE / "style.css").read_bytes()).hexdigest()[:12]))
    shutil.copy2(HERE / "vendor" / "og" / "og-social-1200x630.png", OUT / "assets" / "img" / "og-social-1200x630.png")   # Dot's definitive share image (Dec 18)
    # Speed (Dec 20): the share tags point at a JPEG copy of the same image (q86, ~70 KB instead of ~600 KB); the PNG stays for old shares
    from PIL import Image as _Im
    _Im.open(HERE / "vendor" / "og" / "og-social-1200x630.png").convert("RGB").save(OUT / "assets" / "img" / OG_IMG, "JPEG", quality=86, optimize=True, progressive=True)
    from PIL import Image as _Im
    for n in seasons_files():   # Dot's twelve seasonal illustrations (sources hash-verified above)
        (OUT / n).parent.mkdir(parents=True, exist_ok=True)
        if n.endswith(".webp"):   # Speed (Dec 20): re-encoded at WebP q82, method 6 (~20% smaller, no visible change)
            _Im.open(SEASONS_DIR / n).save(OUT / n, "WEBP", quality=82, method=6)
        else:
            shutil.copy2(SEASONS_DIR / n, OUT / n)
    made = build_images()
    import json as _j
    (OUT / "assets" / "img" / "hero-proof.json").write_text(_j.dumps({"sha256": made["_hero_proof"], "battery_box": HERO_BATTERY, "files": HERO_FILES}, indent=1)) if MODE == "staging" else None
    js = (HERE / "app.js").read_text()
    if MODE == "production":   # audit Dec 20: no internal notes or names in the shipped script
        js = re.sub(r"(?s)(^|(?<=\s))/\*.*?\*/", "", js)
        js = re.sub(r"(?m)^\s*//[^\n]*\n", "", js)
        js = re.sub(r"(?m)[ \t]{2,}//[^\n]*$", "", js)
    (OUT / "assets" / "app.js").write_text(js)
    (OUT / "assets" / CSS_FILE).write_text(CSS_TEXT)
    (OUT / "assets" / "utiliwatt.vcf").write_bytes(vcard().encode("utf-8"))
    if MODE == "staging":
        shutil.copytree(HERE / "fixtures", OUT / "fixtures")
        (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    else:
        assert not (OUT / "fixtures").exists()
    htm = page(made)
    guard(htm, "index")
    assert (OUT / "assets/img" / OG_IMG).exists(), "og:image file missing"
    (OUT / "index.html").write_text(htm)
    for fn in ("privacy-policy.html", "terms.html", "careers.html", "404.html"):   # Dec 19: the support pages share the site's template
        sp = support_page(fn)
        if fn == "privacy-policy.html":
            guard_text(sp, fn)   # Dec 20: the new privacy text gets the same copy gate (Terms stays verbatim from the approved live file: "licensors")
        if fn == "careers.html":
            guard_text(sp, "careers")
            ct = re.sub(r"<[^>]+>", " ", sp.split('<main')[1])
            assert "No current openings" in ct and 'id="ca-form"' in sp and not re.search(r"(?i)benefit|salary|\$\d|apply now|our team of|hiring|join our team|open positions? (?:in|for)\b", ct), "careers: honest talent-network form; no invented roles, pay or benefits"
            if MODE == "production":
                assert "CA-STAGE1" not in sp and 'data-mode="live"' in sp and API_BASE + '"' in sp, "careers: production posts to the live API, no staging stub"
        (OUT / fn).write_text(sp)
    if CITY_MODE == "v2":
        (OUT / "cities").mkdir()
        for c in CITIES:
            ch = page(made, c)
            guard(ch, c["slug"])
            if c.get("hold") or c.get("pending"):
                assert not re.search(r"\$(?!275/kW)\d", ch.split('id="incentives"')[1].split("</section>")[0]), "held/pending city shows a figure: " + c["slug"]
            (OUT / "cities" / ("%s.html" % c["slug"])).write_text(ch)
        print("cities", CITY_MODE, len(CITIES), "pages")
    (OUT / "guides").mkdir()
    for g in G.GUIDES + [None]:
        gh = guide_page(g)
        guard_guide(gh, "guide " + (g["slug"] if g else "index"))
        (OUT / "guides" / ("%s.html" % g["slug"] if g else "index.html")).write_text(gh)
    print("guides", len(G.GUIDES), "pages + index")
    finish_heads()
    if MODE == "production":   # the live site serves both today: a publish must not drop them (Dec 19)
        # SEO (Dec 20): lastmod is the date each page's content last changed, kept in src/sitemap-dates.json (commit it
        # after a production build), not the build date, so search engines see a real change only when there is one.
        today = datetime.date.today().isoformat()
        dfile = HERE / "sitemap-dates.json"
        known = json.loads(dfile.read_text()) if dfile.exists() else {}
        pages = [""] + ["privacy-policy.html", "terms.html", "careers.html"] + (["cities/%s.html" % c["slug"] for c in CITIES] if CITY_MODE == "v2" else []) \
            + ["guides/"] + ["guides/%s.html" % g["slug"] for g in G.GUIDES]
        urls, newk = [], {}
        for u in pages:
            f = OUT / (u + "index.html" if u.endswith("/") or not u else u)
            assert f.is_file(), "sitemap points at a missing page: " + u
            body = re.sub(r'<link rel="stylesheet" href="[^"]*style\.[0-9a-f]+\.css">', "", f.read_text())   # a style-only change is not a content change
            h = hashlib.sha256(body.encode()).hexdigest()[:16]
            old = known.get(u) or {}
            d = old.get("date") if old.get("sha") == h else today
            newk[u] = {"sha": h, "date": d}; urls.append((u, d))
        dfile.write_text(json.dumps(newk, indent=1, sort_keys=True) + "\n")
        (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                         + "".join("  <url><loc>https://utiliwatt.com/%s</loc><lastmod>%s</lastmod></url>\n" % (u, d) for u, d in urls) + "</urlset>\n")
        (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: https://utiliwatt.com/sitemap.xml\n")
        (OUT / "CNAME").write_text("utiliwatt.com\n")   # GitHub Pages custom domain, as in the live repository
        (OUT / ".nojekyll").write_text("")
        print("sitemap", len(urls), "urls")
        # Clean public addresses (Cloudflare migration, Dec 20): Cloudflare Pages answers /x.html with a redirect to /x, and
        # GitHub Pages serves /x as x.html, so canonical, og:url, JSON-LD and the sitemap name /x (index.html -> folder).
        # Relative links between pages stay as they are (they work on both hosts and in the local gates).
        clean = lambda m: "https://utiliwatt.com/" + m.group(1) + ("" if m.group(2) == "index" else m.group(2))
        n_clean = 0
        for f in list(OUT.rglob("*.html")) + [OUT / "sitemap.xml"]:
            if "fixtures" in f.parts: continue
            t0 = f.read_text(); t1 = re.sub(r"https://utiliwatt\.com/((?:[a-z0-9-]+/)*)([a-z0-9-]+)\.html", clean, t0)
            if t1 != t0:
                f.write_text(t1); n_clean += 1
        left = [str(f.relative_to(OUT)) for f in list(OUT.rglob("*.html")) + [OUT / "sitemap.xml"]
                if "fixtures" not in f.parts and re.search(r"https://utiliwatt\.com/[^\"'<\s]*\.html", f.read_text())]
        assert not left, "clean-URL guard: absolute .html address left in %s" % left[:3]
        print("clean public addresses in", n_clean, "files")
    aw = [k for k, v in CR.status().items() if v == CR.AWAITING]
    if aw:
        print("credential slots (internal): %s: %s" % (CR.AWAITING, ", ".join(aw)))
    # installable everywhere (GG PWA close-out): every page links a manifest that exists and resolves to the one app
    for f in OUT.rglob("*.html"):
        if "fixtures" in f.parts: continue
        h = f.read_text(); m = re.search(r'<link rel="manifest" href="([^"]+)"', h)
        assert m, "PWA guard: no manifest link in %s" % f.relative_to(OUT)
        t = (OUT / m.group(1).lstrip("/")) if m.group(1).startswith("/") else (f.parent / m.group(1))
        assert t.resolve().is_file() and json.loads(t.read_text())["name"] == "UtiliWatt", "PWA guard: bad manifest %s in %s" % (m.group(1), f.relative_to(OUT))
        assert 'name="theme-color" content="#09283E"' in h, "PWA guard: theme-color missing in %s" % f.relative_to(OUT)
    print("built", MODE, OUT / "index.html", len(htm.encode()), "bytes", hashlib.sha256(htm.encode()).hexdigest()[:16])


if __name__ == "__main__":
    main()
