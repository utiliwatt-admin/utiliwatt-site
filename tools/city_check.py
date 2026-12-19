"""Browser check of the pre-staged v2 city pages. usage: city_check.py OUT SHOTS
Per city at phone 390x844 and desktop 1440x900: no runtime errors, no failed same-origin requests, one form, city H1,
hero battery visible (same hit test as hero_proof), CTA in the first screen on phone, no horizontal overflow,
exactly one animated energy graphic, no figure on held towns. Plus one fixture-backed address flow per page."""
import functools, http.server, json, pathlib, re, sys, threading
from playwright.sync_api import sync_playwright
OUT, SHOTS = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); SHOTS.mkdir(parents=True, exist_ok=True)
JS = re.search(r'JS = """(.*?)"""', (pathlib.Path(__file__).parent / "hero_proof.py").read_text(), re.S).group(1)
P = json.loads((OUT / "assets/img/hero-proof.json").read_text())
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT)); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = "http://127.0.0.1:%d/" % srv.server_port
slugs = sorted(p.stem for p in (OUT / "cities").glob("*.html"))
HELD = {"foxborough", "nantucket"}
fails, rows = [], []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for slug in slugs:
        for vw, vh in ((390, 844), (1440, 900)):
            ctx = b.new_context(viewport={"width": vw, "height": vh}); pg = ctx.new_page()
            errs, bad = [], []
            pg.on("pageerror", lambda x: errs.append(str(x)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("response", lambda r: bad.append("%s %s" % (r.status, r.url)) if r.url.startswith(base) and r.status >= 400 else None)
            pg.goto(base + "cities/%s.html" % slug, wait_until="networkidle")
            src = pg.evaluate("document.querySelector('.hero-img img').currentSrc")
            fmt = next(f for f, v in P["files"].items() if v[0] in src)
            vis = pg.evaluate(JS, P["battery_box"][fmt])
            r = pg.evaluate("""() => { const c = document.querySelector('.cta-main').getBoundingClientRect(); const bb = document.querySelector('.bbar');
              const ad = document.querySelector('#addr').getBoundingClientRect();
              const bc = bb && getComputedStyle(bb).display !== 'none' && !bb.classList.contains('off') ? [...bb.querySelectorAll('a,button')].find(x => /Check My Incentives/.test(x.textContent)) : null;
              const bcr = bc ? bc.getBoundingClientRect() : null;
              const bt = bb && getComputedStyle(bb).display !== 'none' && !bb.classList.contains('off') ? bb.getBoundingClientRect().top : innerHeight;
              const inc = document.querySelector('#incentives');
              return {h1: document.querySelector('h1').textContent, forms: document.forms.length, cta_bottom: Math.round(c.bottom), bbar: Math.round(bt), addr_top: Math.round(ad.top), addr_bottom: Math.round(ad.bottom), bar_cta: bcr ? (bcr.top >= 0 && bcr.bottom <= innerHeight) : null,
                ovf: document.documentElement.scrollWidth > innerWidth, dg: document.querySelectorAll('svg#dg').length,
                inc_money: /\\$\\d/.test(inc.textContent), canon: document.querySelector('link[rel=canonical]').href,
                screens: +(document.documentElement.scrollHeight / innerHeight).toFixed(2)}; }""")
            name = "%s@%d" % (slug, vw)
            checks = {"no runtime errors": not errs, "no failed requests": not bad, "one form": r["forms"] == 1,
                      "city in H1": slug.replace("-", " ") in r["h1"].lower(), "battery visible": vis["inside_first_screen"] and not vis["covered"],
                      # Dec 18 (GG/Drayton: full hero image as-is): on phone the in-form button may sit below the first screen; the address
                      # field must start in the first screen and the bar's Check My Incentives must be on screen. Desktop: in-form CTA on screen.
                      # GG live audit Dec 19 (supersedes the Dec 18 bar rule): the bar may never cover the form, so on phone it steps aside while
                      # the form is on screen; the first-screen action is then the whole address field, uncovered.
                      "first-screen action": (r["addr_top"] < r["bbar"] and r["bar_cta"] is True) if r["bar_cta"] is not None else (r["cta_bottom"] <= r["bbar"] if vw >= 900 else r["addr_bottom"] <= r["bbar"]), "no overflow": not r["ovf"], "one animated graphic": r["dg"] == 1,
                      "held town shows no figure": (not r["inc_money"]) if slug in HELD else True,
                      "canonical": r["canon"] == "https://utiliwatt.com/cities/%s.html" % slug}
            if vw == 390:
                pg.click("#addr"); pg.keyboard.type("fixture lane", delay=20)
                try:
                    pg.wait_for_selector("#sug li[role=option]:not([aria-disabled])", timeout=5000); sug = True
                except Exception:
                    sug = False
                checks["fixture suggestions load (root path)"] = sug
                pg.screenshot(path=str(SHOTS / ("city-%s-390-first.png" % slug)))
            else:
                pg.screenshot(path=str(SHOTS / ("city-%s-1440-first.png" % slug)))
            for k, v in checks.items():
                if not v:
                    fails.append((name, k, errs[:2], bad[:2], r if k != "battery visible" else vis))
            rows.append({"page": name, **{k: v for k, v in r.items() if k in ("screens", "cta_bottom", "bbar")}, "pass": all(checks.values())})
            ctx.close()
    b.close()
srv.shutdown()
(SHOTS / "city-check.json").write_text(json.dumps({"rows": rows, "fails": [list(map(str, f)) for f in fails]}, indent=1))
for row in rows:
    print(row["page"], "screens", row["screens"], "cta", row["cta_bottom"], "/", row["bbar"], "PASS" if row["pass"] else "FAIL")
for f in fails:
    print("FAIL", f)
print("CITY CHECK", "PASS" if not fails else "FAIL", len(rows), "page-views")
sys.exit(1 if fails else 0)
