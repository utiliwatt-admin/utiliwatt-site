"""Hero proof: (a) the browser receives Dot's exact bytes (SHA-256) at each width, (b) the battery is visible:
its box sits inside the viewport's first screen, is not cropped by object-fit, and no element covers it (25-point hit test).
Captures first screen + full page. Usage: hero_proof.py OUT SHOTS [width:height ...]"""
import hashlib, http.server, json, pathlib, sys, threading, functools
from playwright.sync_api import sync_playwright
OUT, SHOTS = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); SHOTS.mkdir(parents=True, exist_ok=True)
P = json.loads((OUT / "assets/img/hero-proof.json").read_text())
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/" % srv.server_port
SHOOT = {"phone-390": (390, 844), "tablet-768": (768, 1024), "desktop-1440": (1440, 900)}
EXTRA = {"%sx%s" % tuple(a.split(":")): tuple(map(int, a.split(":"))) for a in sys.argv[3:]}
JS = """(box) => {
 const img = document.querySelector('.hero-img img'), r = img.getBoundingClientRect();
 const nw = img.naturalWidth, nh = img.naturalHeight, cs = getComputedStyle(img);
 let s, ox = 0, oy = 0;
 if (cs.objectFit === 'cover') { s = Math.max(r.width / nw, r.height / nh);
   const [px, py] = cs.objectPosition.split(' ').map(v => parseFloat(v) / 100);
   ox = (r.width - nw * s) * px; oy = (r.height - nh * s) * py; } else s = r.width / nw;
 const b = {x0: r.left + ox + box[0] * nw * s, y0: r.top + oy + box[1] * nh * s, x1: r.left + ox + box[2] * nw * s, y1: r.top + oy + box[3] * nh * s};
 const hero = document.querySelector('.hero').getBoundingClientRect();
 const inside = b.x0 >= Math.max(r.left, hero.left) && b.x1 <= Math.min(r.right, hero.right) && b.y0 >= Math.max(r.top, hero.top) && b.y1 <= Math.min(r.bottom, hero.bottom)
   && b.x0 >= 0 && b.x1 <= innerWidth && b.y0 >= 0 && b.y1 <= innerHeight;
 const bbar = document.querySelector('.bbar'); const bt = bbar && getComputedStyle(bbar).display !== 'none' ? bbar.getBoundingClientRect().top : innerHeight;
 let covered = [];
 for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) {
   const x = b.x0 + (b.x1 - b.x0) * (i + .5) / 5, y = b.y0 + (b.y1 - b.y0) * (j + .5) / 5;
   // Anything stacked above the image counts as covering, except transparent layout wrappers that paint nothing.
   const stack = document.elementsFromPoint(x, y), k = stack.indexOf(img);
   const above = (k < 0 ? stack : stack.slice(0, k)).filter(el => !el.matches('.hero, html, body, main') && !(el.matches('.hero-in, .hero-copy, .hero-img') && getComputedStyle(el).backgroundColor === 'rgba(0, 0, 0, 0)'));
   if (k < 0 || above.length || y >= bt) covered.push([Math.round(x), Math.round(y), k < 0 ? 'img-not-hit' : above.map(el => el.className || el.tagName).join('>')]); }
 return {hero: [Math.round(hero.top), Math.round(hero.bottom)], img: [Math.round(r.top), Math.round(r.bottom)], box: Object.fromEntries(Object.entries(b).map(([k, v]) => [k, Math.round(v)])), inside_first_screen: inside, covered, px_w: Math.round(b.x1 - b.x0), px_h: Math.round(b.y1 - b.y0)};
}"""
fmt_of = lambda src: next(f for f, v in P["files"].items() if v[0] in src)
res, ok = {}, True
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for name, (w, h) in {**SHOOT, **EXTRA}.items():
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2 if name in SHOOT else 1)
        got = {}
        pg.on("response", lambda r: got.__setitem__(r.url.rsplit("/", 1)[-1], hashlib.sha256(r.body()).hexdigest()) if "UtiliWatt_Hero" in r.url else None)
        pg.goto(url, wait_until="networkidle")
        src = pg.evaluate("document.querySelector('.hero-img img').currentSrc").rsplit("/", 1)[-1]
        fmt = fmt_of(src)
        vis = pg.evaluate(JS, P["battery_box"][fmt])
        match = got.get(src) == P["sha256"].get(src)
        good = match and vis["inside_first_screen"] and not vis["covered"]
        ok &= good
        res[name] = {"viewport": [w, h], "currentSrc": src, "served_sha256": got.get(src), "dot_master_sha256": P["sha256"].get(src),
                     "identical": match, "battery": vis, "pass": good}
        if name in SHOOT:
            pg.screenshot(path=str(SHOTS / ("v2-cp3-%s-first-screen.png" % name)))
            pg.screenshot(path=str(SHOTS / ("v2-cp3-%s-full.png" % name)), full_page=True)
        pg.close()
    b.close()
(SHOTS / "hero-proof-browser.json").write_text(json.dumps(res, indent=1))
for k, v in res.items():
    print(k, v["currentSrc"], "bytes-identical" if v["identical"] else "BYTES DIFFER", "battery", v["battery"]["box"], "%dx%d" % (v["battery"]["px_w"], v["battery"]["px_h"]),
          "in-first-screen" if v["battery"]["inside_first_screen"] else "NOT IN FIRST SCREEN", "covered:", v["battery"]["covered"][:3], "hero", v["battery"]["hero"], "PASS" if v["pass"] else "FAIL")
print("HERO PROOF", "PASS" if ok else "FAIL")
srv.shutdown()
