#!/usr/bin/env python3
"""Black-viewport investigation harness (UtiliWatt).

Serves the OLD live copy (pkg21) and the NEW v2 staging build locally, drives
Chromium (Playwright, headless) through stress scenarios, captures compositor
frames with CDP Page.startScreencast plus a viewport screenshot after each step,
and measures how much of each frame is near-black (luma < 16, BT.601).

Local only: every request that is not to 127.0.0.1 is aborted (Google Fonts etc.).
Nothing is published or deployed.

Usage:  python3 tools/black_viewport.py [--quick | --report-only | --blank-control]
Outputs: docs/black-viewport/results.json, docs/black-viewport/REPORT.md,
         docs/black-viewport/frames/*.png (flagged frames only),
         docs/black-viewport/shots/*.png (overlay-probe screenshots).
Narrative sections of REPORT.md come from docs/black-viewport/notes.md if present.
"""
import asyncio, base64, io, json, os, random, socket, subprocess, sys, time
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "docs" / "black-viewport"
FRAMES = OUTDIR / "frames"
SHOTS = OUTDIR / "shots"
CHROME = "/opt/pw-browsers/chromium"

BUILDS = {
    "old": ROOT / "baseline" / "pkg21-live",
    "new": ROOT / "out" / "staging",
}
VIEWPORTS = {
    "mobile": dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3),
    "desktop": dict(viewport={"width": 1440, "height": 900}),
}
BLACK_LUMA = 16          # true near-black
DARK_LUMA = 40           # dark (brand navy ~33 counts as dark, not black)
FLAG_FRACTION = 0.60     # a frame is flagged if >= 60% near-black
MAX_FRAMES = 900
MAX_SAVED_PER_RUN = 6
RNG = random.Random(20261218)

