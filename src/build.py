"""UtiliWatt v2 homepage prototype (staging). usage: python3 build.py [staging|production]

staging     -> out/staging/   fixtures bundled, noindex, 'STAGING · SYNTHETIC DATA' ribbon, API mode = fixture
production  -> out/production/ refuses to build unless UW_API_BASE (https, Codex) is set; no fixtures copied,
               API mode = live. (Nothing is deployed from here: GG publishes.)

Facts come from the baseline single sources (baseline/src-pkg22: facts, cities, equipment). Nothing factual is typed here."""
import os, sys, re, json, html, shutil, pathlib, hashlib, datetime
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BASE_SRC = ROOT / "baseline" / "src-pkg22"
sys.path.insert(0, str(BASE_SRC))
os.environ.setdefault("UW_EQUIPMENT", str(pathlib.Path("/tmp/claude-0/s/313363064073/scratchpad/site/data/equipment-database.gg.json")))
import facts as F            # noqa: E402  (baseline single source)
from cities import CITIES    # noqa: E402
assert (ROOT / "baseline" / "data" / "towns-matrix-351.gg.json").exists(), "GG 351-town matrix missing: city data would build without sources"
assert all(c.get("src_date") for c in CITIES), "city overlay from GG's matrix did not apply"
import equipment as EQ       # noqa: E402
sys.path.insert(0, str(HERE))
import content as C          # noqa: E402
from icons import sprite, icon   # noqa: E402
import diagram as D          # noqa: E402
import credentials as CR     # noqa: E402  (prepared slots, empty until the company documents exist)

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
MODE = (ARGS[0] if ARGS else "staging")
assert MODE in ("staging", "production"), MODE
CITY_MODE = OPTS.get("cities", "pkg21")   # pkg21 = keep the live city pages untouched; v2 = new pattern (after owner approval)
assert CITY_MODE in ("pkg21", "v2"), CITY_MODE
API_BASE = os.environ.get("UW_API_BASE", "")
if MODE == "production":
    if not API_BASE.startswith("https://"):
        raise SystemExit("production build refused: UW_API_BASE (Codex, https) is not set. Fixtures never ship.")
OUT = pathlib.Path(OPTS["out"]).resolve() if "out" in OPTS else ROOT / "out" / MODE
IMG_SRC = pathlib.Path("/tmp/claude-0/s/313363064073/scratchpad/official/v3")
LIVE = ROOT / "baseline" / "pkg21-live"
e = html.escape
YEAR = datetime.date.today().year


def phone_link(cls="", label=None):
    return '<a class="%s" href="tel:%s">%s</a>' % (cls, F.PHONE_TEL, label or F.PHONE_TXT)


# ---------------------------------------------------------------- images (responsive, Dot's three formats)
IMAGES = {  # key -> (source stem, alt)
    "hero": ("UtiliWatt_Hero_v2", "A New England home on a rainy fall evening, the family at dinner inside, with a UtiliWatt battery installed on the outside wall"),
}
WIDTHS = {"mobile": (941, [480, 720, 941]), "tablet": (1448, [1024, 1448]), "desktop": (1672, [1280, 1672])}


HERO_SRC = IMG_SRC.parent / "heroV2"  # Dot's Hero V2 (Dec 18), PNG + WebP, SHA-256 verified against GG's list
HERO_FILES = {"mobile": ("UtiliWatt_Hero_Mobile_941x1672_v2", 941, 1672),
              "tablet": ("UtiliWatt_Hero_Tablet_1448x1086_v2", 1448, 1086),
              "desktop": ("UtiliWatt_Hero_Desktop_1672x941_v2", 1672, 941)}
HERO_SHA = {  # GG 2026-12-18 07:37 EST
    "UtiliWatt_Hero_Desktop_1672x941_v2.png": "cd6da9a61fe1ce9a42095fef071223ab0ee89f3e87d6863634d74202d75a9e98",
    "UtiliWatt_Hero_Mobile_941x1672_v2.png": "66da9f8718668e70569bf0480fe4d145cb543828aa8991ed178d5f7fb6fdae8c",
    "UtiliWatt_Hero_Tablet_1448x1086_v2.png": "4dc7a148ea6a7df2372b1b0cc103f1aa7e7d8592a9210019639c994451cf9e64",
    "UtiliWatt_Hero_Desktop_1672x941_v2.webp": "b72b39952c6559a0f6022cf0ae296003e768b44962c9d41dd799c36c0ea31961",
    "UtiliWatt_Hero_Mobile_941x1672_v2.webp": "0ed19a24cc15ec13a22637c1c9ef31aa34e773f9ae6460590cd14e12e7848da4",
    "UtiliWatt_Hero_Tablet_1448x1086_v2.webp": "f4bbee0bd1e12c70666b46b4f144383ddcfd53f8c0e9e455ff70e6e9ee30a0f9",
}
# Battery (Precision Glass unit) bounding box in each master, as fractions of width/height. Used by tools/hero_proof.py.
HERO_BATTERY = {"mobile": (0.770, 0.510, 0.855, 0.590), "tablet": (0.816, 0.505, 0.874, 0.618),
                "desktop": (0.818, 0.484, 0.880, 0.647)}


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
        shutil.copyfile(C03 / name, d / name)
    return alt


def install_picture(k, alt):
    v = INSTALL_VIEW[k]
    f = lambda dev: "UtiliWatt_%s_%s_%dx%d.webp" % ((v, dev) + INSTALL_SIZES[dev])
    out = ['<picture class="in-img">']
    for dev, media in (("Mobile", "(max-width: 599px)"), ("Tablet", "(max-width: 1099px)")):
        out.append('<source media="%s" type="image/webp" srcset="assets/img/%s" width="%d" height="%d">' % ((media, f(dev)) + INSTALL_SIZES[dev]))
    out.append('<img src="assets/img/%s" width="1672" height="941" alt="%s" loading="lazy" decoding="async">' % (f("Desktop"), e(alt)))
    out.append("</picture>")
    return "".join(out)


