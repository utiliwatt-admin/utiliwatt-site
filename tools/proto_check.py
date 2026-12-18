"""Measure the staging prototype: heights (screens, not rounded down) at the three phone sizes, first-screen CTA
position, forms per document, console errors, overflow; screenshots. usage: python3 proto_check.py <outdir> <shotdir>"""
import http.server, threading, functools, sys, json, math, pathlib
from playwright.sync_api import sync_playwright

OUT, SHOTS = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SHOTS.mkdir(parents=True, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/index.html" % port
SIZES = [(390, 844), (360, 800), (412, 915)]
res = {"phones": {}, "widths": {}}


def settle(pg):
    pg.wait_for_load_state("networkidle")
    pg.evaluate("document.fonts && document.fonts.ready")
    h = pg.evaluate("document.documentElement.scrollHeight")
    y = 0
    while y < h:
        pg.evaluate("window.scrollTo(0,%d)" % y); pg.wait_for_timeout(60); y += 600
        h = pg.evaluate("document.documentElement.scrollHeight")
    pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(300)
    pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(150)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for w, h in SIZES:
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if w == 390 else 1)
        pg = ctx.new_page(); errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); settle(pg)
        sh = pg.evaluate("document.documentElement.scrollHeight")
        cta = pg.evaluate("(()=>{const r=document.querySelector('.cta-main').getBoundingClientRect();return [r.top,r.bottom]})()")
        bb = pg.evaluate("(()=>{const r=document.querySelector('.bbar').getBoundingClientRect();return r.top})()")
        info = pg.evaluate("""(()=>({forms:document.forms.length, addr:document.querySelectorAll('input[name=address]').length,
          overflow:document.documentElement.scrollWidth>innerWidth, h2:[...document.querySelectorAll('main h2, .close h2')].map(x=>x.textContent.trim()),
          blocks:[...document.querySelectorAll('main > section, .close')].map(s=>[s.id||s.className, Math.round(s.getBoundingClientRect().height)])}))()""")
        res["phones"]["%dx%d" % (w, h)] = {"px": sh, "screens": round(sh / h, 2), "screens_ceil": math.ceil(sh / h), "cta_top": cta[0], "cta_bottom": cta[1],
                                           "bbar_top": bb, "cta_in_first_screen": cta[1] <= bb, "errors": errs, **info}
        if w == 390:
            pg.screenshot(path=str(SHOTS / "proto-390-first.png"))
            pg.screenshot(path=str(SHOTS / "proto-390-full.png"), full_page=True)
        ctx.close()
    for w in (320, 430, 768, 1024, 1280, 1440, 1920):
        ctx = b.new_context(viewport={"width": w, "height": 900}); pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL); settle(pg)
        res["widths"][w] = {"overflow": pg.evaluate("document.documentElement.scrollWidth>innerWidth"), "px": pg.evaluate("document.documentElement.scrollHeight"), "errors": errs}
        if w in (1440, 768):
            pg.screenshot(path=str(SHOTS / ("proto-%d-first.png" % w)))
        if w == 1440:
            pg.screenshot(path=str(SHOTS / "proto-1440-full.png"), full_page=True)
        ctx.close()
    b.close()
print(json.dumps(res, indent=1))
(SHOTS / "proto-measure.json").write_text(json.dumps(res, indent=1))
