#!/usr/bin/env python3
"""uw_calc_check.py - battery calculator test, run against a FAKE fixture database.

Usage: python3 tools/uw_calc_check.py
Builds a PREVIEW of the site with GG's equipment database and the calculator switched on (UW_LOADS_PREVIEW=1)
into a temp package, tests it, then rebuilds the normal site. Exit 0 = CLEAN.
Checks: no internal value (price/cost/margin) in any built file; skip-everything still gives options
and captures a lead; a full path sends structured data; mobile required, address optional;
partial capture on mobile; no horizontal scroll at 320/390/1440; the calculator is absent from the
normal build.
"""
import functools, http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading
from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SITE / "src"))
import equipment as EQ
fails = []


def ok(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def build(env_extra, pkg):
    env = dict(os.environ, **env_extra)
    subprocess.run([sys.executable, "build_pages.py"], cwd=SITE / "src", env=env, check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, "tools/package.py", "out", str(pkg)], cwd=SITE, check=True, stdout=subprocess.DEVNULL)


def main():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="uwcalc-", dir=str(SITE)))
    pkg = tmp / "pkg"
    try:
        build({"UW_LOADS_PREVIEW": "1"}, pkg)
        secrets = EQ.secrets()
        ok(len(secrets) > 10, "leak list built from GG's internal prices (%d values)" % len(secrets))
        leaks = [(str(p.relative_to(pkg)), s) for p in pkg.rglob("*") if p.is_file() and p.suffix in (".html", ".js", ".json", ".css", ".md", ".txt")
                 for s in secrets if s in p.read_text(errors="ignore")]
        ok(not leaks, "no internal price/cost/margin value in any built file %s" % (leaks[:3] or ""))

        class Q(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a): pass
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(pkg)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        url = "http://127.0.0.1:%d/index.html" % srv.server_port
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
            errs = []
            pg = b.new_page(viewport={"width": 390, "height": 844})
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url)
            ok(pg.locator("#battery-calculator").count() == 1, "calculator renders when a database is present")
            ok("$" not in pg.locator("#battery-calculator").inner_text() and "$" not in pg.locator("#batteries").inner_text(), "no dollar sign in the calculator or the comparison")
            _brands = [t.split()[0] for t in pg.locator("#batteries tbody th").all_inner_texts()]
            ok(len(_brands) == len(EQ.ORDER) and all(b in EQ.ALLOWED_BRANDS for b in _brands), "comparison shows only the owner's five brands: %s" % sorted(set(_brands)))
            ok("byd" not in pg.inner_text("#batteries").lower() and "byd" not in pg.evaluate("JSON.stringify(window.UWCALC ? UWCALC.data() : {})").lower(), "BYD is out of the comparison and the calculator (owner ruling 17/12)")
            _page = pg.content()
            ok(not [x for x in EQ.OWNER_EXCLUDED_BRANDS if x in _page], "no owner-excluded brand anywhere in the preview page (BYD, SolarEdge, Generac, sonnen, Qcells)")
            # Path A: skip everything straight to options
            pg.click("#calcNow")
            ok(pg.locator(".calc-opt").count() == 3, "skip-everything still shows Good/Better/Best")
            ok("essentials" in pg.inner_text("#calcSum"), "skip-everything explains the assumed essentials")
            d = pg.evaluate("UWCALC.data()")
            ok(d["keep_running_assumed"] and d["hours_assumed"] and d["need_kwh"] > 0, "assumptions are flagged in the lead data")
            pg.click("#calcForm button[type=submit]")
            ok(pg.locator("#calcForm .ferr").count() >= 1 and pg.is_hidden("#calcDone"), "send without mobile shows an error, nothing sent")
            pg.fill("#calcMob", "7815550123"); pg.locator("#calcMob").blur()
            ok(pg.evaluate("UW.lastCalcLead && UW.lastCalcLead.kind") == "battery_calc_partial", "partial lead captured on a valid mobile")
            pg.click("#calcForm button[type=submit]")
            lead = pg.evaluate("UW.lastCalcLead")
            ok(lead["kind"] == "battery_calc" and lead["battery_calc"]["recommendation"], "lead sent with the recommendation")
            ok(pg.is_visible("#calcDone"), "success confirmation shown")
            # Path B: full answers on a fresh page
            pg.goto(url)
            pg.click('[data-calc="solar"][data-v="8-12"]'); pg.wait_for_timeout(300)
            for v in ("heat", "well", "fridge"):
                pg.click('[data-calc="keep"][data-v="%s"]' % v)
            pg.click("#calcNext")
            pg.click('[data-calc="hours"][data-v="72"]'); pg.wait_for_timeout(300)
            pg.select_option("#calcInv", "other"); pg.click('[data-calc="gen"][data-v="yes"]'); pg.fill("#calcPanelW", "400"); pg.fill("#calcPanelN", "24")
            pg.click("#calcNext")
            d = pg.evaluate("UWCALC.data()")
            ok(d["solar_size"] == "8-12" and sorted(d["keep_running"]) == ["fridge", "heat", "well"] and d["hours"] == 72, "answers captured exactly")
            ok(d["existing"] == {"inverter": "other", "generator": "yes", "panel_watts": 400, "panel_count": 24}, "existing equipment captured")
            ok(abs(d["need_kwh"] - 22.5) < 0.05, "need = (4+2+1.5) kWh/day x 3 days = 22.5 kWh (got %s)" % d["need_kwh"])
            r = {o["tier"]: o for o in d["recommendation"]}
            ok(r["good"]["id"] == "tesla-pw3" and r["better"]["id"] == "franklin-apower2" and r["best"]["units"] == 2, "other inverter -> interim five-brand route: Tesla PW3 / FranklinWH x1 / FranklinWH x2")
            ok(d["recommended_tier"] == "best" and not r["better"]["covers_need"], "22.5 kWh need -> Best (30 kWh) is the one that fits")
            pg.click("#calcEdit"); pg.click("#calcNext"); pg.click("#calcNext"); pg.click("#calcNext")
            pg.select_option("#calcInv", "enphase"); pg.click("#calcNext")
            ok(pg.evaluate("UWCALC.data().recommendation[0].id") == "enphase-5p", "existing Enphase -> stays in family (IQ Battery 5P x2 for Good)")
            pg.fill("#calcAddr", "Main Street"); pg.fill("#calcMob", "(781) 555-0123")
            pg.click("#calcForm button[type=submit]")
            ok(pg.is_hidden("#calcDone"), "an address without a house number is caught (address is optional, but checked when given)")
            ok(not errs, "no script errors %s" % errs[:2])
            for w in (320, 390, 1440):
                pg.set_viewport_size({"width": w, "height": 900}); pg.goto(url); pg.click("#calcNow")
                sw = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
                ok(sw <= 0, "no horizontal scroll at %d (result screen)" % w)
            b.close()
        srv.shutdown()
    finally:
        build({}, tmp / "plain")
        ok("battery-calculator" not in (tmp / "plain" / "index.html").read_text(), "normal build: calculator OFF without data/equipment.json")
        shutil.rmtree(tmp, ignore_errors=True)
    print("RESULT: " + ("CLEAN" if not fails else "%d FAILED" % len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
