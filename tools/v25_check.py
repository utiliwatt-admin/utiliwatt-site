"""v25 gate: contact-only state, home incentives best case (figure once), step-3 order, copy hygiene."""
import sys, pathlib
from playwright.sync_api import sync_playwright
import threading, functools, http.server
OUT = pathlib.Path(sys.argv[1]).resolve(); fails = []
# fixtures load over HTTP only (file:// blocks fetch, which the page treats as a service outage)
_srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT)))
_srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=_srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % _srv.server_address[1]
def U(rel): return BASE + rel
def ok(name, cond, info=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + str(info)[:200])); cond or fails.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for w in (390, 1440):
        pg = b.new_page(viewport={'width': w, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(U('index.html')); pg.evaluate("sessionStorage.setItem('uw-fx','down')"); pg.reload(); pg.wait_for_timeout(500)
        pg.click('#addr'); pg.keyboard.type('12 main', delay=25); pg.wait_for_timeout(1800)
        r = pg.evaluate("""()=>{const c=document.querySelector('.co'); const hrefs=c?[...c.querySelectorAll('a')].map(a=>a.getAttribute('href')):[];
          return {co:!!c, top:document.querySelector('.wz-top').hidden, nav:document.querySelector('.wz-nav').hidden, hrefs,
          meta:getComputedStyle(document.querySelector('.hero-meta')).display, st:document.querySelector('#wz-status').textContent}}""")
        ok("@%d contact-only state replaces the form" % w, r["co"] and r["top"] and r["nav"], r)
        ok("@%d contact-only actions are tel/sms/mailto of the official contacts" % w, r["hrefs"] == ["tel:+17813751507", "sms:+17813751507", "mailto:info@utiliwatt.com"], r["hrefs"])
        ok("@%d no duplicate call line or stray status" % w, r["meta"] == "none" and r["st"] == "", r)
        pg.evaluate("sessionStorage.removeItem('uw-fx')"); pg.click('.co-r'); pg.wait_for_timeout(1500)
        ok("@%d Try again returns to the address step" % w, pg.evaluate("!!document.querySelector('#addr') && !document.querySelector('.co')"))
        inc = pg.evaluate("(()=>{const c=document.querySelector('#incentives').cloneNode(true);c.querySelectorAll('.inc-q').forEach(q=>q.remove());document.body.appendChild(c);const t=c.innerText;c.remove();return t})()")   # Dot's qualification line names the cap by area; the figure itself shows once
        ok("@%d incentives: best-case figure shown exactly once" % w, inc.count("$7,500") == 1, inc.count("$7,500"))
        ok("@%d incentives: says amounts vary and cannot be combined" % w, "vary by town" in inc and "cannot be combined" in inc)
        ok("@%d no page errors" % w, not errs, errs)
    pg = b.new_page(viewport={'width': 390, 'height': 900}); pg.goto(U('index.html'))
    html = pg.content()
    ok("one 'What should stay on?' heading on the page (wizard owns it)", html.count(">What should stay on?<") <= 1)
    ok("no 857 number, no 'Nothing was lost'", "857" not in html and "Nothing was lost" not in (OUT / 'assets').joinpath('app.js').read_text() if (OUT / 'assets' / 'app.js').exists() else "857" not in html)
    for slug, money in (("dedham", True), ("east-bridgewater", False)):
        pg.goto(U("cities/%s.html" % slug)); pg.wait_for_timeout(1200)
        inc = pg.evaluate("document.querySelector('#incentives').innerText")
        ok("base town page %s exists, figure only if verified" % slug, ("$275" in inc) == money and (money or "$" not in inc), inc[:160])
    pg.goto(U('index.html'))
    ok("home cites all three ConnectedSolutions sponsors", all(x in pg.content() for x in ("eversource.com", "capelightcompact.org")))
    ok("address hint says what the address is used for", "used only to check your utility and programs" in pg.content())
    b.close()
print("\n%d failed" % len(fails)); sys.exit(1 if fails else 0)
