"""Site chrome (header, menu, footer, bottom bar, logo, brand mark) for ALL pages.

Single source of truth (Addition 14 + refinement): every page gets the same parts,
each one built for its device class. Phone (<600), tablet (600-1023) and
desktop (>=1024) each get a layout made for them, not one layout scaled up or down.
Checklist section V.
"""
from cities import CITIES

from facts import PHONE_TEL, PHONE_TXT, EMAIL, SOCIAL, PRIVACY_SHORT, bases_and, bases_schema, AREAS_CTA, FOOTER_AREAS_HEADING  # single source (facts.py)
# Launch 17/12 (Drayton): homepage + Privacy + Terms go live first; the 15 city pages follow.
# Set True when the city pages are published, then rebuild.
CITY_PAGES_LIVE = True


NAV = [("Home Backup", "#home-backup"), ("How It Works", "#how-it-works"),
       ("Incentives", "#incentives"), ("Service Areas", "#areas"), ("FAQ", "#faq")]

_P = {
 "PHONE": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
 "CHAT": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
 "MAIL": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 "MENU": '<path d="M4 7h16M4 12h16M4 17h16"/>',
 "X": '<path d="M6 6l12 12M18 6 6 18"/>',
 "CHEV": '<path d="m9 6 6 6-6 6"/>',
 "PIN": '<path d="M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
 "UP": '<path d="m6 15 6-6 6 6"/>',
}

_BRAND = {  # filled brand glyphs, monochrome (currentColor)
 "Facebook": '<path d="M14 8h3V4h-3c-2.8 0-4 1.7-4 4.3V10H7v4h3v8h4v-8h3l1-4h-4V8.6c0-.4.3-.6.7-.6z"/>',
 "Instagram": '<g fill="none" stroke="currentColor" stroke-width="2"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/></g><circle cx="17.2" cy="6.8" r="1.2"/>',
 "Threads": '<path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M15.2 12a3.2 3.2 0 1 1-6.4 0 3.2 3.2 0 0 1 6.4 0v1.3c0 1.4.9 2.2 2 2.2s2.2-.9 2.2-3.2A7.6 7.6 0 1 0 15 19"/>',
 "TikTok": '<path d="M16.5 3c.4 2.4 1.9 3.9 4.5 4.1v3.4c-1.7.1-3.2-.4-4.5-1.3v6.3c0 3.4-2.6 5.5-5.6 5.5-3.2 0-5.4-2.5-5.4-5.4 0-3.3 2.9-5.7 6.4-5.2v3.5c-1.5-.4-3 .5-3 1.9 0 1.1.9 2 2 2 1.3 0 2.1-.9 2.1-2.3V3z"/>',
}
def social(cls="social"):
    """Social links (footer + contact only). Single source: facts.SOCIAL."""
    li = "".join('<li><a href="%s" target="_blank" rel="noopener noreferrer me" aria-label="UtiliWatt on %s (opens in a new tab)" data-social="%s">'
                 '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true" focusable="false">%s</svg></a></li>'
                 % (u, n, n, _BRAND[n]) for n, u in SOCIAL)
    return '<ul class="%s" aria-label="UtiliWatt on social media">%s</ul>' % (cls, li) if SOCIAL else ""

def icon(name, cls="ic"):
    return ('<svg class="%s" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>') % (cls, _P[name])


# ---------- Logo: the OFFICIAL package (UtiliWatt_Final_Logo_Package.zip) ----------
# hdr  = UtiliWatt_Signature_Premium.svg (light backgrounds), shown at a set height per device class.
# foot = UtiliWatt_White.svg (the package's reverse version for dark backgrounds).
# Vector files at their own proportions (817 x 195 viewBox, whitespace kept): never stretched, cropped or recoloured.
LOGO_FILE = {"hdr": "utiliwatt-logo.svg", "foot": "utiliwatt-logo-white.svg"}
def logo(use, href, p=""):
    return ('<a class="logo logo--%s" href="%s" aria-label="UtiliWatt home">'
            '<img src="%sassets/brand/%s" width="817" height="195" alt=""></a>') % (use, href, p, LOGO_FILE[use])


# ---------- Brand mark / favicon ----------
# Dot's verified W-with-bolt favicon set (GG 17/12): favicon.ico/.svg, favicon-16/32/48, apple-touch-icon,
# icon-192/512, site.webmanifest. A plain W without the bolt must never ship (Drayton 17/12).


def icon_links(p=""):
    """Favicon set = Dot's verified W-with-bolt set (OFFICIAL ASSETS, 17/12), used as delivered."""
    return ('<link rel="icon" href="{p}assets/brand/favicon.ico" sizes="16x16 32x32 48x48">'
            '<link rel="icon" href="{p}assets/brand/favicon.svg" type="image/svg+xml">'
            '<link rel="icon" href="{p}assets/brand/favicon-32.png" sizes="32x32" type="image/png">'
            '<link rel="icon" href="{p}assets/brand/favicon-16.png" sizes="16x16" type="image/png">'
            '<link rel="icon" href="{p}assets/brand/favicon-48.png" sizes="48x48" type="image/png">'
            '<link rel="apple-touch-icon" href="{p}assets/brand/apple-touch-icon.png">'
            '<link rel="manifest" href="{p}assets/brand/site.webmanifest">'
            '<meta name="theme-color" content="#09283E">').format(p=p)


def _href(page, p, anchor):
    """Section links: real anchors on the homepage, index.html#x everywhere else."""
    return anchor if page == "home" else p + "index.html" + anchor

def _check(page, p):
    # Homepage and city pages carry their own address form (#check); legal pages send people to the homepage planner.
    return "#check" if page in ("home", "city") else p + "index.html#check"


def header(page="home", p=""):
    home = "#top" if page == "home" else p + "index.html"
    # city pages live under "Service Areas", so that link shows as current there
    nav = "".join('<a href="%s"%s>%s</a>' % (_href(page, p, h), ' aria-current="page"' if (page == "city" and h == "#areas") else "", t) for t, h in NAV)
    rows = "".join('<a class="srow" href="%s"><span>%s</span>%s</a>' % (_href(page, p, h), t, icon("CHEV", "ic chev")) for t, h in NAV)
    chk = _check(page, p)
    return f'''<header class="hdr" id="hdr" data-page="{page}">
  <div class="wrap hdr-in">
    {logo("hdr", home, p)}
    <nav class="hnav" aria-label="Main">{nav}</nav>
    <div class="hact">
      <a class="hcall" href="tel:{PHONE_TEL}" aria-label="Call {PHONE_TXT}">{icon("PHONE")}<span class="hcall-n">{PHONE_TXT}</span></a>
      <a class="btn btn-hdr js-check" href="{chk}">Check My Home</a>
      <button class="hmenu" id="menuBtn" type="button" aria-expanded="false" aria-controls="sheet" aria-label="Open menu">
        <span class="hm-open">{icon("MENU")}<span class="hm-t">Menu</span></span><span class="hm-close">{icon("X")}<span class="hm-t">Close</span></span>
      </button>
    </div>
  </div>
</header>
<div class="scrim" id="scrim" hidden></div>
<div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-label="Menu" hidden>
  <nav class="snav" aria-label="Menu">{rows}</nav>
  <a class="btn btn-block js-check" href="{chk}">Check My Home</a>
  <div class="qa qa--sheet">
    <a class="qa-b" href="tel:{PHONE_TEL}">{icon("PHONE")}<span>Call</span></a>
    <a class="qa-b" href="sms:{PHONE_TEL}">{icon("CHAT")}<span>Text</span></a>
    <a class="qa-b" href="mailto:{EMAIL}">{icon("MAIL")}<span>Email</span></a>
  </div>
  <p class="smeta">{icon("PIN", "ic ic-s")}Based in {bases_and()}, Massachusetts</p>
  <p class="smeta smeta-l"><a href="{p}privacy-policy.html">Privacy Policy</a><a href="{p}terms.html">Terms &amp; Conditions</a></p>
</div>'''


