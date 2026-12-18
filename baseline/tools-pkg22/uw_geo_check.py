"""uw-geo-check: autocomplete + use-my-location behaviour with a mocked provider (and with the provider down)."""
import sys, json, pathlib, http.server, threading, functools
from playwright.sync_api import sync_playwright
root = pathlib.Path(sys.argv[1]).resolve()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(root)))
threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = "http://127.0.0.1:%d/" % srv.server_address[1]
F = lambda **p: {"type": "Feature", "properties": dict(countrycode="US", state="Massachusetts", **p)}
SEARCH = {"features": [F(housenumber="12", street="Main Street", city="Medford", postcode="02155", type="house"),
                       F(housenumber="12", street="Main Street", city="Malden", postcode="02148", type="house"),
                       F(name="Main Street", city="Melrose", postcode="02176", type="street"),
                       {"type": "Feature", "properties": dict(countrycode="US", state="New Hampshire", housenumber="12", street="Main St", city="Nashua")}]}
# MassGIS statewide suggest (primary source since GG functional test #2): the mock answers like the real service,
# including decoys (other streets / other towns) that the site must filter out.
import urllib.parse as _uq
MG_DB = ["12 MAIN STREET, MEDFORD, MA, 02155", "12 MAIN STREET, MALDEN, MA, 02148", "12 MAIN ST, MELROSE, MA, 02176", "12 MAPLE ST, MEDFORD, MA, 02155",
         "95 VERNON ST, ABINGTON, MA, 02351", "95 VERNON ST, AGAWAM, MA, 01001", "95 MOUNT VERNON ST, BRIGHTON, MA, 02135", "95 VERMONT ST, BROCKTON, MA, 02301"]
def fresh(pg):
    """A first visit: the planner is saved per browser tab since pkg22, so clear that before each fresh-visit check."""
    pg.goto(URL + "index.html"); pg.evaluate("sessionStorage.clear()"); pg.goto(URL + "index.html"); pg.wait_for_timeout(300)

def mg_suggest(route):
    q = _uq.parse_qs(_uq.urlparse(route.request.url).query).get("text", [""])[0].upper()
    num = q.split()[0] if q else ""
    out = [s for s in MG_DB if s.startswith(num + " ")]
    route.fulfill(json={"suggestions": [{"text": s, "magicKey": "k%d" % i, "isCollection": False} for i, s in enumerate(out)]}, headers={"access-control-allow-origin": "*"})
def mg_find(route):
    route.fulfill(json={"candidates": [{"address": "X", "score": 100, "location": {"x": -71.1, "y": 42.4}}]}, headers={"access-control-allow-origin": "*"})
def mock_mg(ctx):
    ctx.route("https://arcgisserver.digital.mass.gov/**/suggest**", mg_suggest)
    ctx.route("https://arcgisserver.digital.mass.gov/**/findAddressCandidates**", mg_find)
    # since pkg22 "Use my location" asks MassGIS first (Photon is the backup)
    ctx.route("https://arcgisserver.digital.mass.gov/**/reverseGeocode**", lambda r: r.fulfill(json={"address": {"Address": "22 BAY RD", "City": "DEDHAM", "Postal": "02026"}}, headers={"access-control-allow-origin": "*"}))
