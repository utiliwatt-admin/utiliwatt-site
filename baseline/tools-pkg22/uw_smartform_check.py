"""Gate for the smart-form WORKING DEMO (demo/smart-form.html), run against LIVE public data.

    python3 tools/uw_smartform_check.py <pkg dir> [shots dir]

The browser's calls to Photon / MassGIS are relayed through Python (urllib, honouring the session proxy
and CA bundle), so the page talks to the real services. Exit 0 = every rule passed.
Rules:
  * a real residential address -> records path -> 3 cards, exactly 1 "best fit", expected tier/route/town
  * a non-residential address and a missing address -> manual fallback -> still 3 cards
  * existing Enphase solar (refine) -> Enphase route; another brand -> retrofit route
  * internal-only: no pulled house figure (area, lot) appears anywhere on the page; no owner field requested
  * no "$" outside the incentive line, no owner-excluded brand, no horizontal overflow at 320/390/1280
"""
import sys, os, re, json, ssl, urllib.parse, threading, functools, http.server, urllib.request, urllib.error, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import equipment as EQ
from playwright.sync_api import sync_playwright

PKG = pathlib.Path(sys.argv[1]).resolve()
SHOTS = pathlib.Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt") if os.path.exists("/root/.ccr/ca-bundle.crt") else ssl.create_default_context()
EXTERNAL = ("photon.komoot.io", "arcgisserver.digital.mass.gov", "services1.arcgis.com")
fails, seen_urls = [], []


def ok(c, msg):
    print(("  ok   " if c else "  FAIL ") + msg)
    if not c:
        fails.append(msg)


def relay(route):
    url = route.request.url
    seen_urls.append(url)
    if "photon.komoot.io" in url:
        # Playwright runs route handlers one at a time: a slow Photon relay would hold up the MassGIS calls.
        # Typed addresses don't need autocomplete (uw_geo_check covers it), so Photon is answered empty at once.
        return route.fulfill(status=200, body='{"features":[]}', headers={"content-type": "application/json", "access-control-allow-origin": "*"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "uw-smartform-check"}), context=CTX, timeout=20) as r:
                return route.fulfill(status=r.status, body=r.read(), headers={"content-type": r.headers.get("content-type", "application/json"), "access-control-allow-origin": "*"})
        except urllib.error.HTTPError as e:
            return route.fulfill(status=e.code, body=e.read(), headers={"access-control-allow-origin": "*"})
        except Exception:
            continue
    route.abort()


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(PKG)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:%d/demo/smart-form.html" % srv.server_address[1]

# (address typed, expected source, tier, route, town, figures that must NOT appear)
CASES = [
    ("17 Larch Rd, Lynn, MA", "records", "better", "new", "lynn", ["1837", "1,837"]),
    ("47 Morgan Ave, Medford, MA", "records", "good", "new", "medford", ["1285", "1,285"]),
    ("100 Keene St, Duxbury, MA", "records", "best", "new", "duxbury", ["2860", "2,860", "2.76"]),
    ("7 Cook Street Ct, Boston, MA", "records", "good", "new", "boston", ["1504", "1,504"]),
]


def no_leak(pg, figs, tag):
    txt = pg.inner_text("body")
    ok(not any(f in txt for f in figs), "%s: no pulled house figure on the page" % tag)


def cards(pg, tag):
    pg.wait_for_selector("#sfOut:not([hidden]) .sf-card", timeout=30000)
    n = pg.locator(".sf-card").count(); fit = pg.locator(".sf-card.is-fit").count()
    ok(n == 3 and fit == 1, "%s: 3 cards, exactly one best fit (%d/%d)" % (tag, n, fit))
    txt = pg.inner_text("#sfCards")
    dollars = [l for l in txt.splitlines() if "$" in l]
    inc = pg.locator(".sf-inc").all_inner_texts()
    ok(all(any(l.strip() in i for i in inc) for l in dollars), "%s: every $ figure is inside the incentive line (no prices)" % tag)
    ok(not any(b.lower() in txt.lower() for b in EQ.OWNER_EXCLUDED_BRANDS), "%s: no owner-excluded brand" % tag)
    return pg.evaluate("window.UWSF")


