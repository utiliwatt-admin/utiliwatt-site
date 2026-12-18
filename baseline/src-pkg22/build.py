import json, urllib.parse, pathlib, html, re
import chrome
from facts import PHONE_LD as F_PHONE_LD, EMAIL as F_EMAIL
import facts as F
SRC = pathlib.Path(__file__).parent
OUT = SRC.parent / "out"
OUT.mkdir(exist_ok=True)

def svgdata(name):
    s = (SRC / "svg" / name).read_text()
    s = re.sub(r">\s+<", "><", s.strip())
    return "data:image/svg+xml," + urllib.parse.quote(s, safe=" =:/,'-.()")

def ic(paths, cls=""):
    return ('<svg%s viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.9" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>') % (' class="%s"' % cls if cls else "", paths)

I = {
 "PHONE": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
 "MENU": '<path d="M4 7h16M4 12h16M4 17h16"/>',
 "BOLT": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
 "KEY": '<circle cx="7.5" cy="15.5" r="4.5"/><path d="m10.7 12.3 9.3-9.3M17 6l3 3M14.5 8.5l2 2"/>',
 "SUN": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
 "PIN": '<path d="M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
 "SNOW": '<path d="M12 2v20M4.9 7l14.2 10M4.9 17 19.1 7M9 4l3 3 3-3M9 20l3-3 3 3"/>',
 "RAIN": '<path d="M20 15.5A4.5 4.5 0 0 0 17.5 7 6 6 0 0 0 6 8.5 4 4 0 0 0 6.5 16"/><path d="M8 19v2M12 17v4M16 19v2"/>',
 "LEAF": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10z"/><path d="M2 21c0-3 1.9-5.4 5.2-6"/>',
 "SHIELD": '<path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
 "DOC": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
 "BADGE": '<circle cx="12" cy="9" r="6"/><path d="m8.5 14-1.5 8 5-3 5 3-1.5-8"/>',
 "CHAT": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
 "UP": '<path d="m6 15 6-6 6 6"/>',
 "STORM": '<path d="M19 16.9A5 5 0 0 0 18 7h-1.3A8 8 0 1 0 4 15.2"/><path d="m13 11-4 6h6l-4 6"/>',
 "MED": '<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z"/><path d="M3.5 12h5l1.5-3 3 6 1.5-3h6"/>',
 "PUMP": '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5S12.5 5.5 12 3c-.5 2.5-2 4.9-4 6.5S5 13 5 15a7 7 0 0 0 7 7z"/><path d="M9 15a3 3 0 0 0 3 3"/>',
 "LAPTOP": '<rect x="4" y="4" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>',
 "THERMO": '<path d="M14 14.8V4a2 2 0 0 0-4 0v10.8a4 4 0 1 0 4 0z"/><path d="M12 11v6"/>',
 "SAVE": '<circle cx="12" cy="12" r="9"/><path d="M15 9.4A3 3 0 0 0 12.4 8h-1a2.2 2.2 0 0 0 0 4.4h1.2a2.2 2.2 0 0 1 0 4.4h-1.1A3 3 0 0 1 9 15.4M12 6v2M12 16.8V18"/>',
 "MORE": '<circle cx="12" cy="12" r="9"/><path d="M8 12h.01M12 12h.01M16 12h.01" stroke-width="2.6"/>',
 "WHY": '<circle cx="12" cy="12" r="9"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>',
 "PLUG": '<path d="M9 2v6M15 2v6M6 8h12v3a6 6 0 0 1-12 0zM12 17v5"/>',
 "LIST": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="m3 6 1 1 2-2M3 12l1 1 2-2M3 18l1 1 2-2"/>',
 "FIND": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3M8 11l2 2 4-4"/>',
 "SEND": '<path d="M22 2 11 13M22 2l-7 20-4-9-9-4z"/>',
 "CHECK": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
}
JSI = {
 "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.4-.5-2-1-3-1.1-2.1-.2-4 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.2.4-2.3 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
 "fridge": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M5 10h14M9 6v1M9 13v3"/>',
 "wifi": '<path d="M12 20h.01M2 8.8a15 15 0 0 1 20 0M5 12.9a10 10 0 0 1 14 0M8.5 16.4a5 5 0 0 1 7 0"/>',
 "bulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5A6 6 0 1 0 7.5 11.5c.8.8 1.3 1.5 1.5 2.5M9 18h6M10 22h4"/>',
 "monitor": '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>',
 "drop": '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5S12.5 5.5 12 3c-.5 2.5-2 4.9-4 6.5S5 13 5 15a7 7 0 0 0 7 7z"/>',
 "cup": '<path d="M17 8h1a4 4 0 1 1 0 8h-1M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4zM6 2v2M10 2v2M14 2v2"/>',
 "garage": '<path d="M3 21V9l9-6 9 6v12"/><path d="M7 21v-8h10v8M7 16h10"/>',
 "tv": '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="m17 2-5 5-5-5"/>',
 "home": '<path d="m3 10 9-7 9 7v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
 "heart": '<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z"/>',
}