def footer(page="home", p=""):
    home = "#top" if page == "home" else p + "index.html"
    explore = "".join('<li><a href="%s">%s</a></li>' % (_href(page, p, h), t) for t, h in NAV)
    chk = _check(page, p)
    if CITY_PAGES_LIVE:
        areas = "".join('<li><a href="%scities/%s.html">%s</a></li>' % (p, c["slug"], c["name"]) for c in CITIES)
    else:  # launch 17/12: city pages not published yet -> each town opens the checker for that town
        areas = "".join('<li><a href="%s" data-city="%s" data-slug="%s">%s</a></li>' % (chk, c["name"], c["slug"], c["name"]) for c in CITIES)
    return f'''<footer class="ftr" id="ftr">
  <div class="wrap">
    <div class="f-top">
      <div class="f-id">
        {logo("foot", home, p)}
        <p class="f-tag">Home battery backup for Massachusetts homes.</p>
        <p class="f-base">{icon("PIN", "ic ic-s")}Based in {bases_and()}, Massachusetts</p>
        {social()}
      </div>
      <div class="f-act">
        <a class="btn js-check" href="{chk}">Check My Home</a>
        <a class="btn btn-ghost-w" href="tel:{PHONE_TEL}">{icon("PHONE")}{PHONE_TXT}</a>
      </div>
    </div>
    <div class="f-cols">
      <div class="f-col f-contact"><h2>Contact</h2><ul>
        <li><a href="tel:{PHONE_TEL}">{icon("PHONE", "ic ic-s")}<span>Call {PHONE_TXT}</span></a></li>
        <li><a href="sms:{PHONE_TEL}">{icon("CHAT", "ic ic-s")}<span>Text {PHONE_TXT}</span></a></li>
        <li><a href="mailto:{EMAIL}">{icon("MAIL", "ic ic-s")}<span>{EMAIL}</span></a></li></ul></div>
      <div class="f-col f-explore"><h2>Explore</h2><ul>{explore}</ul></div>
      <details class="f-col f-areas" id="fAreas" open><summary><h2>{FOOTER_AREAS_HEADING}</h2>{icon("CHEV", "ic chev")}</summary>
        <ul>{areas}</ul><a class="f-all" href="{_href(page, p, "#check")}">{AREAS_CTA}</a></details>
    </div>
    <div class="f-bot">
      <p class="f-note">Installation performed by licensed independent contractors. {PRIVACY_SHORT} Incentives are offered in select areas, subject to verification; program conditions and deadlines apply.</p>
      <div class="f-legal"><span>© 2026 UtiliWatt</span><a href="{p}privacy-policy.html">Privacy Policy</a><a href="{p}terms.html">Terms &amp; Conditions</a><a class="f-totop" href="#top">Back to top <span aria-hidden="true">↑</span></a></div>
    </div>
  </div>
</footer>
<nav class="bbar" id="bbar" aria-label="Quick contact">
  <a class="qa-b" href="tel:{PHONE_TEL}">{icon("PHONE")}<span>Call</span></a>
  <a class="qa-b" href="sms:{PHONE_TEL}">{icon("CHAT")}<span>Text</span></a>
  <a class="qa-b qa-p js-check" href="{chk}"><span>Check My Home</span></a>
</nav>
<button class="totop" id="toTop" type="button" aria-label="Back to top">{icon("UP")}</button>'''