def build_images():
    from PIL import Image
    d = OUT / "assets" / "img"; d.mkdir(parents=True, exist_ok=True)
    made = {"_hero_proof": copy_hero_masters(d), "_c03_alt": copy_c03(d)}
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
    """Dot's Hero V2: WebP first, PNG fallback, each in her three formats."""
    alt = IMAGES["hero"][1]
    out = ['<picture class="hero-img">']
    for fmt, media in (("mobile", "(max-width: 599px)"), ("tablet", "(max-width: 1099px)")):
        stem, w, h = HERO_FILES[fmt]
        out.append('<source media="%s" type="image/webp" srcset="assets/img/%s.webp" width="%d" height="%d">' % (media, stem, w, h))
        out.append('<source media="%s" type="image/png" srcset="assets/img/%s.png" width="%d" height="%d">' % (media, stem, w, h))
    stem, w, h = HERO_FILES["desktop"]
    out.append('<source type="image/webp" srcset="assets/img/%s.webp">' % stem)
    out.append('<img src="assets/img/%s.png" width="%d" height="%d" alt="%s" fetchpriority="high" decoding="async">' % (stem, w, h, e(alt)))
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
    ben = "".join('<li>%s<span><strong>%s</strong> %s</span></li>' % (icon(i), t, d) for i, t, d in C.BENEFITS)
    return f"""<section class="hero" id="top-hero" aria-labelledby="h1">
{hero_picture()}
<div class="wrap hero-in">
 <div class="hero-copy">
  <h1 id="h1">{e(h1).replace(". ", ".<br>", 1)}</h1>
  <p class="lead">{e(lead)}</p>
 </div>
 <div class="wz" id="check" tabindex="-1" aria-labelledby="wz-h">
  <h2 class="sr" id="wz-h">Check My Incentives</h2>
  <form id="uwf" class="wz-form" novalidate autocomplete="on">
   <div class="wz-top" hidden>
    <ol class="prog" aria-label="Progress"></ol>
    <p class="wz-step" id="wz-step" aria-live="polite"></p>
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
 <label class="lbl" for="addr">Your home address</label>
 <div class="cb" id="cb">
  <input id="addr" name="address" type="text" inputmode="text" autocomplete="street-address" spellcheck="false"
   role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="sug" aria-describedby="addr-hint geo-msg"
   placeholder="Street address, town" required>
  <ul class="sug" id="sug" role="listbox" aria-label="Address suggestions" hidden></ul>
 </div>
 <p class="hint" id="addr-hint">Used only to check programs for your home.</p>
 <div class="row1">
  <button type="submit" class="btn primary cta-main" data-act="next">Check My Incentives</button>
  <button type="button" class="btn ghost geo" id="geo">{icon("locate")}<span>Use my location</span></button>
 </div>
 <p class="geo-msg" id="geo-msg" aria-live="polite" hidden></p>
</div>"""


def b02():
    t = "".join(f'<li><button type="button" class="tg" data-load="{k}" aria-pressed="false">{icon(ic)}<span class="tg-l">{lab}</span><span class="tg-s" aria-hidden="true"><svg class="ic ck"><use href="#i-check"/></svg></span></button></li>'
                for k, ic, lab in C.LOADS)
    return f"""<section class="blk" id="protect" aria-labelledby="h-protect">
<div class="wrap">
 <h2 id="h-protect">Protect what matters most.</h2>
 <p class="sub">Tap what should stay on in an outage. Your choices carry into your plan.</p>
 <ul class="tgs" aria-label="What should stay on">{t}</ul>
 <p class="tg-count" id="tg-count" aria-live="polite">Nothing selected yet.</p>
 <a class="btn primary to-wz" href="#check" data-cta>Plan my backup</a>
</div></section>"""


def b03():
    return f"""<section class="blk alt" id="how-it-works" aria-labelledby="h-how">
<div class="wrap how">
 <div class="how-h"><h2 id="h-how">How home backup works.</h2>
 <p class="sub">Choose a situation to see where the power comes from.</p></div>
 {D.controls()}
 <div class="dg-box">{D.svg()}</div>
 <div class="how-cap">{D.caption()}<ol class="how-s" aria-label="In an outage">{"".join("<li>%s</li>" % e(t) for t in C.HOW_STEPS)}</ol></div>
</div></section>"""


BRANDS = ["FranklinWH", "Enphase", "EG4", "Sol-Ark", "Tesla"]
BRAND_PHOTOS = IMG_SRC.parent / "brands"   # Dot's per-brand product shots: <slug>.webp, all the same size. Not delivered yet.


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


def brand_photos():
    from PIL import Image
    have = {b: BRAND_PHOTOS / ("%s.webp" % b.lower().replace("-", "")) for b in BRANDS}
    have = {b: p for b, p in have.items() if p.exists()}
    if len(have) != len(BRANDS):
        return {}          # all five, or none: no empty frames, no mixed cards
    sizes = {Image.open(p).size for p in have.values()}
    assert len(sizes) == 1, "brand photos must share one size: %s" % sizes
    return have


