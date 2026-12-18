"""uw-sync-check -- the UtiliWatt site consistency checker (Drayton 17/12, feedback #8).

"There has to be SOMETHING that checks everything."

Crawls EVERY page of a built package at EVERY width and proves, with evidence, that:
  1. every shared fact (phone, email, bases, service areas, social links, incentive figures,
     deadline) matches the single source of truth (src/facts.py + src/cities.py) on every page;
  2. the same page says the same things at every width (no text, section or fact present at
     one size and missing at another);
  3. shared blocks (footer) are identical across pages;
  4. nothing forbidden ships (draft banners, placeholders, unverified figures, '857', ...);
  5. nothing is broken (console errors, failed requests, horizontal scroll, images that are
     missing, the wrong per-size variant, or cropped/stretched by CSS).

Gate rule: a package ships only with a CLEAN report (exit code 0).

Usage:
    python3 tools/uw_sync_check.py <package_dir> [report_dir] [--widths 320,390,...]
Writes <report_dir>/sync-report.json and SYNC-REPORT.md. Exit 0 = clean, 1 = failures.
"""
import json, re, sys, pathlib, collections

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import facts as F                     # noqa: E402  single source of truth
from cities import CITIES             # noqa: E402

SOCIAL_EXACT = [("Facebook", "https://www.facebook.com/utiliwatt"), ("TikTok", "https://www.tiktok.com/@utiliwatt"),
                ("Instagram", "https://www.instagram.com/utiliwatt"), ("Threads", "https://www.threads.com/@utiliwatt")]
WIDTHS = [320, 390, 540, 768, 1024, 1280, 1440, 1920]
FORBIDDEN = [r"for review only", r"website draft", r"\b857\b", r"\[SECOND BASE\]", r"__[A-Z_]{3,}__",
             r"\bundefined\b", r"\bNaN\b", r"lorem ipsum", r"\$1,200", r"draft demo", r"\bTODO\b"]
# Service areas are a SAMPLE (owner direction Dec 17, 2026): nothing may present the 15 towns as the whole area.
EXHAUSTIVE = [r"\b15 towns\b", r"\ball (of our )?service areas\b", r"\b(only|exclusively) serv(e|es|ing)\b",
              r"\boutside (these|our listed|the listed) (areas|towns|communities)\b", r"\bwe serve (only|these|the following)\b",
              r"\b(complete|full) list of (towns|communities|service areas)\b", r"\bour service areas? (are|is|include)\b"]
EB_ALLOWED = [re.escape(F.bases_and()), r"our East Bridgewater base"]
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"