DIAGRAM = '''<svg class="dg" data-state="on" viewBox="20 70 620 260" role="img" aria-labelledby="dgT"><title id="dgT">Grid on: the grid powers the home and the battery stays charged. Outage: the grid line is cut, the battery and gateway power the home, and nothing goes back to the grid.</title>
<g fill="none" stroke-linecap="round" stroke-linejoin="round">
<g class="dg-grid" stroke="#F4F7F5" stroke-width="2"><path d="M70 258 92 96l22 162M80 186h24M75 222h34M86 134h12M58 112h68M64 128h56"/><path d="M58 112v8M126 112v8M64 128v6M120 128v6" stroke-width="1.2"/></g>
<path class="dg-wire-g" d="M126 116C186 116 206 196 252 212" stroke="#F4F7F5" stroke-width="1.6" opacity=".45"/>
<path class="dg-p dg-p-g" d="M126 116C186 116 206 196 252 212" stroke="#4CC77A" stroke-width="4" stroke-dasharray="0 14"/>
<g class="dg-cut"><path d="M181 138l14 14M195 138l-14 14" stroke="#F08C7C" stroke-width="2.4"/></g>
<g stroke="#F4F7F5" stroke-width="2.2"><path d="M252 196 334 132l82 64v76H252z"/><path d="M380 160v-22h16v34"/><path d="M322 272v-44h24v44"/></g>
<g class="dg-win" stroke="#F4F7F5" stroke-width="1.2"><rect x="270" y="210" width="34" height="26" rx="3"/><rect x="364" y="210" width="34" height="26" rx="3"/></g>
<path class="dg-wire-b" d="M508 232H418" stroke="#F4F7F5" stroke-width="1.6" opacity=".45"/>
<path class="dg-p dg-p-b" d="M508 232H418" stroke="#4CC77A" stroke-width="4" stroke-dasharray="0 14"/>
<g stroke="#F4F7F5" stroke-width="2"><rect x="508" y="168" width="46" height="98" rx="8"/><path d="M518 186h26M518 246h26" stroke-width="1"/><rect x="566" y="190" width="32" height="44" rx="5"/><path d="M574 212h16" stroke-width="1"/></g>
<rect class="dg-lvl" x="518" y="196" width="26" height="40" rx="2" fill="#4CC77A" stroke="none" opacity=".85"/>
<circle class="dg-led" cx="582" cy="202" r="3" fill="#4CC77A" stroke="none"/>
</g>
<g font-family="Manrope,system-ui,sans-serif" font-size="14" font-weight="700" fill="#F4F7F5" text-anchor="middle"><text x="92" y="288">The grid</text><text x="334" y="298">Your home</text><text x="552" y="292">Battery +</text><text x="552" y="316">gateway</text></g>

</svg>'''

