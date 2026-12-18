"""Builds the 15 city pages (cities/<slug>.html) and the restyled legal pages from shared parts.
Run after build.py. Adding a city = one record in cities.py."""
import re, json, html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from cities import CITIES, VERIFIED
from build import ic, I
import chrome
import facts as F

SRC = pathlib.Path(__file__).parent
OUT = SRC.parent / "out"
home = (OUT / "index.html").read_text()
CSS = re.sub(r'--[a-z-]*fallback:url\("data:[^"]*"\);?', "", re.search(r"<style>(.*?)</style>", home, re.S).group(1))
BY = {c["slug"]: c for c in CITIES}
E = html.escape

EXTRA_CSS = """
.crumb{font-size:.85rem;color:var(--muted);margin-bottom:14px}
.crumb a{color:var(--ink-2);text-decoration:none;font-weight:600}.crumb a:hover{text-decoration:underline}
.crumb span{margin:0 6px;color:#9AABB6}
.c-hero{padding:24px 0 40px;background:linear-gradient(180deg,#fff,var(--mist))}
.c-hero h1{font-size:clamp(2rem,6.6vw,3.2rem);max-width:18ch;letter-spacing:-.025em}
.c-hero .sub{margin-top:12px;font-size:1.06rem;color:var(--ink-2);max-width:60ch}
.c-grid{display:grid;gap:24px}
@media (min-width:1024px){.c-grid{grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:48px;align-items:start}.c-hero{padding:40px 0 64px}}
.glance{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:0}
.glance div{background:#fff;border:1px solid var(--line);border-radius:var(--r2);padding:14px}
.glance dt{font-size:.75rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.glance dd{margin:4px 0 0;font-weight:800;color:var(--navy);font-size:1rem;line-height:1.3}
.glance .wide{grid-column:1/-1}
@media (max-width:599px){.glance{grid-template-columns:1fr}}
.c-inc{background:#fff;border:1px solid var(--green-line);border-radius:var(--r2);padding:18px;max-width:760px}
.c-inc h3{font-size:1.15rem}
.c-inc p{margin-top:8px;color:var(--ink-2)}
.c-inc .big{font-size:clamp(1.3rem,4.6vw,1.7rem);font-weight:800;color:var(--navy);margin-top:6px;letter-spacing:-.02em}
.nearby{list-style:none;margin:16px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.nearby a{display:inline-flex;align-items:center;min-height:44px;padding:8px 14px;border-radius:12px;border:1px solid var(--line);background:#fff;color:var(--navy);font-weight:700;text-decoration:none}
.nearby a:hover{border-color:var(--green)}
.back{display:inline-flex;align-items:center;gap:6px;min-height:44px;margin-top:18px;font-weight:800;color:var(--green)}
.l-wrap{max-width:820px}
.l-wrap h1{font-size:clamp(1.9rem,6vw,2.6rem)}
.l-wrap .effective{color:var(--muted);font-size:.92rem;margin-top:8px}
.l-wrap h2{font-size:1.3rem;margin:34px 0 10px;padding-bottom:8px;border-bottom:2px solid var(--green-soft)}
.l-wrap p,.l-wrap li{font-size:1rem;color:var(--ink-2)}
.l-wrap p{margin:10px 0}
.l-wrap ul{padding-left:22px}
.l-wrap li{margin:6px 0}
.l-wrap .box{background:var(--mist);border-left:4px solid var(--green);padding:14px 18px;border-radius:10px;margin:16px 0}
.toc{background:var(--mist);border-radius:var(--r2);padding:16px 18px;margin-top:22px}
.toc h2{font-size:.78rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);border:0;margin:0 0 6px;padding:0}
.toc ol{margin:0;padding-left:0;list-style:none;columns:1}
@media (min-width:700px){.toc ol{columns:2;column-gap:28px}}
.toc li{margin:2px 0}.toc a{display:inline-flex;min-height:44px;align-items:center;font-weight:600}
"""