PROBE = r"""
(() => {
  const vis = e => { if (!e) return false; const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden') return false;
    const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const clean = t => (t || '').replace(/\s+/g, ' ').trim();
  const chrome = 'header, .hdr, .sheet, .bbar, .qa--bar, [class*="bottom"], dialog';
  const main = document.querySelector('main') || document.body;
  // visible text items of the main content (chrome excluded: it is device-specific by design)
  const items = [];
  main.querySelectorAll('h1,h2,h3,h4,p,li,dt,dd,summary,label,figcaption,th,td,blockquote,a.btn,button').forEach(e => {
    if (e.closest(chrome) || e.closest('[data-device-only]')) return;
    if ([...e.children].some(c => /^(P|LI|UL|OL|DIV|H[1-4])$/.test(c.tagName))) return;
    const t = clean(e.innerText || e.textContent); if (!t) return;
    // inside a closed <details> only the summary counts (same at every width)
    const d = e.closest('details'); if (d && !d.open && e.tagName !== 'SUMMARY' && !e.closest('summary')) return;
    if (!vis(e) && !e.closest('[data-carousel]')) return;
    items.push(t);
  });
  const sections = [...document.querySelectorAll('main > section, main section[id], body > section, footer')]
    .map(s => ({ id: s.id || s.getAttribute('aria-labelledby') || s.className, shown: vis(s) }));
  const ftr = document.querySelector('footer');
  const imgs = [...document.querySelectorAll('img')].filter(vis).map(i => {
    const r = i.getBoundingClientRect();
    return { src: i.currentSrc || i.src, nw: i.naturalWidth, nh: i.naturalHeight, bw: r.width, bh: r.height,
             fit: getComputedStyle(i).objectFit, inPicture: !!i.closest('picture') };
  });
  const links = [...document.querySelectorAll('a[href]')].map(a => ({ href: a.getAttribute('href'), text: clean(a.textContent),
     social: a.dataset.social || null, target: a.target, rel: a.rel, inHero: !!a.closest('.hero, header, .hdr'), shown: vis(a),
     inFooter: !!a.closest('footer') }));
  const ftrAreas = ftr ? [...ftr.querySelectorAll('a[data-city], a[href*="cities/"]')].map(a => clean(a.textContent)) : [];
  const areaList = [...document.querySelectorAll('#areaList a')].map(a => clean(a.textContent));
  // spacing: content edges + section padding (one spacing system, Drayton 17/12)
  const spacing = [...document.querySelectorAll('main > section, main > div[id], footer')].filter(vis).map(s => {
    const w = s.querySelector(':scope > .wrap, :scope > div > .wrap') || s.querySelector('.wrap'); const cs = getComputedStyle(s);
    const r = w ? w.getBoundingClientRect() : null;
    return { id: s.id || s.className, left: r ? Math.round(r.left) : null, right: r ? Math.round(innerWidth - r.right) : null,
             pt: Math.round(parseFloat(cs.paddingTop)), pb: Math.round(parseFloat(cs.paddingBottom)) };
  });
  // text blocks for the duplicate-content check (main content, 8+ words)
  const blocks = [];
  main.querySelectorAll('p,li,dd,blockquote,summary,h2,h3').forEach(e => {
    if (e.closest(chrome) || e.closest('footer') || e.closest('nav')) return;
    if ([...e.children].some(c => /^(P|LI|UL|OL|DIV|H2|H3|H4)$/.test(c.tagName))) return;
    const tx = clean(e.textContent); if (tx.split(' ').length >= 8) blocks.push({ t: tx, sec: (e.closest('section') || {}).id || '' });
  });
  return { spacing, blocks, text: clean(document.body.innerText), items, sections, imgs, links, ftrAreas, areaList,
           footerText: ftr ? clean(ftr.innerText) : '',
           overflow: document.documentElement.scrollWidth - window.innerWidth };
})()
"""


ANCHOR_TEST = r"""
async () => {
  const hdr = document.querySelector('#hdr, header');
  const out = []; const seen = new Set();
  for (const a of document.querySelectorAll('a[href^="#"]')) {
    const h = a.getAttribute('href'); if (h === '#' || h === '#top' || seen.has(h)) continue;
    const r0 = a.getBoundingClientRect(); const s = getComputedStyle(a);
    if (s.display === 'none' || s.visibility === 'hidden' || r0.width === 0) continue;
    if (a.closest('.sheet')) continue;
    seen.add(h);
    const id = decodeURIComponent(h.slice(1)); const tgt = document.getElementById(id);
    if (!tgt) { out.push({ href: h, text: a.textContent.trim().slice(0, 40), ok: false, why: 'target id not on the page' }); continue; }
    scrollTo({ top: 0, behavior: 'instant' });
    a.click();
    await new Promise(r => setTimeout(r, 120));
    const hb = hdr ? Math.max(0, hdr.getBoundingClientRect().bottom) : 0;
    let el = tgt; if (el.hidden || getComputedStyle(el).display === 'none') el = tgt.parentElement;
    const tr = el.getBoundingClientRect();
    const ok = tr.top >= hb - 2 && tr.top <= innerHeight * 0.6;
    out.push({ href: h, text: a.textContent.trim().slice(0, 40), ok, why: ok ? '' : `target top ${Math.round(tr.top)}px, header bottom ${Math.round(hb)}px` });
  }
  scrollTo({ top: 0, behavior: 'instant' });
  return out;
}
"""


