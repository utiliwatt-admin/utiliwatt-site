"""Per-section captures of the home page at 1440 / 768 / 390 (and section heights).

usage: python3 tools/section_shots.py OUT_DIR SHOTS_DIR [--dpr N] [--only id,id]
Writes SHOTS_DIR/<width>/<nn>-<section-id>.png and SHOTS_DIR/heights.json.
"""
import sys, json, asyncio, pathlib
from playwright.async_api import async_playwright

args = sys.argv[1:]
OUT, SHOTS = pathlib.Path(args[0]).resolve(), pathlib.Path(args[1]).resolve()
DPR = int(args[args.index("--dpr") + 1]) if "--dpr" in args else 1
ONLY = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
WIDTHS = [(1440, 900, False), (768, 1024, True), (390, 844, True)]


async def main():
    heights = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        for w, h, mob in WIDTHS:
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=DPR, is_mobile=mob, has_touch=mob)
            pg = await ctx.new_page()
            await pg.goto((OUT / "index.html").as_uri())
            await pg.add_style_tag(content=".ribbon{display:none!important}.bbar{display:none!important}*{animation-play-state:paused!important}")
            await pg.evaluate("document.fonts.ready")
            # load lazy images
            await pg.evaluate("""async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))}scrollTo(0,0)}""")
            await pg.wait_for_timeout(500)
            # capture only: images still lazy inside sideways carousels are loaded so the frame shows what a visitor sees after a swipe
            await pg.evaluate("""async()=>{document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');await Promise.all([...document.images].map(i=>(i.complete?Promise.resolve():new Promise(r=>{i.onload=i.onerror=r})).then(()=>i.decode().catch(()=>0))))}""")
            ids = await pg.evaluate("""()=>[...document.querySelectorAll('main > section[id], main > div[id], body > section[id], body > footer')].map(e=>e.id||e.tagName.toLowerCase())""")
            d = SHOTS / str(w)
            d.mkdir(parents=True, exist_ok=True)
            heights[w] = {}
            for i, sid in enumerate(ids):
                sel = "#" + sid if sid != "footer" else "body > footer"
                el = await pg.query_selector(sel)
                bb = await el.bounding_box()
                heights[w][sid] = round(bb["height"])
                if ONLY and sid not in ONLY:
                    continue
                await el.screenshot(path=str(d / f"{i:02d}-{sid}.png"))
            heights[w]["_page"] = await pg.evaluate("document.documentElement.scrollHeight")
            await ctx.close()
        await b.close()
    (SHOTS / "heights.json").write_text(json.dumps(heights, indent=1))
    for w in heights:
        print(w, heights[w])


asyncio.run(main())
