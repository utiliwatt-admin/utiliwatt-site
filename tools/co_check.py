"""Contact-only state gate (Dot v25 defects 1-4). Needs HTTP: co_check.py http://127.0.0.1:8765/"""
import sys
from playwright.sync_api import sync_playwright
BASE = sys.argv[1].rstrip('/') + '/index.html'
res = []
def ok(name, cond, extra=''):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name, extra)

def page(b, fx, w=390):
    ctx = b.new_context(viewport={'width': w, 'height': 844})
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("try{if(!sessionStorage.getItem('uw-init')){sessionStorage.setItem('uw-init','1');sessionStorage.setItem('uw-fx',%r);}}catch(e){}" % fx)
    pg.goto(BASE); pg.wait_for_timeout(600)
    return ctx, pg, errs

def co(pg): return pg.evaluate("document.querySelector('#check').classList.contains('co-on')")
def addr(pg, text='10 Fixture'):
    pg.fill('#addr', text); pg.wait_for_timeout(900)
    li = pg.query_selector('#sug li[data-i]')
    if li: li.click(); pg.wait_for_timeout(200)
    pg.click('#check [data-act=next] >> visible=true')
    pg.wait_for_timeout(1500)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox'])
    for w in (390, 1440):
        # 1: session/address failure -> contact-only, no JS error
        ctx, pg, errs = page(b, 'down', w)
        pg.fill('#addr', '12 Main'); pg.click('[data-act=next]'); pg.wait_for_timeout(1500)
        ok(f'{w} down: contact-only shown', co(pg))
        ok(f'{w} down: no JS errors', not errs, errs)
        ok(f'{w} down: form not rendered', pg.query_selector('#check #addr') is None)
        ok(f'{w} down: call/text/email', all(pg.query_selector(f'#check a[href^="{h}"]') for h in ('tel:+17813751507', 'sms:+17813751507', 'mailto:info@utiliwatt.com')))
        # persistence
        pg.reload(); pg.wait_for_timeout(800)
        ok(f'{w} reload: still contact-only', co(pg) and pg.query_selector('#check #addr') is None)
        # try again while still down
        pg.click('#check .co button'); pg.wait_for_timeout(1200)
        ok(f'{w} retry while down: stays', co(pg) and 'Still unavailable' in pg.inner_text('#check'))
        # recovery
        pg.evaluate("sessionStorage.setItem('uw-fx','')"); pg.click('#check .co button'); pg.wait_for_timeout(1200)
        ok(f'{w} retry after recovery: form back', (not co(pg)) and pg.query_selector('#check #addr') is not None)
        addr(pg)
        ok(f'{w} recovered flow advances', pg.query_selector('#check #addr') is None and not co(pg))
        ok(f'{w} no JS errors overall', not errs, errs); ctx.close()
    # 2: mid-session loss
    ctx, pg, errs = page(b, '')
    addr(pg)
    nx = lambda: pg.evaluate("document.querySelector('#uwf').requestSubmit()")
    pg.click('#go2'); pg.wait_for_timeout(300)           # step 2
    pg.click('#wz-body .tg[data-load=refrigerator]'); nx(); pg.wait_for_timeout(500)   # step 3
    nx(); pg.wait_for_timeout(500)                       # step 4
    pg.click('#check input[name=sol][value=none]', force=True)
    pg.evaluate("sessionStorage.setItem('uw-fx','down')")
    nx(); pg.wait_for_timeout(1800)                      # step 5 -> /sizing fails
    ok('mid-session loss -> contact-only', co(pg))
    ok('mid-session no JS errors', not errs, errs); ctx.close()
    # 3: incentive check failure -> contact-only, not "unknown"
    ctx, pg, errs = page(b, 'inc-down')
    addr(pg)
    ok('incentive-check failure -> contact-only', co(pg))
    ok('inc-down no JS errors', not errs, errs); ctx.close()
    b.close()
f = [n for n, c in res if not c]
print('co_check: %d checks, %d failed' % (len(res), len(f)))
sys.exit(1 if f else 0)