REACH = r"""(()=>{const fixed=e=>{for(let n=e;n;n=n.parentElement){const p=getComputedStyle(n).position;if(p==='fixed'||p==='sticky')return true}return false};
const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&r.bottom>0&&r.top<innerHeight&&parseFloat(s.opacity)>0.1};
const A=[...document.querySelectorAll('a,button')].filter(e=>vis(e)&&fixed(e)&&!e.closest('.sheet'));
return {tel:A.filter(e=>(e.getAttribute('href')||'').startsWith('tel:')).length,
 chk:A.filter(e=>/#check|js-check/.test((e.getAttribute('href')||'')+' '+e.className)||/check my/i.test(e.textContent)).length,
 small:A.filter(e=>{const r=e.getBoundingClientRect();return r.width<40||r.height<40}).map(e=>(e.textContent.trim()||e.getAttribute('aria-label')||e.className).slice(0,24)+' '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height))}})()"""


def anchor_test(pg):
    try:
        return pg.evaluate("(async () => Promise.race([(" + ANCHOR_TEST.strip() + ")(), new Promise(r => setTimeout(() => r([{href:'*',text:'',ok:false,why:'anchor test timed out'}]), 15000))]))()")
    except Exception as e:
        return [{"href": "*", "text": "", "ok": False, "why": "anchor test crashed: %s" % e}]


def link_targets(root):
    """Every link on every page: file must exist; '#id' must exist on the target page."""
    import html as _h
    root = pathlib.Path(root).resolve(); bad = []
    ids = {}
    for p in pages(root):
        ids[p] = set(re.findall(r'\bid="([^"]+)"', p.read_text()))
    for p in pages(root):
        src = re.sub(r"<script.*?</script>|<style.*?</style>", "", p.read_text(), flags=re.S)
        for href in set(re.findall(r'<a\b[^>]*\bhref="([^"]*)"', src)):
            href = _h.unescape(href)
            if re.match(r"(tel|sms|mailto|https?):", href):
                continue
            path, _, frag = href.partition("#")
            tgt = ((root / path.lstrip("/")) if path.startswith("/") else (p.parent / path)).resolve() if path else p
            if path and tgt.is_dir(): tgt = tgt / "index.html"
            rel = str(p.relative_to(root))
            if not tgt.exists():
                bad.append((rel, href, "file does not exist")); continue
            if frag and tgt.suffix == ".html" and frag not in ids.get(tgt, set()):
                bad.append((rel, href, "no id=%r on %s" % (frag, tgt.name)))
            if not path and not frag:
                bad.append((rel, href, "empty link"))
    return bad


def pages(root):
    root = pathlib.Path(root)
    return sorted((p for p in root.rglob("*.html")), key=lambda p: (p.parent != root, str(p)))


def size_class(w):
    return "phone" if w < 600 else "tablet" if w < 1024 else "desktop"