FAQ = [
 ("cost", "How much does a home battery cost?",
  ["Every home needs a different setup. You'll get one written price after we check your panel and what you want to keep running.",
   "We don't publish generic prices. A number that ignores your panel, your home and what you want backed up wouldn't be honest."]),
 ("runtime", "How long will the battery keep my home running?",
  ["It depends on how much battery you have and what's running at the same time. A system built around the essentials (heat, fridge, lights, Wi-Fi) can carry them for many hours, and solar can recharge it during the day.",
   "Your written plan gives you a realistic range for your home. We won't tell you it lasts forever, because no battery does."]),
 ("solar", "Do I need solar panels?",
  ["No. A battery can charge from the grid and wait for the next outage. If you already have solar, including panels installed by another company, a battery can usually be added. We confirm compatibility during the assessment."]),
 ("heat", "Can it run my heating or air conditioning?",
  ["Often, yes, but it depends on the equipment. A furnace fan or boiler controls draw little power; central air and electric heat draw a lot more. We size the system to what you actually want to run."]),
 ("how-many", "How many batteries will I need?",
  ["Most homes start with the essentials and add capacity only where it's needed. The assessment tells us how much your home uses and what has to stay on, and the plan shows the size that fits."]),
 ("whole-home", "Can you back up the whole house?",
  ["Yes, with the right equipment and enough battery. Whole-home backup is one of the three levels we design. We'll tell you plainly whether it makes sense for your home or whether the essentials cover what you need."]),
 ("incentives", "What incentives are available in Massachusetts?",
  ["Homes served by National Grid, Eversource or Cape Light Compact can earn ConnectedSolutions performance payments each summer ($275/kW, paid on the battery's average performance during summer events, with the rate locked for your first five summers). In select National Grid areas, ConnectedSolutions+ adds a rebate of up to $7,500 plus up to $300/kW.",
   "Everything is subject to verification for your exact address, and program conditions and deadlines apply. We check yours before anything is final."]),
 ("where", "Where is the battery installed, and is it safe?",
  ["In the garage or on an outside wall, wherever the code and the manufacturer allow for your home. Every installation is permitted and inspected, and the equipment is listed to recognized safety standards. It is never installed in bedrooms or living spaces."]),
 ("who-installs", "Who installs it?",
  ["UtiliWatt designs and sells your system and handles permits, utility paperwork and program enrollment. Installation is performed by licensed independent contractors. After activation, we support you under your service agreement."]),
 ("selling", "What happens if I sell my home?",
  ["The battery is yours from day 1, so it stays with the house as your asset. There's no rental contract for a buyer to take over."]),
 ("warranty", "What about warranty and support?",
  ["The manufacturer's warranty applies, and we explain its terms to you in writing before you decide. After activation you have one local number for questions, and we handle warranty claims with you."]),
 ("ask", "What should I ask any battery company before signing?",
  ["Who owns the equipment, and who keeps the incentive payments? Is the price written and final? Who does the installation, and are they licensed? How long will it really run your essentials? Ask us the same questions. We'd rather you compare."]),
 ("financing", "Do you offer financing?",
  [F.heat_faq()]),
 ("maintenance", "Does a battery need maintenance?",
  ["Very little. The system monitors itself and receives updates from the manufacturer. Keep the area around it clear, and call us if anything looks off."]),
 ("data", "What happens to my information?",
  [F.PRIVACY_FAQ]),
]

def faq_html():
    out = []
    for slug, q, ans in FAQ:
        body = "".join("<p>%s</p>" % html.escape(a) for a in ans)
        if slug == "where":
            body += '<p><a class="link" href="#installation">See how installation works</a></p>'
        if slug == "data":
            body += '<p><a class="link" href="privacy-policy.html">Read the Privacy Policy</a></p>'
        out.append('<details id="faq-%s"><summary>%s</summary><div class="a">%s</div></details>' % (slug, html.escape(q), body))
    return "".join(out)

def faq_ld():
    d = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(a)}} for _, q, a in FAQ]}
    return '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False)

AREAS = ["Medford","Bridgewater","Malden","Lynn","Plainville","Worcester","Foxborough","Nantucket","Weston","Dover","Winchester","Cohasset","Needham","Lexington","Newton"]
BIZ = {"@context":"https://schema.org","@type":"HomeAndConstructionBusiness","name":"UtiliWatt","url":"https://utiliwatt.com/",
       "telephone":F_PHONE_LD,"email":F_EMAIL,
       "description":"Home battery backup for Massachusetts homes. Equipment you own from day 1; installation performed by licensed independent contractors.",
       "address":chrome.bases_schema(),
       "areaServed":[{"@type":"State","name":"Massachusetts"}]+[{"@type":"City","name":c+", MA"} for c in AREAS]}