with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for w in (390, 1280):
        ctx = br.new_context(viewport={"width": w, "height": 900})
        ctx.route(re.compile(r"https://(%s)/.*" % "|".join(re.escape(h) for h in EXTERNAL)), relay)
        pg = ctx.new_page()
        for addr, src, tier, rt, town, figs in (CASES if w == 390 else CASES[:1]):
            pg.goto(BASE); pg.fill("#sfAddr", addr); pg.keyboard.press("Escape"); pg.click("#sfGo")
            tag = "%s @%d" % (addr, w)
            try:
                r = cards(pg, tag)
            except Exception as e:
                ok(False, "%s: no cards (%s)" % (tag, str(e)[:80])); continue
            ok(r["source"] == src and r["tier"] == tier and r["route"] == rt and r["town"] == town,
               "%s: %s / %s / %s / %s (got %s)" % (tag, src, tier, rt, town, json.dumps(r)))
            no_leak(pg, figs, tag)
            ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), "%s: no horizontal overflow" % tag)
            if SHOTS and addr == CASES[0][0]:
                SHOTS.mkdir(parents=True, exist_ok=True); pg.screenshot(path=str(SHOTS / ("smartform-records-%d.png" % w)), full_page=True)
        ctx.close()

    ctx = br.new_context(viewport={"width": 320, "height": 800})
    ctx.route(re.compile(r"https://(%s)/.*" % "|".join(re.escape(h) for h in EXTERNAL)), relay)
    pg = ctx.new_page()
    # non-residential -> manual
    pg.goto(BASE); pg.fill("#sfAddr", "19 Summer St, Bridgewater, MA"); pg.keyboard.press("Escape"); pg.click("#sfGo")
    pg.wait_for_selector("#sfManual:not([hidden])", timeout=30000)
    ok("non-residential" in pg.inner_text("#sfManualWhy"), "store parcel -> manual fallback (non-residential)")
    pg.select_option("#sfSize", "gt3500"); pg.click("#sfManual button[type=submit]")
    r = cards(pg, "manual / no solar @320")
    ok(r["source"] == "answers" and r["tier"] == "best" and r["route"] == "new" and r["town"] == "bridgewater", "manual: over 3,500 sq ft, no solar -> best / new / bridgewater (%s)" % json.dumps(r))
    ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), "manual @320: no horizontal overflow")
    # missing parcel -> manual, Enphase solar
    pg.goto(BASE); pg.fill("#sfAddr", "25 Summer St, Bridgewater, MA"); pg.keyboard.press("Escape"); pg.click("#sfGo")
    pg.wait_for_selector("#sfManual:not([hidden])", timeout=30000)
    ok("couldn't find public records" in pg.inner_text("#sfManualWhy"), "address without a parcel -> manual fallback")
    pg.select_option("#sfSize", "lt1500"); pg.check("#sfManual input[name=solar][value=yes]")
    ok(pg.is_visible("#sfBrand") and pg.is_visible("#sfPanels") and pg.is_visible("#sfWatts"), "solar = yes shows brand, panels and watts")
    pg.select_option("#sfBrand", "enphase"); pg.fill("#sfPanels", "30"); pg.fill("#sfWatts", "400"); pg.click("#sfManual button[type=submit]")
    r = cards(pg, "manual / Enphase 12 kW @320")
    ok(r["route"] == "enphase" and r["tier"] == "better", "Enphase, 30 x 400 W (12 kW >= 10 kW bump), small house -> enphase / better (%s)" % json.dumps(r))
    if SHOTS:
        pg.screenshot(path=str(SHOTS / "smartform-manual-320.png"), full_page=True)
    # records path + refine with another brand -> retrofit
    pg.goto(BASE); pg.fill("#sfAddr", CASES[0][0]); pg.keyboard.press("Escape"); pg.click("#sfGo"); cards(pg, "refine base")
    pg.click("#sfRefine summary"); pg.check("#sfRefineSlot input[name=solar][value=yes]"); pg.select_option("#sfRBrand", "other2"); pg.click("#sfRefineSlot button[type=submit]")
    pg.wait_for_timeout(300); r = pg.evaluate("window.UWSF")
    ok(r["route"] == "retrofit" and r["source"] == "records", "refine: existing solar, another brand -> retrofit (FranklinWH) route (%s)" % json.dumps(r))
    ok("FranklinWH" in pg.inner_text("#sfCards"), "retrofit cards show FranklinWH")
    ctx.close(); br.close()

parcel_calls = [u for u in seen_urls if "Property_Tax_Parcels" in u]
ok(parcel_calls and not any(f.startswith("OWN") or f == "*" for u in parcel_calls for f in urllib.parse.parse_qs(urllib.parse.urlparse(u).query).get("outFields", ["*"])[0].split(",")), "no owner field is ever requested (%d parcel calls)" % len(parcel_calls))
ok(not any("solar.googleapis.com" in u for u in seen_urls), "Google Solar layer is OFF (no key): never called")
print("\n%d failure(s)" % len(fails))
sys.exit(1 if fails else 0)
