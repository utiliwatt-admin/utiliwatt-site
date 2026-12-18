"""Walks the incentive form through every step at several widths and captures the form area,
plus a spacing measurement of the form card against its column (dead space left/right/top).
Usage: python3 tools/wizard_shots.py OUT SHOTS"""
import http.server, threading, functools, sys, pathlib, json
from playwright.sync_api import sync_playwright

OUT, SHOTS = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); SHOTS.mkdir(parents=True, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/index.html" % srv.server_address[1]
WIDTHS = [(360, 800), (390, 844), (768, 1024), (1024, 768), (1440, 900)]
MEASURE = """() => {
  const card = document.querySelector('.hero-card, #check'); const r = card.getBoundingClientRect();
  const kids = [...card.querySelectorAll('#wz-body > *, .wz-nav, .wz-top')].filter(e => e.offsetParent && e.getBoundingClientRect().width > 0);
  let l = 1e9, rr = -1e9; kids.forEach(k => { const b = k.getBoundingClientRect(); l = Math.min(l, b.left); rr = Math.max(rr, b.right); });
  return {card_l: Math.round(r.left), card_r: Math.round(innerWidth - r.right), card_w: Math.round(r.width), vw: innerWidth,
          in_l: Math.round(l - r.left), in_r: Math.round(r.right - rr)};
}"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for w, h in WIDTHS:
        ctx = b.new_context(viewport={"width": w, "height": h})
        pg = ctx.new_page(); pg.goto(URL); pg.wait_for_load_state("networkidle")
        pg.add_style_tag(content=".ribbon{display:none!important}")
        def shot(name):
            el = pg.locator("#check")
            el.scroll_into_view_if_needed(); pg.wait_for_timeout(150)
            pg.screenshot(path=str(SHOTS / ("wz-%d-%s.png" % (w, name))))
            res.setdefault(w, {})[name] = pg.evaluate(MEASURE)
        shot("1-address")
        pg.click("#addr"); pg.keyboard.type("fixture lane", delay=20); pg.wait_for_selector("#sug li[role=option]:not([aria-disabled])")
        pg.keyboard.press("ArrowDown"); pg.keyboard.press("Enter"); pg.click(".cta-main"); pg.wait_for_selector("#go2")
        shot("1b-result")
        pg.click("#go2"); pg.wait_for_timeout(200); pg.click("#wz-body .tg[data-load=refrigerator]"); shot("2-loads")
        pg.click("[data-act=next]"); pg.wait_for_timeout(200)
        pg.check("input[value=single_family]"); pg.check("input[value='1_day']"); shot("3-home")
        pg.click("[data-act=next]"); pg.wait_for_timeout(200)
        pg.check("input[name=sol][value=existing]"); pg.check("input[name=inv][value=enphase]"); shot("4-solar")
        pg.click("[data-act=next]"); pg.wait_for_selector("dl.res"); shot("5-options")
        pg.click("[data-act=next]"); pg.wait_for_selector("#fn"); shot("6-contact")
        pg.fill("#fn", "Test"); pg.fill("#ph", "7815550100"); pg.check("#auth")
        pg.click("[data-act=next]"); pg.wait_for_selector(".receipt"); shot("7-receipt")
        ctx.close()
    b.close()
json.dump(res, open(SHOTS / "wizard-spacing.json", "w"), indent=1)
for w, d in res.items():
    print(w, {k: (v["card_l"], v["card_r"], v["in_l"], v["in_r"], v["card_w"]) for k, v in d.items()})
srv.shutdown()
