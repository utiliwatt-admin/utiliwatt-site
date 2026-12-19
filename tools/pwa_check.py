#!/usr/bin/env python3
"""PWA gate: serve the build over http://localhost (a secure context), then ask Chromium itself whether the site is
installable (CDP Page.getInstallabilityErrors + Page.getAppManifest), that the service worker controls the page, that the
install prompt event fires, and that the manifest icons are the reworked W at the right sizes.
Also renders the install icons as launchers show them (circle / squircle / rounded square, plus the iOS tile).

usage: pwa_check.py OUT [SHOTS]"""
import sys, json, pathlib, threading, functools, http.server, socketserver

OUT = pathlib.Path(sys.argv[1]).resolve()
SHOTS = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
PAGES = ["index.html", "cities/" + sorted(p.name for p in (OUT / "cities").glob("*.html"))[0], "privacy-policy.html", "terms.html"]
fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def serve():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(OUT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def static_checks():
    from PIL import Image
    for mf_path, root in ((OUT / "site.webmanifest", ""), (OUT / "assets" / "brand" / "site.webmanifest", "../../")):
        m = json.loads(mf_path.read_text())
        rel = mf_path.relative_to(OUT)
        ok(m["name"] == "UtiliWatt" and m["short_name"] == "UtiliWatt", f"{rel}: brand name")
        ok(m["theme_color"] == "#09283E" and m["background_color"] == "#FFFFFF" and m["display"] == "standalone", f"{rel}: brand colors, standalone")
        ok(m["start_url"] == (root or "./") and m["scope"] == (root or "./") and m["id"] == (root or "./"), f"{rel}: start_url/scope/id point at the site root")
        need = {("192x192", "any"), ("512x512", "any"), ("192x192", "maskable"), ("512x512", "maskable")}
        ok({(i["sizes"], i["purpose"]) for i in m["icons"]} == need, f"{rel}: icons 192/512 any + maskable")
        for i in m["icons"]:
            f = mf_path.parent / i["src"]
            im = Image.open(f)
            w = int(i["sizes"].split("x")[0])
            ok(im.size == (w, w), f"{rel}: {i['src']} is {w}x{w}")
            if i["purpose"] == "maskable":
                rgba = im.convert("RGBA")
                ok(rgba.getextrema()[3][0] == 255, f"{rel}: {i['src']} is opaque")
                # every non-white pixel inside the 80% safe circle
                px, c, r = rgba.load(), (w - 1) / 2, 0.4 * w
                out = sum(1 for y in range(w) for x in range(w) if sum(px[x, y][:3]) < 740 and (x - c) ** 2 + (y - c) ** 2 > r * r)
                ok(out == 0, f"{rel}: {i['src']} mark inside the safe zone ({out} px outside)")
            # the reworked W: same bytes as src/brand
            src = OUT.parent.parent / "src" / "brand" / i["src"]
            ok(f.read_bytes() == src.read_bytes(), f"{rel}: {i['src']} is the reworked W from src/brand")
    sw = (OUT / "sw.js").read_text()
    ok("r.method !== 'GET'" in sw and "u.search" in sw and "(api|fixtures)" in sw, "sw.js: never caches non-GET, query strings, API or fixtures")


def browser_checks(base):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        import tempfile
        # a real (persistent) profile: Chromium never offers install in an off-the-record context
        mk = lambda: pw.chromium.launch_persistent_context(tempfile.mkdtemp(prefix="pwa-"), executable_path="/opt/pw-browsers/chromium",
                                                         args=["--no-sandbox", "--bypass-app-banner-engagement-checks"])
        b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        for p in PAGES:
            ctx = mk()
            pg = ctx.pages[0] if ctx.pages else ctx.new_page()
            pg.add_init_script("window.__bip=0;addEventListener('beforeinstallprompt',function(e){window.__bip++;});")
            pg.goto(base + p, wait_until="load")
            cdp = ctx.new_cdp_session(pg)
            ctrl = False
            if p != "privacy-policy.html" and p != "terms.html":
                pg.wait_for_function("navigator.serviceWorker.controller || false", timeout=8000)
                ctrl = True
            else:
                # support pages carry no page script: install from them works once the worker is known (it is, after any visit);
                # check the manifest and installability only
                pass
            man = cdp.send("Page.getAppManifest")
            ok(not man.get("errors"), f"{p}: manifest parses ({man.get('url', '').replace(base, '/')}) {man.get('errors') or ''}")
            errs = cdp.send("Page.getInstallabilityErrors")["installabilityErrors"]
            if p in ("privacy-policy.html", "terms.html") and errs:
                # first visit without the worker: visit home first in the same context, then retry
                pg.goto(base + "index.html", wait_until="load"); pg.wait_for_function("navigator.serviceWorker.controller || false", timeout=8000)
                pg.goto(base + p, wait_until="load"); cdp = ctx.new_cdp_session(pg)
                errs = cdp.send("Page.getInstallabilityErrors")["installabilityErrors"]
            ok(errs == [], f"{p}: Chromium reports installable {[e['errorId'] for e in errs] if errs else ''}")
            if ctrl:
                scope = pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>r&&r.scope)")
                ok(scope == base, f"{p}: worker scope is the site root ({scope})")
                pg.wait_for_timeout(1500)
                ok(pg.evaluate("window.__bip") >= 1, f"{p}: install prompt event fired")
            ctx.close()
        # offline: a visited page still opens
        ctx = mk(); pg = ctx.pages[0] if ctx.pages else ctx.new_page()
        pg.goto(base + "index.html", wait_until="load"); pg.wait_for_function("navigator.serviceWorker.controller || false", timeout=8000)
        pg.reload(wait_until="load"); pg.wait_for_timeout(500)
        ctx.set_offline(True)
        try:
            pg.reload(wait_until="load"); t = pg.title()
        except Exception as e:
            t = "ERR " + str(e)[:60]
        ok("UtiliWatt" in t, f"offline reload serves the cached home ({t[:50]})")
        keys = pg.evaluate("caches.keys().then(ks=>Promise.all(ks.map(k=>caches.open(k).then(c=>c.keys()).then(rs=>rs.map(r=>r.url)))).then(a=>[].concat(...a)))")
        ok(not [k for k in keys if "?" in k or "/fixtures/" in k or "/api/" in k], f"cache holds no query strings, fixtures or API ({len(keys)} entries)")
        ctx.close()
        if SHOTS: proofs(b)
        b.close()