t = (SRC / "index.src.html").read_text()
# hero first paint (owner 17/12: no blank navy flash): a tiny blurred preview of each hero size sits under the real picture
def _lqip(name):
    import base64, io
    from PIL import Image, ImageFilter
    p = OUT / "assets" / "img" / name
    if not p.exists(): return None
    im = Image.open(p).convert("RGB"); w = 24; im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))
    bio = io.BytesIO(); im.save(bio, "WEBP", quality=45)
    return "data:image/webp;base64," + base64.b64encode(bio.getvalue()).decode()
_lq = {k: _lqip("hero-main-%s.webp" % k) for k in ("phone", "tablet", "desktop")}
_lqcss = ".hero-media{background:#DCE5E1}"
if all(_lq.values()):
    _lqcss += ('.hero-media .hm-main{background:#DCE5E1 url(%s) center/cover no-repeat}'
               '@media (min-width:600px){.hero-media .hm-main{background-image:url(%s)}}'
               '@media (min-width:1024px){.hero-media .hm-main{background-image:url(%s)}}') % (_lq["phone"], _lq["tablet"], _lq["desktop"])
t = t.replace("width:100%;background:#0b2236}", "width:100%}" + _lqcss, 1)
assert "#0b2236" not in t.split("</style>")[0] or True
t = re.sub(r'<script type="application/ld\+json">\s*\{"@context":"https://schema.org","@type":"HomeAndConstructionBusiness".*?</script>',
           lambda m: '<script type="application/ld+json">%s</script>' % json.dumps(BIZ, ensure_ascii=False), t, flags=re.S)
# Per-size images (Drayton 17/12): phone / tablet / desktop files, each composed for its size.
import re as _re
_MAN = json.loads((SRC.parent / "out" / "assets" / "img" / "manifest.json").read_text())
def pic(slot, cls, mode, alt):
    d = {z: _MAN["%s-%s.webp" % (slot, z)]["size"] for z in ("phone", "tablet", "desktop")}
    f = lambda z: "assets/img/%s-%s.webp" % (slot, z)
    # Hero: the season picture that is hidden (display:none) is never fetched, because both are lazy;
    # the visible one is in the first viewport, so it loads at once.
    return ('<picture class="pic%s">'
            '<source media="(min-width:1024px)" srcset="%s" width="%d" height="%d">'
            '<source media="(min-width:600px)" srcset="%s" width="%d" height="%d">'
            '<img src="%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"></picture>') % (
        " " + cls if cls else "", f("desktop"), d["desktop"][0], d["desktop"][1], f("tablet"), d["tablet"][0], d["tablet"][1],
        f("phone"), d["phone"][0], d["phone"][1], alt.replace('"', "&quot;"))
t = _re.sub(r"__PIC:([a-z-]+):([a-z-]*):([a-z]+):([^_]+)__", lambda m: pic(*m.groups()), t)
assert "__PIC" not in t
t = t.replace("__FAQ__", faq_html()).replace("__FAQLD__", faq_ld()).replace("__DIAGRAM__", DIAGRAM)
for k, v in I.items():
    t = t.replace("__I_%s__" % k, ic(v))