def b04():
    rows = EQ.comparison()
    by = {b: [r for r in rows if r["brand"] == b] for b in BRANDS}
    order_ok = {"FranklinWH": ["aPower 2"], "Enphase": ["IQ Battery 10C", "IQ Battery 5P"],
                "EG4": ["WallMount 314Ah Indoor", "WallMount 314Ah All Weather", "PowerPro WallMount All Weather 280Ah"],
                "Sol-Ark": ["15K-2P Limitless", "12K-2P-LL Limitless"], "Tesla": ["Powerwall 3"]}
    photos = brand_photos()
    cards, panels = [], []
    for i, b in enumerate(BRANDS):
        items = sorted(by[b], key=lambda r: order_ok[b].index(r["model"]))
        assert [r["model"] for r in items] == order_ok[b], (b, [r["model"] for r in items])
        cat = "Inverter only: needs a battery bank" if b == "Sol-Ark" else ("Battery only: needs a hybrid inverter" if b == "EG4" else "Battery system")
        models = []
        for r in items:
            name = "%s %s" % (r["brand"], r["model"])
            models.append(f"""<li class="eq">
 <h4>{e(r["model"])}</h4>
 <div class="eq-s"><div><span>Stored energy</span><b>{e(r["kwh"])}</b></div><div><span>Continuous power</span><b>{e(r["kw"])}</b></div></div>
 <dl class="eq-d">
  <div><dt>Warranty</dt><dd>{e(r["warranty"])}</dd></div>
  <div><dt>Also needs</dt><dd>{e(r["needs"])}</dd></div>
  <div><dt>Existing solar</dt><dd>{e(r["solar"])}</dd></div>
 </dl>
 <label class="cmp"><input type="checkbox" data-cmp="{r["id"]}" data-name="{e(name)}"> Compare</label>
 <script type="application/json" class="eq-j">{json.dumps({"id": r["id"], "name": name, "kwh": r["kwh"], "kw": r["kw"], "warranty": r["warranty"], "needs": r["needs"], "solar": r["solar"], "cat": cat})}</script>
</li>""")
        n = len(items)
        photo = (f'<img class="br-p" src="assets/img/brand-{b.lower().replace("-", "")}.webp" alt="{e(b)} equipment" width="480" height="360" loading="lazy" decoding="async">' if photos else "")
        short = lambda v: re.split(r" at | on |, ", v)[0]   # the brand card keeps the headline figure; the model card carries the full wording
        key = ("Power", short(_span([r["kw"] for r in items]))) if b == "Sol-Ark" else ("Stored energy", short(_span([r["kwh"] for r in items])))
        cards.append(f"""<li class="br" id="br-{i}">{photo}
 <div class="br-h"><h3>{e(b)}</h3><span class="tag">{cat}</span></div>
 <dl class="br-k">
  <div><dt>{key[0]}</dt><dd>{e(key[1])}</dd></div>
  <div><dt>Warranty</dt><dd>{e(short(_span([r["warranty"] for r in items])))}</dd></div>
 </dl>
 <button type="button" class="br-x" aria-expanded="false" aria-controls="brm-{i}"><span>{"See the model" if n == 1 else "See all %d models" % n}</span>{icon("chev-d")}</button>
</li>""")
        panels.append(f"""<div class="br-m" id="brm-{i}" role="region" aria-label="{e(b)} models" hidden>
 <div class="br-mh"><h3>{e(b)} {"model" if n == 1 else "models"}</h3><button type="button" class="br-c" data-close="{i}">{icon("close")}<span>Close</span></button></div>
 {rail("models-%d" % i, "%s models" % b, "".join(models), "eqs")}
</div>""")
    return f"""<section class="blk" id="systems" aria-labelledby="h-sys">
<div class="wrap">
 <h2 id="h-sys">Explore battery systems.</h2>
 <p class="sub"><strong>kW</strong> is how much can run at the same time. <strong>kWh</strong> is how much energy is stored, which helps set how long it lasts.</p>
 {rail("brands", "Five manufacturers", "".join(cards), "br-g")}
 <div class="br-ms">{"".join(panels)}</div>
 <div class="cmpbox" id="cmpbox" hidden>
  <h3>Your comparison</h3><p class="fine" id="cmp-note" aria-live="polite"></p>
  <div class="cmpt" id="cmpt"></div>
  <button type="button" class="btn ghost sm" id="cmp-clear">Clear comparison</button>
 </div>
 <p class="fine">Manufacturer specifications, checked {e(EQ.CHECKED)}; some battery figures are usable energy at the stated depth of discharge. Your plan confirms the right equipment for your home.</p>
</div></section>"""


def rail(key, label, items, cls, shuffle=False, tag="ul"):
    """Phone/tablet: a user-controlled carousel (native swipe with snap, edges that softly dissolve, a slim
    position bar; arrows only for a mouse). Nothing moves by itself. Desktop (>=900px): the same list is a grid."""
    return (f'<div class="rail-w" data-rail="{key}"><{tag} class="rail {cls}" id="rail-{key}" aria-label="{e(label)}"'
            f'{" data-shuffle" if shuffle else ""}>{items}</{tag}>'
            f'<div class="rail-n"><span class="rail-p" aria-hidden="true"><i></i></span>'
            f'<button type="button" class="rail-b" data-dir="-1" aria-label="Previous" aria-controls="rail-{key}">{icon("chev")}</button>'
            f'<button type="button" class="rail-b" data-dir="1" aria-label="Next" aria-controls="rail-{key}">{icon("chev")}</button></div></div>')


SEASON_ICON = {"winter": "snow", "spring": "storm", "summer": "sun", "fall": "leaf"}


def b05(made):
    # V2.1: one seasonal frame with four small labelled tabs; panels share one grid cell so the height never shifts.
    keys = list(C.SEASONS)
    tabs = "".join(f'<button type="button" role="tab" id="st-{k}" aria-controls="sea-{k}" aria-selected="{"true" if k == keys[0] else "false"}" tabindex="{0 if k == keys[0] else -1}">{icon(SEASON_ICON[k])}<span>{v[0]}</span></button>'
                   for k, v in C.SEASONS.items())
    panes = "".join(f'<div class="sea-p{" on" if k == keys[0] else ""}" id="sea-{k}" role="tabpanel" aria-labelledby="st-{k}" data-sea="{k}"><h3>{v[0]}<span class="now-t">This season</span></h3><p>{v[1]}</p></div>'
                    for k, v in C.SEASONS.items())
    return f"""<section class="blk alt" id="seasons" aria-labelledby="h-sea">
<div class="wrap narrow">
 <h2 id="h-sea">Ready for every Massachusetts season.</h2>
 <div class="sea">
  <div class="tabs sea-t" role="tablist" aria-label="Seasons" data-fade>{tabs}</div>
  <div class="sea-f">{panes}</div>
 </div>
</div></section>"""


