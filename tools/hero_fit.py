import sys,asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--no-sandbox"])
    for w in [900,1024,1199,1279,1280,1366,1440,1680,1920]:
      pg=await b.new_page(viewport={"width":w,"height":1000}); await pg.goto("file://"+sys.argv[1]+"/index.html"); await pg.wait_for_timeout(300)
      r=await pg.evaluate("""()=>{const im=document.querySelector('.hero-img').getBoundingClientRect(),i=document.querySelector('.hero-img img'),c=document.querySelector('.hero-copy').getBoundingClientRect(),m=(document.querySelector('.hero-meta')||document.querySelector('.hero-copy')).getBoundingClientRect(),h=document.querySelector('.hero h1');
        return {imgH:Math.round(im.height),ratio:(im.width/im.height).toFixed(3),natural:(i.naturalWidth/i.naturalHeight).toFixed(3),src:i.currentSrc.split('/').pop().slice(13,30),textTop:Math.round(c.top-im.top),textBottom:Math.round(m.bottom-im.top),h1lines:Math.round(h.getBoundingClientRect().height/parseFloat(getComputedStyle(h).lineHeight))}}""")
      ok=r["textBottom"]<=r["imgH"] and abs(float(r["ratio"])-float(r["natural"]))<0.01 and r["h1lines"]==2
      print(w,r,"OK" if ok else "CHECK")
    await b.close()
asyncio.run(main())
