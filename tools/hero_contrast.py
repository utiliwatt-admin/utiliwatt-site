import sys,asyncio,io
from playwright.async_api import async_playwright
from PIL import Image
OUT=sys.argv[1]
SEL=[("h1 line 1",".hero h1"),("h1 green",".hero .h1-g"),("subline",".hero .lead"),("label",".hero .wz label"),("hint",".hero .wz .hint, .hero .wz small, .hero .wz .wz-note"),("prefer-to-talk",".hero .hero-meta")]
def L(c):
  c=[x/255 for x in c[:3]];c=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in c];return .2126*c[0]+.7152*c[1]+.0722*c[2]
def cr(a,b):a,b=max(a,b),min(a,b);return (a+.05)/(b+.05)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--no-sandbox"])
    for w,h in [(1440,900),(768,1024),(390,844)]:
      pg=await b.new_page(viewport={"width":w,"height":h})
      await pg.goto("file://"+OUT+"/index.html");await pg.wait_for_timeout(600)
      info=[]
      for n,s in SEL:
        el=await pg.query_selector(s)
        if not el: continue
        bb=await el.bounding_box(); col=await el.evaluate("e=>getComputedStyle(e).color")
        info.append((n,bb,[int(x) for x in col[col.index('(')+1:col.index(')')].split(',')[:3]]))
      await pg.add_style_tag(content=".hero-copy,.hero .wz{visibility:hidden!important}.hdr,.bar,header{visibility:hidden!important}")
      img=Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
      res=[]
      for n,bb,col in info:
        if n=="h1 line 1": bb=dict(bb,height=bb["height"]/2)
        lt=L(col);cs=[]
        for y in range(int(bb["y"]),int(bb["y"]+bb["height"]),3):
          for x in range(int(bb["x"]),int(min(w,bb["x"]+bb["width"])),3):
            if 0<=y<img.height: cs.append(cr(lt,L(img.getpixel((x,y)))))
        cs.sort()
        if cs: res.append(f"{n}: min {cs[0]:.2f} p10 {cs[len(cs)//10]:.2f} median {cs[len(cs)//2]:.2f}")
      print(w,"|"," ; ".join(res))
    await b.close()
asyncio.run(main())