CSS = r"""
/* ONE spacing system for the whole site (owner 17/12): every vertical gap is one of these three steps */
:root{--sec:44px;--sec-h:22px;--strip:14px}
@media (min-width:600px){:root{--sec:56px;--sec-h:28px}}
@media (min-width:1024px){:root{--sec:76px;--sec-h:38px}}

/* ===== SITE CHROME (chrome.py) — checklist §V ===== */
.ribbon{background:var(--navy-deep);color:#F2CD6B;text-align:center;font-size:.72rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;padding:6px 12px}
.ic{width:20px;height:20px;flex:none}.ic-s{width:16px;height:16px}

/* Logo: built per use (provisional until the official SVG) */
.logo{display:inline-flex;align-items:center;min-height:44px;text-decoration:none;font-weight:800;line-height:1;white-space:nowrap;flex:none}
.logo img{display:block;width:auto;height:26px}
@media (min-width:600px){.logo--hdr img{height:29px}}
@media (min-width:1024px){.logo--hdr img{height:32px}}
.logo--foot img{height:32px}

/* Buttons: one family. Sizes per context */
.btn-hdr{display:none}
.btn-block{width:100%}

/* Header */
.hdr{position:sticky;top:0;z-index:50;background:#fff;border-bottom:1px solid transparent;transition:border-color .2s,box-shadow .2s}
.hdr.scrolled{border-bottom-color:var(--line);box-shadow:0 4px 16px rgba(9,40,62,.05)}
.hdr-in{display:flex;align-items:center;gap:12px;min-height:var(--hh)}
.hnav{display:none}
.hact{margin-left:auto;display:flex;align-items:center;gap:8px}
.hcall{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-width:44px;height:44px;border-radius:12px;color:var(--navy);text-decoration:none;font-weight:700;font-variant-numeric:tabular-nums;transition:background .15s}
.hcall:hover{background:var(--mist)}
.hcall-n{display:none}
.hmenu{display:inline-flex;align-items:center;justify-content:center;height:44px;padding:0 14px 0 12px;border-radius:12px;border:1px solid var(--line);background:#fff;color:var(--navy);font-weight:700;font-size:.95rem;cursor:pointer;transition:background .15s,border-color .15s}
.hmenu:hover{background:var(--mist)}
.hmenu>span{display:inline-flex;align-items:center;gap:8px}
.hm-close{display:none!important}
.hmenu[aria-expanded="true"]{background:var(--mist);border-color:var(--mist)}
.hmenu[aria-expanded="true"] .hm-open{display:none!important}
.hmenu[aria-expanded="true"] .hm-close{display:inline-flex!important}
/* phone: icon-only call button framed like the menu button */
@media (max-width:599px){.hcall{width:44px;border:1px solid var(--line)}}
/* tablet */
@media (min-width:600px){
  .btn-hdr{display:inline-flex;min-height:44px;padding:0 18px;font-size:.95rem;border-radius:12px}
  .hcall{padding:0 12px}.hcall-n{display:inline}
  .hact{gap:10px}
}
/* desktop */
@media (min-width:1024px){
  .hnav{display:flex;align-items:center;gap:2px;margin-left:20px}
  .hnav a{position:relative;display:inline-flex;align-items:center;height:44px;padding:0 12px;border-radius:10px;color:var(--ink-2);text-decoration:none;font-weight:600;font-size:.95rem;white-space:nowrap;transition:background .15s,color .15s}
  .hnav a:hover{background:var(--mist);color:var(--navy)}
  .hnav a[aria-current="true"],.hnav a[aria-current="page"]{color:var(--navy)}
  .hnav a[aria-current="true"]::after,.hnav a[aria-current="page"]::after{content:"";position:absolute;left:12px;right:12px;bottom:6px;height:2px;border-radius:2px;background:var(--green)}
  .hmenu{display:none}
  .hact{gap:6px}
  .btn-hdr{margin-left:6px}
}
@media (min-width:1024px) and (max-width:1179px){.hnav{margin-left:10px}.hnav a{padding:0 9px;font-size:.9rem}.hnav a[aria-current="true"]::after,.hnav a[aria-current="page"]::after{left:9px;right:9px}}

/* Menu: phone = full-height panel; tablet = anchored card with scrim. Not used at >= 1024 */
.scrim{position:fixed;inset:0;z-index:48;background:rgba(6,28,44,.32);opacity:0;transition:opacity .18s}
.scrim.on{opacity:1}
.sheet{position:fixed;z-index:49;left:0;right:0;top:var(--sheet-top,var(--hh));bottom:0;background:#fff;overflow-y:auto;overscroll-behavior:contain;
  padding:8px var(--gut) calc(20px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:14px;
  opacity:0;transform:translateY(-6px);transition:opacity .18s,transform .18s}
.sheet.on{opacity:1;transform:none}
.sheet[hidden],.scrim[hidden]{display:none}
.snav{display:flex;flex-direction:column}
.srow{display:flex;align-items:center;justify-content:space-between;min-height:56px;padding:0 4px;border-bottom:1px solid var(--line);color:var(--navy);text-decoration:none;font-weight:700;font-size:1.06rem}
.srow .chev{color:#9AAAB5;width:18px;height:18px}
.srow:active{background:var(--mist)}
.smeta{display:flex;align-items:center;gap:6px;margin:0;color:var(--muted);font-size:.88rem}
.smeta-l{gap:18px;margin-top:-6px}.smeta-l a{color:var(--muted);display:inline-flex;align-items:center;min-height:44px}
@media (min-width:600px){
  .sheet{left:auto;right:var(--gut);bottom:auto;width:380px;max-height:calc(100vh - var(--sheet-top,var(--hh)) - 16px);margin-top:8px;
    border:1px solid var(--line);border-radius:16px;box-shadow:0 18px 48px rgba(9,40,62,.18);padding:10px 18px 14px}
}
@media (min-width:1024px){.sheet,.scrim{display:none!important}}
html.menu-open{overflow:hidden}

/* Quick-action buttons: the same part in the bottom bar and the menu */
.qa{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.qa-b{display:flex;align-items:center;justify-content:center;gap:7px;min-height:48px;padding:0 10px;border-radius:12px;background:var(--mist);color:var(--navy);text-decoration:none;font-weight:700;font-size:.95rem;white-space:nowrap;transition:background .15s}
.qa-b:hover{background:#E8EEEC}
.qa-b .ic{width:18px;height:18px}
.qa-p{background:var(--green);color:#fff;font-weight:800}.qa-p:hover{background:var(--green-2)}

/* Bottom bar: phone and small tablet only */
.bbar{position:fixed;left:0;right:0;bottom:0;z-index:60;display:grid;grid-template-columns:1fr 1fr 1.5fr;gap:8px;padding:8px var(--gut) calc(8px + env(safe-area-inset-bottom,0px));
  background:rgba(255,255,255,.98);border-top:1px solid var(--line);transition:transform .2s}
.bbar.away,.bbar.at-check{transform:translateY(110%)}
.bbar>.qa-b{min-width:0}
/* narrow phones (320-359): icon-only Call/Text, CTA takes the rest */
@media (max-width:359px){.bbar{grid-template-columns:52px 52px minmax(0,1fr);padding-left:12px;padding-right:12px}
  .bbar>.qa-b:not(.qa-p){padding:0}
  .bbar>.qa-b:not(.qa-p) span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
@media (min-width:820px){.bbar{display:none}}
/* Back to top (owner finding 17/12): every page, phone + desktop. Sits ABOVE the bottom call bar on phones
   (--bbh = live bar height), hides while a form field is in use or the menu is open, never covers the call button. */
.totop{position:fixed;right:max(14px,env(safe-area-inset-right,0px));bottom:calc(var(--bbh,0px) + 14px);z-index:55;width:44px;height:44px;border-radius:50%;border:1px solid rgba(9,40,62,.12);background:rgba(255,255,255,.92);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);color:var(--navy);box-shadow:0 8px 24px rgba(9,40,62,.14);display:grid;place-items:center;cursor:pointer;opacity:0;visibility:hidden;transform:translateY(8px);transition:opacity .25s,transform .25s,visibility 0s linear .25s,background .2s}
.totop.show{opacity:1;visibility:visible;transform:none;transition:opacity .25s,transform .25s,visibility 0s,background .2s}
.totop:hover{background:#fff;color:var(--green)}
.totop:focus-visible{outline:2px solid var(--green);outline-offset:3px}
@media (min-width:820px){.totop{right:24px;bottom:24px;width:48px;height:48px}}
@media (prefers-reduced-motion:reduce){.totop,.totop.show{transition:none}}

/* Clear-all button inside text fields (owner 17/12) */
.clr{position:relative;display:block;min-width:0}
.clr>input{width:100%;padding-right:44px!important}
.clr-x{position:absolute;top:50%;right:6px;transform:translateY(-50%);width:32px;height:32px;border:0;border-radius:50%;background:transparent;color:var(--navy);display:grid;place-items:center;cursor:pointer;opacity:.55;transition:opacity .15s,background .15s}
.clr-x::before{content:"";width:20px;height:20px;border-radius:50%;background:#E3EBF0 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M6.5 6.5l7 7M13.5 6.5l-7 7' stroke='%2309283E' stroke-width='1.8' stroke-linecap='round'/%3E%3C/svg%3E") center/20px no-repeat}
.clr-x:hover,.clr-x:focus-visible{opacity:1}
.clr-x:hover::before{background-color:#D3E9DB}
.clr-x:focus-visible{outline:2px solid var(--green);outline-offset:1px}
.clr-x[hidden]{display:none}
.tone-navy .clr-x::before,.final .clr-x::before{background-color:#D9E4EA}

/* Inline field messages (micro-detail sweep 17/12) */
.ferr{margin:6px 0 0;font-size:.86rem;line-height:1.4;color:#B42318;font-weight:600;display:flex;gap:6px;align-items:flex-start}
.ferr::before{content:"!";flex:0 0 16px;height:16px;border-radius:50%;background:#B42318;color:#fff;font-size:.7rem;font-weight:800;display:grid;place-items:center;margin-top:1px}
.tone-navy .ferr,.final .ferr{color:#FFB4A9}.tone-navy .ferr::before,.final .ferr::before{background:#FFB4A9;color:#09283E}
input[aria-invalid=true]{border-color:#B42318!important;box-shadow:0 0 0 1px #B42318 inset}
button[aria-busy=true]{opacity:.75;cursor:progress}

/* Address autocomplete + use-my-location (owner #2/#5) */
.ac{position:relative}
.ac-list{position:absolute;left:0;right:0;top:calc(100% + 6px);z-index:70;margin:0;padding:6px;list-style:none;background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 18px 40px rgba(9,40,62,.16);max-height:min(320px,50vh);overflow:auto}
.ac-list[hidden]{display:none}
.ac-opt{display:flex;flex-direction:column;justify-content:center;min-height:44px;padding:8px 12px;border-radius:10px;cursor:pointer;color:var(--navy);line-height:1.3}
.ac-opt b{font-weight:700}
.ac-opt span{font-size:.84rem;color:var(--muted)}
.ac-opt[aria-selected=true],.ac-opt:hover{background:#EEF6F1}
.ac-foot{padding:6px 12px 2px;font-size:.72rem;color:var(--muted)}
.ac-none{padding:10px 12px;font-size:.88rem;color:var(--ink-2);line-height:1.4}
.ac-list{position:static;margin-top:6px;box-shadow:0 8px 20px rgba(9,40,62,.10)}.cap-row{align-items:start}/* every width: the list pushes the actions down instead of covering them (GG live test #1) */
.geo-btn{display:inline-flex;align-items:center;gap:6px;margin-top:10px;padding:8px 12px 8px 10px;min-height:40px;border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--navy);font:inherit;font-size:.9rem;font-weight:700;cursor:pointer;transition:border-color .2s,background .2s}
.geo-btn:hover{border-color:var(--green);background:#F6FBF8}
.geo-btn:focus-visible{outline:2px solid var(--green);outline-offset:2px}
.geo-btn svg{width:18px;height:18px;color:var(--green)}
.geo-btn[aria-busy=true]{opacity:.7;cursor:progress}
.tone-navy .geo-btn,.final .geo-btn{background:transparent;color:#fff;border-color:rgba(255,255,255,.35)}
.tone-navy .geo-btn svg,.final .geo-btn svg{color:#7FD6A0}
.geo-msg{display:flex;gap:8px;align-items:flex-start;margin:8px 0 0;padding:9px 12px;border-radius:10px;font-size:.9rem;line-height:1.4;font-weight:600;color:var(--navy);background:#EEF3F1;border:1px solid #D5E1DC}.geo-msg[hidden]{display:none}.geo-msg::before{content:'';flex:none;width:16px;height:16px;margin-top:2px;border-radius:50%;background:var(--navy)}.geo-msg[data-tone=busy]::before{background:none;border:2px solid #9FB4AC;border-top-color:var(--green);animation:geospin .8s linear infinite}.geo-msg[data-tone=ok]{background:#E8F5EC;border-color:#B7DCC3;color:#0A5A27}.geo-msg[data-tone=ok]::before{background:var(--green) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 8.2l2.6 2.5L12 5.4' fill='none' stroke='%23fff' stroke-width='2'/%3E%3C/svg%3E") center/16px no-repeat}.geo-msg[data-tone=warn]{background:#FFF6E5;border-color:#F0D49A;color:#6B4A00}.geo-msg[data-tone=warn]::before{background:#B7791F url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M8 4v5M8 11.2v.3' fill='none' stroke='%23fff' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E") center/16px no-repeat}.geo-btn[aria-busy=true] svg{animation:geospin 1.2s linear infinite}@keyframes geospin{to{transform:rotate(360deg)}}@media (prefers-reduced-motion:reduce){.geo-msg[data-tone=busy]::before,.geo-btn[aria-busy=true] svg{animation:none}}

/* Footer */
.ftr{background:var(--navy-deep);color:#A9BDCA;font-size:.93rem;padding:var(--sec) 0 var(--sec-h)}
.ftr a{color:#E3EEF4;text-decoration:none}
.ftr a:hover{color:#fff;text-decoration:underline;text-underline-offset:3px}
.ftr h2{margin:0;font-size:.75rem;letter-spacing:.12em;text-transform:uppercase;color:#fff;font-weight:800}
.ftr ul{list-style:none;margin:0;padding:0}
.f-top{display:grid;gap:20px;padding-bottom:28px;border-bottom:1px solid rgba(255,255,255,.10)}
.f-tag{margin:10px 0 0;color:#C9D7E0;max-width:44ch}
.social{list-style:none;margin:14px 0 0;padding:0;display:flex;gap:10px}
.social a{display:grid;place-items:center;width:40px;height:40px;border-radius:50%;border:1px solid rgba(255,255,255,.22);color:#E3EEF4;transition:background .2s,border-color .2s,color .2s}
.social a:hover{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.5);color:#fff}
.social a:focus-visible{outline:2px solid #7FD6A0;outline-offset:2px}
.f-base{display:flex;align-items:center;gap:6px;margin:6px 0 0;color:#E3EEF4;font-weight:700}
.f-act{display:none;gap:10px}
/* the bottom bar already carries Check / Call / Text below 820 px, so the footer action pair only appears from 820 up */
@media (min-width:820px){.f-act{display:grid}}
.f-act .btn{width:100%}
.f-act .btn .ic{width:18px;height:18px}
.f-cols{display:grid;gap:26px;padding:28px 0}
.f-col ul{display:grid;margin-top:8px}
.f-col li a{display:inline-flex;align-items:center;gap:8px;min-height:44px}
.f-contact .ic{color:#7FD6A0}
.f-explore ul{grid-template-columns:1fr 1fr;column-gap:16px}
.f-areas summary{list-style:none;display:flex;align-items:center;gap:10px;min-height:44px;cursor:pointer}
.f-areas summary::-webkit-details-marker{display:none}
.f-count{color:#7F97A6;font-size:.85rem}
.f-areas summary .chev{margin-left:auto;transform:rotate(90deg);transition:transform .2s;color:#7F97A6}
.f-areas[open] summary .chev{transform:rotate(-90deg)}
.f-areas ul{grid-template-columns:1fr 1fr;column-gap:16px;margin-top:2px}
.f-all{display:inline-flex;align-items:center;min-height:44px;margin-top:4px;color:#7FD6A0!important;font-weight:700}
.f-bot{display:grid;gap:12px;padding-top:20px;border-top:1px solid rgba(255,255,255,.10)}
.f-bot{padding-right:58px}@media (min-width:820px){.f-bot{padding-right:64px}}/* keeps the legal links clear of the back-to-top button (owner 17/12) */
.f-note{margin:0;font-size:.82rem;line-height:1.55;color:#8CA3B1;max-width:92ch}
.f-legal{display:flex;flex-wrap:wrap;align-items:center;gap:0 18px;font-size:.85rem;color:#8CA3B1}
.f-legal a{display:inline-flex;align-items:center;min-height:44px;color:#C9D7E0}.f-legal .f-totop{margin-left:auto;font-weight:700;color:#fff}
/* pointer:fine (mouse) gets a tighter link rhythm; touch keeps 44 px targets */
@media (pointer:fine){.f-col li a,.f-legal a,.f-all{min-height:32px}.f-col ul{margin-top:10px}}
/* tablet */
@media (min-width:600px){
  .f-top{grid-template-columns:1fr auto;align-items:end}
  .f-act{grid-auto-flow:column}
  .f-act .btn{width:auto}
  .f-cols{grid-template-columns:1fr 1fr;column-gap:32px}
  .f-explore ul{grid-template-columns:1fr}
  .f-areas{grid-column:1 / -1}
  .f-areas summary{pointer-events:none;min-height:0}
  .f-areas summary .chev,.f-count{display:none}
  .f-areas ul{grid-template-columns:repeat(3,1fr);margin-top:10px}
  .f-bot{grid-template-columns:1fr auto;align-items:end;column-gap:32px}
}
/* desktop */
@media (min-width:1024px){
  .f-cols{grid-template-columns:1fr 1fr 2.2fr;column-gap:48px;padding:36px 0}
  .f-areas{grid-column:auto}
}
@media (prefers-reduced-motion:reduce){.sheet,.scrim,.bbar,.hdr,.f-areas summary .chev{transition:none}}
@media print{.hdr,.bbar,.ribbon,.totop,.sheet,.scrim,.f-act,.f-cols{display:none!important}body{padding:0}}
"""

