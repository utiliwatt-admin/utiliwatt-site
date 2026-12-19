"""Short flow gate: five steps, no estimate screen, request sent with the homeowner's answers.
Usage: launch_check.py <out-dir built with --flow=short>"""
import sys, pathlib, threading, functools, http.server
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1]).resolve(); fails = []
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT)))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = 'http://127.0.0.1:%d/' % srv.server_address[1]
def ok(n, c, i=''):
    print(('PASS ' if c else 'FAIL ') + n + ('' if c else '  ' + str(i)[:200])); c or fails.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for w in (390, 1440):
        pg = b.new_page(viewport={'width': w, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(B + 'index.html'); pg.wait_for_timeout(500)
        # record what the page sends to /leads (fixture path runs in-page; wrap API.call is private, so hook JSON.stringify of the lead body)
        pg.evaluate("window.__uwTest=[]")
        pg.click('#addr'); pg.keyboard.type('fixture lane', delay=20); pg.wait_for_selector('#sug li[role=option]:not([aria-disabled])')
        pg.keyboard.press('ArrowDown'); pg.keyboard.press('Enter'); pg.click('.cta-main'); pg.wait_for_selector('#go2')
        pg.click('#go2'); pg.wait_for_timeout(200)
        ok('@%d step text says of 5' % w, 'of 5' in pg.inner_text('#wz-step').lower(), pg.inner_text('#wz-step'))
        ok('@%d five progress marks' % w, pg.evaluate("document.querySelectorAll('.prog li').length") == 5)
        pg.click('#wz-body .tg[data-load=refrigerator]'); pg.click('[data-act=next]'); pg.wait_for_timeout(200)
        pg.click('[data-act=next]'); pg.wait_for_timeout(200)
        pg.click('#wz-body input[name=sol][value=existing]', force=True); pg.click('[data-act=next]'); pg.wait_for_timeout(400)
        t = pg.inner_text('#wz-body')
        ok('@%d step 5 is the contact step, no estimate' % w, 'How should we reach you?' in t and 'backup estimate' not in t.lower() and pg.query_selector('#fn') is not None, t[:120])
        ok('@%d button reads Send my request' % w, pg.inner_text('[data-act=next]').strip() == 'Send my request')
        ok('@%d what-happens-next box present' % w, pg.query_selector('#wz-body .nx') is not None)
        pg.fill('#fn', 'Test'); pg.fill('#ph', '(781) 555-0100'); pg.check('#auth')
        pg.click('[data-act=next]'); pg.wait_for_selector('.receipt', timeout=5000)
        ok('@%d receipt shown' % w, 'Request received' in pg.inner_text('#wz-body'))
        lead = pg.evaluate("JSON.stringify(window.__uwTest[window.__uwTest.length-1]||{})")
        ok('@%d lead carries answers, no sizing refs' % w, '"answers"' in lead and '"refrigerator"' in lead and '"existing"' in lead and 'sizing_ref' not in lead and 'reco_ref' not in lead, lead[:200])
        ok('@%d no page errors' % w, not errs, errs)
    # roof hint: an address the backend flags with solar pre-selects "Yes, I have solar" and says so; others show nothing
    for addr, want in (('22 synthetic', True), ('fixture lane', False)):
        pg = b.new_page(viewport={'width': 390, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(B + 'index.html'); pg.wait_for_timeout(500)
        pg.click('#addr'); pg.keyboard.type(addr, delay=20); pg.wait_for_selector('#sug li[role=option]:not([aria-disabled])')
        pg.keyboard.press('ArrowDown'); pg.keyboard.press('Enter'); pg.click('.cta-main'); pg.wait_for_selector('#go2')
        pg.click('#go2'); pg.wait_for_timeout(200); pg.click('#wz-body .tg[data-load=refrigerator]'); pg.click('[data-act=next]'); pg.wait_for_timeout(200)
        pg.click('[data-act=next]'); pg.wait_for_timeout(300)
        note = pg.query_selector('#roof-note') is not None and 'Includes data from Google Maps' in pg.inner_text('#roof-note')
        sel = pg.evaluate("(document.querySelector('input[name=sol]:checked')||{}).value||''")
        ok('roof hint %s: note %s, pre-selected %s' % (addr, want, want), note == want and (sel == 'existing') == want, (note, sel))
        ok('roof hint %s: no page errors' % addr, not errs, errs)
    b.close()
print('\n%d failed' % len(fails)); sys.exit(1 if fails else 0)