JS = "window.__GEO=" + json.dumps(F.GEO) + ";\nwindow.__F=" + json.dumps({"tel": F.PHONE_TEL, "phone": F.PHONE_TXT, "email": F.EMAIL}) + ";\n" + chrome.JS + r"""
(function(){if(new Date()>new Date(2026,11,31,23,59,59)){[].forEach.call(document.querySelectorAll('[data-deadline]'),function(n){n.remove()})}
var f=document.getElementById('cityForm');if(f){f.addEventListener('submit',function(e){e.preventDefault();var v=f.address.value.trim();if(!window.UWF.check(f.address)){f.address.focus();return}
var b=f.querySelector('button[type=submit]');if(!window.UWF.busy(b,true,'Checking\u2026'))return;window.UWF.mem.set(/,/.test(v)?v:v+', '+f.dataset.city+', MA','',f.dataset.city);
if(!/,/.test(v))v+=', '+f.dataset.city+', MA';location.href='../index.html?addr='+encodeURIComponent(v)+'&src='+f.dataset.src+'#check'})}})();"""
JS = JS.replace("var v=f.address.value.trim();if(!window.UWF.check(f.address)){f.address.focus();return}",
  "var v=f.address.value.trim();if(zm){f.address.setAttribute('data-rule','zip');if(!window.UWF.check(f.address)){f.address.focus();return}location.href='../index.html?zip='+v+'&src='+f.dataset.src+'#check';return}if(!window.UWF.check(f.address)){f.address.focus();return}")
JS = JS.replace("var f=document.getElementById('cityForm');if(f){", r"""var f=document.getElementById('cityForm'),zm=false;if(f){
/* ZIP alternative, same wording and behaviour as the home planner (GG parity 17/12) */
var zt=document.getElementById('zipToggle'),sv={addr:'',zip:''},ph=f.address.placeholder;if(zt)zt.addEventListener('click',function(){var a=f.address;sv[zm?'zip':'addr']=a.value;zm=!zm;a.value=sv[zm?'zip':'addr'];if(window.UWF)window.UWF.show(a,'');
a.placeholder=zm?'5-digit ZIP code':ph;a.setAttribute('inputmode',zm?'numeric':'text');a.setAttribute('autocomplete',zm?'postal-code':'street-address');a.setAttribute('data-rule',zm?'zip':'address');a.maxLength=zm?5:524288;
document.getElementById('addrLabel').textContent=zm?'Your ZIP code in '+f.dataset.city:'Your address in '+f.dataset.city;zt.textContent=zm?'Use my full address instead':'Prefer to use your ZIP code?';var gb=f.querySelector('.geo-btn');if(gb)gb.style.display=zm?'none':'';a.focus()});
""")
JS += r"""
/* Callback form: same markup, payload (uw.lead.v1, kind callback) and confirmation as the home page (GG test #1) */
(function(){var sf=document.getElementById('shortForm');if(!sf)return;var $=function(s){return document.querySelector(s)},F=window.__F||{},TEL=F.tel,PHONE=F.phone;
var EP=(($('meta[name="uw-lead-endpoint"]')||{}).content||'').trim()||null;
var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var UTM={};location.search.replace(/[?&](utm_[a-z]+|gclid)=([^&]*)/g,function(_,k,v){UTM[k]=decodeURIComponent(v)});
function post(p){if(!EP)return Promise.resolve(null);var t=new Promise(function(r){setTimeout(function(){r(false)},9000)}),q;
try{q=fetch(EP,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p),keepalive:true}).then(function(r){return!!(r&&r.ok)},function(){return false})}catch(e){q=Promise.resolve(false)}return Promise.race([q,t])}
sf.addEventListener('submit',function(e){e.preventDefault();var nm=$('#sfName').value.trim(),mb=$('#sfMob').value.trim(),zp=$('#sfZip').value.trim();
if(!window.UWF.checkAll([$('#sfMob'),$('#sfZip')]))return;var b=sf.querySelector('button[type=submit]');if(!window.UWF.busy(b,true,'Sending…'))return;
var city=(document.getElementById('cityForm')||{dataset:{}}).dataset,d=$('#sfDone');
var cp={schema:'uw.lead.v1',kind:'callback',source:'short-form-'+(city.src||'city'),page:location.pathname,created_at:new Date().toISOString(),address:zp,address_precision:'zip',town:city.city||'',
contact:{first_name:nm,mobile:mb,email:''},consent:{automated_calls_texts:!!sf.querySelector('input[type=checkbox]').checked,wording_version:'LE-8.3-v1',shown_at:new Date().toISOString()},attribution:UTM};
Promise.all([post(cp),new Promise(function(r){setTimeout(r,250)})]).then(function(rr){var ok=rr[0];window.UWF.busy(b,false);d.hidden=false;
if(ok===true){d.className='sf-done ok';d.innerHTML='<strong>Request received'+(nm?', '+esc(nm):'')+'.</strong><span>A person on our team will call '+esc(mb)+' during business hours.</span>'}
else{var m='Hi UtiliWatt, please call me.'+(nm?'\nName: '+nm:'')+'\nMobile: '+mb+(zp?'\nZIP: '+zp:'')+(city.city?'\nTown: '+city.city:'');d.className='sf-done manual';
d.innerHTML='<strong>'+(ok===false?"We couldn't send it just now.":'Almost done: send it to us in one tap.')+'</strong><span>Your request is written for you. Send it by text, or call us now.</span><span class="sf-act"><a class="btn" href="sms:'+TEL+'?body='+encodeURIComponent(m)+'">Text my request</a><a class="btn btn-line" href="tel:'+TEL+'">Call '+esc(PHONE)+'</a></span>'}
try{d.focus()}catch(x){}})})})();
/* FAQ deep links */
(function(){function o(){var h=location.hash;if(h.indexOf('#faq-')===0){var d=document.querySelector(h);if(d)d.open=true}}window.addEventListener('hashchange',o);o()})();"""