# --------------------------------------------------------------- analysis
def analyse_png_bytes(data):
    im = Image.open(io.BytesIO(data)).convert("L")  # PIL "L" = ITU-R 601 luma
    w, h = im.size
    if w > 260:
        im = im.resize((max(1, w // 3), max(1, h // 3)), Image.NEAREST)
    a = np.asarray(im, dtype=np.uint8)
    n = a.size
    black = float((a < BLACK_LUMA).sum()) / n
    dark = float((a < DARK_LUMA).sum()) / n
    # largest contiguous near-black horizontal band (rows that are >= 90% black)
    rows = (a < BLACK_LUMA).mean(axis=1) >= 0.9
    best = cur = 0
    for r in rows:
        cur = cur + 1 if r else 0
        best = max(best, cur)
    return {
        "black": round(black, 4),
        "dark": round(dark, 4),
        "band": round(best / a.shape[0], 4),
        "mean": round(float(a.mean()), 1),
        "std": round(float(a.std()), 1),
    }


class Recorder:
    """Collects screencast frames + step screenshots for one run."""

    def __init__(self, run_id):
        self.run_id = run_id
        self.frames = []      # (t, bytes)
        self.shots = []       # (label, bytes)
        self.cdp = None
        self.t0 = time.time()

    async def start(self, cdp, vp):
        self.cdp = cdp

        def on_frame(ev):
            if len(self.frames) < MAX_FRAMES:
                self.frames.append((round(time.time() - self.t0, 3), base64.b64decode(ev["data"])))
            asyncio.ensure_future(_safe(cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})))

        cdp.on("Page.screencastFrame", on_frame)
        await cdp.send("Page.startScreencast", {
            "format": "png", "everyNthFrame": 1,
            "maxWidth": vp["viewport"]["width"], "maxHeight": vp["viewport"]["height"],
        })

    async def stop(self):
        await _safe(self.cdp.send("Page.stopScreencast"))

    async def shot(self, page, label):
        try:
            b = await page.screenshot(scale="css", timeout=8000)
            self.shots.append((label, b))
        except Exception as e:  # screenshot failure itself is a data point
            self.shots.append((label + " [screenshot failed: %s]" % str(e)[:80], None))

    def summarise(self):
        flagged, maxb, maxd, maxband, uniform = [], 0.0, 0.0, 0.0, 0
        saved = dark_saved = dark_heavy = 0
        for kind, items in (("frame", self.frames), ("shot", self.shots)):
            for i, (tag, data) in enumerate(items):
                if data is None:
                    continue
                try:
                    m = analyse_png_bytes(data)
                except Exception:
                    continue
                maxb, maxd, maxband = max(maxb, m["black"]), max(maxd, m["dark"]), max(maxband, m["band"])
                if m["std"] < 1.5:
                    uniform += 1
                if m["dark"] >= FLAG_FRACTION:
                    dark_heavy += 1
                    if dark_saved < 1 and self.run_id.startswith("default_") and m["black"] < FLAG_FRACTION:
                        Image.open(io.BytesIO(data)).save(FRAMES / ("%s_DARKNAVY_%s%03d.png" % (self.run_id, kind, i)))
                        dark_saved += 1
                if m["black"] >= FLAG_FRACTION:
                    name = None
                    if saved < MAX_SAVED_PER_RUN:
                        name = "%s_%s%03d.png" % (self.run_id, kind, i)
                        Image.open(io.BytesIO(data)).save(FRAMES / name)
                        saved += 1
                    flagged.append({"kind": kind, "index": i, "tag": tag, "file": name, **m})
        return {
            "frames": len(self.frames), "shots": len([s for s in self.shots if s[1] is not None]),
            "max_black": round(maxb, 4), "max_dark": round(maxd, 4), "max_black_band": round(maxband, 4),
            "uniform_frames": uniform, "dark_heavy_frames": dark_heavy, "flagged": flagged,
        }


async def _safe(coro):
    try:
        return await coro
    except Exception as e:
        return {"error": str(e)[:200]}

# --------------------------------------------------------------- page helpers
async def page_height(page):
    return await page.evaluate("Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)")

async def wheel_burst(page, dy, n, wait=0):
    for _ in range(n):
        await page.mouse.wheel(0, dy)
        if wait:
            await page.wait_for_timeout(wait)

async def touch_fling(cdp, vp, distance, speed=6000):
    w, h = vp["viewport"]["width"], vp["viewport"]["height"]
    await _safe(cdp.send("Input.synthesizeScrollGesture", {
        "x": w // 2, "y": h // 2, "yDistance": distance, "speed": speed,
        "gestureSourceType": "touch", "repeatCount": 0}))

STATE_JS = r"""() => {
  const vw = innerWidth, vh = innerHeight;
  const L = c => { const m = c && c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number);
    return {l: Math.round(0.299*p[0]+0.587*p[1]+0.114*p[2]), a: p.length > 3 ? p[3] : 1}; };
  const d = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).join('.') : '');
  const vis = [];
  for (const e of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(e);
    if (cs.position !== 'fixed') continue;
    const r = e.getBoundingClientRect();
    if (r.width * r.height < 0.5 * vw * vh) continue;
    vis.push({el: d(e), display: cs.display, visibility: cs.visibility, opacity: cs.opacity,
      hidden: e.hidden, bg: cs.backgroundColor, luma: L(cs.backgroundColor)});
  }
  const c = document.elementFromPoint(vw/2, vh/2);
  return {scrollY: Math.round(scrollY), htmlClass: document.documentElement.className,
    htmlOverflow: getComputedStyle(document.documentElement).overflow,
    bodyOverflow: getComputedStyle(document.body).overflow,
    visibility: document.visibilityState, center: c ? d(c) : null, bigFixed: vis,
    ps: window.__ps || [], vw, vh};
}"""

STATIC_JS = r"""() => {
  const vw = innerWidth, vh = innerHeight, VA = vw * vh;
  const L = c => { const m = c && c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number);
    return {l: Math.round(0.299*p[0]+0.587*p[1]+0.114*p[2]), a: p.length > 3 ? p[3] : 1}; };
  const d = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0,3).join('.') : '');
  const out = {viewport: [vw, vh], fixed_sticky: [], will_change: [], transform: [], filter: [], backdrop_filter: [],
    mix_blend: [], big_transformed_layers: [], dark_overlays: [], dark_large_inflow: [], counts: {}};
  const all = document.querySelectorAll('body *');
  out.counts.elements = all.length;
  for (const e of all) {
    if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') continue;
    const cs = getComputedStyle(e), r = e.getBoundingClientRect();
    const base = {el: d(e), w: Math.round(r.width), h: Math.round(r.height), display: cs.display,
      visibility: cs.visibility, opacity: cs.opacity, hiddenAttr: e.hidden, z: cs.zIndex};
    if (cs.position === 'fixed' || cs.position === 'sticky')
      out.fixed_sticky.push({...base, position: cs.position, bg: cs.backgroundColor, transition: cs.transition.slice(0, 120)});
    if (cs.willChange !== 'auto') out.will_change.push({...base, will_change: cs.willChange});
    if (cs.transform !== 'none') out.transform.push({...base, transform: cs.transform.slice(0, 60)});
    if (cs.filter !== 'none') out.filter.push({...base, filter: cs.filter});
    const bf = cs.backdropFilter || cs.webkitBackdropFilter;
    if (bf && bf !== 'none') out.backdrop_filter.push({...base, backdrop_filter: bf});
    if (cs.mixBlendMode !== 'normal') out.mix_blend.push({...base, mix_blend_mode: cs.mixBlendMode});
    if (cs.transform !== 'none' && r.height > 3 * vh) out.big_transformed_layers.push(base);
    const lu = L(cs.backgroundColor);
    // size: for hidden/display:none fixed elements, use the declared inset size (fixed + inset:0 covers the viewport)
    let area = r.width * r.height;
    if (lu && lu.l < 40 && lu.a > 0) {
      const fixedFull = cs.position === 'fixed' && cs.top === '0px' && cs.bottom === '0px' && cs.left === '0px' && cs.right === '0px';
      if (cs.position === 'fixed' && (area >= 0.8 * VA || fixedFull))
        out.dark_overlays.push({...base, bg: cs.backgroundColor, luma: lu.l, alpha: lu.a, inset0: fixedFull,
          currently_visible: cs.display !== 'none' && cs.visibility !== 'hidden' && +cs.opacity > 0 && area > 0});
      else if (area >= 0.8 * VA || (r.width >= 0.8 * vw && r.height >= 0.8 * vh))
        out.dark_large_inflow.push({...base, bg: cs.backgroundColor, luma: lu.l, alpha: lu.a, top: Math.round(r.top + scrollY)});
    }
  }
  out.counts.transform = out.transform.length;
  out.transform = out.transform.slice(0, 25);
  out.page_height = document.documentElement.scrollHeight;
  out.lazy_images = [...document.images].filter(i => i.loading === 'lazy').length;
  out.images = document.images.length;
  return out;
}"""

FIND_MENU_JS = r"""() => {
  const bs = [...document.querySelectorAll('button,[role=button]')].filter(b => {
    const t = ((b.getAttribute('aria-label') || '') + ' ' + b.textContent).toLowerCase();
    const r = b.getBoundingClientRect();
    return /menu/.test(t) && r.width > 0 && r.height > 0 && getComputedStyle(b).visibility !== 'hidden';
  });
  if (!bs.length) return null;
  const b = bs[0]; if (!b.id) b.id = '__bv_menu';
  return '#' + b.id;
}"""

ANCHORS_JS = r"""() => {
  const ids = [];
  for (const a of document.querySelectorAll('a[href^="#"]')) {
    const id = a.getAttribute('href').slice(1);
    if (!id || ids.includes(id)) continue;
    const t = document.getElementById(id);
    if (!t || t.closest('svg')) continue;
    ids.push(id);
  }
  for (const s of document.querySelectorAll('section[id],main[id],footer[id]'))
    if (!ids.includes(s.id)) ids.push(s.id);
  return ids.slice(0, 24);
}"""

# --------------------------------------------------------------- scenarios
async def sc_fast(page, cdp, vp, rec, ctx):
    H = await page_height(page)
    n = H // 2000 + 3
    await wheel_burst(page, 2000, n)
    await rec.shot(page, "after fast down (wheel)")
    await wheel_burst(page, -2000, n)
    await rec.shot(page, "after fast up (wheel)")
    if vp.get("has_touch"):
        await touch_fling(cdp, vp, -H, 8000)
        await rec.shot(page, "after touch fling down")
        await touch_fling(cdp, vp, H, 8000)
        await rec.shot(page, "after touch fling up")
    return {"page_height": H, "scrollY_end": await page.evaluate("scrollY")}

async def sc_extended(page, cdp, vp, rec, ctx):
    H = await page_height(page)
    ys, i = [], 0
    while await page.evaluate("scrollY + innerHeight") < H - 2 and i < 120:
        await page.mouse.wheel(0, 240)
        await page.wait_for_timeout(45)
        i += 1
        if i % 12 == 0:
            await rec.shot(page, "extended down step %d" % i)
            ys.append(await page.evaluate("scrollY"))
    await rec.shot(page, "extended bottom")
    for j in range(60):
        await page.mouse.wheel(0, -420)
        await page.wait_for_timeout(30)
    await rec.shot(page, "extended back up")
    return {"steps": i, "page_height": H, "sampled_scrollY": ys}

async def sc_direction(page, cdp, vp, rec, ctx):
    H = await page_height(page)
    await page.evaluate("y => scrollTo(0, y)", H // 2)
    await page.wait_for_timeout(200)
    for k in range(30):
        dy = 1400 if k % 2 == 0 else -1400
        await wheel_burst(page, dy, 2)
        if k % 3 == 0:
            await wheel_burst(page, -dy // 10, 3)
        if k % 10 == 9:
            await rec.shot(page, "direction burst %d" % k)
    if vp.get("has_touch"):
        for k in range(8):
            await touch_fling(cdp, vp, -900 if k % 2 == 0 else 900, 9000)
        await rec.shot(page, "after touch direction flings")
    return {"page_height": H}

async def sc_anchors(page, cdp, vp, rec, ctx):
    ids = await page.evaluate(ANCHORS_JS)
    for i, id_ in enumerate(ids):
        await page.evaluate("id => { location.hash = id }", id_)
        await page.wait_for_timeout(120 if i % 2 else 650)
        await rec.shot(page, "hash #%s" % id_)
    # click visible in-page links (desktop nav / footer)
    clicked = 0
    for id_ in ids[:8]:
        loc = page.locator('a[href="#%s"]:visible' % id_).first
        if await loc.count():
            try:
                await loc.click(timeout=1500)
                clicked += 1
                await page.wait_for_timeout(400)
                await rec.shot(page, "click #%s" % id_)
            except Exception:
                pass
    return {"anchors": ids, "clicked": clicked}

async def sc_restore(page, cdp, vp, rec, ctx):
    info = {"bfcache_not_used": []}
    base = ctx["base"]
    cdp.on("Page.backForwardCacheNotUsed", lambda ev: info["bfcache_not_used"].append(
        [r.get("reason") for r in ev.get("notRestoredExplanations", [])]))
    await page.mouse.wheel(0, 2500)
    await page.wait_for_timeout(300)
    await page.goto(base + "privacy-policy.html", wait_until="load")
    await page.wait_for_timeout(300)
    await page.go_back(wait_until="commit")
    await page.wait_for_timeout(500)
    await rec.shot(page, "after back from privacy-policy")
    info["after_back"] = await page.evaluate(STATE_JS)
    await page.go_forward(wait_until="commit")
    await page.go_back(wait_until="commit")
    await page.wait_for_timeout(300)
    await rec.shot(page, "after forward+back")
    # lifecycle freeze / resume (tab discarded-ish)
    info["freeze"] = await _safe(cdp.send("Page.setWebLifecycleState", {"state": "frozen"}))
    await asyncio.sleep(1.0)
    info["resume"] = await _safe(cdp.send("Page.setWebLifecycleState", {"state": "active"}))
    await page.wait_for_timeout(300)
    await page.mouse.wheel(0, 800)
    await page.wait_for_timeout(200)
    await rec.shot(page, "after frozen->active")
    # background / foreground via a second tab
    other = await page.context.new_page()
    await other.goto("about:blank")
    await other.bring_to_front()
    await asyncio.sleep(0.6)
    info["visibility_while_background"] = await page.evaluate("document.visibilityState")
    await page.bring_to_front()
    await page.wait_for_timeout(300)
    info["visibility_after_foreground"] = await page.evaluate("document.visibilityState")
    await other.close()
    info["focus_emulation"] = await _safe(cdp.send("Emulation.setFocusEmulationEnabled", {"enabled": True}))
    await page.mouse.wheel(0, -800)
    await page.wait_for_timeout(200)
    await rec.shot(page, "after background->foreground")
    info["final"] = await page.evaluate(STATE_JS)
    return info

async def sc_slow_media(page, cdp, vp, rec, ctx):
    # route installed before load in run_one (ctx["route"] = "slow")
    H = await page_height(page)
    await wheel_burst(page, 600, H // 600 + 2, wait=30)
    await rec.shot(page, "slow media: bottom, images pending")
    await wheel_burst(page, -900, H // 900 + 2, wait=30)
    await rec.shot(page, "slow media: top")
    await page.wait_for_timeout(2500)
    await wheel_burst(page, 1500, H // 1500 + 2)
    await rec.shot(page, "slow media: fast down after partial load")
    await page.wait_for_timeout(1500)
    await rec.shot(page, "slow media: settled")
    return {"page_height": H}

async def sc_decode(page, cdp, vp, rec, ctx):
    H = await page_height(page)
    await wheel_burst(page, 500, H // 500 + 2, wait=40)
    await rec.shot(page, "decode errors: bottom")
    await wheel_burst(page, -2000, H // 2000 + 2)
    await page.wait_for_timeout(400)
    await rec.shot(page, "decode errors: top")
    broken = await page.evaluate("[...document.images].filter(i => i.complete && i.naturalWidth === 0).length")
    return {"page_height": H, "broken_images": broken}

async def sc_memory(page, cdp, vp, rec, ctx):
    H = await page_height(page)
    res = []
    for i in range(40):
        await page.mouse.wheel(0, 500 if (i // 10) % 2 == 0 else -500)
        if i % 5 == 0:
            res.append(await _safe(cdp.send("Memory.simulatePressureNotification", {"level": "critical"})))
            await _safe(cdp.send("Memory.forciblyPurgeJavaScriptMemory"))
            await _safe(cdp.send("HeapProfiler.collectGarbage"))
        if i % 10 == 9:
            await rec.shot(page, "memory pressure step %d" % i)
        await page.wait_for_timeout(25)
    errs = [r for r in res if isinstance(r, dict) and r.get("error")]
    return {"page_height": H, "pressure_calls": len(res), "pressure_errors": errs[:2]}

async def sc_cpu(page, cdp, vp, rec, ctx):
    r = await _safe(cdp.send("Emulation.setCPUThrottlingRate", {"rate": 6}))
    H = await page_height(page)
    n = H // 2000 + 3
    await wheel_burst(page, 2000, n)
    await rec.shot(page, "cpu x6: fast down")
    await wheel_burst(page, -2000, n)
    await rec.shot(page, "cpu x6: fast up")
    await page.evaluate("y => scrollTo(0, y)", H // 2)
    for k in range(12):
        await wheel_burst(page, 1200 if k % 2 == 0 else -1200, 2)
    await rec.shot(page, "cpu x6: direction bursts")
    if vp.get("has_touch"):
        await touch_fling(cdp, vp, -H, 8000)
        await rec.shot(page, "cpu x6: touch fling")
    await _safe(cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1}))
    return {"throttle": r}

async def sc_menu(page, cdp, vp, rec, ctx):
    if not vp.get("is_mobile"):
        return {"skipped": "menu is not used at >= 1024px (both builds hide it on desktop)"}
    sel = await page.evaluate(FIND_MENU_JS)
    if not sel:
        return {"error": "menu button not found"}
    states = []
    btn = page.locator(sel)
    for k in range(10):
        await page.mouse.wheel(0, 700)
        await page.wait_for_timeout(60)
        try:
            await btn.click(timeout=2000)                      # open
        except Exception as e:
            states.append({"k": k, "click_error": str(e)[:100]})
            continue
        await page.wait_for_timeout(RNG.choice([0, 16, 60, 200]))
        await page.mouse.wheel(0, 300)                         # wheel while open (should be locked)
        if k % 3 == 0:
            await rec.shot(page, "menu open %d" % k)
        if k % 4 == 1:                                         # rapid double toggle race
            await btn.click(timeout=2000)
            await btn.click(timeout=2000)
            await page.wait_for_timeout(10)
        await btn.click(timeout=2000)                          # close
        await page.wait_for_timeout(RNG.choice([0, 30, 250]))
        await page.mouse.wheel(0, -200)
        st = await page.evaluate(STATE_JS)
        states.append({"k": k, "htmlClass": st["htmlClass"], "center": st["center"],
                       "visibleBigFixed": [b for b in st["bigFixed"] if b["display"] != "none" and b["visibility"] != "hidden" and float(b["opacity"]) > 0]})
    await page.wait_for_timeout(400)
    await rec.shot(page, "menu: after 10 cycles")
    final = await page.evaluate(STATE_JS)
    return {"menu_button": sel, "cycles": states, "final": final}

SCENARIOS = {
    "fast_scroll": sc_fast,
    "extended_scroll": sc_extended,
    "direction_changes": sc_direction,
    "anchor_jumps": sc_anchors,
    "restored_tab": sc_restore,
    "slow_media": sc_slow_media,
    "decode_errors": sc_decode,
    "memory_pressure": sc_memory,
    "cpu_throttle_x6": sc_cpu,
    "menu_fixed_layers": sc_menu,
}
VARIANT_SCENARIOS = ["fast_scroll", "direction_changes", "menu_fixed_layers", "cpu_throttle_x6"]

IMG_EXT = (".webp", ".png", ".jpg", ".jpeg", ".avif", ".gif")

def corrupt(body, ctype):
    if len(body) > 64 and RNG.random() < 0.5:
        b = bytearray(body[: len(body) // 2])           # truncated real image
        for i in range(32, len(b), 97):
            b[i] ^= 0xFF                                 # plus flipped bytes
        return bytes(b)
    return bytes(RNG.getrandbits(8) for _ in range(4096))  # pure garbage

async def install_routes(context, ctx, mode):
    ctx["routed"] = 0
    root = ctx["dir"]

    async def handler(route):
        url = route.request.url
        if not url.startswith("http://127.0.0.1"):
            ctx.setdefault("blocked_external", set()).add(url.split("/")[2])
            return await route.abort()
        path = url.split("?")[0].split("#")[0]
        if path.lower().endswith(IMG_EXT) and mode in ("slow", "decode"):
            ctx["routed"] += 1
            if mode == "slow":
                await asyncio.sleep(RNG.uniform(2.0, 4.0))
                return await _safe(route.continue_())
            rel = path.split("/", 3)[3] if path.count("/") >= 3 else ""
            f = root / rel
            body = f.read_bytes() if f.is_file() else b""
            ext = path.rsplit(".", 1)[-1].lower()
            ct = {"jpg": "image/jpeg", "jpeg": "image/jpeg"}.get(ext, "image/" + ext)
            return await _safe(route.fulfill(status=200, body=corrupt(body, ct), headers={"content-type": ct}))
        return await route.continue_()

    await context.route("**/*", handler)

# --------------------------------------------------------------- overlay probes (stuck-open tests)
async def overlay_probes(browser, build, base, ctxinfo):
    """Mobile-first tests: can a dark full-viewport layer get stuck open?"""
    out = {}
    vp = VIEWPORTS["mobile"]

    async def fresh():
        c = await browser.new_context(**vp)
        await c.add_init_script("addEventListener('pageshow', e => { (window.__ps = window.__ps || []).push(e.persisted) })")
        await install_routes(c, ctxinfo, "none")
        p = await c.new_page()
        await p.goto(base + "index.html", wait_until="load")
        await p.wait_for_timeout(300)
        return c, p

    async def snap(p, label):
        name = "probe_%s_%s.png" % (build, label)
        try:
            b = await p.screenshot(scale="css")
            (SHOTS / name).write_bytes(b)
            m = analyse_png_bytes(b)
        except Exception as e:
            name, m = None, {"error": str(e)[:100]}
        st = await p.evaluate(STATE_JS)
        return {"shot": name, "luma": m, "state": st}

    async def open_menu(p):
        sel = await p.evaluate(FIND_MENU_JS)
        if not sel:
            return None
        await p.locator(sel).click()
        await p.wait_for_timeout(300)
        return sel

    tests = {}
    # a) open menu -> programmatic anchor (hash) change
    c, p = await fresh()
    sel = await open_menu(p)
    tests["menu_then_hash"] = {"open": await snap(p, "menu_open")}
    await p.evaluate("location.hash = 'faq'")
    await p.wait_for_timeout(600)
    tests["menu_then_hash"]["after_hash"] = await snap(p, "menu_then_hash")
    await c.close()
    # b) open menu -> navigate away -> back (bfcache restore)
    c, p = await fresh()
    await open_menu(p)
    await p.goto(base + "privacy-policy.html", wait_until="load")
    await p.go_back(wait_until="commit")
    await p.wait_for_timeout(900)
    tests["menu_then_nav_back"] = await snap(p, "menu_then_back")
    await c.close()
    # c) open menu -> rotate 390x844 -> 844x390 -> 1440x900 -> 390x844
    c, p = await fresh()
    await open_menu(p)
    seq = {}
    for (w, h) in ((844, 390), (1440, 900), (390, 844)):
        await p.set_viewport_size({"width": w, "height": h})
        await p.wait_for_timeout(400)
        seq["%dx%d" % (w, h)] = await snap(p, "menu_resize_%dx%d" % (w, h))
    tests["menu_then_rotate_resize"] = seq
    await c.close()
    # d) open menu -> Escape; open menu -> scroll attempt (scroll lock)
    c, p = await fresh()
    await open_menu(p)
    y0 = await p.evaluate("scrollY")
    await p.mouse.wheel(0, 1200)
    await p.wait_for_timeout(300)
    y1 = await p.evaluate("scrollY")
    await p.keyboard.press("Escape")
    await p.wait_for_timeout(400)
    tests["menu_scroll_lock_then_escape"] = {"scrollY_before": y0, "scrollY_after_wheel_while_open": y1,
                                             "after_escape": await snap(p, "menu_escape")}
    await c.close()
    # e) open menu -> freeze/resume lifecycle while open -> close
    c, p = await fresh()
    await open_menu(p)
    cdp = await c.new_cdp_session(p)
    await _safe(cdp.send("Page.setWebLifecycleState", {"state": "frozen"}))
    await asyncio.sleep(0.8)
    await _safe(cdp.send("Page.setWebLifecycleState", {"state": "active"}))
    await p.wait_for_timeout(300)
    sel = await p.evaluate(FIND_MENU_JS)
    if sel:
        await p.locator(sel).click()
    await p.wait_for_timeout(400)
    tests["menu_frozen_then_close"] = await snap(p, "menu_frozen_close")
    await c.close()
    # f) new build: restart-confirm dialog (.dlg, dark rgba(9,40,62,.55))
    c, p = await fresh()
    has = await p.evaluate("!!document.querySelector('[data-restart]') && !!document.querySelector('.dlg')")
    if has:
        await p.evaluate("document.querySelector('[data-restart]').click()")
        await p.wait_for_timeout(300)
        r = {"open": await snap(p, "dlg_open")}
        await p.mouse.click(8, 300)                      # tap on the dark backdrop, outside the dialog card
        await p.wait_for_timeout(300)
        r["after_backdrop_tap"] = await snap(p, "dlg_after_backdrop_tap")
        await p.evaluate("location.hash = 'faq'")
        await p.wait_for_timeout(400)
        r["after_hash"] = await snap(p, "dlg_after_hash")
        await p.set_viewport_size({"width": 844, "height": 390})
        await p.wait_for_timeout(300)
        r["after_rotate"] = await snap(p, "dlg_after_rotate")
        await p.keyboard.press("Escape")
        await p.wait_for_timeout(300)
        r["after_escape"] = await snap(p, "dlg_after_escape")
        tests["restart_dialog"] = r
    else:
        tests["restart_dialog"] = {"n/a": "no [data-restart]/.dlg in this build"}
    await c.close()
    return tests

# --------------------------------------------------------------- runner
def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

async def run_one(browser, build, vpname, scen, base, variant, ctxinfo):
    vp = VIEWPORTS[vpname]
    run_id = "%s_%s_%s_%s" % (variant, build, vpname, scen)
    rec = Recorder(run_id)
    context = await browser.new_context(**vp)
    await context.add_init_script("addEventListener('pageshow', e => { (window.__ps = window.__ps || []).push(e.persisted) })")
    mode = {"slow_media": "slow", "decode_errors": "decode"}.get(scen, "none")
    await install_routes(context, ctxinfo, mode)
    page = await context.new_page()
    console_errors = []
    page.on("console", lambda m: console_errors.append(m.text[:160]) if m.type == "error" else None)
    page.on("pageerror", lambda e: console_errors.append("pageerror: " + str(e)[:160]))
    crashed = []
    page.on("crash", lambda *_: crashed.append(True))
    cdp = await context.new_cdp_session(page)
    t0 = time.time()
    detail, err = {}, None
    try:
        wait = "domcontentloaded" if mode == "slow" else "load"
        await page.goto(base + "index.html", wait_until=wait, timeout=30000)
        await rec.start(cdp, vp)
        await page.mouse.move(vp["viewport"]["width"] // 2, vp["viewport"]["height"] // 2)
        await page.wait_for_timeout(300)
        await rec.shot(page, "loaded")
        detail = await asyncio.wait_for(SCENARIOS[scen](page, cdp, vp, rec, {**ctxinfo, "base": base}), timeout=90)
        if mode != "none":
            detail["routed_requests"] = ctxinfo.get("routed", 0)
        await page.wait_for_timeout(200)
    except Exception as e:
        err = "%s: %s" % (type(e).__name__, str(e)[:300])
    finally:
        await _safe(rec.stop())
    summ = rec.summarise()
    await _safe(context.close())
    return {"variant": variant, "build": build, "viewport": vpname, "scenario": scen,
            "seconds": round(time.time() - t0, 1), "error": err, "crashed": bool(crashed),
            "console_errors": console_errors[:6], "detail": detail, **summ}


async def main(quick=False):
    for d in (OUTDIR, FRAMES, SHOTS):
        d.mkdir(parents=True, exist_ok=True)
    for f in list(FRAMES.glob("*.png")) + list(SHOTS.glob("*.png")):
        f.unlink()
    servers, bases = [], {}
    for b, d in BUILDS.items():
        port = free_port()
        servers.append(subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1",
                                         "--directory", str(d)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        bases[b] = "http://127.0.0.1:%d/" % port
    time.sleep(1.0)
    T0 = time.time()
    results = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "runs": [], "static": {}, "probes": {},
               "env": {}, "thresholds": {"black_luma": BLACK_LUMA, "dark_luma": DARK_LUMA, "flag_fraction": FLAG_FRACTION}}
    variants = [("default", [])] + ([] if quick else [("gpu_raster", ["--enable-gpu-rasterization"]),
                                                       ("disable_gpu", ["--disable-gpu"])])
    blocked = set()
    try:
        async with async_playwright() as pw:
            for vname, args in variants:
                browser = await pw.chromium.launch(executable_path=CHROME, args=args,
                                                   ignore_default_args=["--disable-back-forward-cache"])
                if vname == "default":
                    results["env"]["browser_version"] = browser.version
                    pg = await browser.new_page()
                    await pg.goto("about:blank")
                    results["env"]["webgl_renderer"] = await pg.evaluate("""() => { try { const g = document.createElement('canvas').getContext('webgl');
                        if (!g) return 'no webgl'; const x = g.getExtension('WEBGL_debug_renderer_info');
                        return x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER); } catch (e) { return String(e); } }""")
                    await pg.close()
                    for b in BUILDS:
                        ci = {"dir": BUILDS[b]}
                        results["static"][b] = {}
                        for vpn, vp in VIEWPORTS.items():
                            c = await browser.new_context(**vp)
                            await install_routes(c, ci, "none")
                            p = await c.new_page()
                            await p.goto(bases[b] + "index.html", wait_until="load")
                            top = await p.evaluate(STATIC_JS)
                            H = await page_height(p)
                            await p.evaluate("h => scrollTo(0, h)", H)
                            await p.wait_for_timeout(500)
                            bottom = await p.evaluate(STATIC_JS)
                            results["static"][b][vpn] = {"at_top": top, "at_bottom_dark_inflow": bottom["dark_large_inflow"],
                                                          "at_bottom_fixed": bottom["fixed_sticky"]}
                            await c.close()
                        try:
                            results["probes"][b] = await asyncio.wait_for(overlay_probes(browser, b, bases[b], ci), 120)
                        except Exception as ex:
                            results["probes"][b] = {"probe_error": "%s: %s" % (type(ex).__name__, str(ex)[:300])}
                        blocked |= ci.get("blocked_external", set())
                scen_list = list(SCENARIOS) if vname == "default" else VARIANT_SCENARIOS
                if quick:
                    scen_list = ["fast_scroll", "menu_fixed_layers"]
                for b in BUILDS:
                    for vpn in VIEWPORTS:
                        for s in scen_list:
                            if s == "menu_fixed_layers" and vpn == "desktop" and vname != "default":
                                continue
                            ci = {"dir": BUILDS[b]}
                            r = await run_one(browser, b, vpn, s, bases[b], vname, ci)
                            blocked |= ci.get("blocked_external", set())
                            results["runs"].append(r)
                            print("%-12s %-4s %-7s %-18s frames=%4d maxBlack=%.3f flagged=%d %s%s" % (
                                vname, b, vpn, s, r["frames"], r["max_black"], len(r["flagged"]),
                                r["seconds"], " ERR " + r["error"] if r["error"] else ""), flush=True)
                await browser.close()
    finally:
        for s in servers:
            s.terminate()
    results["env"]["blocked_external_hosts"] = sorted(blocked)
    results["env"]["total_seconds"] = round(time.time() - T0, 1)
    (OUTDIR / "results.json").write_text(json.dumps(results, indent=1, default=str))
    write_report(results)
    print("done in %.0fs" % (time.time() - T0))

# --------------------------------------------------------------- report
def write_report(R):
    notes = OUTDIR / "notes.md"
    L = []
    L.append("# Black viewport investigation (UtiliWatt)\n")
    L.append("Generated by `tools/black_viewport.py` on %s. Raw data: `results.json`. "
             "Flagged frames (if any): `frames/`. Overlay-probe screenshots: `shots/`.\n" % R["generated"])
    L.append("**No fix is claimed in this report.** It records what was tested, what reproduced and what did not.\n")
    L.append("## Environment and limitations\n")
    e = R["env"]
    L.append("- Browser: Chromium %s (Chrome for Testing), headless, Linux container, Playwright Python. Only Chromium was available: **no WebKit/Safari, no Firefox.**" % e.get("browser_version"))
    L.append("- Headless Chromium here has no real GPU. Compositing/raster run in software (SwiftShader or software compositor); "
             "`--enable-gpu-rasterization` and `--disable-gpu` were run as variants but cannot emulate a real mobile GPU, tile memory limits or driver bugs.")
    L.append("- Mobile = Chromium device emulation (390x844, DPR 3, touch, is_mobile). It is not iOS Safari and not a real phone.")
    L.append("- Both builds were served locally by `python -m http.server`. All non-local requests were aborted (blocked hosts: %s), so web fonts fall back to system fonts." % (", ".join(e.get("blocked_external_hosts", [])) or "none"))
    L.append("- Frames: CDP `Page.startScreencast` (PNG, every frame, CSS-pixel size) + a viewport screenshot after each step. "
             "Near-black = BT.601 luma < %d. A frame is flagged when >= %d%% of it is near-black. Brand navy #09283E has luma ~33, so it counts as \"dark\" (< %d) but not \"black\"."
             % (R["thresholds"]["black_luma"], int(R["thresholds"]["flag_fraction"] * 100), R["thresholds"]["dark_luma"]))
    L.append("- Screencast only delivers frames the compositor actually produced; a black flash shorter than one produced frame, or one that only exists on a physical display path, cannot be seen.")
    L.append("- Harness total run time: %ss.\n" % e.get("total_seconds"))
    L.append("- WebGL renderer reported by the default launch: `%s` (i.e. software GL, not a device GPU).\n" % e.get("webgl_renderer"))
    L.append("## Results: scenario x build x viewport\n")
    L.append("max black = highest near-black fraction in any frame or screenshot of the run; max dark = same for luma < 40; flagged = frames/screenshots >= 60% near-black.\n")
    L.append("dark-heavy = frames/screenshots where >= 60% of pixels have luma < 40 (brand navy / footer); these are NOT flagged as black but are listed because a mostly-navy screen may be what a user calls \"black\".\n")
    L.append("| variant | build | viewport | scenario | frames | shots | max black | max dark | flagged | dark-heavy | error / note |")
    L.append("|---|---|---|---|---:|---:|---:|---:|---:|---:|---|")
    for r in R["runs"]:
        note = r["error"] or (r["detail"].get("skipped", "") if isinstance(r["detail"], dict) else "")
        if r.get("crashed"):
            note = "PAGE CRASHED " + note
        L.append("| %s | %s | %s | %s | %d | %d | %.3f | %.3f | %d | %d | %s |" % (
            r["variant"], r["build"], r["viewport"], r["scenario"], r["frames"], r["shots"],
            r["max_black"], r["max_dark"], len(r["flagged"]), r.get("dark_heavy_frames", 0), (note or "")[:90].replace("|", "/")))
    fl = [(r, f) for r in R["runs"] for f in r["flagged"]]
    L.append("\nTotal flagged frames: **%d** across %d runs.\n" % (len(fl), len(R["runs"])))
    if fl:
        L.append("| run | kind | step/time | black | dark | evidence |")
        L.append("|---|---|---|---:|---:|---|")
        for r, f in fl[:40]:
            L.append("| %s/%s/%s/%s | %s | %s | %.3f | %.3f | %s |" % (r["variant"], r["build"], r["viewport"], r["scenario"],
                     f["kind"], f["tag"], f["black"], f["dark"], f["file"] or "(not saved)"))
        L.append("")
    if R.get("blank_frame_control"):
        L.append("## Control: fully uniform (blank) frames\n")
        L.append("Some runs contain a few frames that are one flat colour. This control re-runs the direction-change scenario with and without step screenshots.\n")
        L.append("| build | viewport | step screenshots | rep | frames | blank frames (luma, t, during/right after a screenshot) |")
        L.append("|---|---|---|---:|---:|---|")
        for x in R["blank_frame_control"]:
            L.append("| %s | %s | %s | %d | %d | %s |" % (x["build"], x["viewport"], "yes" if x["screenshots"] else "no", x["rep"], x["frames"],
                     ", ".join("%s @%ss %s" % (int(f["mean_luma"]), f["t"], "yes" if f["during_or_right_after_screenshot"] else "NO") for f in x["blank_frames"]) or "none"))
        L.append("")
    L.append("## Restored tab / bfcache details\n")
    for r in R["runs"]:
        if r["scenario"] == "restored_tab" and isinstance(r["detail"], dict) and "final" in r["detail"]:
            d = r["detail"]
            L.append("- %s/%s/%s: pageshow.persisted sequence=%s; bfcache not used reasons=%s; visibility while other tab in front=%s (headless does not hide the page); freeze/resume errors=%s" % (
                r["variant"], r["build"], r["viewport"], d["final"].get("ps"), d.get("bfcache_not_used") or "none reported",
                d.get("visibility_while_background"), [x for x in (d.get("freeze"), d.get("resume")) if x] or "none"))
    L.append("")
    L.append("## Static checks\n")
    for b, per in R["static"].items():
        L.append("### %s build\n" % b)
        for vpn, s in per.items():
            t = s["at_top"]
            L.append("**%s** (page height %s px, %s images, %s lazy):\n" % (vpn, t["page_height"], t["images"], t["lazy_images"]))
            L.append("- fixed/sticky: " + ("; ".join("`%s` %s z=%s %dx%d display=%s vis=%s opacity=%s bg=%s" % (
                x["el"], x["position"], x["z"], x["w"], x["h"], x["display"], x["visibility"], x["opacity"], x["bg"]) for x in t["fixed_sticky"]) or "none"))
            L.append("- will-change: " + ("; ".join("`%s` %s" % (x["el"], x["will_change"]) for x in t["will_change"]) or "none"))
            L.append("- transform: %d elements (e.g. %s)" % (t["counts"]["transform"], ", ".join("`%s`" % x["el"] for x in t["transform"][:6]) or "none"))
            L.append("- filter: " + ("; ".join("`%s` %s" % (x["el"], x["filter"]) for x in t["filter"]) or "none"))
            L.append("- backdrop-filter: " + ("; ".join("`%s` %s" % (x["el"], x["backdrop_filter"]) for x in t["backdrop_filter"]) or "none"))
            L.append("- mix-blend-mode: " + ("; ".join("`%s` %s" % (x["el"], x["mix_blend_mode"]) for x in t["mix_blend"]) or "none"))
            L.append("- transformed layers taller than 3x viewport: " + (", ".join("`%s` (%dpx)" % (x["el"], x["h"]) for x in t["big_transformed_layers"]) or "none"))
            L.append("- dark full-viewport fixed overlays (bg luma < 40): " + ("; ".join("`%s` bg=%s luma=%s alpha=%s display=%s opacity=%s visible-now=%s" % (
                x["el"], x["bg"], x["luma"], x["alpha"], x["display"], x["opacity"], x["currently_visible"]) for x in t["dark_overlays"]) or "none"))
            L.append("- dark in-flow blocks >= 80% of viewport: " + ("; ".join("`%s` bg=%s luma=%s %dx%d at y=%s" % (
                x["el"], x["bg"], x["luma"], x["w"], x["h"], x["top"]) for x in (t["dark_large_inflow"] + s["at_bottom_dark_inflow"])[:8]) or "none"))
            L.append("")
    L.append("## Overlay stuck-open probes (mobile 390x844)\n")
    for b, tests in R["probes"].items():
        L.append("### %s build\n" % b)
        def fmt(x):
            if not isinstance(x, dict) or "state" not in x:
                return json.dumps(x)[:200]
            st, m = x["state"], x["luma"]
            vis = [f["el"] for f in st["bigFixed"] if f["display"] != "none" and f["visibility"] != "hidden" and float(f["opacity"] or 0) > 0]
            return "shot `%s`, black=%s dark=%s mean=%s; html class=`%s` overflow=%s; visible big fixed layers=%s; centre element=`%s`; pageshow persisted=%s" % (
                x["shot"], m.get("black"), m.get("dark"), m.get("mean"), st["htmlClass"], st["htmlOverflow"], vis or "none", st["center"], st["ps"])
        for name, v in tests.items():
            if isinstance(v, dict) and "state" not in v and not any(k == "n/a" for k in v):
                for sub, x in v.items():
                    L.append("- **%s / %s**: %s" % (name, sub, fmt(x) if isinstance(x, dict) else x))
            else:
                L.append("- **%s**: %s" % (name, fmt(v)))
        L.append("")
    if notes.exists():
        L.append(notes.read_text())
    (OUTDIR / "REPORT.md").write_text("\n".join(L) + "\n")


async def blank_frame_control():
    """Control experiment: are the fully uniform (all-white) frames real, or caused by page.screenshot()?
    Runs the direction-change scenario with and without step screenshots and records when blank frames occur."""
    out = []
    async with async_playwright() as pw:
        br = await pw.chromium.launch(executable_path=CHROME)
        for b, d in BUILDS.items():
            port = free_port()
            srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(d)],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(0.8)
            try:
                for vpn, vp in VIEWPORTS.items():
                    for shots in (True, False):
                        for rep in range(2):
                            c = await br.new_context(**vp)
                            await install_routes(c, {"dir": d}, "none")
                            p = await c.new_page()
                            cdp = await c.new_cdp_session(p)
                            await p.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
                            rec = Recorder("ctl")
                            windows = []
                            orig = rec.shot
                            async def tshot(page, label, orig=orig, rec=rec, windows=windows, shots=shots):
                                if not shots:
                                    return
                                a = time.time() - rec.t0
                                await orig(page, label)
                                windows.append((round(a, 3), round(time.time() - rec.t0, 3)))
                            rec.shot = tshot
                            await rec.start(cdp, vp)
                            await p.mouse.move(100, 100)
                            await sc_direction(p, cdp, vp, rec, {})
                            await rec.stop()
                            blank = []
                            for i, (t, data) in enumerate(rec.frames):
                                m = analyse_png_bytes(data)
                                if m["std"] < 1.5:
                                    near = any(w0 - 0.01 <= t <= w1 + 0.06 for w0, w1 in windows)
                                    blank.append({"frame": i, "t": t, "mean_luma": m["mean"], "during_or_right_after_screenshot": near})
                            out.append({"build": b, "viewport": vpn, "screenshots": shots, "rep": rep,
                                        "frames": len(rec.frames), "blank_frames": blank, "screenshot_windows": windows})
                            print(out[-1]["build"], vpn, "shots" if shots else "noshots", rep, len(rec.frames), blank, flush=True)
                            await c.close()
            finally:
                srv.terminate()
        await br.close()
    R = json.loads((OUTDIR / "results.json").read_text())
    R["blank_frame_control"] = out
    (OUTDIR / "results.json").write_text(json.dumps(R, indent=1, default=str))
    write_report(R)


if __name__ == "__main__":
    if "--blank-control" in sys.argv:  # run after a full run; merges into results.json
        asyncio.run(blank_frame_control())
        sys.exit(0)
    if "--report-only" in sys.argv:   # rebuild REPORT.md from results.json (+ notes.md) without re-running
        write_report(json.loads((OUTDIR / "results.json").read_text()))
    else:
        asyncio.run(main(quick="--quick" in sys.argv))
