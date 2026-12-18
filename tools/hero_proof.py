"""Proof that the hero serves Dot's exact masters: currentSrc per viewport, SHA-256 of the bytes the browser received,
and first-screen + full-page captures at phone 390, tablet 768, desktop 1440. Usage: hero_proof.py OUT SHOTS"""
import hashlib, http.server, json, pathlib, sys, threading, functools
from playwright.sync_api import sync_playwright
OUT, SHOTS = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); SHOTS.mkdir(parents=True, exist_ok=True)
master = json.loads((OUT / "assets/img/hero-proof.json").read_text())
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/" % srv.server_port
VPS = {"phone-390": (390, 844), "tablet-768": (768, 1024), "desktop-1440": (1440, 900)}
res, ok = {}, True
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for name, (w, h) in VPS.items():
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        got = {}
        pg.on("response", lambda r: got.__setitem__(r.url.rsplit("/", 1)[-1], hashlib.sha256(r.body()).hexdigest()) if "hero-night-comfort" in r.url else None)
        pg.goto(url, wait_until="networkidle")
        src = pg.evaluate("document.querySelector('.hero-img img').currentSrc").rsplit("/", 1)[-1]
        match = got.get(src) == master.get(src)
        ok &= match
        res[name] = {"viewport": [w, h], "currentSrc": src, "served_sha256": got.get(src), "dot_master_sha256": master.get(src), "identical": match}
        pg.screenshot(path=str(SHOTS / ("v2-cp2-%s-first-screen.png" % name)))
        pg.screenshot(path=str(SHOTS / ("v2-cp2-%s-full.png" % name)), full_page=True)
        pg.close()
    b.close()
(SHOTS / "hero-proof-browser.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1)); print("HERO PROOF", "PASS" if ok else "FAIL")
srv.shutdown()
