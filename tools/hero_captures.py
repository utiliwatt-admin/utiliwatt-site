"""Hero captures for review, rendered from the wired WebP masters in the final build.

usage: python3 tools/hero_captures.py OUT_DIR SHOTS_DIR
Writes first-screen PNGs (lossless) at 1x (true pixels) and at the device's own density, plus a JSON with the
image actually served, its natural size and the scale factor the browser applied (above 1.0 = the master is enlarged).
"""
import sys, json, asyncio, pathlib
from playwright.async_api import async_playwright

OUT, SHOTS = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
SHOTS.mkdir(parents=True, exist_ok=True)
VIEWS = [("desktop-1440x900", 1440, 900, (1, 2), False),
         ("desktop-1920x1080", 1920, 1080, (1,), False),
         ("mobile-390x844", 390, 844, (1, 3), True)]


async def main():
    rep = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        for name, w, h, dprs, mob in VIEWS:
            for dpr in dprs:
                ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=mob, has_touch=mob)
                pg = await ctx.new_page()
                await pg.goto((OUT / "index.html").as_uri())
                await pg.add_style_tag(content=".ribbon{display:none!important}")
                await pg.evaluate("document.fonts.ready")
                await pg.wait_for_function("(()=>{const i=document.querySelector('.hero-img img');return i.complete&&i.naturalWidth>0})()")
                await pg.wait_for_timeout(400)
                info = await pg.evaluate("""()=>{const i=document.querySelector('.hero-img img'),r=i.getBoundingClientRect();
                  return {served:i.currentSrc.split('/').pop(),natural:[i.naturalWidth,i.naturalHeight],
                          shown_css:[Math.round(r.width),Math.round(r.height)],dpr:devicePixelRatio,
                          scale:+(r.width*devicePixelRatio/i.naturalWidth).toFixed(3)}}""")
                f = SHOTS / f"hero-{name}@{dpr}x.png"
                await pg.screenshot(path=str(f))
                info.update(file=f.name, view=name)
                rep.append(info)
                print(info)
                await ctx.close()
        await b.close()
    (SHOTS / "hero-captures.json").write_text(json.dumps(rep, indent=1))


asyncio.run(main())
