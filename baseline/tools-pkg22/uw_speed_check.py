#!/usr/bin/env python3
"""uw_speed_check.py - page-speed budget on an emulated mid-range phone.

Usage: python3 tools/uw_speed_check.py <package_dir> [report.md]
Exit 0 = every page within budget.

Emulation: 390x844 viewport, DPR 2.625, CPU slowed 4x, network "4G mid" (9 Mbps down,
1.5 Mbps up, 85 ms RTT) through Chrome DevTools. Cold cache for each page.
Budgets (per page, first view, before any scroll):
  weight   <= 1,600 KB transferred
  requests <= 40
  LCP      <= 2,500 ms
  CLS      <= 0.10
  images   no visible raster image (SVG is vector and exempt) decoded at more than 1.6x the pixels it is shown at (DPR-aware)
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

BUDGET = dict(weight_kb=1600, requests=40, lcp_ms=2500, cls=0.10, img_ratio=1.6)
DPR = 2.625

OBS = r"""
window.__lcp=0;window.__cls=0;
new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});
new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true});
"""

IMGS = r"""(dpr)=>[...document.images].filter(i=>{const r=i.getBoundingClientRect();return i.complete&&i.naturalWidth&&!/\.svg(\?|$)/i.test(i.currentSrc||i.src)&&r.width>0&&r.top<innerHeight&&r.bottom>0})
 .map(i=>{const r=i.getBoundingClientRect();return {src:(i.currentSrc||i.src).split('/').pop(),nat:i.naturalWidth,shown:Math.round(r.width),ratio:i.naturalWidth/(r.width*dpr)}})"""


def pages(root):
    out = []
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(".html"):
                out.append(os.path.relpath(os.path.join(d, f), root))
    return sorted(out)


def main():
    root = sys.argv[1]
    rep = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "..", "SPEED-REPORT.md")
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=root)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/" % srv.server_port
    rows, fails = [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        for rel in pages(root):
            ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=DPR,
                                is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            cdp = ctx.new_cdp_session(pg)
            cdp.send("Network.enable")
            cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 85,
                     "downloadThroughput": 9e6 / 8, "uploadThroughput": 1.5e6 / 8})
            cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            got = {"n": 0, "bytes": 0}
            cdp.on("Network.loadingFinished", lambda e: got.update(n=got["n"] + 1, bytes=got["bytes"] + e.get("encodedDataLength", 0)))
            pg.add_init_script(OBS)
            pg.goto(base + rel, wait_until="load", timeout=60000)
            pg.wait_for_timeout(1500)
            lcp, cls = pg.evaluate("[window.__lcp, window.__cls]")
            imgs = pg.evaluate(IMGS, DPR)
            r = dict(page=rel, kb=round(got["bytes"] / 1024), req=got["n"], lcp=round(lcp), cls=round(cls, 3))
            rows.append(r)
            if r["kb"] > BUDGET["weight_kb"]: fails.append((rel, "weight", "%d KB > %d KB" % (r["kb"], BUDGET["weight_kb"])))
            if r["req"] > BUDGET["requests"]: fails.append((rel, "requests", "%d > %d" % (r["req"], BUDGET["requests"])))
            if r["lcp"] > BUDGET["lcp_ms"]: fails.append((rel, "lcp", "%d ms > %d ms" % (r["lcp"], BUDGET["lcp_ms"])))
            if r["cls"] > BUDGET["cls"]: fails.append((rel, "cls", "%.3f > %.2f" % (r["cls"], BUDGET["cls"])))
            for i in imgs:
                if i["ratio"] > BUDGET["img_ratio"]:
                    fails.append((rel, "oversized-image", "%s: %dpx decoded, shown %dpx (x%.1f of need)" % (i["src"], i["nat"], i["shown"], i["ratio"])))
            print("%-40s %5d KB %3d req LCP %5d ms CLS %.3f" % (rel, r["kb"], r["req"], r["lcp"], r["cls"]), file=sys.stderr)
            ctx.close()
        b.close()
    srv.shutdown()
    L = ["# UtiliWatt speed report (mid-range phone)", "",
         "Emulation: 390x844 @%.3gx, CPU 4x slower, 4G mid (9/1.5 Mbps, 85 ms RTT), cold cache." % DPR,
         "Budgets: %d KB, %d requests, LCP %d ms, CLS %.2f, images <= %.1fx needed pixels." % (
             BUDGET["weight_kb"], BUDGET["requests"], BUDGET["lcp_ms"], BUDGET["cls"], BUDGET["img_ratio"]), "",
         "**Result: %s**" % ("CLEAN" if not fails else "%d over budget" % len(fails)), "",
         "| Page | KB | Requests | LCP ms | CLS |", "|---|---:|---:|---:|---:|"]
    L += ["| %s | %d | %d | %d | %.3f |" % (r["page"], r["kb"], r["req"], r["lcp"], r["cls"]) for r in rows]
    if fails:
        L += ["", "## Over budget", ""] + ["- %s - %s: %s" % f for f in fails]
    open(rep, "w").write("\n".join(L) + "\n")
    print("\n".join(L[-len(fails) - 1:]) if fails else "CLEAN")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
