"""uw-inventory: reverse-engineers the built site into an itemized inventory.

Every page -> every section -> every item (headline, text, claim, number, image,
form field, button/link, list item), one row each, with a stable item id.
The same extractor feeds uw-sync-check, so the inventory and the consistency
proof read the same items.

Usage: python3 tools/uw_inventory.py <site_dir> <out_dir> [width]
Writes inventory.json and INVENTORY.md (verdict column to be filled per item).
"""
import json, os, re, sys, pathlib
from playwright.sync_api import sync_playwright

EXTRACT = r"""
(() => {
  const vis = e => { const s = getComputedStyle(e); const r = e.getBoundingClientRect();
    return s.display !== 'none' && s.visibility !== 'hidden' && (r.width > 0 || r.height > 0); };
  const clean = t => (t || '').replace(/\s+/g, ' ').trim();
  const secs = [...document.querySelectorAll('body > header, body > main > section, body > main > div > section, main section, body > footer, footer.ftr, .sheet, dialog')]
    .filter((e, i, a) => !a.some(o => o !== e && o.contains(e) && o.tagName === 'SECTION'));
  const seen = new Set(); const out = [];
  secs.forEach((s, si) => {
    const h = s.querySelector('h1,h2');
    const sid = s.id || (s.getAttribute('aria-labelledby') || '') || (h ? clean(h.textContent).slice(0, 40) : s.tagName.toLowerCase() + si);
    const add = (cat, el, text, extra) => {
      if (!text || seen.has(el)) return; seen.add(el);
      out.push(Object.assign({ section: sid, cat, text, visible: vis(el) }, extra || {}));
    };
    s.querySelectorAll('h1,h2,h3,h4,summary,legend').forEach(e => add('headline', e, clean(e.textContent), { tag: e.tagName.toLowerCase() }));
    s.querySelectorAll('img').forEach(e => add('image', e, e.getAttribute('alt') || '(no alt)', { src: e.currentSrc || e.src, natural: e.naturalWidth + 'x' + e.naturalHeight, box: Math.round(e.getBoundingClientRect().width) + 'x' + Math.round(e.getBoundingClientRect().height) }));
    s.querySelectorAll('input,select,textarea').forEach(e => { if (e.type === 'hidden' || e.classList.contains('hp')) return;
      const l = e.id && document.querySelector('label[for="' + e.id + '"]');
      add('field', e, clean(l ? l.textContent : (e.getAttribute('aria-label') || e.name)), { name: e.name, type: e.type, required: e.required, placeholder: e.placeholder || '' }); });
    s.querySelectorAll('a,button').forEach(e => add(e.tagName === 'A' ? 'link' : 'button', e, clean(e.textContent) || e.getAttribute('aria-label') || '', { href: e.getAttribute('href') || '' }));
    s.querySelectorAll('p,li,dd,dt,td,th,figcaption,label,span.micro,small').forEach(e => {
      if ([...e.children].some(c => /^(P|LI|UL|OL|DIV)$/.test(c.tagName))) return;
      const t = clean(e.textContent); if (!t) return;
      add(/\$|\d+\s?(kW|kWh|%|days?|years?|hours?)/i.test(t) ? 'claim-number' : 'text', e, t);
    });
  });
  return out;
})()
"""

def pages(site):
    site = pathlib.Path(site)
    return sorted([p for p in site.rglob('*.html')], key=lambda p: (p.parent != site, str(p)))

def run(site, width=1440):
    rows = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
        for p in pages(site):
            pg = b.new_page(viewport={'width': width, 'height': 900})
            pg.goto('file://' + str(p.resolve())); pg.wait_for_timeout(300)
            rel = str(p.relative_to(site))
            for i, r in enumerate(pg.evaluate(EXTRACT)):
                r['page'] = rel; rows.append(r)
            pg.close()
        b.close()
    # stable ids: page / section / category / n
    cnt = {}
    for r in rows:
        k = (r['page'], r['section'], r['cat']); cnt[k] = cnt.get(k, 0) + 1
        r['id'] = '%s#%s/%s-%02d' % (r['page'].replace('.html', ''), re.sub(r'[^a-z0-9]+', '-', r['section'].lower()).strip('-'), r['cat'], cnt[k])
        r['verdict'] = ''
    return rows

if __name__ == '__main__':
    site, out = sys.argv[1], pathlib.Path(sys.argv[2]); w = int(sys.argv[3]) if len(sys.argv) > 3 else 1440
    out.mkdir(parents=True, exist_ok=True)
    rows = run(site, w)
    (out / 'inventory.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    from collections import Counter
    c = Counter((r['page'], r['cat']) for r in rows)
    print(len(rows), 'items')
    for k, v in sorted(c.items()): print(' ', k, v)