REV = {"features": [F(housenumber="22", street="Bay Road", city="Dedham", postcode="02026", type="house")]}
fails = []
def ok(c, w):
    print(("  ok   " if c else "  FAIL ") + w); (None if c else fails.append(w))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for w in (390, 1280):
        print("== width", w)
        ctx = b.new_context(viewport={"width": w, "height": 860}, geolocation={"latitude": 42.2418, "longitude": -71.1662}, permissions=["geolocation"])
        ctx.route("https://photon.komoot.io/api/**", lambda r: r.fulfill(json=SEARCH))
        ctx.route("https://photon.komoot.io/reverse**", lambda r: r.fulfill(json=REV))
        mock_mg(ctx)
        pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        fresh(pg)
        pg.click("#addr"); pg.keyboard.type("12 Main", delay=30); pg.wait_for_timeout(600)
        opts = pg.locator("#addr-ac .ac-opt")
        ok(opts.count() == 3, "suggestions appear as you type, only the typed street (12 Maple filtered out) (%d)" % opts.count())
        ok("MassGIS" in pg.inner_text("#addr-ac"), "suggestions come from the state's address database (MassGIS), credited")
        ok(pg.get_attribute("#addr", "aria-expanded") == "true", "combobox announces the open list")
        h = opts.first.bounding_box()["height"]; ok(h >= 44, "suggestion rows are 44px+ tap targets (%.0f)" % h)
        pg.keyboard.press("ArrowDown"); pg.keyboard.press("ArrowDown")
        ok(pg.get_attribute("#addr", "aria-activedescendant") == "addr-ac-1", "arrow keys move through suggestions")
        pg.keyboard.press("Enter"); pg.wait_for_timeout(400)
        ok(pg.input_value("#addr") == "12 Main Street, Malden, MA 02148", "Enter picks the full address (%r)" % pg.input_value("#addr"))
        ok(pg.is_visible('.pl-s[data-s="2"]'), "picking a full address goes straight to the answer")
        ok(pg.get_attribute("#eligNow", "data-variant") == "A" and "Malden" in pg.inner_text("#eligNow"), "answer uses the picked town (Malden)")
        # use my location (final section field)
        fresh(pg)
        btn = pg.locator(".hero .geo-btn")
        ok(btn.is_visible(), "'Use my location' sits next to the address field")
        btn.click(); pg.wait_for_timeout(150)
        ok(pg.locator(".hero .geo-msg").get_attribute("data-tone") == "busy" and "Finding" in btn.inner_text(), "location shows a visible 'finding' state right after the click")
        pg.wait_for_timeout(1100)
        ok(pg.locator(".hero .geo-msg").get_attribute("data-tone") == "ok", "location result shown as a success box")
        ok(pg.input_value("#addr") == "22 Bay Rd, Dedham, MA 02026", "location fills the address (%r)" % pg.input_value("#addr"))
        ok("22 Bay Rd" in pg.locator(".hero .geo-msg").inner_text(), "location tells the visitor what it found (%r)" % pg.locator(".hero .geo-msg").inner_text())
        # GG functional test #2: '95 Vernon St, Brockton' must never offer other streets or other towns
        fresh(pg)
        pg.click("#addr"); pg.keyboard.type("95 Vernon St, Brockton", delay=20); pg.wait_for_timeout(900)
        ok(pg.locator("#addr-ac .ac-opt").count() == 0, "no wrong street or town offered for 95 Vernon St, Brockton (%d)" % pg.locator("#addr-ac .ac-opt").count())
        ok(pg.locator("#addr-ac .ac-none").is_visible(), "says plainly there is no exact match, and the typed address still works")
        pg.fill("#addr", ""); pg.keyboard.type("95 Vernon St", delay=20); pg.wait_for_timeout(900)
        labs = [x.inner_text() for x in pg.locator("#addr-ac .ac-opt b").all()]
        ok(len(labs) == 2 and all(l.startswith("95 Vernon St") for l in labs), "street-only search lists only Vernon St (not Mount Vernon or Vermont) %s" % labs)
        # GG #3: Escape closes, and the open list never covers the button on phones
        if w < 600:
            bb = pg.locator("#addr-ac").bounding_box(); sb = pg.locator("#s1 button[type=submit]").bounding_box()
            ok(bb["y"] + bb["height"] <= sb["y"] + 1, "phone: the open list pushes the button down instead of covering it")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(500)
        ok(pg.locator("#addr-ac").is_hidden(), "Escape closes the list")
        pg.keyboard.type(" ", delay=10); pg.keyboard.press("Escape"); pg.wait_for_timeout(900)
        ok(pg.locator("#addr-ac").is_hidden(), "Escape also cancels a search still on its way (list stays closed)")
        ok(not errs, "no script errors %s" % errs[:2]); ctx.close()
    # slow provider: the answer arrives after the visitor has moved on -> the list must stay closed
    import time as _t
    ctx = b.new_context(viewport={"width": 390, "height": 860})
    ctx.route("https://photon.komoot.io/api/**", lambda r: r.fulfill(json=SEARCH)); mock_mg(ctx)
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    fresh(pg)
    pg.click("#addr"); pg.keyboard.type("12 Main", delay=20)
    pg.locator("#addr").blur(); pg.wait_for_timeout(1200)   # the debounced search fires and answers AFTER the blur
    ok(pg.locator("#addr-ac").is_hidden() and pg.get_attribute("#addr", "aria-expanded") != "true", "late suggestions never re-open the list after focus moved on (it would cover the next button)")
    ok(not errs, "no script errors %s" % errs[:2]); ctx.close()
    # MassGIS down: Photon fallback still suggests (filtered to the typed street)
    ctx = b.new_context(viewport={"width": 390, "height": 860})
    ctx.route("https://photon.komoot.io/api/**", lambda r: r.fulfill(json=SEARCH)); ctx.route("https://arcgisserver.digital.mass.gov/**", lambda r: r.abort())
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    fresh(pg); pg.click("#addr"); pg.keyboard.type("12 Main", delay=20); pg.wait_for_timeout(900)
    ok(pg.locator("#addr-ac .ac-opt").count() == 3 and "OpenStreetMap" in pg.inner_text("#addr-ac"), "MassGIS down: falls back to the second source (%d)" % pg.locator("#addr-ac .ac-opt").count())
    ok(not errs, "no script errors %s" % errs[:2]); ctx.close()
    # declined permission + provider down
    ctx = b.new_context(viewport={"width": 390, "height": 860})
    ctx.route("https://photon.komoot.io/**", lambda r: r.abort()); ctx.route("https://arcgisserver.digital.mass.gov/**", lambda r: r.abort())
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    fresh(pg)
    pg.click("#addr"); pg.keyboard.type("12 Main St, Medford", delay=20); pg.wait_for_timeout(700)
    ok(pg.locator("#addr-ac .ac-opt").count() == 0, "provider down: no list, field still works")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(300); ok(pg.is_visible('.pl-s[data-s="2"]'), "provider down: typed address still gets its answer")
    fresh(pg); pg.locator(".hero .geo-btn").click(); pg.wait_for_timeout(800)
    ok("type" in pg.locator(".hero .geo-msg").inner_text().lower(), "declined location: friendly fallback (%r)" % pg.locator(".hero .geo-msg").inner_text())
    ok(not errs, "no script errors %s" % errs[:2]); ctx.close(); b.close()
srv.shutdown(); print("RESULT:", "CLEAN" if not fails else "%d FAIL" % len(fails)); sys.exit(1 if fails else 0)