JS = r"""(function(){
var d=document,h=d.getElementById('hdr'),b=d.getElementById('menuBtn'),s=d.getElementById('sheet'),sc=d.getElementById('scrim'),bb=d.getElementById('bbar'),tt=d.getElementById('toTop'),root=d.documentElement;
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function onScroll(){h.classList.toggle('scrolled',scrollY>4);if(tt){var bh=(bb&&getComputedStyle(bb).display!=='none'&&!bb.classList.contains('away')&&!bb.classList.contains('at-check'))?bb.offsetHeight:0;root.style.setProperty('--bbh',bh+'px');var fe=d.activeElement,typing=fe&&/^(INPUT|SELECT|TEXTAREA)$/.test(fe.tagName);tt.classList.toggle('show',roomy()&&scrollY>innerHeight*1.2&&!typing&&!root.classList.contains('menu-open'))}}
/* GG live test 18/12 #4: the floating button only shows where the side margin can hold it clear of every card and button;
   narrower screens use the footer "Back to top" link instead, so it never sits on content */
function roomy(){var w=d.querySelector('main .wrap');if(!w)return false;var r=w.getBoundingClientRect(),pr=parseFloat(getComputedStyle(w).paddingRight)||0;return innerWidth-(r.right-pr)>=88}
addEventListener('scroll',onScroll,{passive:true});onScroll();
if(tt)tt.addEventListener('click',function(){scrollTo({top:0,behavior:reduce?'auto':'smooth'})});
function setMenu(o){
  if(o){s.style.setProperty('--sheet-top',Math.max(0,h.getBoundingClientRect().bottom)+'px');s.hidden=false;sc.hidden=false;root.classList.add('menu-open');
    requestAnimationFrame(function(){s.classList.add('on');sc.classList.add('on')});var f=s.querySelector('a');if(f)f.focus({preventScroll:true})}
  else{s.classList.remove('on');sc.classList.remove('on');root.classList.remove('menu-open');setTimeout(function(){if(!s.classList.contains('on')){s.hidden=true;sc.hidden=true}},reduce?0:180)}
  b.setAttribute('aria-expanded',o?'true':'false');b.setAttribute('aria-label',o?'Close menu':'Open menu');if(bb)bb.classList.toggle('away',o)}
function isOpen(){return b.getAttribute('aria-expanded')==='true'}
b.addEventListener('click',function(){setMenu(!isOpen())});
sc.addEventListener('click',function(){setMenu(false);b.focus({preventScroll:true})});
s.addEventListener('click',function(e){if(e.target.closest('a'))setMenu(false)});
d.addEventListener('keydown',function(e){if(!isOpen())return;
  if(e.key==='Escape'){setMenu(false);b.focus({preventScroll:true});return}
  if(e.key==='Tab'){var f=[b].concat([].slice.call(s.querySelectorAll('a'))),i=f.indexOf(d.activeElement);
    if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus()}}});
addEventListener('resize',function(){if(isOpen()&&innerWidth>=1024)setMenu(false)});
/* bottom bar steps aside while a form field is focused */
d.addEventListener('focusin',function(e){if(bb&&e.target.matches('input,select,textarea'))bb.classList.add('away')});d.addEventListener('focusin',function(){setTimeout(onScroll,0)});d.addEventListener('focusout',function(){setTimeout(onScroll,0)});
d.addEventListener('focusout',function(e){if(bb&&e.target.matches('input,select,textarea')&&!isOpen())bb.classList.remove('away')});
/* service areas: collapsed on phones, always open from tablet up */
var fa=d.getElementById('fAreas');if(fa){var mq=matchMedia('(max-width:599px)');var sync=function(){fa.open=!mq.matches};sync();mq.addEventListener?mq.addEventListener('change',sync):mq.addListener(sync)}
/* clear-all (x) inside every text field (owner 17/12) */
var CLR='input[type=text],input[type=tel],input[type=email],input[type=search],input:not([type])';
function clr(inp){if(inp.closest('.clr')||inp.classList.contains('hp')||inp.type==='hidden'||inp.closest('[aria-hidden=true]'))return;
var w=d.createElement('span');w.className='clr';var cs=getComputedStyle(inp);w.style.flex=cs.flex;w.style.gridColumn=cs.gridColumn;
inp.parentNode.insertBefore(w,inp);w.appendChild(inp);
var x=d.createElement('button');x.type='button';x.className='clr-x';x.hidden=!inp.value;x.setAttribute('aria-label','Clear '+((inp.labels&&inp.labels[0]&&inp.labels[0].textContent.trim())||'field'));w.appendChild(x);
var up=function(){x.hidden=!inp.value};inp.addEventListener('input',up);inp.addEventListener('change',up);inp.addEventListener('uw:place',up);inp.addEventListener('focus',up);
x.addEventListener('mousedown',function(e){e.preventDefault()});
x.addEventListener('click',function(){inp.value='';inp._place=null;inp.dispatchEvent(new Event('input',{bubbles:true}));inp.removeAttribute('aria-invalid');if(window.UWF&&UWF.show)UWF.show(inp,'');x.hidden=true;inp.focus()});
inp._clrSync=up}
d.querySelectorAll(CLR).forEach(clr);
/* values set by script (prefill, autocomplete) */
var desc=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value');
Object.defineProperty(HTMLInputElement.prototype,'value',{configurable:true,get:function(){return desc.get.call(this)},set:function(v){desc.set.call(this,v);if(this._clrSync)this._clrSync()}});
/* ---- shared form layer (micro-detail sweep 17/12) ---- */
var UWF=window.UWF={};
UWF.digits=function(v){var x=String(v||'').replace(/\D/g,'');if(x.length===11&&x[0]==='1')x=x.slice(1);return x};
UWF.fmtPhone=function(v){var x=UWF.digits(v).slice(0,10);if(x.length<4)return x;if(x.length<7)return '('+x.slice(0,3)+') '+x.slice(3);return '('+x.slice(0,3)+') '+x.slice(3,6)+'-'+x.slice(6)};
UWF.rule=function(f){
  var v=(f.value||'').trim(),r=f.getAttribute('data-rule')||(f.type==='tel'?'phone':f.type==='email'?'email':'');
  if(!v)return f.required?(f.getAttribute('data-msg-empty')||'Please fill this in.'):'';
  if(r==='phone'&&UWF.digits(v).length!==10)return 'Please enter a 10-digit US mobile number, like (781) 375-1507.';
  if(r==='email'&&!/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(v))return 'That email looks incomplete. Please check it, or leave it blank.';
  if(r==='zip'&&!/^\d{5}$/.test(v))return 'Please enter a 5-digit ZIP code.';
  if(r==='zip'&&!/^0[12]/.test(v))return 'That ZIP is outside Massachusetts. We currently serve Massachusetts homes.';
  if(r==='address'&&!/\d+[a-z]?\s+\S{2,}/i.test(v))return 'Add the house number, like 12 Main St.';
  if(r==='name'&&v.length<2)return 'Please enter your first name.';
  return '';
};
UWF.show=function(f,msg){
  var id=(f.id||f.name)+'-err',el=d.getElementById(id),host=f.closest('.clr')||f;
  var slot=d.getElementById((f.id||f.name)+'-slot');
  if(msg){if(!el){el=d.createElement('p');el.className='ferr';el.id=id;el.setAttribute('role','alert');if(slot)slot.appendChild(el);else host.parentNode.insertBefore(el,host.nextSibling)}
    el.textContent=msg;f.setAttribute('aria-invalid','true');var db=(f.getAttribute('aria-describedby')||'').split(' ').filter(Boolean);if(db.indexOf(id)<0){db.push(id);f.setAttribute('aria-describedby',db.join(' '))}}
  else{if(el)el.remove();f.removeAttribute('aria-invalid')}
  return !msg;
};
UWF.check=function(f){return UWF.show(f,UWF.rule(f))};
UWF.checkAll=function(list){var first=null;list.forEach(function(f){if(f&&!UWF.check(f)&&!first)first=f});if(first)first.focus();return !first};
UWF.busy=function(btn,on,label){if(!btn)return;if(on){if(btn.getAttribute('aria-busy')==='true')return false;btn._lbl=btn.innerHTML;btn.setAttribute('aria-busy','true');btn.disabled=true;if(label)btn.textContent=label}
  else{btn.removeAttribute('aria-busy');btn.disabled=false;if(btn._lbl)btn.innerHTML=btn._lbl}return true};
d.querySelectorAll('input[type=tel]').forEach(function(f){f.setAttribute('inputmode','tel');f.addEventListener('input',function(){var s=f.selectionStart===f.value.length;var n=UWF.fmtPhone(f.value);if(n!==f.value){f.value=n;if(s)f.setSelectionRange(n.length,n.length)}})});
d.querySelectorAll('input[data-rule],input[type=tel],input[type=email],input[required]').forEach(function(f){
  f.addEventListener('input',function(){f._typed=true;if(f.getAttribute('aria-invalid')==='true')UWF.check(f)});
  f.addEventListener('blur',function(e){var to=e.relatedTarget;if(to&&to.type==='submit'&&to.form===f.form)return;/* submit validates anyway; showing it now would shift the button under the click */if(f._typed&&f.value.trim())UWF.check(f)});
});

/* ---- Lot 3: reserved error rows, keyboard-safe actions, remembered address, bar off while the check is on screen ---- */
d.querySelectorAll('input[data-rule],input[type=tel],input[type=email],input[required]').forEach(function(f){
  if(!f.id||f.classList.contains('hp')||d.getElementById(f.id+'-slot'))return;
  var a=f.closest('.cap-row')||f.closest('.ac')||f.closest('.clr')||f;var sl=d.createElement('div');sl.className='ferr-slot'+(f.getAttribute('data-rule')==='address'?' is-addr':'');sl.id=f.id+'-slot';
  a.parentNode.insertBefore(sl,a.nextSibling)});
d.addEventListener('focusin',function(e){var f=e.target;if(!f.matches||!f.matches('input,select,textarea')||!f.form)return;
  var btn=f.form.querySelector('button[type=submit]');if(!btn||btn.offsetParent===null)return;
  setTimeout(function(){if(d.activeElement!==f)return;var vv=window.visualViewport,vh=vv?vv.height:innerHeight,r=btn.getBoundingClientRect(),need=r.bottom-vh+16;if(need<=0)return;
    var hh=(h?h.getBoundingClientRect().bottom:0)+8,room=f.getBoundingClientRect().top-hh;var by=Math.min(need,Math.max(0,room));if(by>0)scrollBy({top:by,behavior:'auto'})},320)});
UWF.mem={get:function(){try{return JSON.parse(sessionStorage.getItem('uw.addr'))||null}catch(e){return null}},
  set:function(v,zip,town){if(!v)return;var o=UWF.mem.get()||{};if(o.v!==v){o={v:v,zip:zip||'',town:town||''}}else{if(zip)o.zip=zip;if(town)o.town=town}try{sessionStorage.setItem('uw.addr',JSON.stringify(o))}catch(e){}}};
d.addEventListener('uw:place',function(e){var it=e.detail||{};if(it.house)UWF.mem.set(it.label,it.zip,it.town)});
(function(){var m=UWF.mem.get();if(!m)return;
  d.querySelectorAll('input[data-rule=address]').forEach(function(f){if(f.value)return;var city=f.form&&f.form.getAttribute('data-city');
    if(city){var c=city.toLowerCase();if(!((m.town||'').toLowerCase()===c||m.v.toLowerCase().indexOf(c)>-1))return}f.value=m.v});
  var z=d.getElementById('sfZip');if(z&&!z.value&&m.zip)z.value=m.zip})();
var ck=d.getElementById('check');ck=ck&&(ck.closest('.cap')||ck);
if(bb&&ck&&'IntersectionObserver' in window){new IntersectionObserver(function(es){bb.classList.toggle('at-check',es[0].isIntersecting);onScroll()},{threshold:.15}).observe(ck)}
/* ---- address autocomplete + use my location (owner #2/#5); provider from facts.GEO ---- */
var GEO=window.__GEO||null;
function geoLabel(p){var st=p.street||(p.type==='street'?p.name:'');var line1=((p.housenumber?p.housenumber+' ':'')+(st||p.name||'')).trim();var town=p.city||p.town||p.village||p.district||'';
  return {line1:line1,town:town,zip:p.postcode||'',label:line1+(town?', '+town:'')+', MA'+(p.postcode?' '+p.postcode:''),house:!!p.housenumber,ll:p.__ll||null}}
function geoFetch(url){var c=window.AbortController?new AbortController():null;var tm=setTimeout(function(){c&&c.abort()},4000);
  return fetch(url,c?{signal:c.signal}:{}).then(function(r){clearTimeout(tm);return r.json()})}
var SUF={street:'st',st:'st',road:'rd',rd:'rd',avenue:'ave',ave:'ave',av:'ave',drive:'dr',dr:'dr',lane:'ln',ln:'ln',court:'ct',ct:'ct',place:'pl',pl:'pl',terrace:'ter',ter:'ter',circle:'cir',cir:'cir',boulevard:'blvd',blvd:'blvd',parkway:'pkwy',pkwy:'pkwy',highway:'hwy',hwy:'hwy',way:'way',square:'sq',sq:'sq'};
function gNorm(s){return (s||'').toLowerCase().replace(/[^a-z0-9 ]+/g,' ').replace(/\s+/g,' ').trim()}
/* what the visitor typed: house number, street words (suffix dropped), town */
function gWant(q){var p=q.split(','),a=gNorm(p[0]),town=gNorm(p.slice(1).join(' ').replace(/\b(ma|mass|massachusetts)\b/gi,' ').replace(/\b\d{5}\b/g,' '));
  var m=a.match(/^(\d+[a-z]?)\s*(.*)$/),num=m?m[1]:'',rest=(m?m[2]:a).split(' ').filter(Boolean);
  var sx='';if(rest.length>1&&SUF[rest[rest.length-1]]){sx=SUF[rest.pop()]}return {num:num,street:rest,suf:sx,town:town,full:/,/.test(q)}}
/* a suggestion is shown only if its number, street and (when typed) town agree with what was typed */
function gMatch(it,w){var l=gNorm(it.line1).split(' ');if(w.num&&/^\d/.test(l[0]||'')){if(l[0]!==w.num)return false;l=l.slice(1)}
  if(l.length&&SUF[l[l.length-1]]){var s2=SUF[l.pop()];if(w.suf&&s2!==w.suf)return false}
  for(var i=0;i<w.street.length;i++){var t=w.street[i],last=i===w.street.length-1;if(!l[i]||(last&&!w.full?l[i].indexOf(t)!==0:l[i]!==t&&!(last&&l[i].indexOf(t)===0)))return false}
  if(w.town.length>=3){var tw=gNorm(it.town);if(tw.indexOf(w.town)!==0&&w.town.indexOf(tw)!==0)return false}return true}
function tcase(s){return s.toLowerCase().replace(/(^|[\s-])([a-z])/g,function(m,a,b){return a+b.toUpperCase()})}
function mgItem(s){var p=s.text.split(/\s*,\s*/),line1=tcase(p[0]||''),town=tcase(p[1]||''),zip=(p[3]||'').trim();
  return {line1:line1,town:town,zip:zip,label:line1+(town?', '+town:'')+', MA'+(zip?' '+zip:''),house:/^\d/.test(line1),ll:null,mk:s.magicKey,src:'massgis'}}
function mgSearch(q){var w=gWant(q);var txt=(w.num?w.num+' ':'')+w.street.join(' ')+(w.suf?' '+w.suf:'');
  return geoFetch(GEO.mg_suggest+'?f=json&maxSuggestions=15&text='+encodeURIComponent(txt+(w.town?', '+w.town:''))).then(function(j){
    var all=(j.suggestions||[]).filter(function(s){return !s.isCollection}).map(mgItem);
    if(w.town.length>=3&&!all.some(function(it){return gMatch(it,w)})){/* the town nudges ranking only softly: ask again for street-only matches */
      return geoFetch(GEO.mg_suggest+'?f=json&maxSuggestions=15&text='+encodeURIComponent(txt)).then(function(j2){return all.concat((j2.suggestions||[]).map(mgItem))})}
    return all}).then(function(all){var seen={};return all.filter(function(it){if(seen[it.label])return false;seen[it.label]=1;return gMatch(it,w)})})}
function phSearch(q){var w=gWant(q);return geoFetch(GEO.search+'?q='+encodeURIComponent(q)+'&limit=7&lang=en&bbox='+GEO.bbox+'&layer=house&layer=street').then(function(j){
  return (j.features||[]).map(function(f){var p=f.properties;p.__ll=f.geometry&&f.geometry.coordinates||null;return p}).filter(function(p){return p.countrycode==='US'&&/massachusetts/i.test(p.state||'')}).map(geoLabel).filter(function(it){return gMatch(it,w)})})}
function geoSearch(q){if(!GEO.mg_suggest)return phSearch(q);
  return mgSearch(q).then(function(r){return r.length?r:phSearch(q).catch(function(){return []})},function(){return phSearch(q)})}
/* coordinates for a MassGIS pick (the smart form's parcel lookup uses them) */
function mgLocate(it){if(!it||!it.mk||it.ll)return Promise.resolve(it);
  return geoFetch(GEO.mg_find+'?f=json&outSR=4326&maxLocations=1&magicKey='+encodeURIComponent(it.mk)+'&SingleLine='+encodeURIComponent(it.label)).then(function(j){var c=(j.candidates||[])[0];if(c&&c.location)it.ll=[c.location.x,c.location.y];return it},function(){return it})}
window.UWGEO={want:gWant,match:gMatch,locate:mgLocate};
function mgReverse(lat,lon){var loc=encodeURIComponent(JSON.stringify({x:+lon,y:+lat,spatialReference:{wkid:4326}}));return geoFetch(GEO.mg_reverse+'?f=json&outSR=4326&distance=100&location='+loc).then(function(j){var a=j&&j.address;if(!a||!a.Address)return null;var line1=tcase(a.Address),town=tcase(a.City||''),zip=(a.Postal||'').trim();return {line1:line1,town:town,zip:zip,label:line1+(town?', '+town:'')+', MA'+(zip?' '+zip:''),house:/^\d/.test(line1),ll:[+lon,+lat],src:'massgis'}})}
function geoReverse(lat,lon){if(!GEO.mg_reverse)return phReverse(lat,lon);return mgReverse(lat,lon).then(function(it){return it||phReverse(lat,lon)},function(){return phReverse(lat,lon)})}
function phReverse(lat,lon){return geoFetch(GEO.reverse+'?lat='+lat+'&lon='+lon+'&limit=1&lang=en').then(function(j){var f=(j.features||[])[0];if(f)f.properties.__ll=f.geometry&&f.geometry.coordinates||null;return f&&/massachusetts/i.test(f.properties.state||'')?geoLabel(f.properties):(f?{outside:true}:null)})}
function acAttach(inp,opts){
  if(!GEO||inp._ac)return;inp._ac=1;opts=opts||{};
  var host=inp.closest('.clr')||inp;var box=d.createElement('div');box.className='ac';host.parentNode.insertBefore(box,host);box.appendChild(host);
  var id=(inp.id||'addr')+'-ac';var ul=d.createElement('ul');ul.className='ac-list';ul.id=id;ul.setAttribute('role','listbox');ul.hidden=true;box.appendChild(ul);
  inp.setAttribute('role','combobox');inp.setAttribute('aria-autocomplete','list');inp.setAttribute('aria-expanded','false');inp.setAttribute('aria-controls',id);
  var items=[],act=-1,tm,seq=0;
  function close(){ul.hidden=true;inp.setAttribute('aria-expanded','false');inp.removeAttribute('aria-activedescendant');act=-1}
  function mark(i){act=i;[].forEach.call(ul.querySelectorAll('.ac-opt'),function(o,k){o.setAttribute('aria-selected',k===i?'true':'false')});if(i>=0)inp.setAttribute('aria-activedescendant',id+'-'+i)}
  function pick(i){var it=items[i];if(!it)return;inp.value=it.label;inp._place=it;mgLocate(it);inp.dispatchEvent(new CustomEvent('uw:place',{bubbles:true,detail:it}));close();if(it.mk)inp.setAttribute('data-src','massgis');
    if(window.UWF)UWF.check(inp);if(opts.submitOnPick&&inp.form&&it.house){inp.form.requestSubmit?inp.form.requestSubmit():inp.form.dispatchEvent(new Event('submit',{cancelable:true}))}}
  function render(){ul.innerHTML='';items.forEach(function(it,i){var li=d.createElement('li');li.className='ac-opt';li.id=id+'-'+i;li.setAttribute('role','option');li.setAttribute('aria-selected','false');
    li.innerHTML='<b></b><span></span>';li.firstChild.textContent=it.line1;li.lastChild.textContent=(it.town?it.town+', ':'')+'MA'+(it.zip?' '+it.zip:'');
    li.addEventListener('mousedown',function(e){e.preventDefault()});li.addEventListener('click',function(){pick(i)});ul.appendChild(li)});
    if(!items.length&&nomatch){var nm=d.createElement('li');nm.className='ac-none';nm.textContent="No exact match for that address yet. Check the spelling, or continue with it as typed.";ul.appendChild(nm)}
    var f=d.createElement('li');f.className='ac-foot';f.setAttribute('aria-hidden','true');f.textContent=items.length&&items[0].mk?'Address suggestions: MassGIS, Commonwealth of Massachusetts':'Address suggestions © OpenStreetMap contributors';if(items.length)ul.appendChild(f);
    var show=(items.length||nomatch)&&!muted&&d.activeElement===inp;/* a late answer never re-opens the list after focus has moved on */
    ul.hidden=!show;inp.setAttribute('aria-expanded',show?'true':'false');act=-1;if(show)fit()}
  /* GG live test 18/12 #1: the open list pushes the actions down (never covers them) and is capped so
     "Check My Home" and "Use my location" stay on screen; the list scrolls inside itself if needed */
  function fit(){var vh=(window.visualViewport&&visualViewport.height)||innerHeight,r=inp.getBoundingClientRect(),room=vh-r.bottom-12;
    if(room<310&&r.top>90){scrollBy(0,Math.min(r.top-90,310-room));r=inp.getBoundingClientRect();room=vh-r.bottom-12}
    var av=Math.max(112,Math.min(260,room-160)),row=(ul.querySelector('.ac-opt')||{}).offsetHeight||54,k=Math.max(1,Math.floor((av-12-row/2)/row));
    ul.style.maxHeight=(ul.scrollHeight<=av?av:12+k*row+Math.round(row/2))+'px'}/* a half row peeks out when the list scrolls, so more suggestions are obvious */
  var nomatch=false,muted=false;
  inp.addEventListener('input',function(){inp._place=null;inp.removeAttribute('data-src');muted=false;nomatch=false;var q=inp.value.trim();clearTimeout(tm);if(q.length<4||/^\d{1,5}$/.test(q)){++seq;items=[];render();return}
    tm=setTimeout(function(){var my=++seq;geoSearch(q).then(function(r){if(my!==seq)return;items=r.slice(0,5);var w=gWant(q);nomatch=!items.length&&!!w.num&&w.street.length>0&&(w.full||w.street.join('').length>=4);render()}).catch(function(){if(my!==seq)return;items=[];nomatch=false;render()})},220)});
  /* Escape always closes and cancels any answer still on its way (GG functional test #3) */
  inp.addEventListener('keydown',function(e){if(e.key==='Escape'){if(!ul.hidden||tm){e.preventDefault();e.stopPropagation()}clearTimeout(tm);++seq;muted=true;close();return}
    if(ul.hidden)return;var n=items.length;if(!n)return;
    if(e.key==='ArrowDown'){e.preventDefault();mark((act+1)%n)}else if(e.key==='ArrowUp'){e.preventDefault();mark((act-1+n)%n)}
    else if(e.key==='Enter'&&act>=0){e.preventDefault();pick(act)}else if(e.key==='Tab'){close()}});
  inp.addEventListener('blur',function(){setTimeout(close,150)});
  if(opts.locate&&navigator.geolocation){
    var b=d.createElement('button');b.type='button';b.className='geo-btn';
    b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="3.2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/><circle cx="12" cy="12" r="7.5"/></svg><span>Use my location</span>';
    var msg=d.createElement('p');msg.className='geo-msg';msg.setAttribute('role','status');msg.hidden=true;
    var after=opts.after||box;var sl=d.getElementById(inp.id+'-slot');if(sl&&sl.previousSibling===after)after=sl;/* the error row stays right under the field */after.parentNode.insertBefore(b,after.nextSibling);b.parentNode.insertBefore(msg,b.nextSibling);
    var say=function(t,tone){msg.textContent=t;msg.hidden=!t;msg.setAttribute('data-tone',tone||'info')};
    b.addEventListener('click',function(){if(b.getAttribute('aria-busy')==='true')return;b.setAttribute('aria-busy','true');b.lastChild.textContent='Finding your address…';say('Asking your browser for your location. Allow it if it asks.','busy');
      var fin=false,wd=setTimeout(function(){done("We couldn't get your location. Please type your address.")},15000);
      var t0=Date.now();var done=function(t,tone){if(fin)return;fin=true;clearTimeout(wd);var go=function(){b.removeAttribute('aria-busy');b.lastChild.textContent='Use my location';say(t||'',tone||'warn');if(t)inp.focus()};
        /* the "finding" state stays up long enough to be seen, even when the browser answers instantly (GG live test #3) */
        var wait=700-(Date.now()-t0);if(wait>0)setTimeout(go,wait);else go()};
      try{navigator.geolocation.getCurrentPosition(function(pos){geoReverse(pos.coords.latitude.toFixed(6),pos.coords.longitude.toFixed(6)).then(function(it){
          if(!it)return done("We couldn't find an address there. Please type it in.");
          if(it.outside)return done('That location is outside Massachusetts. Please type your home address.');
          inp.value=it.label;inp._place=it;inp.dispatchEvent(new CustomEvent('uw:place',{bubbles:true,detail:it}));done(it.house?'Found: '+it.label+'. Check it is your home before you continue.':'We found your street. Add the house number, like 12 Main St.',it.house?'ok':'warn');
          if(window.UWF)UWF.check(inp);if(!it.house){inp.focus();inp.setSelectionRange(0,0)}}).catch(function(){done("We couldn't look up your address right now. Please type it in.")})},
        function(err){done(err&&err.code===1?'Location is turned off for this site in your browser. Type your address above instead.':"We couldn't get your location. Please type your address above.")},{enableHighAccuracy:true,timeout:10000,maximumAge:60000})}catch(x){done("We couldn't get your location. Please type your address above.")}});
  }
}
window.UWAC=acAttach;
d.querySelectorAll('input[data-rule=address]').forEach(function(f){acAttach(f,{submitOnPick:f.id==='addr',locate:f.id==='addr'||f.id==='finAddr',after:f.closest('.cap-row')||null})});
})();"""

# --- UtiliWatt field icon set (owner 17/12, Council Option A): one stroke family, navy #09283E, applied to every form on every page
import urllib.parse as _up
_FI = {
 "given-name": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
 "tel-national": '<rect x="7" y="2" width="10" height="20" rx="2.5"/><path d="M11 18h2"/>',
 "email": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 "postal-code": '<path d="M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
 "street-address": '<path d="m3 10 9-7 9 7v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
}
def _fi_uri(p):
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#3E5A6E" stroke-width="1.9" '
         'stroke-linecap="round" stroke-linejoin="round">%s</svg>') % p
    return "data:image/svg+xml," + _up.quote(s, safe=" =:/,'-.()#").replace("#", "%23")
CSS += "".join('input[autocomplete="%s"]:not(.hp){background-image:url("%s")!important;background-repeat:no-repeat!important;background-size:19px 19px!important;background-position:13px 50%%!important;padding-left:42px!important}' % (k, _fi_uri(v)) for k, v in _FI.items())
