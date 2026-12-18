"""Performs real touch swipes on every phone carousel (raw touch events: a quick flick, then
the browser's own momentum and snap), saves a frame sequence of the first swipe of each, and measures the motion:
frames, largest frame-to-frame step, whether it comes to rest on a card edge, and the dissolve state at rest.
Usage: python3 tools/carousel_motion.py OUT SHOTS"""
import http.server, threading, functools, sys, pathlib, json, time
from playwright.sync_api import sync_playwright

OUT, SHOTS = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); SHOTS.mkdir(parents=True, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/index.html" % srv.server_address[1]
TRACK = """(id) => { const r = document.getElementById(id), xs = window.__xs = [], t0 = performance.now();
  (function f() { xs.push(Math.round(r.scrollLeft * 10) / 10); if (performance.now() - t0 < 1600) requestAnimationFrame(f); })(); }"""
REST = """(id) => { const r = document.getElementById(id), rl = r.getBoundingClientRect().left + parseFloat(getComputedStyle(r).scrollPaddingLeft || 20);
  const max = r.scrollWidth - r.clientWidth;
  const snapped = [...r.children].some(c => Math.abs(c.getBoundingClientRect().left - rl) < 2) || Math.abs(r.scrollLeft - max) < 2 || r.scrollLeft < 2;
  return {x: Math.round(r.scrollLeft), snapped, fl: getComputedStyle(r).getPropertyValue('--fl').trim(), fr: getComputedStyle(r).getPropertyValue('--fr').trim()}; }"""
report, ok = {}, True
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg = ctx.new_page(); pg.goto(URL); pg.wait_for_load_state("networkidle")
    pg.add_style_tag(content=".ribbon{display:none!important}")
    cdp = ctx.new_cdp_session(pg)
    for rid in ("rail-brands", "rail-programs", "rail-cities"):   # V2.1: seasons are tabs, process is a vertical list
        pg.evaluate("(id) => window.scrollBy(0, document.getElementById(id).getBoundingClientRect().top - 220)", rid)
        pg.wait_for_timeout(500)
        box = pg.evaluate("(id) => { const b = document.getElementById(id).getBoundingClientRect(); return [b.left + b.width * 0.75, b.top + Math.min(b.height / 2, 90)]; }", rid)
        runs = []
        for k, dx in enumerate((-240, -240, 240)):
            pg.evaluate(TRACK, rid)
            x, y = (box[0], box[1]) if dx < 0 else (box[0] - 200, box[1])
            cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
            for i in range(1, 9):   # a quick flick: 8 moves, 16 ms apart, then release (momentum + snap follow)
                cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x + dx * i / 8, "y": y}]}); time.sleep(0.016)
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            if k == 0:
                clip = pg.evaluate("(id) => { const b = document.getElementById(id).parentNode.getBoundingClientRect(); return {x: 0, y: Math.max(0, b.top - 8), width: 390, height: Math.min(b.height + 16, 560)}; }", rid)
                for f in range(6):
                    pg.screenshot(path=str(SHOTS / ("frame-%s-%d.png" % (rid, f))), clip=clip); pg.wait_for_timeout(80)
            pg.wait_for_timeout(1700); xs = pg.evaluate("window.__xs")
            steps = [abs(xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
            runs.append({"dx": dx, "frames": len(xs), "max_step": max(steps) if steps else 0, "moved": xs[-1] != xs[0], "rest": pg.evaluate(REST, rid)})
        report[rid] = runs
        # each swipe either moves and rests on a card edge, or was already at the end it pushes toward (no bounce, no drift)
        good = all(r["rest"]["snapped"] and (r["moved"] or (r["dx"] < 0 and r["rest"]["fr"] == "0px") or (r["dx"] > 0 and r["rest"]["fl"] == "0px")) for r in runs)
        ok &= good
        print(("PASS " if good else "FAIL ") + rid, [(r["dx"], r["rest"]["x"], r["rest"]["snapped"], r["rest"]["fl"], r["rest"]["fr"], r["max_step"]) for r in runs])
    ctx.close(); b.close()
json.dump(report, open(SHOTS / "carousel-motion.json", "w"), indent=1)
print("CAROUSEL MOTION", "PASS" if ok else "FAIL")
srv.shutdown()
sys.exit(0 if ok else 1)