def b06(made):
    keys = list(C.INSTALL)                       # first tab is the default
    alt = made["_c03_alt"]
    tabs = "".join(f'<button type="button" role="tab" id="it-{k}" aria-controls="ip-{k}" aria-selected="{"true" if k == keys[0] else "false"}" tabindex="{0 if k == keys[0] else -1}">{v[0]}</button>' for k, v in C.INSTALL.items())
    pts = "".join("<li>%s%s</li>" % (icon("check"), p) for p in C.INSTALL_POINTS)
    def panel(k):
        t, d = C.INSTALL[k]
        media = install_picture(k, alt[INSTALL_VIEW[k]]) + '<span class="ill">Illustrative scene</span>'
        return f'<div class="ip{" on" if k == keys[0] else ""}" role="tabpanel" id="ip-{k}" aria-labelledby="it-{k}" tabindex="0"><div class="in-media">{media}</div><h3>{t}</h3><p>{d}</p></div>'
    return f"""<section class="blk" id="installation" aria-labelledby="h-inst">
<div class="wrap inst">
 <div class="inst-h"><h2 id="h-inst">Installed where it belongs, and done safely.</h2>
 <div class="tabs seg-t" role="tablist" aria-label="Installation location">{tabs}</div></div>
 <div class="inst-p">{"".join(panel(k) for k in C.INSTALL)}</div>
 <div class="inst-t"><h3 class="h3">What every installation follows</h3><ul class="ticks">{pts}</ul><p class="inst-n">{e(C.INSTALL_NOTE)}</p></div>
</div></section>"""