def page(title, desc, canon, body, p, ld=""):
    kind = "city" if p == "../" else "legal"
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">
<meta name="theme-color" content="#09283E">{LEAD_META if p == "../" else ""}<meta name="color-scheme" content="light">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="https://utiliwatt.com/assets/img/og-social-1200x630.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
{chrome.icon_links(p)}<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400..800&display=swap" rel="stylesheet">
<style>{CSS}{EXTRA_CSS}</style>{ld}</head>
<body id="top"><a class="skip" href="#main">Skip to content</a>
{chrome.header(kind, p)}<main id="main">{body}</main>{chrome.footer(kind, p)}<script>{JS}</script></body></html>'''

def _date(iso):
    import datetime
    return datetime.date.fromisoformat(iso).strftime("%b %-d, %Y") if iso else VERIFIED

def headline(c):
    if c["program"] == "csplus":
        if c.get("hold"):
            return "Performance payments"      # owner hold: no rebate here, rate held until the owner decides
        if c.get("pending"):
            return "Rebate + performance payments"
        return ("Up to %s + %s/kW" % (c["up"], c["rate"])) if c.get("up") else ("%s/kW per summer" % c["rate"])
    return "%s/kW per summer" % F.BASE_RATE

def program_card(c):
    """Block 2: built only from the town's verified record (GG matrix). No averages (owner rule 17/12)."""
    C = c["name"]
    cs = c["program"] == "csplus"
    prog = "ConnectedSolutions+" if cs else "ConnectedSolutions"
    who = "National Grid" if cs else c["utility"]
    chips = ['<li>%s</li>' % ("Selected areas of %s" % C if (c.get("scope") or "").startswith("selected") else "Whole town")]
    if not cs:
        chips.append("<li>Rate locked for your first 5 summers</li>")
    if cs and c.get("deadline_quoted"):
        chips.append('<li data-deadline>Interconnection by %s</li>' % F.DEADLINE_TXT)
    if cs and c.get("hold"):
        what = ("No upfront rebate here: payments come from your battery's average output during summer events. "
                "We confirm the current rate for your exact address first.")
    elif cs and c.get("pending"):
        what = ("An upfront rebate plus performance payments on your battery's average output during summer events. "
                "Amounts differ by area, so we confirm the current offer for your exact address first.")
    elif cs:
        parts = (["an upfront rebate of up to %s" % c["up"]] if c.get("up") else ["no upfront rebate"]) + \
                ["%s/kW for your battery's average output during summer events" % c["rate"]]
        what = "In selected areas: " + " plus ".join(parts) + "."
    else:
        what = "Performance payments for your battery's average output during summer events, through Mass Save."
    dl = ""
    if cs and c.get("deadline_quoted"):
        dl = ('<p class="cp-dl" data-deadline>The enhanced rebate requires the interconnection process to start by <strong>%s</strong>. '
              "Sending a form doesn't start it.</p>" % F.DEADLINE_TXT)
    mixed = ('<p class="cp-note"><strong>Check your utility first.</strong> This offer is for National Grid addresses. Eversource addresses in %s '
             'fall under standard ConnectedSolutions (%s/kW per summer).</p>' % (C, F.BASE_RATE)) if c.get("mixed") else ""
    src = c.get("src_url")
    srcl = ('<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (E(src), E(who))) if src else E(who)
    return ('<div class="cp"><p class="cp-k">%s · %s</p><h2 class="cp-big" id="h-cp">%s</h2><p class="cp-what">%s</p>'
            '<ul class="cp-chips">%s</ul>%s%s<p class="fine">Subject to verification for your exact address. Source: %s, verified %s.</p></div>'
            % (prog, E(c["utility"]), headline(c), what, "".join(chips), dl, mixed, srcl, _date(c.get("src_date"))))

CITY_CSS = """
.c-hero{padding:22px 0 36px;background:linear-gradient(180deg,#fff,var(--mist))}
.c-hero h1{font-size:clamp(1.9rem,6.4vw,3rem);max-width:18ch;letter-spacing:-.025em}
.c-hero .sub{margin-top:10px;font-size:1.02rem;color:var(--ink-2);max-width:60ch}
.c-line{margin-top:10px;font-weight:800;color:var(--green);font-size:.95rem}
.c-grid{display:grid;gap:22px;margin-top:6px}
@media (min-width:1024px){.c-grid{grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:48px;align-items:start}.c-hero{padding:36px 0 56px}}
.c-hero .cap{margin-top:18px}
.cp{background:#fff;border:1px solid var(--green-line);border-radius:var(--r2);padding:20px;box-shadow:0 10px 30px rgba(9,40,62,.06)}
.cp-k{font-size:.76rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin:0}
.cp-big{font-size:clamp(1.5rem,5vw,2rem);font-weight:800;color:var(--navy);margin-top:6px;letter-spacing:-.02em}
.cp-what{margin-top:8px;color:var(--ink-2)}
.cp-chips{list-style:none;margin:14px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.cp-chips li{font-size:.85rem;font-weight:700;color:var(--navy);background:var(--green-soft);border-radius:999px;padding:6px 12px}
.cp-dl,.cp-note{margin-top:12px;color:var(--ink-2);font-size:.95rem}
.cp .fine{margin-top:12px}
.reasons{list-style:none;margin:18px 0 0;padding:0;display:grid;gap:12px}
@media (min-width:768px){.reasons{grid-template-columns:repeat(3,minmax(0,1fr))}}
.reasons li{display:flex;gap:12px;align-items:flex-start;background:#fff;border:1px solid var(--line);border-radius:var(--r2);padding:16px;font-weight:700;color:var(--navy);line-height:1.4}
.reasons li b{flex:none;display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--green);color:#fff;font-size:.85rem}
.c-talk{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.c-talk .btn{width:auto;flex:1 1 160px}
.c-foot{margin-top:26px;padding-top:16px;border-top:1px solid var(--line);font-size:.95rem;color:var(--ink-2);display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px}
.c-foot a{display:inline-flex;align-items:center;min-height:44px;font-weight:700;color:var(--navy)}
.c-foot .back{margin:0;color:var(--green)}
"""
EXTRA_CSS += CITY_CSS

CITY_BODY = """<section class="c-hero" aria-labelledby="h1"><div class="wrap">
<nav class="crumb" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>›</span><a href="../index.html#areas">Service Areas</a><span>›</span><strong aria-current="page">{C}</strong></nav>
<div class="c-grid"><div><p class="kicker">Home battery backup · {C}, MA</p><h1 id="h1">Home battery backup in {C}.</h1>
<p class="c-line">{line}</p>
<p class="sub">{intro}</p>
<form class="cap" id="cityForm" data-city="{C}" data-src="city-{slug}" action="../index.html#check" novalidate><span id="check"></span>
<label class="small" for="addr" id="addrLabel">Your address in {C}</label><div class="cap-row"><input type="text" id="addr" name="address" placeholder="e.g. 12 Main St" autocomplete="street-address" autocapitalize="words" spellcheck="false" enterkeyhint="go" required data-rule="address" data-msg-empty="Add your street and town so we can check it.">
<button class="btn" type="submit">Check My Home</button></div><p class="micro">We check your exact address, not the town average. You see what we found before we ask for your phone number.</p><p class="alt"><button type="button" id="zipToggle">Prefer to use your ZIP code?</button></p></form></div>
{card}</div></div></section>
<section aria-labelledby="h-why"><div class="wrap"><p class="kicker">Why {C} homes add a battery</p><h2 class="t" id="h-why">What matters in {C}.</h2>
<ul class="reasons">{reasons}</ul>
<p class="c-foot"><span>Nearby:</span> {near} <a class="back" href="../index.html#areas">← More communities we serve</a></p></div></section>
<section id="faq" class="tone-mist" aria-labelledby="h-faq"><div class="wrap"><p class="kicker">Questions</p><h2 class="t" id="h-faq">Straight answers.</h2>
<div class="faq">{faq}</div></div></section>
<section id="contact" class="tone-navy final" aria-labelledby="h-talk"><div class="wrap final-grid"><div>
<h2 id="h-talk">Talk to a local team.</h2>
<p class="lede">Based in {bases}, Massachusetts. Installation by licensed independent contractors, with a permit and inspection on every job.</p>
<div class="btns"><a class="btn btn-light" href="tel:{tel}">Call {phone}</a><a class="btn btn-ghost-w" href="sms:{tel}">Text us</a><a class="btn btn-ghost-w" href="mailto:{email}">Email</a></div></div>
{short}</div></section>"""

_rel = lambda m: re.sub(r'href="(?!https?:|tel:|sms:|mailto:|#|\.\./)([^"]+)"', r'href="../\1"', m)
SHORT = _rel(re.search(r'<form class="short" id="shortForm".*?</form>', home, re.S).group(0))
FAQ_HTML = _rel(re.search(r'<div class="faq">(.*?)</div>\s*</div>\s*</section>', home, re.S).group(1)).replace('href="#installation"', 'href="../index.html#installation"')
LEAD_META = re.search(r'<meta name="uw-lead-endpoint"[^>]*>', home).group(0)
for c in CITIES:
    C, slug = c["name"], c["slug"]
    prog = "ConnectedSolutions+" if c["program"] == "csplus" else "ConnectedSolutions"
    who = "National Grid" if c.get("mixed") else c["utility"]
    reasons = "".join('<li><b aria-hidden="true">%d</b><span>%s</span></li>' % (i + 1, E(r)) for i, r in enumerate(c["reasons"]))
    near = " · ".join('<a href="%s.html">%s</a>' % (n, BY[n]["name"]) for n in c["nearby"])
    canon = "https://utiliwatt.com/cities/%s.html" % slug
    ld = '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": "Home battery backup in %s, MA" % C, "serviceType": "Home battery backup systems",
         "provider": {"@type": "HomeAndConstructionBusiness", "name": "UtiliWatt", "telephone": F.PHONE_LD, "url": "https://utiliwatt.com/",
                      "address": chrome.bases_schema()},
         "areaServed": [{"@type": "City", "name": "%s, MA" % C}, {"@type": "State", "name": "Massachusetts"}]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://utiliwatt.com/"},
            {"@type": "ListItem", "position": 2, "name": "Service Areas", "item": "https://utiliwatt.com/#areas"},
            {"@type": "ListItem", "position": 3, "name": C, "item": canon}]}]}, ensure_ascii=False)
    body = CITY_BODY.format(C=C, slug=slug, line="%s · %s · %s" % (E(who), prog, headline(c)), intro=E(c["intro"]), card=program_card(c),
                            reasons=reasons, faq=FAQ_HTML, short=SHORT, bases=chrome.bases_and(), tel=F.PHONE_TEL, phone=F.PHONE_TXT, email=F.EMAIL, near=near)
    title = "Home Battery Backup in %s, MA — UtiliWatt" % C
    desc = "Home battery backup for %s homes. %s: %s, subject to verification for your address. Call %s." % (C, prog, headline(c), F.PHONE_TXT)
    (OUT / "cities").mkdir(exist_ok=True)
    (OUT / "cities" / ("%s.html" % slug)).write_text(page(title, desc, canon, body, "../", ld))

# Legal pages: same text, new shell, TOC, linked phone.
REPO = pathlib.Path("/home/user/digupdog/utiliwatt-site")
for fn, title in [("privacy-policy.html", "Privacy Policy"), ("terms.html", "Terms & Conditions")]:
    src = (REPO / fn).read_text()
    main = re.search(r"<main>(.*?)</main>", src, re.S).group(1)
    main = re.sub(r"\+1 781-375-1507", '<a href="tel:%s">%s</a>' % (F.PHONE_TEL, F.PHONE_TXT), main)
    main = re.sub(r"(?<![\w@])info@utiliwatt\.com(?![^<]*</a>)", '<a href="mailto:%s">%s</a>' % (F.EMAIL, F.EMAIL), main)
    # Contact block: bases from the single source (facts.py). The official mailing address is an owner decision (pending).
    main = main.replace("East Bridgewater, MA", chrome.bases_and() + ", MA")
    # GG gate pkg21 item 3: name the address-lookup services the website uses (the visitor's typed address goes to them)
    if fn == "privacy-policy.html":
        anchor_li = "<li>Authorities or other parties when required by law"
        assert main.count(anchor_li) == 1, "privacy text changed: re-place the address-lookup disclosure"
        main = main.replace(anchor_li, "<li><strong>Address lookup services</strong> &mdash; when you type an address on our website or choose &ldquo;Use my location,&rdquo; "
            "the address text you type, or the location your browser shares if you allow it, is sent to the Commonwealth of Massachusetts&rsquo; "
            "MassGIS address service and, as a backup, to Photon, an address service built on OpenStreetMap data, so we can suggest matching addresses. "
            "Your name, phone number and email are never sent to these services;</li>\n    " + anchor_li)
    heads = []
    def anchor(m):
        t = re.sub(r"<[^>]+>", "", m.group(1)); a = "s-" + re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:40]
        heads.append((a, t)); return '<h2 id="%s">%s</h2>' % (a, m.group(1))
    main = re.sub(r"<h2>(.*?)</h2>", anchor, main)
    toc = '<nav class="toc" aria-label="On this page"><h2>On this page</h2><ol>%s</ol></nav>' % "".join('<li><a href="#%s">%s</a></li>' % (a, html.unescape(t)) for a, t in heads)
    main = re.sub(r'(<p class="effective">.*?</p>)', r"\1" + toc.replace("\\", "\\\\"), main, count=1, flags=re.S)
    body = '<section><div class="wrap l-wrap"><nav class="crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>›</span><strong aria-current="page">%s</strong></nav>%s<a class="back" href="index.html">← Back to home</a></div></section>' % (E(title), main.replace('class="page"', ''))
    (OUT / fn).write_text(page("%s — UtiliWatt" % title, "UtiliWatt %s. UtiliWatt, %s, Massachusetts. %s · %s." % (title, chrome.bases_and(), F.PHONE_TXT, F.EMAIL), "https://utiliwatt.com/" + fn, body, ""))
print("ok", len(CITIES), "cities")

# 404 (owner navigation review 17/12): routes every lost visitor back. GitHub Pages serves it for any
# missing path, at any depth, so links resolve from the site root via <base href="/">.
nf = '''<section><div class="wrap l-wrap nf"><p class="kicker">Page not found</p><h1 class="t">This page isn't here.</h1>
<p class="lede">The link may be old or mistyped. Here's where to go next.</p>
<ul class="nf-go">
<li><a class="btn" href="index.html#check">Check my address</a></li>
<li><a class="btn btn-ghost" href="tel:%s">Call %s</a></li>
</ul>
<p><a class="link" href="index.html">Home</a> · <a class="link" href="index.html#areas">Service areas</a> · <a class="link" href="index.html#faq">Questions</a> · <a class="link" href="privacy-policy.html">Privacy Policy</a></p>
</div></section>''' % (F.PHONE_TEL, F.PHONE_TXT)
_404 = page("Page not found — UtiliWatt", "This page isn't here. Check your address, call %s, or go back to the UtiliWatt home page." % F.PHONE_TXT, "https://utiliwatt.com/404.html", nf, "")
# root-absolute URLs (no <base>: it would turn in-page anchors like the skip link into navigations)
_404 = re.sub(r'(href|src)="(?!https?:|tel:|sms:|mailto:|#|/|data:)([^"]+)"', r'\1="/\2"', _404)
_404 = _404.replace("<head>", '<head><meta name="robots" content="noindex">', 1)
(OUT / "404.html").write_text(_404)
print("ok 404")

# Smart-form WORKING DEMO (owner order 17/12): a test page. Not in the nav, the sitemap or any link; noindex.
import smart_demo as _sf
_d = page("Smart form demo (test page) — UtiliWatt", "Internal test page.", "https://utiliwatt.com/demo/smart-form.html", _sf.page_body(), "../")
_d = _d.replace("<head>", '<head><meta name="robots" content="noindex,nofollow">', 1)
_d = re.sub(r' aria-current="(?:true|page)"', "", _d)   # a test page is no section of the site
_d = _d.replace("</head>", "<style>%s</style></head>" % _sf.CSS, 1)
_d = _d.replace("</body></html>", "<script>%s</script></body></html>" % _sf.script(), 1)
(OUT / "demo").mkdir(exist_ok=True)
(OUT / "demo" / "smart-form.html").write_text(_d)
print("ok demo/smart-form.html (test page)")
