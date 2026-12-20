import re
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
    # WS-A Dec 19: "Use my location" moved above the field (label row); the test is now "no overlap", in either position
    ok("suggestions never cover Use my location", s["b"] <= g["t"] or g["b"] <= s["t"], (s, g))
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
    ok("medical note shown at selection, same text in page and planner (Dot S02)", "cannot replace life-safety support" in pg.inner_text("#wz-body") and pg.is_visible("#protect .pr-med"))
    pg.click("#wz-body .tg[data-load=heating_cooling]")
    ok("toggle in wizard syncs block 02", pg.get_attribute("#protect .tg[data-load=heating_cooling]", "aria-pressed") == "true")
    ok("heating follow-up appears", "What heats your home" in pg.inner_text("#wz-body"))

    # hash navigation + Back/Forward keep the step
    pg.click(".hero-meta a", modifiers=[]) if False else None
    pg.evaluate("location.hash='#faq'"); pg.wait_for_timeout(200)
    pg.go_back(); pg.wait_for_timeout(300)
    ok("hash change + Back keeps step 2", pg.evaluate("__uw.state().step") == 2, pg.evaluate("__uw.state().step"))
    pg.eval_on_selector(".bb-main", "e => e.click()"); pg.wait_for_timeout(500)   # Dec 19: the bar steps aside while the form is on screen; the tap still has to work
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
    ok("no stale sending notice after the receipt", pg.inner_text("#wz-status").strip() == "")
    ok("page never wider than the screen", pg.evaluate("document.documentElement.scrollWidth") == pg.evaluate("innerWidth"))
    ok("contact not stored after send", "7815550100" not in pg.evaluate("JSON.stringify(sessionStorage)"))
    ok("success window opens after send", pg.is_visible("#done.in") and "Request received" in pg.inner_text("#done"))
    ok("success window holds focus", pg.evaluate("document.getElementById('done').contains(document.activeElement)"))
    pg.click("#done .dn-a [data-dn-x]"); pg.wait_for_timeout(400)
    ok("Done closes the window and unlocks scroll", pg.is_hidden("#done") and not pg.evaluate("document.documentElement.classList.contains('dn-open')"))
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
    ok("current season marked and shown in the one frame", pg.evaluate("[...document.querySelectorAll('.sea-p.now')].map(c=>c.dataset.sea)") == [cur]
       and pg.evaluate("[...document.querySelectorAll('.sea-p.on')].map(c=>c.dataset.sea)") == [cur] and pg.get_attribute("#st-" + cur, "aria-selected") == "true", cur)
    # V2.1 seasons: one frame, four tabs, crossfade on user change, no height shift
    h0 = pg.evaluate("document.getElementById('seasons').offsetHeight"); hs = []
    for k in ("winter", "spring", "summer", "fall"):
        pg.click("#st-" + k); pg.wait_for_timeout(260); hs.append(pg.evaluate("document.getElementById('seasons').offsetHeight"))
        ok("season tab %s shows only its panel" % k, pg.evaluate("[...document.querySelectorAll('.sea-p')].filter(p => getComputedStyle(p).visibility === 'visible').map(p => p.dataset.sea)") == [k])
    ok("season frame keeps one height", set(hs) == {h0}, (h0, hs))
    ok("season crossfade 150-220 ms", 150 <= pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.sea-p')).transitionDuration) * 1000") <= 220)
    pg.click("#st-" + cur)
    ok("no season photos served", pg.evaluate("document.querySelectorAll('.sea-img, img[src*=section-]').length") == 0)
    # owner, Dec 18 11:37: phone/tablet carousels; edges dissolve where more cards wait; user-controlled only
    rails = pg.evaluate("""[...document.querySelectorAll('.rail')].filter(r => !r.closest('[hidden]')).map(r => ({id: r.id, sc: r.scrollWidth > r.clientWidth, mask: getComputedStyle(r).maskImage || getComputedStyle(r).webkitMaskImage}))""")
    ok("phone (cp9, no stacking): brands, installation, process, commitments, programs and cities are carousels; seasons stay one tabbed frame",
       {r["id"] for r in rails if r["sc"]} >= {"rail-brands", "rail-install", "rail-steps", "rail-programs"}
       and pg.locator("#rail-seasons").count() == 0, rails)
    ok("process: six stage cards side by side on phone", len(set(pg.evaluate("[...document.querySelectorAll('.steps > li')].map(e => Math.round(e.getBoundingClientRect().y))"))) == 1
       and pg.locator(".steps > li").count() == 6)
    ok("every multi-card carousel has the dissolving edge mask", all("gradient" in (r["mask"] or "") for r in rails if r["id"] != "rail-brands"), rails)
    # owner, Dec 18: phone battery cards are one per screen at the ideal width, with navigation, opening and closing cleanly
    bw = pg.evaluate("""(() => { const r = document.getElementById('rail-brands'), cs = getComputedStyle(r); const cw = r.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
        const vis = [...r.children].filter(c => { const b = c.getBoundingClientRect(); return b.right > 1 && b.left < innerWidth - 1; });
        return {w: Math.round(r.children[0].getBoundingClientRect().width), cw: Math.round(cw), vis: vis.length, nav: [...document.querySelectorAll('#systems .rail-b')].every(b => b.offsetWidth > 0), cnt: document.querySelector('#systems .rail-c').textContent}; })()""")
    ok("phone brands: one card per screen at the full content width, arrows and 1 of 5", bw["w"] == bw["cw"] and bw["vis"] == 1 and bw["nav"] and bw["cnt"] == "1 of 5", bw)
    pg.evaluate("document.querySelector('#br-0').scrollIntoView({block:'center',inline:'nearest'})"); pg.click("#br-0 .br-x"); pg.wait_for_timeout(300)
    ok("phone brands: the card opens in place", pg.is_visible("#brm-0"))
    pg.click("#systems .rail-b[data-dir='1']"); pg.wait_for_timeout(900)
    ok("phone brands: next shows brand 2 alone and closes the one left behind", pg.is_hidden("#brm-0") and pg.inner_text("#systems .rail-c") == "2 of 5"
       and pg.evaluate("(() => { const b = document.getElementById('br-1').getBoundingClientRect(); return Math.abs(b.left - 20) < 2; })()"))
    pg.click("#systems .rail-b[data-dir='-1']"); pg.wait_for_timeout(900)
    ok("only carousels scroll sideways on phone", pg.evaluate("""[...document.querySelectorAll('body *')].filter(e => { const o = getComputedStyle(e).overflowX;
        return (o === 'auto' || o === 'scroll') && e.scrollWidth > e.clientWidth + 1 && !e.classList.contains('rail') && !e.closest('.tabs'); }).length""") == 0)
    fl = lambda rid: pg.evaluate("(id) => [getComputedStyle(document.getElementById(id)).getPropertyValue('--fl').trim(), getComputedStyle(document.getElementById(id)).getPropertyValue('--fr').trim()]", rid)
    HAS_CR = pg.locator("#rail-cities").count() > 0   # Dec 20: index uses the towns list; the city rail is on city pages only
    ok("at the start: no fade on the left, fade on the right", fl("rail-guides") == ["0px", "56px"], fl("rail-guides"))
    x0 = pg.evaluate("document.getElementById('rail-guides').scrollLeft"); pg.wait_for_timeout(2500)
    ok("nothing moves by itself", pg.evaluate("document.getElementById('rail-guides').scrollLeft") == x0)
    bar0 = pg.evaluate("getComputedStyle(document.querySelector('[data-rail=guides] .rail-p i')).transform")
    pg.evaluate("document.getElementById('rail-guides').scrollLeft = 300"); pg.wait_for_timeout(700)
    ok("mid-carousel: both edges dissolve", fl("rail-guides") == ["56px", "56px"], fl("rail-guides"))
    ok("position bar follows the swipe", pg.evaluate("getComputedStyle(document.querySelector('[data-rail=guides] .rail-p i')).transform") != bar0)
    pg.evaluate("const r = document.getElementById('rail-guides'); r.scrollLeft = r.scrollWidth"); pg.wait_for_timeout(700)
    ok("at the end: no fade on the right", fl("rail-guides")[1] == "0px", fl("rail-guides"))
    pg.evaluate("document.getElementById('rail-guides').scrollLeft = 0"); pg.wait_for_timeout(300)
    order = pg.evaluate("[...document.querySelectorAll('#rail-cities .cc-n')].map(e => e.textContent)")
    pg.reload(); pg.wait_for_load_state("networkidle")
    if HAS_CR: ok("city order stable within the session (reload)", pg.evaluate("[...document.querySelectorAll('#rail-cities .cc-n')].map(e => e.textContent)") == order)
    if HAS_CR: ok("session storage holds only public town slugs", all(x.replace("-", "").isalpha() for x in json.loads(pg.evaluate("sessionStorage.getItem('uw.cc')"))))
    if HAS_CR: ok("cities carousel starts at its first card", pg.evaluate("document.getElementById('rail-cities').scrollLeft") == 0)
    if HAS_CR:
        pg.click(".cc-all"); ok("See all cities shows every city without swiping", pg.evaluate("(() => { const r = document.getElementById('rail-cities'); return r.scrollWidth <= r.clientWidth + 1 && [...r.querySelectorAll('.cc')].every(c => { const b = c.getBoundingClientRect(); return b.width > 0 && b.right <= innerWidth; }); })()"))
    if HAS_CR: pg.click(".cc-all")
    ok("brand cards show type, key figure and warranty", all(pg.is_visible("#br-%d .tag" % i) and pg.locator("#br-%d .br-k > div" % i).count() == 2 for i in range(5)))

    # diagram: four states, utility isolated in outage, no export
    def dgset(sit, sol):   # Dec 19: a Solar panels switch plus four situation buttons replace the two toggles
        pg.click('[data-sit=%s]' % sit)
        if pg.get_attribute('.sol-sw', 'aria-checked') != ('true' if sol else 'false'): pg.click('.sol-sw')
    dgset('outage', True); pg.wait_for_timeout(400)
    ok("outage+solar caption (Dot S03), solar qualifier shown", "isolated from the grid" in pg.inner_text("#dg-cap") and pg.is_visible("#dg-q"))
    vis = lambda sel: pg.evaluate("[...document.querySelectorAll('#dg %s')].some(e => getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0)" % sel)
    ok("utility isolated shown in outage (Dot C_02)", vis(".isolated") and not vis(".connected"))
    ok("no mains route in outage", not vis(".mains"))
    ok("diagram desc follows state", "isolated from the grid" in pg.evaluate("document.querySelector('#dg desc').textContent") and pg.locator(".how-o, .how-s").count() == 0)
    for g, s_ in (("on", "off"), ("on", "on"), ("off", "off")):
        dgset('day' if g == 'on' else 'outage', s_ == 'on'); pg.wait_for_timeout(150)
        ok("diagram state %s|%s" % (g, s_), pg.evaluate("[document.querySelector('#dg').dataset.grid, document.querySelector('#dg').dataset.solar]") == [g, s_])

    # equipment compare max 3
    ok("five brand cards in order", pg.locator(".br h3").all_inner_texts() == ["FranklinWH", "Enphase", "EG4", "Sol-Ark", "Tesla"])
    ok("no click-out in systems", pg.locator("#systems a[href^=http]").count() == 0)
    ok("models hidden until expanded", pg.is_hidden("#brm-2"))
    pg.click("#br-2 .br-x"); ok("EG4 expands in place", pg.is_visible("#brm-2") and pg.get_attribute("#br-2 .br-x", "aria-expanded") == "true")
    ok("the card itself holds its three models (no nested carousel)", pg.locator("#br-2 #brm-2 .eqs > .eq").count() == 3 and pg.locator("#brm-2 .rail").count() == 0)
    boxes = pg.locator("#brm-2 [data-cmp]")
    for i in range(3): boxes.nth(i).check()
    pg.click("#br-0 .br-x"); ok("one brand open at a time", pg.is_visible("#brm-0") and pg.is_hidden("#brm-2"))
    ok("4th compare disabled at three", pg.is_disabled("#brm-0 [data-cmp]"))
    ok("comparison shows three", pg.locator("#cmpt .gcs .gc").count() == 3)
    pg.click("#br-0 .br-x"); ok("the same button collapses the models", pg.is_hidden("#brm-0") and pg.get_attribute("#br-0 .br-x", "aria-expanded") == "false")
    # faq + more
    ok("one address check on the page, in the hero; every other check CTA is a slim link back to it (Drayton, Dec 18)",
       pg.locator("form").count() == 1 and pg.locator("#top-hero form #addr").count() == 1 and pg.locator("input[autocomplete=street-address]").count() == 1
       and pg.evaluate("[...document.querySelectorAll('a[href$=\"#check\"]')].every(a => a.offsetHeight < 80 && !a.querySelector('input,form'))")
       and pg.evaluate("![...document.querySelectorAll('h1,h2,h3')].some(h => /qualifies for/i.test(h.textContent))"))
    ok("faq has Dot's 15 questions (GG, Dec 18); related sections linked by name, not copied", pg.locator(".qa").count() == 15 and pg.locator(".qa-to").count() == 8 and pg.locator(".qa-a a[href$='privacy-policy.html']").count() == 1)
    pg.click("#qb-0"); ok("faq expands with aria-expanded", pg.get_attribute("#qb-0", "aria-expanded") == "true" and pg.is_visible("#qa-0"))
    pg.click("#qb-6"); ok("faq: one open at a time", pg.is_hidden("#qa-0") and pg.is_visible("#qa-6"))
    ok("faq by topic (Drayton, Dec 19): four tabs covering all fifteen once; only the first topic's four questions shown",
       pg.locator("#faq [role=tab]").count() == 4 and pg.locator("#faq [role=tabpanel]").count() == 4
       and pg.locator(".qa:visible").count() == 4 and pg.get_attribute("#ft-cost", "aria-selected") == "true")
    pg.click("#ft-backup"); ok("faq: choosing a topic swaps the list (Backup power: five)", pg.locator(".qa:visible").count() == 5
       and pg.get_attribute("#ft-backup", "aria-selected") == "true" and pg.is_hidden("#fp-cost"))
    pg.focus("#ft-backup"); pg.keyboard.press("ArrowRight"); ok("faq tabs: arrow keys move between topics", pg.get_attribute("#ft-install", "aria-selected") == "true"
       and pg.evaluate("document.activeElement.id") == "ft-install")
    pg.click("#ft-cost")
    NCITY = len(list((pathlib.Path(sys.argv[1]) / "cities").glob("*.html")))   # Dec 19: + East Bridgewater and Dedham (our bases)
    if HAS_CR: ok("cities in random order with all %d" % NCITY, pg.locator("#rail-cities .cc").count() == NCITY == 17)
    dp = ctx.new_page(); dp.set_viewport_size({"width": 1440, "height": 900}); dp.goto(URL); dp.wait_for_load_state("networkidle")
    ok("desktop: grids, no carousel", dp.evaluate("[...document.querySelectorAll('.rail')].filter(r => !r.closest('[hidden]') && r.scrollWidth > r.clientWidth).length") == 0)
    ok("desktop: installation shows both images side by side", len(set(dp.evaluate("[...document.querySelectorAll('.ip')].map(e => Math.round(e.getBoundingClientRect().y))"))) == 1 and dp.locator(".ip").count() == 2)
    ok("desktop: three ownership cards in a row, process one six-stage row; no commitments section (Drayton, Dec 18: commitments belong in the quote)",
       len(set(dp.evaluate("[...document.querySelectorAll('.lv')].map(e => Math.round(e.getBoundingClientRect().y))"))) == 1
       and len(set(dp.evaluate("[...document.querySelectorAll('.steps > li')].map(e => Math.round(e.getBoundingClientRect().y))"))) == 1
       and dp.locator("#trust, .cm, #rail-commit").count() == 0)
    ok("desktop faq (Drayton, Dec 19 by topic): heading and topic control on one row, the topic's questions in two columns filling the width, none open by default",
       dp.locator(".qa-a:visible").count() == 0
       and abs(dp.evaluate("document.getElementById('h-faq').getBoundingClientRect().bottom - document.querySelector('#faq .faq-t').getBoundingClientRect().bottom")) < 24
       and dp.evaluate("document.querySelector('#faq .faq-t').getBoundingClientRect().left > document.getElementById('h-faq').getBoundingClientRect().right")
       and dp.evaluate("(()=>{const h=document.querySelector('#faq .faq-h').getBoundingClientRect(),l=document.getElementById('faq-l').getBoundingClientRect();return Math.abs(h.width-l.width)<2})()")
       and len(set(dp.evaluate("[...document.querySelectorAll('.qa')].filter(e => e.offsetParent).map(e => Math.round(e.getBoundingClientRect().x))"))) == 2)
    y12 = dp.evaluate("document.getElementById('q-12').getBoundingClientRect().top - document.getElementById('faq-l').getBoundingClientRect().top")
    dp.click("#qb-0"); ok("desktop faq: answer opens under its question; the other column does not move", dp.is_visible("#qa-0")
       and dp.evaluate("document.getElementById('qa-0').getBoundingClientRect().top >= document.getElementById('qb-0').getBoundingClientRect().bottom - 1")
       and abs(dp.evaluate("document.getElementById('q-12').getBoundingClientRect().top - document.getElementById('faq-l').getBoundingClientRect().top") - y12) < 1)
    dp.click("#qb-0"); ok("desktop faq: clicking again closes it", dp.is_hidden("#qa-0"))
    dp.evaluate("location.hash='#q-3'"); dp.wait_for_timeout(150); ok("faq deep link opens the question inside its topic", dp.is_visible("#qa-2")
       and dp.get_attribute("#ft-backup", "aria-selected") == "true" and dp.locator(".qa-a:visible").count() == 1)
    ok("brand photos: five, one size, 4:3", dp.evaluate("[...document.querySelectorAll('.br-p')].map(i => i.naturalWidth + 'x' + i.naturalHeight).join()") == ",".join(["1200x900"] * 5))
    ok("desktop: five brand cards in one row", len(set(dp.evaluate("[...document.querySelectorAll('.br')].map(e => Math.round(e.getBoundingClientRect().y))"))) == 1)
    dp.close()
    ok("contact card: one phone number and one e-mail (V2.1), QR, vCard link; the footer repeats none of it (Dec 18: no duplicates)", all(pg.evaluate("(s) => document.querySelector(s).innerText.split('(781) 375-1507').length - 1", x) == 1 and pg.evaluate("(s) => document.querySelector(s).innerText.split('info@utiliwatt.com').length - 1", x) == 1 for x in ("#contact",))
       and pg.evaluate("(() => { const t = document.querySelector('.ft').innerText; return !t.includes('375-1507') && !t.includes('info@utiliwatt.com') && !t.includes('Dedham') && !document.querySelector('.ft .soc') })()")
       and not re.search(r"\(857\)|857[-. ]\d{3}|\+1857", pg.evaluate("document.documentElement.outerHTML")) and pg.locator("#contact svg.qr").count() == 1
       and pg.get_attribute(".vc-add", "href") == "assets/utiliwatt.vcf")
    vcf = pg.evaluate("fetch('assets/utiliwatt.vcf').then(r => r.text())")
    q = pg.evaluate("() => { const s = [...document.querySelectorAll('svg.qr')]; return {n: s.length, inContact: s.every(e => e.closest('#contact')), label: (document.querySelector('#contact .qr-l') || {}).textContent, frame: getComputedStyle(document.querySelector('#contact .qr-f')).borderTopColor} }")
    ok("Brand Book QR: one QR page-wide, only in #contact, green-outlined card, label 'Add our contact'",
       q["n"] == 1 and q["inContact"] and q["label"] == "Add our contact" and q["frame"] == "rgb(8, 124, 51)", q)
    ok("vCard download matches the QR payload", vcf == json.load(open(OUT.parent.parent / "src/vendor/contact-qr.json"))["payload"])
    ok("installation: Garage and Exterior cards plus one checklist of four", pg.locator(".ip").count() == 2 and pg.locator(".ichk li").count() == 4)
    ok("coverage levels (Dot S07): three equal cards with decorative tier marks and one line of copy each; no ownership checklist",
       pg.locator(".lv").count() == 3 and len(set(pg.evaluate("[...document.querySelectorAll('.lv')].map(e => getComputedStyle(e).borderColor + '|' + getComputedStyle(e).boxShadow)"))) == 1
       and pg.locator(".lv .lv-i .ic").count() == 3 and pg.locator(".lv .lv-p").count() == 3 and pg.locator(".own-b, .lv-l").count() == 0 and pg.locator("#lt-0, .lv.on, .lv-t").count() == 0)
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
    # owner, Dec 19: the live towns rows (slow marquee + live dot, paused on hover, off for reduced motion) are approved and are not an energy graphic
    # one-shot form step entrance (owner, Dec 20: better transitions) is not an energy graphic
    an["hosts"] = [h for h in an["hosts"] if h not in ("tw-k", "tw-track") and not h.startswith("st ")]
    ok("exactly one animated energy graphic", an["graphics"] == 1 and an["hosts"] in (["svg#dg"], []), an)
    ok("no runtime errors", not errs, errs)
    ctx.close(); b.close()

fails = [r for r in R if not r[1]]
print("\n%d checks, %d failed" % (len(R), len(fails)))
(SHOTS / "flow-results.json").write_text(json.dumps(R, indent=1))
sys.exit(1 if fails else 0)