def b07():
    """V2.1 ownership: three positive starting points. Desktop three compact cards; phone three selectors, one description."""
    tabs = "".join(f'<button type="button" role="tab" id="lt-{i}" aria-controls="lv-{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(t)}</button>' for i, (t, d) in enumerate(C.LEVELS))
    cards = "".join(f'<div class="lv{" on" if i == 0 else ""}" id="lv-{i}" role="tabpanel" aria-labelledby="lt-{i}"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, (t, d) in enumerate(C.LEVELS))
    pts = "".join("<li>%s%s</li>" % (icon("check"), e(p)) for p in C.OWNERSHIP)
    return f"""<section class="blk alt" id="ownership" aria-labelledby="h-own">
<div class="wrap">
 <h2 id="h-own">Your system, your starting point.</h2>
 <p class="sub">Three ways to begin, each subject to design and a load assessment.</p>
 <div class="tabs seg-t lv-t" role="tablist" aria-label="Backup level">{tabs}</div>
 <div class="lvs">{cards}</div>
 <ul class="ticks own-l">{pts}</ul>
</div></section>"""


def b08():
    s = "".join(f'<li><span class="n" aria-hidden="true">{i}</span><div><h3>{t}</h3><p><span class="who">{w}</span> {d}</p></div></li>' for i, (t, w, d) in enumerate(C.STEPS, 1))
    return f"""<section class="blk" id="steps" aria-labelledby="h-steps">
<div class="wrap">
 <h2 id="h-steps">From your address to a working battery.</h2>
 <ol class="steps" aria-label="Six stages">{s}</ol>
 <p class="fine">Each stage depends on your home, the permit office and your utility; none comes with a set date.</p>
</div></section>"""


def programs():
    """Approved program records rendered at build; server copy (GET /v1/content/programs) controls expiry at runtime."""
    return [
        {"id": "csplus", "name": "ConnectedSolutions+", "amount": "Up to %s rebate, plus up to %s/kW per summer" % (F.CSPLUS_MAX_UP, F.CSPLUS_RATE),
         "geo": "Select National Grid areas only", "basis": "Rebate per the program; summer payments on the battery's average performance during events",
         "verified": F.VERIFIED, "source": "https://www.nationalgrid.com/us/ma/connectedsolutionsplus", "src_label": "National Grid",
         "expires": None},   # owner, Dec 18: the year-end deadline is not published; expiry is server-controlled
        {"id": "cs", "name": "ConnectedSolutions", "amount": "%s/kW per summer, rate locked for the first %d summers" % (F.BASE_RATE, F.BASE_LOCK_SUMMERS),
         "geo": "Electric customers of %s" % F.CS_SPONSORS, "basis": "Paid on the battery's average contribution during summer events",
         "verified": F.VERIFIED, "source": "https://www.nationalgrid.com/us/ma/electric/home/ways-to-save/energy-saving-programs/connectedsolutions/battery-program", "src_label": "National Grid",
         "expires": None},
    ]


def b09():
    cards = "".join(f"""<li class="pg" data-prog="{p["id"]}"{(' data-expires="%s"' % p["expires"]) if p["expires"] else ""}>
 <h3>{e(p["name"])}</h3><p class="amt">{e(p["amount"])}</p>
 <dl><div><dt>Where</dt><dd>{e(p["geo"])}</dd></div><div><dt>Paid on</dt><dd>{e(p["basis"])}</dd></div>
 <div><dt>Source</dt><dd><a href="{e(p["source"])}" rel="noopener" target="_blank">{e(p["src_label"])}<span class="sr"> (opens in a new tab)</span></a>, verified {e(p["verified"])}</dd></div></dl>
 <p class="pg-pend" hidden>Verification pending. Check your address for the current terms.</p>
</li>""" for p in programs())
    return f"""<section class="blk alt" id="incentives" aria-labelledby="h-inc">
<div class="wrap">
 <h2 id="h-inc">Massachusetts battery incentives.</h2>
 <p class="sub">These are separate programs, not a combined total.</p>
 {rail("programs", "Programs", "".join(cards), "pgs")}
 <p class="fine">Interconnection starts when your installer files with the utility; program enrollment comes after installation. Sending an inquiry on this website does neither.{pend("Wording for GG check")}</p>
 <a class="btn primary to-wz" href="#check" data-cta>Check My Incentives</a>
</div></section>"""


def b10():
    acc = []
    for k, t, ic, items in C.COMMIT_GROUPS:
        on = k == C.COMMIT_OPEN
        li = "".join(f'<li>{icon("check")}<span>{e(x)}</span></li>' for x in items)
        acc.append(f'<div class="ac{" open" if on else ""}" style="order:{len(acc)}"><h3><button type="button" class="ac-b" aria-expanded="{"true" if on else "false"}" aria-controls="ac-{k}" id="acb-{k}">{icon(ic)}<span>{e(t)}</span>{icon("chev-d")}</button></h3>'
                   f'<div class="ac-p" id="ac-{k}" role="region" aria-labelledby="acb-{k}"{"" if on else " hidden"}><ul class="ticks">{li}</ul></div></div>')
    return f"""<section class="blk" id="trust" aria-labelledby="h-trust">
<div class="wrap">
 <h2 id="h-trust">Done properly, and on paper.</h2>
 <div class="acs"><div class="ac-c">{acc[0]}{acc[2]}</div><div class="ac-c">{acc[1]}{acc[3]}</div></div>{cred_line("trust", "cr-reg")}
</div></section>"""


def b11(city=None):
    pool = [c for c in CITIES if city is None or c["slug"] in city["nearby"]]
    pre = "" if city is None else "../cities/"
    chips = "".join(f'<li><a class="cc" href="{pre if city else "cities/"}{c["slug"]}.html"><span class="cc-n">{e(c["name"])}</span>'
                    f'<span class="cc-u">{e(c["utility"].split(" (")[0])}</span></a></li>' for c in pool)
    allc = '<p class="chip-cta"><a href="../#communities">All communities</a></p>' if city else ""
    seeall = '<button type="button" class="more cc-all" aria-expanded="false" aria-controls="rail-cities">%s<span>See all cities</span></button>' % icon("plus") if len(pool) > 3 else ""
    faq = []
    for i, (cat, q, a) in enumerate(C.FAQ):
        a = a or F.PRIVACY_FAQ
        faq.append(f'<div class="qa" data-cat="{cat}" id="q-{i + 1}"><h3><button type="button" aria-expanded="false" aria-controls="qa-{i}" id="qb-{i}"><span>{e(q)}</span>{icon("chev-d")}</button></h3>'
                   f'<div class="qa-a" id="qa-{i}" role="region" aria-labelledby="qb-{i}"><p>{e(a)}</p></div></div>')
    filt = "".join(f'<button type="button" class="fl" aria-pressed="{"true" if k == "all" else "false"}" data-f="{k}">{e(t)}</button>' for k, t in [("all", "All")] + C.FAQ_FILTERS)
    return f"""<section class="blk alt" id="communities" aria-labelledby="h-com">
<div class="wrap">
 <h2 id="h-com">{e(F.AREAS_HEADING) if city is None else "Nearby communities"}</h2>
 {rail("cities", "Communities we serve", chips, "cc-g" + (" cc-3" if len(pool) > 6 else ""), shuffle=True)}{seeall}{allc}
 <p class="chip-cta"><a href="#check" data-cta>Don&rsquo;t see yours? Check your address</a></p>
</div></section>
<section class="blk" id="faq" aria-labelledby="h-faq">
<div class="wrap narrow">
 <h2 id="h-faq">Straight answers.</h2>
 <div class="fls" role="group" aria-label="Filter questions" hidden>{filt}</div>
 <div class="faq" id="faq-l">{"".join(faq)}</div>
</div></section>"""


QR = json.loads((HERE / "vendor" / "contact-qr.json").read_text())


def cred_line(place, cls):
    """Prepared credential slot. Renders nothing at all until a real document value is filled in credentials.py."""
    got = CR.filled(place)
    if not got:
        return ""
    return '<p class="%s">%s%s</p>' % (cls, icon("check") if place == "trust" else "",
                                     " · ".join(e(val) if k == "legal_name" else "%s: %s" % (e(lbl), e(val)) if k == "insurance" else "%s #%s" % (e(lbl), e(val)) for k, lbl, val in got))


def vcard():
    """The one vCard: what the QR encodes and what 'Add our contact' downloads (same bytes)."""
    soc = dict((n.lower(), u) for n, u in F.SOCIAL)
    lines = ["BEGIN:VCARD", "VERSION:3.0", "N:;;;;", "FN:UtiliWatt", "ORG:UtiliWatt", "X-ABShowAs:COMPANY",
             "TEL;TYPE=WORK,VOICE:" + F.PHONE_TEL, "EMAIL;TYPE=WORK:" + F.EMAIL, "URL:https://utiliwatt.com"]
    lines += ["X-SOCIALPROFILE;TYPE=%s:%s" % (k, soc[k]) for k in ("facebook", "instagram", "threads", "tiktok")]
    v = "\r\n".join(lines + ["END:VCARD"]) + "\r\n"
    assert v == QR["payload"], "contact QR is stale: re-encode src/vendor/contact-qr.json from vcard() and run tools/qr_verify.py"
    return v


def qr_svg():
    m, n, q = QR["modules"], QR["size"], 4
    d = []
    for y, row in enumerate(m):
        x = 0
        while x < n:
            if row[x] == "1":
                k = x
                while k < n and row[k] == "1":
                    k += 1
                d.append("M%d %dh%dv1H%dz" % (x + q, y + q, k - x, x + q)); x = k
            else:
                x += 1
    d = "".join(d)
    return (f'<svg class="qr" viewBox="0 0 {n + 2 * q} {n + 2 * q}" role="img" aria-label="QR code that adds UtiliWatt to your contacts" shape-rendering="crispEdges">'
            f'<rect width="100%" height="100%" fill="#fff"/><path fill="#09283E" d="{d}"/></svg>')


def b12(home="#"):
    vcard()
    links = [f'<a href="{e(u)}" rel="noopener" target="_blank">{n}<span class="sr"> (opens in a new tab)</span></a>'
             for n, u in sorted(F.SOCIAL, key=lambda x: ["Facebook", "Instagram", "Threads", "TikTok"].index(x[0]))]
    soc = ", ".join(links[:-1]) + " and " + links[-1]
    return f"""<section class="close" id="contact" aria-labelledby="h-close">
<div class="wrap cl-g">
 <div class="cl-t"><h2 id="h-close">Ready to protect your home?</h2>
 <p class="sub">Start with your address, or talk with us directly.</p>
 <a class="btn primary lg to-wz" href="#check" data-cta>Check My Incentives</a></div>
 <div class="vc" aria-labelledby="vc-h">
  <div class="vc-qr">{qr_svg()}<p>Scan to save UtiliWatt contact</p></div>
  <div class="vc-b"><h3 id="vc-h">UtiliWatt</h3>
   <ul class="vc-l">
    <li>{icon("phone")}<span><a href="tel:{F.PHONE_TEL}">{F.PHONE_TXT}</a> &middot; <a href="sms:{F.PHONE_TEL}">Text</a></span></li>
    <li>{icon("mail")}<a href="mailto:{F.EMAIL}">{F.EMAIL}</a></li>
    <li>{icon("people")}<span>@utiliwatt on {soc}</span></li>
   </ul>
   <a class="btn ghost sm vc-add" href="assets/utiliwatt.vcf" download="UtiliWatt.vcf" type="text/vcard">{icon("plus")}Save UtiliWatt contact</a>
  </div>
 </div>
</div></section>
<footer class="ft"><div class="wrap ft-g">
 <div class="ft-b"><img src="assets/brand/utiliwatt-logo.svg" alt="UtiliWatt" width="132" height="32" loading="lazy">
  <p>{e(F.bases_and())}, MA</p>
  <p><a href="tel:{F.PHONE_TEL}">{F.PHONE_TXT}</a><br><a href="mailto:{F.EMAIL}">{F.EMAIL}</a></p></div>
 <nav aria-label="Footer"><ul class="ft-l">{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV(home))}</ul></nav>
 <ul class="ft-s" aria-label="UtiliWatt on social media">{"".join(f'<li><a href="{e(u)}" rel="noopener" target="_blank">{n}<span class="sr"> (opens in a new tab)</span></a></li>' for n, u in sorted(F.SOCIAL, key=lambda x: ["Facebook", "Instagram", "Threads", "TikTok"].index(x[0])))}</ul>
</div>
<div class="wrap ft-fine"><p><a href="privacy-policy.html">Privacy Policy</a> &middot; <a href="terms.html">Terms and Conditions</a> &middot; Not affiliated with National Grid, Eversource or Mass Save.</p>
{cred_line("footer", "ft-cred")}<p>&copy; <span id="yr">{YEAR}</span> UtiliWatt. All rights reserved.</p></div>
</footer>"""


def NAV(home):
    # V2.1 anchors: Home Backup / How It Works / Incentives / Service Areas / FAQ
    return [(home + "systems", "Home Backup"), ("#how-it-works", "How It Works"), ("#incentives", "Incentives"), ("#communities", "Service Areas"), ("#faq", "FAQ")]


def header(home="#"):
    nav = NAV(home)
    links = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in nav)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="hd" id="hd"><div class="wrap hd-in">
 <a class="logo" href="./" aria-label="UtiliWatt home"><img src="assets/brand/utiliwatt-logo.svg" alt="UtiliWatt" width="132" height="32"></a>
 <nav class="dnav" aria-label="Main"><ul>{links}</ul></nav>
 <div class="dact"><a class="btn primary sm" href="#check" data-cta>Check My Incentives</a><a class="btn ghost sm" href="tel:{F.PHONE_TEL}">{icon("phone")}{F.PHONE_TXT}</a></div>
 <button type="button" class="menu-b" id="menu-b" aria-expanded="false" aria-controls="menu">{icon("menu")}<span>Menu</span></button>
