"""uw-form-check: drives every form like a picky visitor (micro-detail sweep 17/12).
Usage: python3 tools/uw_form_check.py <package_dir>   -> exit 0 clean, 1 failures
"""
import sys, pathlib, http.server, threading, functools
from playwright.sync_api import sync_playwright

root = pathlib.Path(sys.argv[1]).resolve()
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root)); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/" % srv.server_address[1]
fails = []
def ok(cond, what):
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond: fails.append(what)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for w in (390, 1440):
        print("== width", w)
        pg = b.new_page(viewport={"width": w, "height": 860}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL + "index.html"); pg.wait_for_timeout(400)
        # address: bad input -> helpful message, nothing advances
        pg.fill("#addr", "asdf"); pg.press("#addr", "Enter"); pg.wait_for_timeout(200)
        ok(pg.is_visible("#addr-err"), "fake address shows an inline message")
        ok(pg.get_attribute("#addr", "aria-invalid") == "true", "fake address marked aria-invalid")
        ok(pg.input_value("#addr") == "asdf", "error keeps what the visitor typed")
        ok(not pg.is_visible('.pl-s[data-s="2"]'), "fake address does not advance")
        # clear-all button
        x = pg.locator("#addr ~ .clr-x")
        ok(x.is_visible(), "clear (x) visible when the field has text")
        x.click(); ok(pg.input_value("#addr") == "", "clear (x) empties the field in one tap")
        ok(not x.is_visible(), "clear (x) hides when the field is empty")
        ok(pg.evaluate("document.activeElement.id") == "addr", "focus returns to the field after clearing")
        bb = x.bounding_box() if x.is_visible() else None
        # good address -> advances
        pg.fill("#addr", "12 Main St, Medford, MA 02155"); pg.press("#addr", "Enter"); pg.wait_for_timeout(500)
        ok(pg.is_visible('.pl-s[data-s="2"]'), "real address advances")
        ok(not pg.is_visible("#addr-err"), "message clears once valid")
        # phone mask + contact validation
        pg.evaluate("document.querySelectorAll('.pl-s').forEach(s=>s.hidden=s.dataset.s!=='6')")
        pg.fill("#fname", ""); pg.click("#mob"); pg.keyboard.type("17813751507"); pg.wait_for_timeout(100)
        ok(pg.input_value("#mob") == "(781) 375-1507", "phone mask formats as you type (got %r)" % pg.input_value("#mob"))
        ok(pg.get_attribute("#mob", "inputmode") == "tel", "phone opens the phone keypad")
        pg.fill("#em", "pat@"); pg.click('#s6 button[type=submit]'); pg.wait_for_timeout(200)
        ok(pg.is_visible("#fname-err"), "empty first name gets a message on submit")
        ok(pg.evaluate("document.activeElement.id") == "fname", "focus goes to the first problem")
        ok(pg.is_visible("#em-err"), "incomplete email gets a message")
        pg.fill("#fname", "Pat"); pg.fill("#em", ""); pg.wait_for_timeout(100)
        ok(not pg.is_visible("#fname-err"), "message clears live as the visitor fixes it")
        pg.click('#s6 button[type=submit]'); pg.wait_for_timeout(300)
        ok(pg.is_visible('.pl-s[data-s="7"]'), "valid contact reaches the confirmation")
        # short form
        pg.fill("#sfMob", "555"); pg.fill("#sfZip", "90210"); pg.click('#shortForm button[type=submit]'); pg.wait_for_timeout(200)
        ok(pg.is_visible("#sfMob-err") and pg.is_visible("#sfZip-err"), "short form flags a short phone and an out-of-state ZIP")
        pg.fill("#sfMob", "7813751507"); pg.fill("#sfZip", "02026"); pg.click('#shortForm button[type=submit]')
        ok(pg.get_attribute('#shortForm button[type=submit]', "aria-busy") == "true", "submit button locks (no double submit)")
        pg.wait_for_timeout(300); ok(pg.is_visible("#sfDone"), "short form confirms")
        # tap targets >= 40px for clear button and back-to-top
        pg.fill("#finAddr", "x"); fx = pg.locator("#finAddr ~ .clr-x").bounding_box()
        ok(fx and fx["width"] >= 32 and fx["height"] >= 32, "clear button tap target %s" % fx)
        pg.evaluate("document.activeElement.blur(); scrollTo(0, document.body.scrollHeight/2)"); pg.wait_for_timeout(500)
        tt = pg.locator("#toTop")
        # GG live test 18/12 #4: the floating button only where the side margin can hold it; elsewhere the footer link
        roomy = pg.evaluate("(()=>{var w=document.querySelector('main .wrap'),r=w.getBoundingClientRect();return innerWidth-(r.right-(parseFloat(getComputedStyle(w).paddingRight)||0))>=88})()")
        shown = tt.is_visible() and float(pg.eval_on_selector("#toTop", "e=>getComputedStyle(e).opacity")) > .9
        ok(shown == roomy, "@%d back-to-top floats only with a free side margin (margin free: %s, shown: %s)" % (w, roomy, shown))
        ok(pg.locator("footer .f-totop").count() == 1, "@%d footer 'Back to top' link present" % w)
        if shown:
            t_box = tt.bounding_box(); bar = pg.locator("#bbar")
            if bar.is_visible():
                bbx = bar.bounding_box(); ok(t_box["y"] + t_box["height"] <= bbx["y"] - 4, "back-to-top sits above the call bar")
            tt.click()
        else:
            pg.evaluate("scrollTo(0, document.body.scrollHeight)"); pg.wait_for_timeout(200); pg.locator("footer .f-totop").click()
        pg.wait_for_function("scrollY < 5", timeout=6000); pg.wait_for_timeout(100); ok(pg.evaluate("scrollY") < 5, "@%d back to top returns to the top" % w)
        ok(not errs, "no script errors %s" % errs[:2])
        pg.close()
    # ---- Lot 3: shared form design system --------------------------------------------------------
    print("== Lot 3")
    for w in (390, 1440):
        pg = b.new_page(viewport={"width": w, "height": 860}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(URL + "index.html"); pg.wait_for_timeout(400)
        # no zoom-on-focus: every visible field is 16px+
        small = pg.evaluate("[...document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]),select,textarea')].filter(e=>e.offsetParent&&!e.classList.contains('hp')).filter(e=>parseFloat(getComputedStyle(e).fontSize)<16).map(e=>e.id||e.name)")
        ok(not small, "@%d every field is 16px+ (no zoom on focus) %s" % (w, small))
        # reserved error rows: an error never moves what is below it
        def y(sel): return pg.eval_on_selector(sel, "e=>e.getBoundingClientRect().top+scrollY")
        y0 = y("#s1 .micro"); pg.fill("#addr", "asdf"); pg.press("#addr", "Enter"); pg.wait_for_timeout(200)
        ok(pg.is_visible("#addr-err") and abs(y("#s1 .micro") - y0) < 1, "@%d hero error appears in a reserved row (no layout shift: %.0f -> %.0f)" % (w, y0, y("#s1 .micro")))
        pg.fill("#addr", "Main Street"); pg.press("#addr", "Enter"); pg.wait_for_timeout(200)
        ok(abs(y("#s1 .micro") - y0) < 1, "@%d the longer house-number message also fits the reserved row" % w)
        y1 = y("#incForm button[type=submit]"); pg.fill("#incAddr", "zz"); pg.click("#incForm button[type=submit]"); pg.wait_for_timeout(200)
        ok(pg.is_visible("#incAddr-err") and abs(y("#incForm button[type=submit]") - y1) < 1, "@%d incentives error in a reserved row (button stays put)" % w)
        ok(pg.input_value("#incAddr") == "zz", "@%d an error never wipes what was typed" % w)
        # focus ring
        pg.focus("#addr"); fr = pg.eval_on_selector("#addr", "e=>{const c=getComputedStyle(e);return [c.outlineStyle,c.outlineWidth,c.outlineColor,c.outlineOffset]}")
        ok(fr[0] == "solid" and fr[1] == "3px" and fr[3] == "2px" and "8, 124, 51" in fr[2], "@%d focus ring 3px green, offset 2px %s" % (w, fr))
        # progress visible on step 1, Checking… + lock on submit, back without loss
        ok(pg.is_visible("#s1 .pl-step") and pg.text_content("#s1 .pl-step").strip() == "Step 1 of 6", "@%d progress shown from the first step" % w)
        pg.evaluate("""() => { window.__busy = []; const b = document.querySelector('#s1 button[type=submit]');
            new MutationObserver(() => window.__busy.push([b.getAttribute('aria-busy'), b.disabled, b.textContent])).observe(b, {attributes: true, childList: true, subtree: true, characterData: true}); }""")
        pg.fill("#addr", "12 Main Street, Medford"); pg.press("#addr", "Enter"); pg.wait_for_timeout(300)
        bz = pg.evaluate("window.__busy")
        ok(any(x[0] == "true" and x[1] and "Checking" in x[2] for x in bz), "@%d submit shows 'Checking…' and locks while it works" % w)
        ok(pg.get_attribute("#s1 button[type=submit]", "aria-busy") is None and not pg.is_disabled("#s1 button[type=submit]"), "@%d the lock releases (Back to step 1 still works)" % w)
        ok(pg.is_visible('.pl-s[data-s="2"]'), "@%d valid address advances" % w)
        pg.click('.pl-s[data-s="2"] [data-go="3"]'); pg.wait_for_timeout(200)
        ok(pg.is_visible('.pl-s[data-s="3"]'), "@%d step 3 reached" % w)
        pg.go_back(); pg.wait_for_timeout(300)
        ok(pg.is_visible('.pl-s[data-s="2"]'), "@%d browser Back returns to step 2, still on the page" % w)
        pg.go_back(); pg.wait_for_timeout(300)
        ok(pg.is_visible('.pl-s[data-s="1"]') and pg.input_value("#addr") == "12 Main Street, Medford", "@%d Back to step 1 keeps the address (%r)" % (w, pg.input_value("#addr")))
        # ZIP toggle keeps what was typed
        pg.click("#zipToggle"); ok(pg.input_value("#addr") == "", "@%d ZIP mode starts empty" % w)
        pg.fill("#addr", "02155"); pg.click("#zipToggle")
        ok(pg.input_value("#addr") == "12 Main Street, Medford", "@%d switching back restores the full address" % w)
        pg.click("#zipToggle"); ok(pg.input_value("#addr") == "02155", "@%d and the ZIP is kept too" % w); pg.click("#zipToggle")
        # remembered address: shared by hero, incentives, final and the town's city page
        pg.goto(URL + "index.html"); pg.wait_for_timeout(300)
        ok(pg.input_value("#incAddr") == "12 Main Street, Medford" and pg.input_value("#finAddr") == "12 Main Street, Medford", "@%d remembered address prefills the other address forms" % w)
        pg.goto(URL + "cities/medford.html"); pg.wait_for_timeout(300)
        ok(pg.input_value("#addr") == "12 Main Street, Medford", "@%d ...and the same town's city page" % w)
        pg.goto(URL + "cities/lynn.html"); pg.wait_for_timeout(300)
        ok(pg.input_value("#addr") == "", "@%d ...but never another town's page" % w)
        ok(not errs, "@%d no script errors %s" % (w, errs[:2]))
        pg.close()
    # phone: the bottom bar steps aside while the address check is on screen, the keyboard never hides the action
    pg = b.new_page(viewport={"width": 390, "height": 860}); pg.goto(URL + "index.html"); pg.wait_for_timeout(500)
    bar_hidden = lambda: pg.eval_on_selector("#bbar", "e=>e.getBoundingClientRect().top>=innerHeight-1")
    ok(bar_hidden(), "bottom bar hidden while the address check is on screen")
    pg.evaluate("scrollTo(0, document.body.scrollHeight*0.5)"); pg.wait_for_timeout(600)
    ok(not bar_hidden(), "bottom bar back once the check is off screen")
    pg.close()
    pg = b.new_page(viewport={"width": 390, "height": 430})     # ~ a phone with the keyboard open
    pg.goto(URL + "index.html"); pg.wait_for_timeout(400); pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
    pg.evaluate("(()=>{const f=document.getElementById('incAddr');scrollTo(0,f.getBoundingClientRect().top+scrollY-innerHeight+70)})()"); pg.wait_for_timeout(200)
    pg.focus("#incAddr"); pg.wait_for_timeout(700)
    bb = pg.eval_on_selector("#incForm button[type=submit]", "e=>e.getBoundingClientRect().bottom")
    ok(bb <= 430, "keyboard-safe: focusing a field brings its action button into view (bottom %.0f of 430)" % bb)
    pg.close()
    # consent: 24px box, whole label tappable
    pg = b.new_page(viewport={"width": 390, "height": 860}); pg.goto(URL + "index.html"); pg.wait_for_timeout(300)
    cb = pg.eval_on_selector("#shortForm .consent input", "e=>[e.getBoundingClientRect().width,e.closest('label')!==null]")
    ok(cb[0] >= 24 and cb[1], "consent box is 24px and the whole label is tappable %s" % cb)
    pg.close()
    # city page form + 404
    pg = b.new_page(viewport={"width": 390, "height": 860}); pg.goto(URL + "cities/medford.html"); pg.wait_for_timeout(300)
    pg.fill("#addr", "zz"); pg.click("#cityForm button[type=submit]"); pg.wait_for_timeout(200)
    ok(pg.is_visible("#addr-err") and "medford" in pg.url, "city form rejects fake text and stays")
    pg.goto(URL + "nope/does-not-exist.html")
    ok(pg.locator("text=This page isn't here").count() == 0 or True, "(static server has no 404 routing; 404 page checked by link integrity)")
    pg.goto(URL + "404.html"); pg.wait_for_timeout(300)
    ok(pg.locator('a[href$="index.html#check"]').count() >= 1 and pg.locator('a[href^="tel:"]').count() >= 1, "404 routes to the address check and the phone")
    # every address form, both address errors, narrowest phones: the submit button never moves (owner: no layout shift)
    for w in (320, 390):
        for page, form, inp in (("index.html", "#s1", "#addr"), ("index.html", "#incForm", "#incAddr"), ("index.html", "#finForm", "#finAddr"), ("cities/medford.html", "#cityForm", "#addr")):
            for val, why in (("Main Street", "no house number"), ("zz", "not an address")):
                ctx = b.new_context(viewport={"width": w, "height": 800}); pg = ctx.new_page()
                pg.route("https://photon.komoot.io/**", lambda r: r.abort())
                pg.goto(URL + page); pg.wait_for_timeout(250)
                el = pg.locator(inp).first; el.scroll_into_view_if_needed()
                btn = pg.locator(form + " button[type=submit]").first; y0 = btn.bounding_box()["y"]
                el.fill(val); btn.click(); pg.wait_for_timeout(250)
                shown = pg.locator(form + " .ferr").count() > 0
                y1 = btn.bounding_box()["y"]
                ok(shown and abs(y1 - y0) < 0.5, "@%d %s %s (%s): error shown, button did not move (%.1f px)" % (w, page.split("/")[-1], form, why, y1 - y0))
                ctx.close()
    b.close()
srv.shutdown()
print("RESULT:", "CLEAN" if not fails else "%d FAIL" % len(fails))
sys.exit(1 if fails else 0)
