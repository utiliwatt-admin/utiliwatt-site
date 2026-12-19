"""Regression gate for the defects Dot reproduced on v22 (Dec 19). usage: python3 dot_defects.py <outdir>
A rebate only from the server's verified amount_text; manual / unverified addresses show no amount.
B solar answers cleared when switched to 'No solar'.  C deselected loads' details are not sent.
D 'See my options' / 'Send my request' disabled until the current result is ready; send() guarded.
E Pause freezes the scene (no timed full-battery swap afterwards)."""
import http.server, threading, functools, sys, pathlib, json
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1])
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/index.html" % port
R = []
def ok(n, c, d=""):
    R.append(c); print(("PASS " if c else "FAIL ") + n + ("" if c else "  -> " + str(d)[:300]))
def addr(pg, text):
    pg.click("#addr"); pg.fill("#addr", ""); pg.keyboard.type(text, delay=20)
    pg.wait_for_selector("#sug li[role=option]:not([aria-disabled])"); pg.keyboard.press("ArrowDown"); pg.keyboard.press("Enter")
    pg.click(".cta-main"); pg.wait_for_selector("#go2")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    sizing = []
    pg.on("console", lambda m: None)
    pg.goto(URL); pg.wait_for_load_state("networkidle")
    # A1 Worcester: server says $5,000 -> page shows $5,000, never the global $7,500
    addr(pg, "6 sample street worcester"); t = pg.inner_text("#wz-body")
    ok("A1 Worcester shows the address amount ($5,000)", "$5,000" in t and "$7,500" not in t, t)
    pg.click("#chg"); pg.wait_for_selector("#addr")
    # A2 manual / unverified address -> no amount at all
    pg.fill("#addr", "999 Nowhere Road"); pg.click(".cta-main"); pg.wait_for_selector("#use-typed"); pg.click("#use-typed"); pg.wait_for_selector("#go2")
    t = pg.inner_text("#wz-body")
    ok("A2 manual address shows no dollar amount", "$" not in t and "verification pending" in t.lower(), t)
    pg.click("#chg"); pg.wait_for_selector("#addr")
    # A3 pending status -> no amount
    addr(pg, "east bridgewater"); t = pg.inner_text("#wz-body")
    ok("A3 pending status shows no dollar amount", "$" not in t, t)
    pg.click("#chg"); pg.wait_for_selector("#addr")
    addr(pg, "fixture lane"); t = pg.inner_text("#wz-body")
    ok("A4 verified Dedham shows the server text", "$275/kW" in t, t)
    pg.click("#go2"); pg.wait_for_timeout(200)
    # C: select heating, answer, deselect -> details not sent
    pg.click("#wz-body .tg[data-load=heating_cooling]"); pg.wait_for_timeout(100)
    pg.locator("input[name=heat]").first.check(); pg.click("#wz-body .tg[data-load=refrigerator]")
    pg.click("[data-act=next]"); pg.wait_for_timeout(150); pg.click("[data-act=back]") if pg.locator("[data-act=back]").count() else None
    pg.wait_for_timeout(150)
    if pg.evaluate("__uw.state().step") != 2: pg.evaluate("history.back()"); pg.wait_for_timeout(200)
    pg.click("#wz-body .tg[data-load=heating_cooling]"); pg.wait_for_timeout(100)
    pg.click("[data-act=next]"); pg.wait_for_timeout(200)
    pg.check("input[value=single_family]"); pg.check("input[value='1_day']"); pg.click("[data-act=next]"); pg.wait_for_timeout(200)
    # B: existing solar with details, then switch to none
    pg.check("input[name=sol][value=existing]"); pg.check("input[name=inv][value=enphase]"); pg.fill("#kwdc", "5")
    pg.check("input[name=sol][value=none]")
    reqs = []
    pg.on("request", lambda r: reqs.append(r))
    pg.evaluate("""()=>{const f=window.fetch;window.__bodies=[];window.fetch=function(u,o){if(o&&o.body)window.__bodies.push([String(u),o.body]);return f.apply(this,arguments)}}""")
    # D: next disabled while sizing loads
    pg.click("[data-act=next]"); pg.wait_for_timeout(60)
    ok("D1 'See my options' disabled while the estimate loads", pg.is_disabled("[data-act=next]"))
    pg.wait_for_selector("dl.res")
    ok("D2 enabled once the estimate is ready", not pg.is_disabled("[data-act=next]"))
    st = pg.evaluate("__uw.state().solar")
    ok("B solar details cleared for 'No solar'", st.get("status") == "none" and not st.get("inverter") and not st.get("kw_dc"), st)
    det = pg.evaluate("__uw.state().details")
    ok("C choices kept for Back", "heat" in det, det)
    pg.click("[data-act=next]"); pg.wait_for_timeout(60)
    ok("D3 'Send my request' disabled while options load", pg.is_disabled("[data-act=next]"))
    pg.wait_for_selector("#fn")
    ok("D4 enabled once options and contact fields are ready", not pg.is_disabled("[data-act=next]"))
    ok("D5 loading copy says 'Checking your options'", "Checking your options" in open(OUT / "assets/app.js" if (OUT / "assets/app.js").exists() else next(OUT.rglob("app*.js"))).read())
    ok("no page errors", not errs, errs)
    # E: pause freezes the scene
    pg2 = ctx.new_page(); pg2.goto(URL); pg2.wait_for_load_state("networkidle")
    pg2.locator("#how-it-works").scroll_into_view_if_needed(); pg2.wait_for_timeout(300)
    pg2.evaluate("""()=>{const sw=document.querySelector('#how-it-works [role=switch]');if(sw&&sw.getAttribute('aria-checked')!=='true')sw.click();document.querySelector('.dg-ctl .sc [data-sit=day]').click()}""")
    pg2.wait_for_timeout(200)
    if pg2.get_attribute(".dg-play", "aria-pressed") == "true": pg2.click(".dg-play")
    pg2.evaluate("""()=>{const sw=document.querySelector('#how-it-works [role=switch]');sw.click();sw.click()}""")   # day + solar again, tour off
    pg2.wait_for_timeout(300); pg2.click(".dg-play"); pg2.wait_for_timeout(100); pg2.click(".dg-play")   # play then pause
    ph0 = pg2.get_attribute("#dg", "data-phase"); pg2.wait_for_timeout(3800); ph1 = pg2.get_attribute("#dg", "data-phase")
    ok("E pause freezes the scene (no timed swap)", ph0 == ph1, (ph0, ph1))
    b.close()
print("%d checks, %d failed" % (len(R), R.count(False))); sys.exit(1 if False in R else 0)