</div>
<div class="menu" id="menu" hidden><nav aria-label="Menu"><ul>{links}</ul></nav>
<button type="button" class="btn ghost restart" data-restart>{icon("restart")}Start over</button></div>
</header>
<nav class="bbar" aria-label="Quick actions">
 <a class="bb-main" href="#check" data-cta>{icon("bolt")}<span>Check My Incentives</span></a>
 <a href="tel:{F.PHONE_TEL}">{icon("phone")}<span>Call</span></a>
 <a href="sms:{F.PHONE_TEL}">{icon("text")}<span>Text</span></a>
</nav>"""


def _date(iso):
    y, m, d = map(int, iso.split("-"))
    return datetime.date(y, m, d).strftime("%b %-d, %Y")


SAID_ELSEWHERE = ("simplest place",)   # installation block already says it


def city_local(c):
    """One local paragraph + the utility and recorded facts. Sentences that repeat a listed fact or another block are dropped."""
    facts = c.get("facts", [])
    vals = [v.replace("about ", "") for _, v in facts]
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", c["local"]) if x.strip()]
    keep = [x for x in sents if not any(v in x for v in vals) and not any(k in x for k in SAID_ELSEWHERE)]
    local = f'<p>{e(" ".join(keep))}</p>' if keep else ""
    fl = "".join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in facts)
    return f"""<section class="blk" id="local" aria-labelledby="h-local">
