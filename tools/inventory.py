"""Baseline inventory of a built package: routes, metadata, forms, headings, phone heights, screenshots.
usage: python3 inventory.py <pkgdir> <outdir> <label>"""
import http.server, threading, functools, sys, json, os, math, re
from playwright.sync_api import sync_playwright
PKG, OUT, LABEL = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT + "/shots", exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=PKG))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
U = "http://127.0.0.1:%d/" % srv.server_address[1]
pages = sorted(os.path.relpath(os.path.join(r, f), PKG) for r, d, fs in os.walk(PKG) for f in fs if f.endswith(".html"))
VPS = [(390, 844), (360, 800), (412, 915)]
META_JS = """() => {
 const q=s=>document.querySelector(s), a=(s,f)=>[...document.querySelectorAll(s)].map(f);
 return {title:document.title, desc:q('meta[name=description]')?.content||null, canonical:q('link[rel=canonical]')?.href||null,
  robots:q('meta[name=robots]')?.content||null, og:Object.fromEntries(a('meta[property^="og:"]',m=>[m.getAttribute('property'),m.content])),
  jsonld:a('script[type="application/ld+json"]',s=>{try{const j=JSON.parse(s.textContent);return (j['@graph']||[j]).map(x=>x['@type'])}catch(e){return ['PARSE-ERROR']}}).flat(),
  h1:a('h1',e=>e.textContent.trim().replace(/\\s+/g,' ')), h2:a('h2',e=>e.textContent.trim().replace(/\\s+/g,' ')),
  forms:a('form',f=>({id:f.id||null,cls:f.className,action:f.getAttribute('action'),fields:[...f.querySelectorAll('input,select,textarea')].filter(i=>i.type!=='hidden'&&!i.classList.contains('hp')).map(i=>i.name||i.id||i.type)})),
  addressInputs:a('input[autocomplete="street-address"],input[data-rule=address]',e=>e.id).length,
  tel:[...new Set(a('a[href^="tel:"]',e=>e.getAttribute('href')))], sms:[...new Set(a('a[href^="sms:"]',e=>e.getAttribute('href').split('?')[0]))],
  mail:[...new Set(a('a[href^="mailto:"]',e=>e.getAttribute('href')))], social:[...new Set(a('footer a[href^="http"]',e=>new URL(e.href).host))],
  fixed:a('*',e=>e).filter(e=>{const c=getComputedStyle(e);return (c.position==='fixed'||c.position==='sticky')&&c.display!=='none'}).map(e=>(e.id||e.className||e.tagName).toString().slice(0,30))}
}"""
inv = {"label": LABEL, "pages": {}}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for pg_ in pages:
        rec = {}
        for (w, h) in VPS:
            ctx = b.new_context(viewport={"width": w, "height": h}); pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(U + pg_, wait_until="load"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
            # settle lazy media: scroll through then back
            H0 = pg.evaluate("document.documentElement.scrollHeight")
            for y in range(0, H0, h): pg.evaluate("scrollTo(0,%d)" % y); pg.wait_for_timeout(40)
            pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(300)
            H = pg.evaluate("document.documentElement.scrollHeight")
            if w == 390:
                rec["meta"] = pg.evaluate(META_JS); rec["errors"] = errs
                slug = pg_.replace("/", "_").replace(".html", "")
                pg.screenshot(path="%s/shots/%s-390-first.png" % (OUT, slug))
                if pg_ == "index.html": pg.screenshot(path="%s/shots/index-390-full.png" % OUT, full_page=True)
            rec["h_%dx%d" % (w, h)] = {"px": H, "screens": round(H / h, 2), "screens_ceil": math.ceil(H / h)}
            ctx.close()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}); pg = ctx.new_page(); pg.goto(U + pg_); pg.wait_for_timeout(500)
        rec["h_1440x900"] = {"px": pg.evaluate("document.documentElement.scrollHeight")}
        if pg_ in ("index.html", "cities/medford.html"): pg.screenshot(path="%s/shots/%s-1440-first.png" % (OUT, pg_.replace("/", "_").replace(".html", "")))
        ctx.close()
        inv["pages"][pg_] = rec; print(pg_, {k: v for k, v in rec.items() if k.startswith("h_")})
    b.close()
for f in ("robots.txt", "sitemap.xml", "CNAME", "site.webmanifest"):
    fp = os.path.join(PKG, f)
    inv[f] = open(fp).read() if os.path.exists(fp) else None
inv["assets"] = sorted(os.path.relpath(os.path.join(r, f), PKG) for r, d, fs in os.walk(PKG) for f in fs if not f.endswith(".html"))
json.dump(inv, open(OUT + "/inventory-%s.json" % LABEL, "w"), indent=1)
