import sys,asyncio
from playwright.async_api import async_playwright
OUT=sys.argv[1]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--no-sandbox"])
    res={}
    for case in ["backdrop","escape-focus-out","hashchange","rotation","escape-in","keep","back","focus-addr-escape"]:
      ctx=await b.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)
      pg=await ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
      await pg.goto("file://"+OUT+"/index.html"); await pg.wait_for_timeout(400)
      await pg.evaluate("history.pushState({x:1},'',location.href)")
      await pg.evaluate("""()=>{var x=document.createElement('button');x.type='button';x.id='tr';x.setAttribute('data-restart','');x.textContent='Start over';document.querySelector('#check').appendChild(x)}""")
      await pg.click('#tr'); await pg.wait_for_timeout(100)
      opened=await pg.evaluate("!document.querySelector('#dlg-restart').hidden")
      if case=="backdrop": await pg.touchscreen.tap(10,10)
      elif case=="escape-focus-out":
        await pg.evaluate("document.activeElement.blur()"); await pg.mouse.click(5,5) if False else None
        await pg.evaluate("document.body.focus()"); await pg.keyboard.press("Escape")
      elif case=="escape-in": await pg.keyboard.press("Escape")
      elif case=="hashchange": await pg.evaluate("location.hash='#faq'")
      elif case=="rotation": await pg.set_viewport_size({"width":844,"height":390}); await pg.evaluate("window.dispatchEvent(new Event('orientationchange'))")
      elif case=="back": await pg.evaluate("history.back()")
      elif case=="focus-addr-escape":
        await pg.evaluate("(document.querySelector('#addr')||document.body).focus()"); await pg.keyboard.press("Escape")
      elif case=="keep": await pg.click('[data-dlg=no]')
      await pg.wait_for_timeout(250)
      closed=await pg.evaluate("document.querySelector('#dlg-restart').hidden")
      res[case]=(opened,closed,errs[:2]); await ctx.close()
    await b.close()
    ok=all(o and c and not e for o,c,e in res.values())
    for k,v in res.items(): print(k,"opened" if v[0] else "NOT-OPENED","closed" if v[1] else "STILL-OPEN",v[2])
    print("DIALOG","PASS" if ok else "FAIL")
asyncio.run(main())