def check(root, widths):
    from playwright.sync_api import sync_playwright
    root = pathlib.Path(root).resolve()
    fails, notes = [], []
    seen = {}                                   # (page, width) -> probe
    allowed_fig = F.figures_allowed() | F.example_figures()
    city_by_slug = {c["slug"]: c for c in CITIES}
    names = [c["name"] for c in CITIES]

    def fail(page, w, rule, detail):
        fails.append({"page": page, "width": w, "rule": rule, "detail": detail})

    # serve the package over HTTP like the real host (relative links, <base>, lazy loading behave as live)
    import http.server, threading, functools
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    H = functools.partial(Q, directory=str(root))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base_url = "http://127.0.0.1:%d/" % srv.server_address[1]
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        for p in pages(root):
            rel = str(p.relative_to(root))
            for w in widths:
                pg = b.new_page(viewport={"width": w, "height": 900}, reduced_motion="reduce")
                pg.set_default_timeout(20000)
                print("  .. %s @%d" % (rel, w), file=sys.stderr, flush=True)
                errs, bad = [], []
                pg.on("console", lambda m, errs=errs: errs.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda e, errs=errs: errs.append(str(e)))
                pg.on("requestfailed", lambda r, bad=bad: bad.append(r.url))
                pg.on("response", lambda r, bad=bad: bad.append(r.url) if r.status >= 400 else None)
                pg.goto(base_url + str(p.relative_to(root)), wait_until="load")
                # bring every lazy image in (scroll through the page), then back to top
                pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
                pg.evaluate("(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,25));}scrollTo(0,0);})()")
                try: pg.wait_for_function("[...document.images].every(i=>i.complete)", timeout=10000)
                except Exception: pass
                pg.wait_for_timeout(250)
                d = pg.evaluate(PROBE)
                d["_fr"] = pg.evaluate("""() => { const h = document.querySelector('#areas h2'), c = document.querySelector('#areasCheck');
                    return { h: h ? h.textContent.trim() : '', cta: c ? c.textContent.trim() : '', href: c ? c.getAttribute('href') : '' } }""")
                # ---- energy-flow diagram (rebuilt 18/12: visitor-driven Normal day / Power outage x Solar on/off) ----
                FLOWJS = """(fm) => { const f = document.getElementById('flowDiagram'); if (!f) return null;
                    const vis = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.display !== 'none' && c.visibility !== 'hidden'; };
                    const shown = [...f.querySelectorAll('[data-flow]')].filter(vis).map(e => e.dataset.flow);
                    const out = { shown, mode: f.dataset.mode, anim: [...f.querySelectorAll('.fd-dots')].map(e => getComputedStyle(e).animationName).filter(n => n !== 'none').length,
                                  over: f.getBoundingClientRect().right > document.documentElement.clientWidth + 1,
                                  toGrid: f.querySelectorAll('[class*="2g"]').length,
                                  ctl: [...f.querySelectorAll('.fd-seg [role=radio], .fd-sw')].map(e => Math.round(Math.min(e.getBoundingClientRect().height, e.getBoundingClientRect().width))) };
                    if (fm) { const st = document.createElement('style'); st.textContent = '#flowDiagram *{transition:none!important}'; document.head.appendChild(st); const op = {};
                      for (const m of ['normal','outage']) for (const s of [false, true]) { const key = m + (s ? '-solar' : '');
                        f.classList.toggle('fd-normal', m === 'normal'); f.classList.toggle('fd-outage', m === 'outage'); f.classList.toggle('fd-solar', s);
                        const v = [...f.querySelectorAll('[data-flow]')].find(vis);
                        op[key] = {}; for (const k of ['s2h','s2b','g2b','g2h','b2h']) { const e = v && v.querySelector('.fd-p-'+k); op[key][k] = e ? getComputedStyle(e).getPropertyValue('opacity') : null; } }
                      out.op = op; }
                    return out; }"""
                FLOW_ON = {"normal": ("g2h", "g2b"), "normal-solar": ("s2h", "s2b", "g2h"),
                           "outage": ("b2h",), "outage-solar": ("s2h", "s2b", "b2h")}
                fl = pg.evaluate(FLOWJS, False)
                if fl is not None:
                    want = "phone" if w < 600 else ("tablet" if w < 1024 else "desktop")
                    if fl["shown"] != [want]: fail(rel, w, "flow-variant", "visible %s, expected [%s]" % (fl["shown"], want))
                    if fl["mode"] != "outage" or fl["anim"]: fail(rel, w, "flow-reduced", "reduced motion must be static outage: mode=%s, animated paths=%d" % (fl["mode"], fl["anim"]))
                    if fl["over"]: fail(rel, w, "flow-overflow", "diagram wider than the viewport")
                    if fl["toGrid"]: fail(rel, w, "flow-outage", "a path toward the grid exists (%d)" % fl["toGrid"])
                    if not fl["ctl"] or min(fl["ctl"]) < 44: fail(rel, w, "flow-controls", "mode/solar controls missing or under 44px: %s" % fl["ctl"])
                    mp = b.new_page(viewport={"width": w, "height": 900})
                    mp.goto(base_url + rel, wait_until="load"); mp.wait_for_timeout(200)
                    fm = mp.evaluate(FLOWJS, True); mp.close()
                    o = fm["op"]
                    for st, on in FLOW_ON.items():
                        for k in ("s2h", "s2b", "g2b", "g2h", "b2h"):
                            v = float(o[st][k] or 0)
                            if st.startswith("outage") and k in ("g2h", "g2b") and v > 0.01:
                                fail(rel, w, "flow-outage", "grid flow %s visible during %s (opacity %s)" % (k, st, v))
                            elif k in on and v < 0.5: fail(rel, w, "flow-modes", "%s does not show %s (opacity %s)" % (st, k, v))
                            elif k not in on and v > 0.01: fail(rel, w, "flow-modes", "%s shows %s, which it must not (opacity %s)" % (st, k, v))
                    if not fm["anim"]: fail(rel, w, "flow-motion", "no animated flow without reduced motion")
                # ---- grid/outage toggle: starts on Grid on, real state, outage never shows grid flow -------------
                og = pg.evaluate("""() => { const s = document.querySelector('.og-seg'), d = document.querySelector('.dg'); if (!s || !d) return null;
                    const r = { start: d.dataset.state }; s.querySelector('[data-state=down]').click();
                    const op = c => { const e = d.querySelector(c); return e ? parseFloat(getComputedStyle(e).opacity) : -1; };
                    r.down = d.dataset.state; r.g = op('.dg-p-g'); r.b = op('.dg-p-b'); r.checked = s.querySelector('[aria-checked=true]').dataset.state;
                    s.querySelector('[data-state=on]').click(); r.back = d.dataset.state; return r; }""")
                if og is not None:
                    if og["start"] != "on" or og["down"] != "down" or og["checked"] != "down" or og["back"] != "on":
                        fail(rel, w, "toggle-state", "toggle does not drive the real state: %s" % og)
                    if og["g"] > 0.01 or og["b"] < 0.5: fail(rel, w, "toggle-outage", "outage shows grid flow %.2f / battery flow %.2f" % (og["g"], og["b"]))
                # ---- seasons: featured = the real current season (facts.SEASONS), no carousel ----------------
                sg = pg.evaluate("() => { const g = document.getElementById('seasonsGrid'); if (!g) return null; return { feat: g.dataset.feat, n: g.querySelectorAll('.season.is-feat').length, car: !!g.closest('[data-carousel]') || g.hasAttribute('data-carousel'), badge: [...g.querySelectorAll('.now')].filter(e => !e.hidden).map(e => e.closest('.season').dataset.s) }; }")
                if sg is not None:
                    import datetime as _dt
                    mo = _dt.date.today().month
                    want = [k for k, ms in F.SEASONS if mo in ms][0]
                    if sg["feat"] != want or sg["n"] != 1 or sg["badge"] != [want] or sg["car"]:
                        fail(rel, w, "season-featured", "featured %s (%d), badge %s, carousel %s; calendar says %s" % (sg["feat"], sg["n"], sg["badge"], sg["car"], want))
                # lead-capture reachability (north star): at mid-page and near the end, the address check and the
                # phone are one tap away in the fixed chrome (header / bottom bar), with 40px+ tap targets
                for frac in (0.5, 0.85):
                    pg.evaluate("f => scrollTo(0, document.body.scrollHeight * f)", frac); pg.wait_for_timeout(120)
                    rr = pg.evaluate(REACH)
                    if not rr["tel"]: fail(rel, w, "reach-phone", "no phone link in the fixed header/bar at %d%% scroll" % (frac * 100))
                    if not rr["chk"]: fail(rel, w, "reach-check", "no address-check action in the fixed header/bar at %d%% scroll" % (frac * 100))
                    for s in rr["small"]: fail(rel, w, "tap-target", "fixed control under 40px: %s" % s)
                pg.evaluate("scrollTo(0,0)")
                d["anchors"] = anchor_test(pg) if True else []
                pg.close()
                seen[(rel, w)] = d
                t = d["text"]
                # ---- broken -------------------------------------------------------------------
                for e in errs: fail(rel, w, "console-error", e[:200])
                for a in d.get("anchors", []):
                    if not a["ok"]: fail(rel, w, "anchor-landing", "%s (%r): %s" % (a["href"], a["text"], a["why"]))
                for u in sorted(set(bad)):
                    if u.startswith(base_url) or "utiliwatt" in u: fail(rel, w, "failed-request", u.replace(base_url, "/"))
                if d["overflow"] > 0: fail(rel, w, "horizontal-scroll", "%dpx wider than the screen" % d["overflow"])
                # ---- forbidden ----------------------------------------------------------------
                for pat in FORBIDDEN:
                    for m in re.finditer(pat, t, re.I): fail(rel, w, "forbidden", "%r ... %s" % (m.group(0), t[max(0, m.start()-50):m.end()+30]))
                # ---- identity facts -----------------------------------------------------------
                for m in re.finditer(r"\(\d{3}\)\s?\d{3}-\d{4}|\+?1?[ -]?\d{3}[ -.]\d{3}[ -.]\d{4}", t):
                    if m.group(0).strip() not in (F.PHONE_TXT,): fail(rel, w, "phone", m.group(0))
                for m in re.finditer(r"[\w.+-]+@[\w-]+\.[\w.]+", t):
                    if m.group(0).rstrip(".") != F.EMAIL: fail(rel, w, "email", m.group(0))
                for l in d["links"]:
                    h = l["href"]
                    if h.startswith("tel:") and h != "tel:" + F.PHONE_TEL: fail(rel, w, "tel-link", h)
                    if h.startswith("sms:") and not h.startswith("sms:" + F.PHONE_TEL): fail(rel, w, "sms-link", h)
                    if h.startswith("mailto:") and not h.startswith("mailto:" + F.EMAIL): fail(rel, w, "mailto-link", h)
                if F.PHONE_TXT not in t: fail(rel, w, "phone-missing", "phone number not visible on the page")
                if F.EMAIL not in t: fail(rel, w, "email-missing", "email not visible on the page")
                # ---- bases ----------------------------------------------------------------------
                if F.bases_and() not in t: fail(rel, w, "bases-missing", "'%s' not stated on the page" % F.bases_and())
                masked = t
                for a in EB_ALLOWED: masked = re.sub(a, "", masked)
                for base in F.BASES:
                    if base == "East Bridgewater":
                        for m in re.finditer(base, masked): fail(rel, w, "bases-partial", "'%s' stated without the other base: ...%s..." % (base, masked[max(0, m.start()-60):m.end()+40]))
                # ---- service areas framed as a sample ------------------------------------------
                for pat in EXHAUSTIVE:
                    for m in re.finditer(pat, t, re.I): fail(rel, w, "areas-exhaustive", "%r ... %s" % (m.group(0), t[max(0, m.start()-50):m.end()+30]))
                if d["areaList"]:
                    fr = d["_fr"]
                    if fr["h"] != F.AREAS_HEADING: fail(rel, w, "areas-framing", "section heading %r != %r" % (fr["h"], F.AREAS_HEADING))
                    if fr["cta"] != F.AREAS_CTA or not (fr["href"] or "").endswith("#check"): fail(rel, w, "areas-framing", "check-your-address CTA under the town grid missing or not linked to #check")
                if F.FOOTER_AREAS_HEADING.lower() not in t.lower(): fail(rel, w, "areas-framing", "footer list is not framed as a sample")
                # ---- service areas + social ---------------------------------------------------
                if d["ftrAreas"] and d["ftrAreas"] != names: fail(rel, w, "areas-footer", "footer list %s != %s" % (d["ftrAreas"], names))
                if not d["ftrAreas"]: fail(rel, w, "areas-footer", "footer has no service-area list")
                if d["areaList"] and d["areaList"] != names: fail(rel, w, "areas-section", "section list %s != %s" % (d["areaList"], names))
                soc = [l for l in d["links"] if l["social"]]
                want = dict(F.SOCIAL)
                got = {l["social"]: l for l in soc if l["inFooter"]}
                for n, u in F.SOCIAL:
                    if n not in got: fail(rel, w, "social-missing", "%s not in the footer" % n)
                for l in soc:
                    if l["social"] not in want: fail(rel, w, "social-unknown", l["social"])
                    elif l["href"] != want[l["social"]]: fail(rel, w, "social-href", "%s -> %s" % (l["social"], l["href"]))
                    if l["target"] != "_blank" or "noopener" not in l["rel"]: fail(rel, w, "social-attrs", l["social"])
                    if l["inHero"]: fail(rel, w, "social-placement", "%s link in hero/header" % l["social"])
                # OWNER RULE 17/12 (+ GG live audit 16:50): the social list is exactly these four. LinkedIn never.
                if F.SOCIAL != SOCIAL_EXACT: fail(rel, w, "social-list", "facts.SOCIAL must be exactly %s" % SOCIAL_EXACT)
                for l in d["links"]:
                    if re.search(r"(linkedin|youtube|youtu\.be|twitter|x\.com/|nextdoor|pinterest|threads\.net)", l["href"] or "", re.I):
                        fail(rel, w, "social-forbidden", l["href"])
                # ---- owner-excluded equipment brands: never anywhere in the page source (owner ruling 17/12) ----
                import equipment as _EQ
                for brand in sorted(getattr(_EQ, "OWNER_EXCLUDED_BRANDS", ())):
                    if re.search(r"\b" + re.escape(brand) + r"\b", p.read_text(encoding="utf-8")): fail(rel, w, "brand-excluded", "%s is excluded by the owner but appears in the page source" % brand)
                # ---- owner-held figures: never anywhere in the page source (text, meta, schema, data) --------
                raw = p.read_text(encoding="utf-8")
                for hf in sorted(getattr(F, "HELD_FIGURES", ())):
                    if re.search(re.escape(hf) + r"(?![0-9])", raw): fail(rel, w, "figure-held", "%s is on owner hold but appears in the page source" % hf)
                # ---- figures + deadline ---------------------------------------------------------
                figs = set(re.findall(r"\$\d[\d,]*", t))
                for f in sorted(figs - allowed_fig): fail(rel, w, "figure-unverified", f)
                slug = rel.split("/")[-1][:-5] if rel.startswith("cities/") else None
                if slug in city_by_slug:
                    c = city_by_slug[slug]
                    own = {c.get(k) for k in ("up", "rate", "avg") if c.get(k)}
                    if c.get("pending"):
                        leak = figs & own - {F.BASE_RATE}
                        if leak: fail(rel, w, "figure-pending", "pending town shows %s" % sorted(leak))
                    else:
                        for f in sorted(own - figs): fail(rel, w, "figure-missing", "%s's own figure %s not shown" % (c["name"], f))
                        if c["program"] == "base" and F.BASE_RATE not in figs: fail(rel, w, "figure-missing", F.BASE_RATE)
                for m in re.finditer(r"\b(?:%s)\.? 31,? 20\d\d" % MONTHS, t):
                    if m.group(0) != F.DEADLINE_TXT and m.group(0).startswith("Dec"): fail(rel, w, "deadline-format", m.group(0))
                # ---- images: right per-size variant, not cropped or stretched -------------------
                for im in d["imgs"]:
                    if im["nw"] == 0: fail(rel, w, "image-missing", im["src"]); continue
                    m = re.search(r"-(phone|tablet|desktop)\.webp", im["src"])
                    if m and im["inPicture"] and m.group(1) != size_class(w): fail(rel, w, "image-variant", "%s at %dpx (expected %s)" % (im["src"].split("/")[-1], w, size_class(w)))
                    if im["bw"] > 2 and im["bh"] > 2 and m:
                        r1, r2 = im["nw"] / im["nh"], im["bw"] / im["bh"]
                        if abs(r1 - r2) / r1 > 0.02: fail(rel, w, "image-cropped", "%s file %.3f vs box %.3f" % (im["src"].split("/")[-1], r1, r2))
        b.close()
    srv.shutdown()

    # ---- link integrity: every href resolves (files + ids) ----------------------------------
    for rel, href, why in link_targets(root):
        fail(rel, 0, "link-target", "%s -> %s" % (href, why))
    # ---- same page, every width: same content, same sections ---------------------------------
    for p in pages(root):
        rel = str(p.relative_to(root))
        per = {w: seen[(rel, w)] for w in widths}
        allitems = collections.Counter()
        for w in widths: allitems.update(set(per[w]["items"]))
        for it, n in allitems.items():
            if n < len(widths):
                missing = [w for w in widths if it not in set(per[w]["items"])]
                fail(rel, missing[0], "width-parity", "%r missing at %s" % (it[:90], missing))
        secs = {w: {s["id"] for s in per[w]["sections"] if s["shown"]} for w in widths}
        alls = set().union(*secs.values())
        for s in sorted(alls):
            miss = [w for w in widths if s not in secs[w]]
            if miss: fail(rel, miss[0], "section-parity", "section %r hidden at %s" % (s, miss))
    # ---- one spacing system: same content edges in every section, few padding steps ----------
    for p in pages(root):
        rel = str(p.relative_to(root))
        for w in widths:
            # footer = shared chrome at the full site width; legal pages use a narrower reading column by design
            sp = [s for s in seen[(rel, w)]["spacing"] if s["left"] is not None and s["id"] not in ("ftr", "ftr ")]
            lefts = collections.Counter(s["left"] for s in sp)
            if len(lefts) > 1:
                main_left = lefts.most_common(1)[0][0]
                for s in sp:
                    if abs(s["left"] - main_left) > 1: fail(rel, w, "spacing-edge", "section %r content starts at %dpx, others at %dpx" % (s["id"], s["left"], main_left))
            for s in sp:
                if s["left"] is not None and s["right"] is not None and abs(s["left"] - s["right"]) > 1:
                    fail(rel, w, "spacing-symmetry", "section %r left %dpx vs right %dpx" % (s["id"], s["left"], s["right"]))
            pads = sorted({s["pt"] for s in sp} | {s["pb"] for s in sp})
            if len(pads) > 4: fail(rel, w, "spacing-steps", "section paddings use %d different values: %s" % (len(pads), pads))
    # ---- duplicate content: the same (or near-same) text block twice on a page ---------------
    def toks(s): return set(re.findall(r"[a-z0-9$]+", s.lower()))
    allowed_rep = [re.compile(x, re.I) for x in getattr(F, "ALLOWED_REPEATS", {})]
    for p in pages(root):
        rel = str(p.relative_to(root)); bl = seen[(rel, widths[-1])]["blocks"]; flagged = set()
        for i in range(len(bl)):
            for j in range(i + 1, len(bl)):
                a, b2 = bl[i]["t"], bl[j]["t"]
                if a in flagged: continue
                ta, tb = toks(a), toks(b2)
                sim = len(ta & tb) / max(1, len(ta | tb))
                if sim >= 0.8 and not any(r.search(a) for r in allowed_rep):
                    flagged.add(a); fail(rel, widths[-1], "duplicate-content", "%.0f%% same: [%s] %r ~ [%s] %r" % (sim * 100, bl[i]["sec"], a[:80], bl[j]["sec"], b2[:80]))
    # ---- footer identical across pages (per width) ------------------------------------------
    for w in widths:
        ft = collections.defaultdict(list)
        for p in pages(root):
            rel = str(p.relative_to(root)); ft[seen[(rel, w)]["footerText"]].append(rel)
        if len(ft) > 1:
            groups = sorted(ft.items(), key=lambda kv: -len(kv[1]))
            for txt, pgs in groups[1:]:
                fail(pgs[0], w, "footer-drift", "footer differs from %s on %s" % (groups[0][1][0], pgs))
    return fails, notes, len(pages(root))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    widths = WIDTHS
    for a in sys.argv[1:]:
        if a.startswith("--widths"):
            widths = [int(x) for x in a.split("=", 1)[1].split(",")]
    root = args[0]
    out = pathlib.Path(args[1] if len(args) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    fails, notes, n = check(root, widths)
    rep = {"tool": "uw-sync-check", "package": str(root), "pages": n, "widths": widths,
           "checks": n * len(widths), "failures": fails, "clean": not fails,
           "source_of_truth": {"phone": F.PHONE_TXT, "email": F.EMAIL, "bases": F.bases_and(),
                               "areas": [c["name"] for c in CITIES], "social": F.SOCIAL,
                               "figures_allowed": sorted(F.figures_allowed() | F.example_figures()),
                               "deadline": F.DEADLINE_TXT, "verified": F.VERIFIED}}
    (out / "sync-report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    by = collections.Counter(f["rule"] for f in fails)
    md = ["# uw-sync-check report", "", "Package: `%s`  " % root, "Pages: %d · widths: %s · page-loads: %d" % (n, ", ".join(map(str, widths)), n * len(widths)), "",
          "**Result: %s**" % ("CLEAN — 0 failures" if not fails else "NOT CLEAN — %d failures" % len(fails)), ""]
    if fails:
        md += ["| rule | count |", "|---|---|"] + ["| %s | %d |" % kv for kv in by.most_common()] + ["", "## Failures", ""]
        md += ["- `%s` @%d **%s** — %s" % (f["page"], f["width"], f["rule"], f["detail"]) for f in fails[:500]]
    (out / "SYNC-REPORT.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:12 + len(by)]))
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