<div class="wrap narrow">
 <h2 id="h-local">About {e(c["name"])}.</h2>
 <p class="sub">{e(c["intro"])}</p>
 {local}
 <dl class="cfacts"><div><dt>Electric utility</dt><dd>{e(c["utility"])}</dd></div>{fl}</dl>
</div></section>"""


def city_programs(c):
    """The city's program cards, from the city record (GG 351-town matrix overlay). Held or unverified: no figure."""
    src = c.get("src_url"); vd = _date(c["src_date"]) if c.get("src_date") else F.VERIFIED
    util = c["utility"].split(" (")[0]
    base = programs()[1]
    cards = []
    if c["program"] == "csplus":
        if c.get("pending") or c.get("hold") or not c.get("up"):
            amt, basis = "Current rate confirmed for your address", "Summer performance payments; we confirm the current terms before any numbers"
        else:
            amt = "Up to %s rebate, plus up to %s/kW per summer" % (c["up"], c["rate"])
            basis = "Rebate per the program; summer payments on the battery's average performance during events"
        dl = ""   # owner decision Dec 18: no deadline notice on the public site
        cards.append(dict(id="csplus", name="ConnectedSolutions+", amt=amt, geo="Selected %s areas of %s" % (util, c["name"]), basis=basis, dl=dl,
                          src=src, lab=util, vd=vd, exp=None))
        geo2 = "%s addresses outside the selected areas" % c["name"]
        if not (c.get("hold") or c.get("pending")):   # owner hold / unverified: no figures of any kind on the page
          cards.append(dict(id="cs", name=base["name"], amt=base["amount"], geo=geo2, basis=base["basis"], dl="", src=base["source"], lab=base["src_label"], vd=base["verified"], exp=None))
    else:
        cards.append(dict(id="cs", name=base["name"], amt=base["amount"], geo="%s electric customers in %s" % (util, c["name"]), basis=base["basis"], dl="",
                          src=src or base["source"], lab=util, vd=vd, exp=None))
    li = "".join(f"""<li class="pg" data-prog="{p["id"]}"{(' data-expires="%s"' % p["exp"]) if p["exp"] else ""}>
 <h3>{e(p["name"])}</h3><p class="amt">{e(p["amt"])}</p>
 <dl><div><dt>Where</dt><dd>{e(p["geo"])}</dd></div><div><dt>Paid on</dt><dd>{e(p["basis"])}</dd></div>{p["dl"]}
 <div><dt>Source</dt><dd><a href="{e(p["src"])}" rel="noopener" target="_blank">{e(p["lab"])}<span class="sr"> (opens in a new tab)</span></a>, verified {e(p["vd"])}</dd></div></dl>
 <p class="pg-pend" hidden>Verification pending. Check your address for the current terms.</p>
</li>""" for p in cards)
    return f"""<section class="blk alt" id="incentives" aria-labelledby="h-inc">
<div class="wrap">
 <h2 id="h-inc">Battery incentives in {e(c["name"])}.</h2>
 <p class="sub">These are separate programs, not a combined total.</p>
 <ul class="pgs">{li}</ul>
 <p class="fine">Interconnection starts when your installer files with the utility; program enrollment comes after installation. Sending an inquiry on this website does neither.</p>
</div></section>"""


def relink_city(htm):
    """City pages live one folder down: point shared files at the site root."""
    htm = re.sub(r'(?<=["\s,])(assets/|favicon\.ico|apple-touch-icon\.png|site\.webmanifest|privacy-policy\.html|terms\.html)', r"../\1", htm)
    return htm.replace('href="./"', 'href="../"')


def page(made, city=None):
    css = (HERE / "style.css").read_text()
    js_cfg = {"mode": "fixture" if MODE == "staging" else "live", "api": API_BASE or "/v1", "build": MODE, "root": "../" if city else "",
              "loads": [[k, lab] for k, _, lab in C.LOADS], "dg": D.states_json(), "seasons": list(C.SEASONS),
              "contact": {"tel": F.PHONE_TEL, "txt": F.PHONE_TXT, "email": F.EMAIL}}
    robots = '<meta name="robots" content="noindex,nofollow">' if MODE == "staging" else ""
    ribbon = '<div class="ribbon" role="note">STAGING · SYNTHETIC DATA · not for customers</div>' if MODE == "staging" else ""
    url = "https://utiliwatt.com/" + ("cities/%s.html" % city["slug"] if city else "")
    ld = {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "name": "UtiliWatt", "url": url,
          "telephone": F.PHONE_LD, "email": F.EMAIL, "address": F.bases_schema(),
          "areaServed": ({"@type": "City", "name": city["name"] + ", MA"} if city else "Massachusetts"),
          "sameAs": [u for _, u in F.SOCIAL]}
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
                           city_local(city), b03(), city_programs(city), b08(), b10(), b11(city)])
        foot, hdr = b12(home="../#"), header(home="../#")
    else:
        title = "UtiliWatt — Home Battery Backup in Massachusetts"
        desc = "Automatic home battery backup for Massachusetts homeowners. Keep the essentials running, with or without solar. Check the incentives for your address."
        ogd = "Power goes out. Your life goes on. Automatic home battery backup for Massachusetts homeowners."
        body = "\n".join([b01(made), b02(), b03(), b04(), b05(made), b06(made), b07(), b08(), b10(), b09(), b11()])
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
<meta property="og:url" content="{url}"><meta property="og:image" content="https://utiliwatt.com/assets/img/og-social-1200x630.png">
<meta name="theme-color" content="#09283E">
<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" href="assets/brand/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" as="image" type="image/webp" href="assets/img/UtiliWatt_Hero_Mobile_941x1672_v2.webp" media="(max-width: 599px)" fetchpriority="high">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400..800&display=swap" rel="stylesheet">
<style>{css}</style>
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
 <div class="dlg-in"><h2 id="dlg-t">Start over?</h2><p id="dlg-d">This clears your address and answers on this device. You can't undo it.</p>
 <div class="row1"><button type="button" class="btn ghost" data-dlg="no">Keep my answers</button><button type="button" class="btn danger" data-dlg="yes">Start over</button></div></div>