def proofs(b):
    import base64
    SHOTS.mkdir(parents=True, exist_ok=True)
    d = lambda f: "data:image/png;base64," + base64.b64encode((OUT / f).read_bytes()).decode()
    cell = lambda img, rad, lab, bg: (f'<figure><div style="width:96px;height:96px;border-radius:{rad};overflow:hidden;background:{bg};box-shadow:0 1px 4px rgba(0,0,0,.25)">'
                                      f'<img src="{img}" width="96" height="96" style="display:block"></div><figcaption>{lab}</figcaption></figure>')
    m, a, ap = d("icon-maskable-512.png"), d("icon-512.png"), d("apple-touch-icon.png")
    rows = []
    for wall, ink in (("#e9eef2", "#09283E"), ("#111", "#eee")):
        rows.append(f'<div class="row" style="background:{wall};color:{ink}">' + "".join([
            cell(m, "50%", "Android circle", "#fff"), cell(m, "30%", "Android squircle", "#fff"), cell(m, "18%", "Android rounded", "#fff"),
            cell(ap, "22%", "iPhone home screen", "#fff"), cell(a, "0", "Desktop app (any)", "transparent")]) + "</div>")
    html = ('<html><body style="margin:0;font:13px system-ui"><style>.row{display:flex;gap:28px;padding:24px 28px}figure{margin:0;text-align:center}'
            'figcaption{margin-top:8px}</style>' + "".join(rows) + "</body></html>")
    pg = b.new_page(device_scale_factor=2, viewport={"width": 700, "height": 320})
    pg.set_content(html); pg.wait_for_timeout(200)
    pg.screenshot(path=str(SHOTS / "pwa-install-icons.png"), full_page=True)
    pg.close()


static_checks()
srv = serve()
browser_checks(f"http://127.0.0.1:{srv.server_address[1]}/")
srv.shutdown()
print("PWA", "FAIL %d" % len(fails) if fails else "PASS")
sys.exit(1 if fails else 0)
