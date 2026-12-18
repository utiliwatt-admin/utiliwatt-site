from playwright.sync_api import sync_playwright
import sys
D="/tmp/claude-0/s/313363064073/scratchpad/c4/heroprev"; O="/tmp/claude-0/s/313363064073/scratchpad/c4/hero"
dpr = float(sys.argv[1]) if len(sys.argv) > 1 else 1
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for w,h in ((1440,900),(1024,768),(768,1024),(390,844)):
        pg=b.new_page(viewport={"width":w,"height":h}, device_scale_factor=dpr)
        pg.goto("file://%s/index.html"%D); pg.wait_for_timeout(800)
        pg.add_style_tag(content=".ribbon,.bbar{display:none!important}")
        hh=pg.evaluate("document.getElementById('top-hero').getBoundingClientRect().bottom+scrollY")
        bat=pg.evaluate("(()=>{const f=document.querySelector('.wz').getBoundingClientRect();return [Math.round(f.top+scrollY),Math.round(f.bottom+scrollY),Math.round(f.left),Math.round(f.right)]})()")
        pg.screenshot(path="%s/prev-%d%s.png"%(O,w,"" if dpr==1 else "@2x"), clip={"x":0,"y":0,"width":w,"height":hh}, full_page=True)
        print(w, round(hh), "form", bat)
        pg.close()
    b.close()