</div>
<script>window.UW={json.dumps(js_cfg)};window.UW.programs={json.dumps(programs())};</script>
<script src="assets/app.js" defer></script>
</body></html>"""
    return relink_city(htm) if city else htm


def guard(htm, label):
    EQ.leak_guard(htm)
    txt = re.sub(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]+", "data:", htm)   # embedded art bytes are not copy
    for bad in ("857", "BYD", "LinkedIn", "YouTube", "Nextdoor", "$400"):
        assert bad not in txt, "banned content in %s: %s" % (label, bad)
    assert 'class="pend"' not in htm and "GG approval" not in htm, "staging approval marks must not be in markup: " + label
    for stem, _, _ in HERO_FILES.values():
        assert "assets/img/%s.webp" % stem in htm and "assets/img/%s.png" % stem in htm, label
    assert "section-" not in htm and "sea-img" not in htm, "withdrawn season photos must not be served: " + label
    assert "hero-night-comfort" not in htm, "superseded hero set must not be served: " + label
    assert "garage-" not in htm and "install-garage" not in htm, "withdrawn garage scene must not be served: " + label
    assert "install-exterior-v2" not in htm and "plan-box" not in htm, "superseded installation art must not be served: " + label
    assert htm.count('id="dg"') == 1 and 'class="dg"' not in htm and htm.count("@keyframes uw-current") == 1, "exactly one animated energy graphic (Dot C_02): " + label
    assert "RealWinter" not in htm and "Winter_" not in htm, "failed winter scene must not be served: " + label
    assert htm.count('class="br"') in (0, 5) and 'target="_blank"' not in htm.split('id="systems"')[-1].split("</section>")[0], "brand cards: five, no click-out: " + label
    assert htm.count("<form") == 1, "one form per landing document: " + label
    assert not re.search(r"(?i)\b(?:dec(?:ember)?\.?\s*31|12/31)\b|2026-12-31", txt), "owner decision: no year-end deadline on the public site: " + label
    lease_hits = re.findall(r"(?i)\b(?:rent|rental|rentals|renting|lease|leases|leased|leasing|lessee|lessor|escalator)\b", re.sub(r"<[^>]+>", " ", htm))
    assert not lease_hits, "owner directive: no rental/lease wording on any page (%s): %s" % (label, lease_hits)
    vis = re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(style|script)[^>]*>.*?</\1>", " ", txt))
    for k, pat in CR.CLAIM_PATTERNS.items():   # owner: invent nothing until the company documents exist
        if not CR.CREDS[k]:
            assert not re.search(pat, vis), "credential claimed without a document (%s) in %s" % (k, label)
    if not CR.any_filled():
        assert "cr-reg" not in htm.split("</style>")[-1] and "ft-cred" not in htm.split("</style>")[-1] and "legalName" not in htm and '"identifier"' not in htm, "empty credential slots must render nothing: " + label
    for m in re.finditer(r"(?i)licens", re.sub(r"<[^>]+>", " ", htm)):   # GG Dec 18: only the independent installer may be called licensed
        ctx = re.sub(r"<[^>]+>", " ", htm)[max(0, m.start() - 40):m.start()]
        assert "independent" in ctx and "UtiliWatt" not in ctx, "GATE: 'licensed' must describe only the independent installing contractor: ..." + ctx
    assert "mask-image" in htm and "setInterval" not in htm and "autoplay" not in htm.lower(), "carousels: dissolving edges, user-controlled only: " + label
    if MODE == "production":
        assert "fixtures/" not in htm and "STAGING" not in htm, label


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets" / "img").mkdir(parents=True)
    # Preserve baseline routes untouched (15 city URLs, support documents) until the pattern is approved for propagation.
    for p in (["cities"] if CITY_MODE == "pkg21" else []) + ["privacy-policy.html", "terms.html", "404.html", "favicon.ico", "favicon.svg", "apple-touch-icon.png",
              "icon-192.png", "icon-512.png", "site.webmanifest", "assets/brand", "assets/img/og-social-1200x630.png"]:
        s = LIVE / p
        (shutil.copytree if s.is_dir() else shutil.copy2)(s, OUT / p)
    made = build_images()
    import json as _j
    (OUT / "assets" / "img" / "hero-proof.json").write_text(_j.dumps({"sha256": made["_hero_proof"], "battery_box": HERO_BATTERY, "files": HERO_FILES}, indent=1)) if MODE == "staging" else None
    shutil.copy2(HERE / "app.js", OUT / "assets" / "app.js")
    (OUT / "assets" / "utiliwatt.vcf").write_bytes(vcard().encode("utf-8"))
    if MODE == "staging":
        shutil.copytree(HERE / "fixtures", OUT / "fixtures")
        (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    else:
        assert not (OUT / "fixtures").exists()
    htm = page(made)
    guard(htm, "index")
    assert (OUT / "assets/img/og-social-1200x630.png").exists(), "og:image file missing"
    (OUT / "index.html").write_text(htm)
    if CITY_MODE == "v2":
        (OUT / "cities").mkdir()
        for c in CITIES:
            ch = page(made, c)
            guard(ch, c["slug"])
            if c.get("hold") or c.get("pending"):
                assert not re.search(r"\$\d", ch.split('id="incentives"')[1].split("</section>")[0]), "held/pending city shows a figure: " + c["slug"]
            (OUT / "cities" / ("%s.html" % c["slug"])).write_text(ch)
        print("cities", CITY_MODE, len(CITIES), "pages")
    print("built", MODE, OUT / "index.html", len(htm.encode()), "bytes", hashlib.sha256(htm.encode()).hexdigest()[:16])


if __name__ == "__main__":
    main()
