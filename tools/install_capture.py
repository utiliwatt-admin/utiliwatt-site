"""Captures with every image actually rendered. usage: install_capture.py OUT SHOTS PREFIX
Lazy images only load near the viewport, so a straight full-page screenshot shows them blank. This tool scrolls
the page like a visitor, waits until every rendered <img> has decoded (complete + naturalWidth > 0), and fails
if any visible image is blank. Then: each Installation tab at 390 / 768 / 1440, and full pages at the same widths."""
import functools, http.server, json, pathlib, sys, threading
from playwright.sync_api import sync_playwright
OUT, SHOTS, PRE = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
SHOTS.mkdir(parents=True, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT)); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/" % srv.server_port
PENDING = """() => [...document.images].filter(i => i.getClientRects().length && i.offsetParent !== null)
  .filter(i => !(i.complete && i.naturalWidth > 0)).map(i => i.currentSrc || i.src)"""


def load_all(pg):
    h = pg.evaluate("document.documentElement.scrollHeight")
    for y in range(0, h + 1, 400):
        pg.evaluate("y => window.scrollTo(0, y)", y); pg.wait_for_timeout(80)
    pg.wait_for_function(PENDING.replace("() =>", "() => (") + ").length === 0", timeout=15000)
    pg.evaluate("Promise.all([...document.images].filter(i => i.offsetParent !== null).map(i => i.decode().catch(() => null)))")
    pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(300)


res, ok = {}, True
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for name, (w, h) in {"phone-390": (390, 844), "tablet-768": (768, 1024), "desktop-1440": (1440, 900)}.items():
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(url, wait_until="networkidle")
        load_all(pg)
        tabs = pg.locator("#installation [role=tab]")
        per = []
        for i in range(tabs.count()):
            t = tabs.nth(i); label = t.inner_text().strip(); key = t.get_attribute("id")[3:]
            t.click(); pg.wait_for_timeout(250)
            pane = pg.locator("#ip-" + key)
            pane.scroll_into_view_if_needed(); pg.wait_for_timeout(150)
            pg.wait_for_function("k => [...document.querySelectorAll('#ip-' + k + ' img')].every(i => i.complete && i.naturalWidth > 0)", arg=key, timeout=10000)
            info = pg.evaluate("""k => { const p = document.getElementById('ip-' + k); const im = p.querySelector('img'); const sv = p.querySelector('svg.plan');
              return {visible: !p.hidden, img: im ? {src: (im.currentSrc || im.src).split('/').pop(), natural: [im.naturalWidth, im.naturalHeight],
                      shown: [Math.round(im.getBoundingClientRect().width), Math.round(im.getBoundingClientRect().height)]} : null,
                      plan_svg: !!sv}; }""", key)
            good = info["visible"] and ((info["img"] and info["img"]["natural"][0] > 0 and info["img"]["shown"][0] > 0) or info["plan_svg"])
            ok &= bool(good)
            f = "%s-%s-installation-%s.png" % (PRE, name, key)
            pg.locator("#installation").screenshot(path=str(SHOTS / f))
            per.append({"tab": label, **info, "rendered": bool(good), "capture": f})
        tabs.nth(0).click(); pg.wait_for_timeout(200)
        load_all(pg)
        blank = pg.evaluate(PENDING)
        ok &= not blank
        pg.screenshot(path=str(SHOTS / ("%s-%s-full.png" % (PRE, name))), full_page=True)
        pg.screenshot(path=str(SHOTS / ("%s-%s-first-screen.png" % (PRE, name))))
        res[name] = {"installation_tabs": per, "blank_images_in_full_capture": blank}
        pg.close()
    b.close()
srv.shutdown()
(SHOTS / ("%s-install-capture.json" % PRE)).write_text(json.dumps(res, indent=1))
for k, v in res.items():
    for t in v["installation_tabs"]:
        print(k, t["tab"], "image" if t["img"] else "plan", (t["img"] or {}).get("src", ""), (t["img"] or {}).get("natural", ""), "RENDERED" if t["rendered"] else "BLANK")
    print(k, "blank images in full-page capture:", v["blank_images_in_full_capture"])
print("INSTALL CAPTURE", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
