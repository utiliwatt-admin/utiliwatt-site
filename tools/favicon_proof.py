"""Rasterize the favicon SVG with Chromium at its real sizes and build a proof sheet.
Usage: python3 tools/favicon_proof.py NEW_SVG OUT_DIR [OLD_DIR]
Writes OUT_DIR/png/{16,32,48,180,192,512}.png and OUT_DIR/proof_actual.png (1:1 pixels: browser-tab strips, light and
dark, old vs new) and OUT_DIR/proof_zoom.png (the 16px and 32px rasters, each pixel enlarged 12x for inspection)."""
import base64, io, pathlib, sys
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

SVG = pathlib.Path(sys.argv[1]).read_text()
OUT = pathlib.Path(sys.argv[2]); (OUT / "png").mkdir(parents=True, exist_ok=True)
OLD = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else None
SIZES = [16, 32, 48, 180, 192, 512]


def raster(svg_text, size, page):
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg_text.encode()).decode()
    page.set_content('<html><body style="margin:0;background:transparent"><img id="i" src="%s" width="%d" height="%d" style="display:block"></body></html>' % (uri, size, size))
    page.wait_for_timeout(50)
    return Image.open(io.BytesIO(page.locator("#i").screenshot(omit_background=True))).convert("RGBA")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
    pg = b.new_page(device_scale_factor=1)
    imgs = {s: raster(SVG, s, pg) for s in SIZES}
    pg.emulate_media(color_scheme="dark")
    dark = {s: raster(SVG, s, pg) for s in (16, 32)}   # what a dark-theme browser draws from the same SVG
    b.close()
for s, im in imgs.items():
    im.save(OUT / "png" / ("%d.png" % s))
old = {}
if OLD:
    for s in (16, 32):
        f = OLD / ("favicon-%d.png" % s)
        if f.exists():
            old[s] = Image.open(f).convert("RGBA")

try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
except OSError:
    font = ImageFont.load_default()

# 1:1 tab strips
rows = [("light tab", (222, 225, 230), (32, 33, 36)), ("dark tab", (53, 54, 58), (232, 234, 237)), ("white page", (255, 255, 255), (32, 33, 36))]
W, H = 520, 40 * len(rows) * (2 if old else 1) + 10
sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255)); d = ImageDraw.Draw(sheet)
y = 5
for label, bg, fg in rows:
    for tag, src in (([("new", dark if label == "dark tab" else imgs)] + ([("old", old)] if old else []))):
        d.rectangle([0, y, W, y + 36], fill=bg)
        x = 10
        for s in (16, 32):
            if s in src:
                sheet.alpha_composite(src[s], (x, y + 18 - s // 2)); x += s + 14
        d.text((x + 6, y + 12), "%s  %s  UtiliWatt | Home battery backup" % (tag.upper(), label), fill=fg, font=font)
        y += 40
sheet.save(OUT / "proof_actual.png")

# zoomed inspection (nearest neighbour, 12x), on white and on the dark tab colour
Z = 12
tiles = []
for s in (16, 32):
    for src_tag, src in (("new", imgs), ("old", old)):
        if s not in src:
            continue
        for bg in ((255, 255, 255), (53, 54, 58)):
            t = Image.new("RGBA", (s, s), bg + (255,)); t.alpha_composite((dark if src_tag == "new" and bg[0] < 100 else src)[s])
            tiles.append(("%s %dpx" % (src_tag, s), t.resize((s * Z if s == 16 else s * Z // 2,) * 2, Image.NEAREST)))
tw = max(t.size[0] for _, t in tiles); cols = 4
zs = Image.new("RGBA", (cols * (tw + 16) + 16, ((len(tiles) + cols - 1) // cols) * (tw + 36) + 16), (255, 255, 255, 255)); dz = ImageDraw.Draw(zs)
for i, (lab, t) in enumerate(tiles):
    cx, cy = 16 + (i % cols) * (tw + 16), 16 + (i // cols) * (tw + 36)
    zs.alpha_composite(t, (cx, cy + 18)); dz.text((cx, cy), lab, fill=(20, 20, 20), font=font)
zs.save(OUT / "proof_zoom.png")
print("proof written", OUT)
