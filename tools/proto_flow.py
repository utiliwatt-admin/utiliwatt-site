"""Functional browser test of the staging prototype (synthetic fixtures). usage: python3 proto_flow.py <outdir> <shotdir>
Prints PASS/FAIL per check and exits 1 on any failure."""
import http.server, threading, functools, sys, pathlib, json
from playwright.sync_api import sync_playwright

OUT, SHOTS = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); SHOTS.mkdir(parents=True, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/index.html" % port
R = []
def ok(name, cond, detail=""):
    R.append((name, bool(cond), detail)); print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  -> " + str(detail)))

def box(pg, sel):
    return pg.evaluate("(s)=>{const r=document.querySelector(s).getBoundingClientRect();return {t:r.top,b:r.bottom,l:r.left,r:r.right}}", sel)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, geolocation={"latitude": 42.25, "longitude": -71.17}, permissions=["geolocation"])
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    leads = []
    pg.on("request", lambda r: None)
    pg.goto(URL); pg.wait_for_load_state("networkidle")

    # block 02 before address -> carried into step 2
    pg.click("#protect .tg[data-load=refrigerator]"); pg.click("#protect .tg[data-load=medical]")
    ok("block02 toggle pressed state", pg.get_attribute("#protect .tg[data-load=refrigerator]", "aria-pressed") == "true")
    ok("block02 count announces names", "Refrigerator" in pg.inner_text("#protect .tg-count"))

    # step 1 autocomplete in flow, never covering actions
    pg.click("#addr"); pg.keyboard.type("fixture lane", delay=30); pg.wait_for_selector("#sug li[role=option]:not([aria-disabled])")
    s, g = box(pg, "#sug"), box(pg, "#geo")
    ok("suggestions never cover Use my location", s["b"] <= g["t"], (s, g))
    pg.screenshot(path=str(SHOTS / "flow-390-suggest.png"))
    pg.keyboard.press("ArrowDown"); pg.keyboard.press("Enter")
    ok("list closes after selection", pg.is_hidden("#sug"))
    ok("address filled", "Dedham" in pg.input_value("#addr"), pg.input_value("#addr"))
    pg.click(".cta-main"); pg.wait_for_selector("#go2")
    ok("incentive result shown", "ConnectedSolutions" in pg.inner_text("#wz-body"), pg.inner_text("#wz-body")[:200])
    ok("synthetic label on result", "SYNTHETIC" in pg.inner_text("#wz-body"))
    pg.screenshot(path=str(SHOTS / "flow-390-step1-result.png"))
    pg.click("#go2"); pg.wait_for_timeout(200)
    ok("step 2 reached", pg.evaluate("__uw.state().step") == 2)
    ok("step 2 reuses block-02 choices", pg.get_attribute("#wz-body .tg[data-load=refrigerator]", "aria-pressed") == "true")
    ok("medical note shown", "independent emergency plan" in pg.inner_text("#wz-body"))
    pg.click("#wz-body .tg[data-load=heating_cooling]")
    ok("toggle in wizard syncs block 02", pg.get_attribute("#protect .tg[data-load=heating_cooling]", "aria-pressed") == "true")
    ok("heating follow-up appears", "What heats your home" in pg.inner_text("#wz-body"))

    # hash navigation + Back/Forward keep the step
    pg.click(".hero-meta a", modifiers=[]) if False else None
    pg.evaluate("location.hash='#faq'"); pg.wait_for_timeout(200)
    pg.go_back(); pg.wait_for_timeout(300)
    ok("hash change + Back keeps step 2", pg.evaluate("__uw.state().step") == 2, pg.evaluate("__uw.state().step"))
    pg.click(".bb-main"); pg.wait_for_timeout(500)
    ok("bottom-bar CTA returns to current step (no reset)", pg.evaluate("__uw.state().step") == 2 and pg.is_visible("#wz-body .tg"))
    pg.reload(); pg.wait_for_load_state("networkidle")
    ok("reload keeps step and loads", pg.evaluate("__uw.state().step") == 2 and pg.get_attribute("#wz-body .tg[data-load=medical]", "aria-pressed") == "true")
    ok("no contact data in sessionStorage", "first_name" not in pg.evaluate("JSON.stringify(sessionStorage)"))

    pg.click("[data-act=next]"); pg.wait_for_timeout(200)
    ok("step 3 reached", pg.evaluate("__uw.state().step") == 3)
    ok("no duplicate heating question in step 3", "Heating" not in [x.strip() for x in pg.locator("#wz-body legend").all_inner_texts()])
    pg.check("input[value=single_family]"); pg.check("input[value='1_day']")
    pg.click("[data-act=next]"); pg.wait_for_timeout(200)
    pg.click("[data-act=next]"); pg.wait_for_timeout(200)
    ok("step 4 requires a solar answer", pg.evaluate("__uw.state().step") == 4 and "solar" in pg.inner_text("#wz-status").lower())
    pg.check("input[name=sol][value=existing]"); pg.check("input[name=inv][value=enphase]")
    pg.click("[data-act=next]"); pg.wait_for_selector("dl.res")
    t = pg.inner_text("#wz-body")
    ok("step 5 shows numeric kW / kWh / runtime from API", "kW" in t and "kWh" in t and "hours" in t, t[:300])
    ok("step 5 shows solar scenario separately", "With your solar" in t)
    pg.screenshot(path=str(SHOTS / "flow-390-step5.png"))
    pg.click("[data-act=next]"); pg.wait_for_selector("#fn")
    ok("step 6 three configurations", pg.locator("#wz-body .cfgs li").count() == 3)
    ok("automated consent unchecked by default", not pg.is_checked("#auto"))
    pg.click("[data-act=next]"); pg.wait_for_timeout(200)
    ok("validation names missing fields", "first name" in pg.inner_text("#wz-status"), pg.inner_text("#wz-status"))
    pg.fill("#fn", "Test"); pg.fill("#ph", "7815550100"); pg.check("#auth")
    pg.evaluate("sessionStorage.setItem('uw-fx','lead-fail')")
    pg.click("[data-act=next]"); pg.wait_for_selector("#retry-send")
    ok("failure shows Retry/Call/Text/Email", all(x in pg.inner_text("#send-err") for x in ("Retry", "Call", "Text", "Email")))
    ok("input preserved after failure", pg.input_value("#fn") == "Test")
    ok("no receipt on failure", pg.evaluate("!!__uw.state().receipt") is False)
    pg.screenshot(path=str(SHOTS / "flow-390-send-fail.png"))
    pg.evaluate("sessionStorage.removeItem('uw-fx')")
    pg.click("#retry-send"); pg.wait_for_selector(".receipt")
    ok("receipt only after acceptance", "Request received" in pg.inner_text("#wz-body") and pg.evaluate("__uw.state().receipt.id").startswith("L-FX-"))
    ok("synthetic receipt labeled", "no real request was sent" in pg.inner_text("#wz-body"))
    ok("contact not stored after send", "7815550100" not in pg.evaluate("JSON.stringify(sessionStorage)"))
    pg.screenshot(path=str(SHOTS / "flow-390-receipt.png"))

    # start over is confirmed
    pg.click(".receipt [data-restart]"); ok("start over asks to confirm", pg.is_visible("#dlg-restart"))
    pg.click("[data-dlg=no]"); ok("cancel keeps receipt", pg.evaluate("!!__uw.state().receipt"))
    pg.click(".receipt [data-restart]"); pg.evaluate("document.activeElement.blur()"); pg.keyboard.press("Escape")
    ok("dialog closes on Escape after focus left it", pg.is_hidden("#dlg-restart") and pg.evaluate("!!__uw.state().receipt"))
    pg.click(".receipt [data-restart]"); pg.mouse.click(5, 5)
    ok("dialog closes on backdrop tap", pg.is_hidden("#dlg-restart") and pg.evaluate("!!__uw.state().receipt"))
    pg.click(".receipt [data-restart]"); pg.click("[data-dlg=yes]"); pg.wait_for_timeout(200)
    ok("confirmed start over resets", pg.evaluate("__uw.state().step") == 1 and pg.evaluate("__uw.state().loads.length") == 0 and pg.is_visible("#addr"))

    # GPS success
    pg.click("#geo"); pg.wait_for_selector("#geo-msg[data-tone=ok]", timeout=8000)
    ok("GPS success announced with address", "Found" in pg.inner_text("#geo-msg"))
    pg.screenshot(path=str(SHOTS / "flow-390-gps-ok.png"))
    ctx.close()

    # GPS denied
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    pg = ctx.new_page(); pg.goto(URL); pg.wait_for_load_state("networkidle")
    pg.evaluate("""navigator.geolocation.getCurrentPosition=(s,e)=>setTimeout(()=>e({code:1}),100)""")
    pg.click("#geo"); pg.wait_for_selector("#geo-msg[data-tone=warn]", timeout=8000)
    ok("GPS denied announced", "turned off" in pg.inner_text("#geo-msg"))
    ok("geo message is a live region", pg.get_attribute("#geo-msg", "aria-live") == "polite")

    # seasons (America/New_York) incl. boundaries and year rollover
    cases = {"2026-12-01T05:30:00Z": "winter", "2026-12-01T04:30:00Z": "fall", "2027-01-01T04:59:00Z": "winter", "2027-03-01T05:00:00Z": "spring",
             "2027-06-01T04:00:00Z": "summer", "2027-09-01T04:00:00Z": "fall", "2027-08-31T23:00:00Z": "summer"}
    got = {k: pg.evaluate("(d)=>__uwSeason(new Date(d))", k) for k in cases}
    ok("season boundaries in America/New_York", got == cases, got)
    cur = pg.evaluate("__uwSeason(new Date())")
    ok("current season card marked", pg.evaluate("[...document.querySelectorAll('.sea-c.now')].map(c=>c.dataset.sea)") == [cur], cur)
    ok("no season photos served", pg.evaluate("document.querySelectorAll('.sea-img, img[src*=section-]').length") == 0)
    # owner, Dec 18: no side-scrolling; phone/tablet use vertical patterns
    ok("no horizontally scrollable element on phone", pg.evaluate("""[...document.querySelectorAll('body *')].filter(e => { const o = getComputedStyle(e).overflowX;
        return (o === 'auto' || o === 'scroll') && e.scrollWidth > e.clientWidth + 1; }).length""") == 0)
    ok("seasons: tabs on phone, current season selected, one card shown",
       pg.get_attribute("#st-" + cur, "aria-selected") == "true" and pg.locator(".sea-c:visible").count() == 1 and pg.is_visible("#sea-" + cur))
    other = [k for k in ("winter", "spring", "summer", "fall") if k != cur][0]
    pg.click("#st-" + other); ok("season tab switches the card", pg.is_visible("#sea-" + other) and pg.is_hidden("#sea-" + cur))
    pg.focus("#st-" + other); pg.keyboard.press("End"); ok("season tabs: End key selects the last tab", pg.get_attribute("#st-fall", "aria-selected") == "true")
    pg.click("#st-" + cur)
    pg.click("#br-1 .br-h h3"); ok("brand row: tapping the row expands it", pg.is_visible("#brm-1") and pg.get_attribute("#br-1 .br-x", "aria-expanded") == "true")
    pg.click("#br-1 .br-h h3"); ok("brand row: tapping again collapses it", pg.is_hidden("#brm-1"))
    ok("brand rows show type and stored energy collapsed", all(pg.is_visible("#br-%d .tag" % i) and pg.is_visible("#br-%d .br-k > div:nth-child(2)" % i) for i in range(5)))

    # diagram: four states, utility isolated in outage, no export
    pg.click("[data-dg=grid][data-v=off]"); pg.click("[data-dg=solar][data-v=on]"); pg.wait_for_timeout(400)
    ok("outage+solar caption", "Nothing is sent to the grid" in pg.inner_text("#dg-cap"))
    vis = lambda sel: pg.evaluate("[...document.querySelectorAll('#dg %s')].some(e => getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0)" % sel)
    ok("utility isolated shown in outage (Dot C_02)", vis(".isolated") and not vis(".connected"))
    ok("no mains route in outage", not vis(".mains"))
    ok("diagram desc follows state", "Nothing is sent to the grid" in pg.evaluate("document.querySelector('#dg desc').textContent"))
    for g, s_ in (("on", "off"), ("on", "on"), ("off", "off")):
        pg.click("[data-dg=grid][data-v=%s]" % g); pg.click("[data-dg=solar][data-v=%s]" % s_); pg.wait_for_timeout(150)
        ok("diagram state %s|%s" % (g, s_), pg.evaluate("[document.querySelector('#dg').dataset.grid, document.querySelector('#dg').dataset.solar]") == [g, s_])

    # equipment compare max 3
    ok("five brand cards in order", pg.locator(".br h3").all_inner_texts() == ["FranklinWH", "Enphase", "EG4", "Sol-Ark", "Tesla"])
    ok("no click-out in systems", pg.locator("#systems a[href^=http]").count() == 0)
    ok("models hidden until expanded", pg.is_hidden("#brm-2"))
    pg.click("#br-2 .br-x"); ok("EG4 expands in place", pg.is_visible("#brm-2") and pg.get_attribute("#br-2 .br-x", "aria-expanded") == "true")
    boxes = pg.locator("#brm-2 [data-cmp]")
    for i in range(3): boxes.nth(i).check()
    pg.click("#br-0 .br-x"); ok("4th compare disabled at three", pg.is_disabled("#brm-0 [data-cmp]"))
    ok("comparison shows three", pg.locator("#cmpt .r").first.locator("span").count() == 3)
    pg.click("#br-2 .br-x"); ok("EG4 collapses", pg.is_hidden("#brm-2"))
    # faq + more
    pg.click("#qb-0"); ok("faq expands with aria-expanded", pg.get_attribute("#qb-0", "aria-expanded") == "true" and pg.is_visible("#qa-0"))
    ok("faq shows six first", pg.locator(".qa:visible").count() == 6)
    pg.click(".qa-more"); ok("faq reveals the rest", pg.locator(".qa:visible").count() == len(pg.locator(".qa").all()))
    ok("cities in random order with all 15", pg.locator("#city-list .chip").count() == 15)
    dp = ctx.new_page(); dp.set_viewport_size({"width": 1440, "height": 900}); dp.goto(URL); dp.wait_for_load_state("networkidle")
    ok("desktop: all four seasons, no tab row", dp.evaluate("[...document.querySelectorAll('.sea-c')].filter(e => getComputedStyle(e).display !== 'none').length") == 4 and dp.is_hidden(".sea-t"))
    ok("desktop: five brand cards in one row", len(set(dp.evaluate("[...document.querySelectorAll('.br')].map(e => Math.round(e.getBoundingClientRect().y))"))) == 1)
    dp.close()
    ok("contact card: one phone number, one e-mail, QR, vCard link", pg.evaluate("document.body.innerText.split('(781) 375-1507').length - 1") == 1
       and pg.evaluate("document.body.innerText.split('info@utiliwatt.com').length - 1") == 1 and pg.locator("#contact svg.qr").count() == 1
       and pg.get_attribute(".vc-add", "href") == "assets/utiliwatt.vcf")
    vcf = pg.evaluate("fetch('assets/utiliwatt.vcf').then(r => r.text())")
    ok("vCard download matches the QR payload", vcf == json.load(open(OUT.parent.parent / "src/vendor/contact-qr.json"))["payload"])
    pg.click(".more"); ok("more commitments revealed", pg.locator("#cm-more li").count() == 5 and pg.is_visible("#cm-more"))
    # menu + Escape restores focus
    pg.click("#menu-b"); pg.keyboard.press("Escape")
    ok("menu Escape restores focus", pg.evaluate("document.activeElement.id") == "menu-b")
    # exactly ONE animated energy graphic (owner rule): scroll the whole page so every lazy animation can start, then count
    pg.evaluate("window.scrollTo(0, 0)")
    for y in range(0, pg.evaluate("document.body.scrollHeight"), 600):
        pg.evaluate("y => window.scrollTo(0, y)", y); pg.wait_for_timeout(60)
    an = pg.evaluate("""() => { const hosts = new Set(document.getAnimations().filter(a => a instanceof CSSAnimation).map(a => {
        const t = a.effect && a.effect.target; const g = t && t.closest && t.closest('svg, [class]'); const s = t && t.closest && t.closest('svg#dg');
        return s ? 'svg#dg' : (t ? (t.className && t.className.baseVal !== undefined ? t.className.baseVal : t.className) || t.tagName : 'none'); }));
        return {graphics: document.querySelectorAll('svg#dg').length, hosts: [...hosts]}; }""")
    ok("exactly one animated energy graphic", an["graphics"] == 1 and an["hosts"] in (["svg#dg"], []), an)
    ok("no runtime errors", not errs, errs)
    ctx.close(); b.close()

fails = [r for r in R if not r[1]]
print("\n%d checks, %d failed" % (len(R), len(fails)))
(SHOTS / "flow-results.json").write_text(json.dumps(R, indent=1))
sys.exit(1 if fails else 0)