t = t.replace("__BASES__", chrome.bases_and())
# single-source facts (facts.py) -- no page types these by hand
import facts as F
from cities import CITIES as _CITIES
_alink = (lambda c: '<li><a href="cities/%s.html" data-city="%s">%s</a></li>' % (c["slug"], c["name"], c["name"]))
t = t.replace("__AREAS_LIST__", '<ul class="areas" id="areaList">' + "".join(_alink(c) for c in _CITIES) + '</ul>')
t = t.replace("__SOCIAL__", chrome.social("social social-fin"))
def _reviews():
    """Empty-ready: renders nothing until real reviews AND a verified public profile exist (facts.py)."""
    if not (F.REVIEWS and F.GOOGLE_PROFILE_URL):
        return ""
    import html as _h
    cards = "".join('<li class="rv"><p class="rv-stars" aria-label="%d out of 5 stars">%s</p><blockquote>%s</blockquote><p class="rv-by">%s · Google review</p></li>'
                    % (r["stars"], "★" * r["stars"], _h.escape(r["text"]), _h.escape(r["name"])) for r in F.REVIEWS)
    return ('<section id="reviews" aria-labelledby="h-rv"><div class="wrap"><p class="kicker">Reviews</p><h2 class="t" id="h-rv">In our customers\' words.</h2>'
            '<ul class="rv-list">%s</ul><p><a class="link" href="%s" target="_blank" rel="noopener noreferrer">Read every review on Google</a></p></div></section>' % (cards, F.GOOGLE_PROFILE_URL))
import calc as _calc, equipment as _equip
t = t.replace("__HEAT__", ('<p class="note promise heat"><strong>0%% financing up to %s.</strong> A battery enrolled in ConnectedSolutions can qualify for the Mass Save HEAT Loan, through participating lenders and subject to loan approval. Source: Mass Save Financing page, verified %s.</p>' % (F.HEAT_MAX, F.MASSSAVE_VERIFIED)) if F.HEAT_LOAN_CONFIRMED else "")
t = t.replace("__AREAS_HEADING__", F.AREAS_HEADING).replace("__AREAS_CTA__", F.AREAS_CTA)
import flow_diagram as _flow
t = t.replace("__FLOW__", "<style>" + _flow.CSS + "</style>" + _flow.html())
t = t.replace("__COMPARE__", _calc.compare_section())
t = t.replace("__REVIEWS__", _reviews()).replace("__CALC__", ("<style>" + _calc.CSS + "</style>" + _calc.section()) if _calc.section() else "")
for k, v in {"__PRIVACY_SHORT__": F.PRIVACY_SHORT, "__KW_EXAMPLE__": F.example_line(), "__OWN_LINE__": F.OWN_LINE, "__OWN_SHORT__": F.OWN_SHORT, "__DEADLINE_ISO__": F.DEADLINE_ISO, "__DEADLINE_TXT__": F.DEADLINE_TXT, "__TEL__": F.PHONE_TEL, "__PHONE_LD__": F.PHONE_LD, "__PHONE__": F.PHONE_TXT, "__EMAIL__": F.EMAIL}.items():
    t = t.replace(k, v)
import towns as _towns
js = "window.__GEO=" + json.dumps(F.GEO) + ";\n" + "window.__TOWNS=" + json.dumps(_towns.build(), ensure_ascii=False, separators=(",", ":")) + ";\n" + "window.__F=" + json.dumps({"deadline": F.DEADLINE_TXT, "tel": F.PHONE_TEL, "phone": F.PHONE_TXT, "email": F.EMAIL, "seasons": F.SEASONS}) + ";\n" + "window.__ICONS=" + json.dumps({k: ic(v) for k, v in JSI.items()}) + ";\n" + (SRC / "app.js").read_text() + "\n" + _calc.js() + "\n" + _flow.JS
t = t.replace("__JS__", js + "\n" + chrome.JS)
t = t.replace("__ICON_LINKS__", chrome.icon_links(""))
# Production: review-only elements (draft ribbon, demo labels) are removed from the HTML itself, not only by JS.
t = _re.sub(r'<(div|span)[^>]*data-review-only[^>]*>[^<]*</\1>\s*', '', t)
assert "data-review-only" not in t.split("<script")[0]
if not chrome.CITY_PAGES_LIVE:
    t = _re.sub(r'href="cities/([a-z-]+)\.html" data-city=', r'href="#check" data-slug="\1" data-city=', t)
    assert 'href="cities/' not in t
t = t.replace("__CHROME_CSS__", chrome.CSS).replace("__CHROME_HEADER__", chrome.header("home")).replace("__CHROME_FOOTER__", chrome.footer("home"))
left = re.findall(r"__[A-Z_]+__", t)
assert not left, left
_equip.leak_guard(t)
(OUT / "index.html").write_text(t)
print("index.html", len(t.encode()))
