"""Site inventory, generated from the rendered build (so it is always current).

For the home page and every city page: each section in order, its heading, every piece of content
inside it, the pattern each device gets, its height, and a spacing audit (dead space / content bunched
to one side) at 360, 390, 768, 1024 and 1440 px.

Usage: python3 tools/inventory.py OUT DOCS
Writes DOCS/INVENTORY.md and DOCS/inventory.json. Exit code 1 if the spacing audit finds a defect."""
import http.server, threading, functools, sys, pathlib, json, re, datetime
from playwright.sync_api import sync_playwright

OUT, DOCS = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); DOCS.mkdir(parents=True, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:%d/" % srv.server_address[1]
WIDTHS = [(360, 800), (390, 844), (768, 1024), (1024, 768), (1440, 900)]

REGIONS = """() => [...document.querySelectorAll('body > header, main > section, main > div > section, body > section, body > footer, main section.blk, section.close, footer.ft')]
  .filter((e, i, a) => a.indexOf(e) === i && !e.closest('[hidden]'))"""

# content of one region: ordered list of visible-in-DOM content items (independent of width)
CONTENT = """(el) => {
  const out = []; const seen = new Set();
  const pick = 'h1,h2,h3,h4,p,li,dt,dd,button,a,label,img,svg[role=img],legend,figcaption,[role=tab],summary,input[type=text],input[type=search]';
  el.querySelectorAll(pick).forEach(n => {
    if (n.closest('script,template,.sr,[aria-hidden=true]') && n.tagName !== 'IMG') return;
    if (n.closest('.rail-n')) return;
    let t = (n.tagName === 'IMG') ? ('[image] ' + (n.getAttribute('alt') || '') + ' <' + (n.getAttribute('src') || '').split('/').pop() + '>')
          : (n.tagName === 'INPUT') ? ('[field] ' + (n.getAttribute('placeholder') || n.id))
          : (n.innerText || n.textContent || '').replace(/\\s+/g, ' ').trim();
    if (!t) return;
    if (['LI', 'DD', 'DT', 'P', 'A', 'BUTTON', 'LABEL'].includes(n.tagName) && n.querySelector('h3,h4,p,li,dl')) return;  // containers: their parts are listed
    const tag = n.tagName.toLowerCase() + (n.getAttribute('role') === 'tab' ? '[tab]' : '');
    const k = tag + '|' + t; if (seen.has(k)) return; seen.add(k);
    out.push([tag, t.slice(0, 220)]);
  });
  return out;
}"""

# per-width layout facts + spacing audit for one region
LAYOUT = """(el) => {
  const vw = innerWidth, r = el.getBoundingClientRect();
  let wrap = el.querySelector(':scope > .wrap, :scope > div > .wrap') || el.querySelector('.wrap') || el;
  if (getComputedStyle(wrap).display === 'contents') wrap = el;   // phone/tablet hero: the wrap dissolves so copy, scene and form can stack
  const w = wrap.getBoundingClientRect();
  const vis = n => { const s = getComputedStyle(n); const b = n.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && b.width > 0 && b.height > 0 && !n.closest('[hidden]'); };
  const rails = [...el.querySelectorAll('.rail')].filter(vis).map(x => ({id: x.id, carousel: x.scrollWidth > x.clientWidth + 2, items: x.children.length,
      fade: getComputedStyle(x).maskImage !== 'none' || getComputedStyle(x).webkitMaskImage !== 'none'}));
  const pattern = [];
  if (rails.some(x => x.carousel)) pattern.push('carousel'); else if (rails.length) pattern.push('grid');
  if (el.querySelector('[role=tablist]') && vis(el.querySelector('[role=tablist]'))) pattern.push('tabs');
  if (el.querySelector('.qa')) pattern.push('accordion');
  if (el.querySelector('.tgs') && vis(el.querySelector('.tgs'))) pattern.push('tile grid');
  if (el.querySelector('#dg')) pattern.push('diagram');
  if (el.querySelector('.disc') && vis(el.querySelector('.disc'))) pattern.push('expand');
  if (el.querySelector('.more,.qa-more')) pattern.push('show more');
  // spacing audit: every visible block-level child of the wrap
  const issues = [];
  const kids = [...wrap.children].filter(vis);
  let L = 1e9, R = -1e9;
  kids.forEach(k => { const b = k.getBoundingClientRect(); L = Math.min(L, b.left); R = Math.max(R, b.right); });
  const gapL = Math.round(L - w.left), gapR = Math.round(w.right - R);
  const notes = [];
  if (kids.length && gapR - gapL > Math.max(24, 0.12 * w.width)) {
    if (el.matches('.hero') && vw >= 900) notes.push('form column on the left by design: the right ' + gapR + 'px show the scene (house, family, battery); hero V6.2 Panorama full image, text and form on the left (Drayton, Dec 18)');
    else issues.push('content bunched left: ' + gapR + 'px unused on the right of the column');
  }
  if (kids.length && gapL - gapR > Math.max(24, 0.12 * w.width)) issues.push('content bunched right: ' + gapL + 'px unused on the left of the column');
  const sideL = Math.round(w.left), sideR = Math.round(vw - w.right);
  if (Math.abs(sideL - sideR) > 2 && !el.matches('header')) issues.push('column off-center: ' + sideL + 'px left vs ' + sideR + 'px right');
  // dead space inside cards/containers: a visible card whose content leaves a large empty band at its bottom
  el.querySelectorAll('.rail > li, .vc, .hero-card, .cmpbox').forEach(c => {
    if (!vis(c)) return; const b = c.getBoundingClientRect(); const inner = [...c.children].filter(vis);
    if (!inner.length) return; const last = Math.max(...inner.map(i => i.getBoundingClientRect().bottom));
    if (b.bottom - last > 64) issues.push('empty band ' + Math.round(b.bottom - last) + 'px at the bottom of ' + (c.id || c.className.split(' ')[0]));
  });
  // nothing may overflow the viewport sideways
  [...el.querySelectorAll('*')].forEach(n => { if (!vis(n) || n.closest('.rail')) return; const b = n.getBoundingClientRect(); if (b.right > vw + 1 || b.left < -1) issues.push('overflows the screen: ' + n.tagName.toLowerCase() + '.' + (n.className && n.className.baseVal === undefined ? n.className.split(' ')[0] : '')); });
  return {height: Math.round(r.height), pattern: pattern.join(' + ') || 'static', rails, gapL, gapR, side: [sideL, sideR], issues: [...new Set(issues)].slice(0, 8), notes};
}"""


def label(pg, el):
    return pg.evaluate("(e) => e.id || e.tagName.toLowerCase() + (e.className ? '.' + String(e.className).split(' ')[0] : '')", el)


def heading(pg, el):
    return pg.evaluate("(e) => { const h = e.querySelector('h1,h2'); return h ? h.innerText.replace(/\\s+/g,' ').trim() : ''; }", el)


def survey(b, url):
    page = {"url": url, "sections": []}
    for wi, (w, h) in enumerate(WIDTHS):
        ctx = b.new_context(viewport={"width": w, "height": h}); pg = ctx.new_page()
        pg.goto(BASE + url); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(250)
        els = pg.evaluate_handle(REGIONS).evaluate_handle("a => a")
        n = pg.evaluate("a => a.length", els)
        for i in range(n):
            el = pg.evaluate_handle("([a, i]) => a[i]", [els, i]).as_element()
            name = label(pg, el)
            if wi == 0:
                page["sections"].append({"id": name, "heading": heading(pg, el), "content": pg.evaluate(CONTENT, el), "widths": {}})
            sec = next(s for s in page["sections"] if s["id"] == name)
            sec["widths"][w] = pg.evaluate(LAYOUT, el)
        page.setdefault("totals", {})[w] = pg.evaluate("document.documentElement.scrollHeight")
        ctx.close()
    return page


with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    pages = [survey(b, "index.html")]
    cities = sorted(x.name for x in (OUT / "cities").glob("*.html"))
    for c in cities:
        pages.append(survey(b, "cities/" + c))
    b.close()
srv.shutdown()

json.dump(pages, open(DOCS / "inventory.json", "w"), indent=1)

# ---------- markdown
W = [w for w, _ in WIDTHS]
md = ["# UtiliWatt site inventory", "",
      "Generated from the built pages by `tools/inventory.py` on %s. Do not edit by hand: rebuild, then re-run." % datetime.date.today().isoformat(),
      "Every section, in page order, with every piece of content inside it, the pattern each device gets, its height, and the spacing audit.", ""]
home = pages[0]
md += ["## Page length (px)", "", "| Page | " + " | ".join(str(w) for w in W) + " |", "|---|" + "---|" * len(W)]
for pg in pages:
    md.append("| %s | %s |" % (pg["url"], " | ".join(str(pg["totals"][w]) for w in W)))
defects = []
for pg in pages:
    for s in pg["sections"]:
        for w in W:
            for iss in s["widths"].get(w, {}).get("issues", []):
                defects.append((pg["url"], s["id"], w, iss))
md += ["", "## Spacing audit", "", ("**%d finding(s).**" % len(defects)) if defects else "**No findings** at %s px on %d pages." % (", ".join(map(str, W)), len(pages)), ""]
for d in defects[:200]:
    md.append("- %s · %s · %dpx: %s" % d)
notes = sorted({(s["id"], w, n) for pg in pages for s in pg["sections"] for w in W for n in s["widths"].get(w, {}).get("notes", [])})
if notes:
    md += ["", "Justified exceptions (same on every page):", ""] + ["- %s · %dpx: %s" % n for n in notes]
md += ["", "## Home page, section by section", ""]
for i, s in enumerate(home["sections"], 1):
    md.append("### %d. %s%s" % (i, s["id"], (" — " + s["heading"]) if s["heading"] else ""))
    md.append("")
    md.append("| | " + " | ".join(str(w) for w in W) + " |")
    md.append("|---|" + "---|" * len(W))
    md.append("| Pattern | " + " | ".join(s["widths"][w]["pattern"] for w in W) + " |")
    md.append("| Height | " + " | ".join(str(s["widths"][w]["height"]) for w in W) + " |")
    md.append("")
    md.append("Content (%d items):" % len(s["content"]))
    md.append("")
    for tag, t in s["content"]:
        md.append("- `%s` %s" % (tag, t.replace("|", "/")))
    md.append("")
md += ["## City pages", "", "Same template as the home page; the sections that differ by city are listed per page.", ""]
base_ids = [s["id"] for s in home["sections"]]
for pg in pages[1:]:
    ids = [s["id"] for s in pg["sections"]]
    md.append("### %s" % pg["url"])
    md.append("")
    md.append("Sections: " + ", ".join(ids))
    for s in pg["sections"]:
        hs = next((x for x in home["sections"] if x["id"] == s["id"]), None)
        if hs is None or hs["content"] != s["content"]:
            diff = [c for c in s["content"] if hs is None or c not in hs["content"]]
            if diff:
                md.append("")
                md.append("- **%s**%s: %s" % (s["id"], (" — " + s["heading"]) if s["heading"] else "", " · ".join(t for _, t in diff[:14]) + (" …" if len(diff) > 14 else "")))
    md.append("")
(DOCS / "INVENTORY.md").write_text("\n".join(md) + "\n")
print("INVENTORY", len(pages), "pages,", sum(len(p["sections"]) for p in pages), "sections,", len(defects), "spacing findings")
for d in defects[:40]:
    print("  ", d)
sys.exit(1 if defects else 0)
