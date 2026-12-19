"""UtiliWatt favicon (GG review, Dec 18: the old mark was too thick, the W unreadable at real size).

A thinner, cleaner W in the brand green #087C33, four even strokes with the forward slant of the wordmark, and the
lightning cut kept: a bolt-shaped gap through the second stroke, edged with the light brand green #5BC65C.
Drawn as geometry on a 64-unit grid where one 16px pixel = 4 units, so at 16px every stroke is exactly 2px wide and
every gap at least 1px; 32px doubles it. Writes the SVG master and every raster the site serves.
Usage: python3 tools/favicon_make.py [OUT_DIR]  (default src/brand/, which the build copies over the baseline set)"""
import io, pathlib, sys

GREEN, LIGHT = "#087C33", "#5BC65C"
SLANT = 0.13   # forward lean, like the wordmark's W


def lean(x, y):   # shear about the baseline (y = 54)
    return x + SLANT * (54 - y), y


def poly(pts, dx=0.0):
    return " ".join("%.2f,%.2f" % (lean(x, y)[0] + dx, y) for x, y in pts)


def band(line, hw):
    """A polyline drawn as joined parallelograms of horizontal half-width hw (flat, horizontal ends)."""
    return [[(x0 - hw, y0), (x0 + hw, y0), (x1 + hw, y1), (x1 - hw, y1)] for (x0, y0), (x1, y1) in zip(line, line[1:])]


def svg(p=None):
    p = dict(dict(top=9, bot=55, hw=4.0, xs=(7, 17.5, 30, 42.5, 55), ym=31, jog=4.4, bolt=LIGHT), **(p or {}))
    top, bot, hw, xs, ym, jg = p["top"], p["bot"], p["hw"], p["xs"], p["ym"], p["jog"]
    # stroke 2 (peak down to the left join) IS the lightning bolt: two parallel halves offset sideways by the jog,
    # which cuts a notch into each side (the lightning cut), in the light brand green
    x1 = (xs[2] * (bot - ym) + (xs[1] - jg) * (ym - top)) / (bot - top)   # keeps both halves parallel
    s1 = band([(xs[0], top), (xs[1], bot)], hw)
    s2 = band([(xs[2], top), (x1, ym)], hw) + band([(x1 + jg, ym), (xs[1], bot)], hw)
    s34 = band([(xs[2], top), (xs[3], bot), (xs[4], top)], hw)
    allp = s1 + s2 + s34
    xmin = min(lean(x, y)[0] for q in allp for x, y in q); xmax = max(lean(x, y)[0] for q in allp for x, y in q)
    dx = (64 - xmax - xmin) / 2
    P = lambda qs: "".join('<polygon points="%s"/>' % poly(q, dx) for q in qs)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<style>.w{fill:%s}.b{fill:%s}@media (prefers-color-scheme:dark){.w{fill:%s}.b{fill:#fff}}</style>'
            '<g class="w">%s%s</g><g class="b">%s</g></svg>') % (GREEN, p["bolt"], LIGHT, P(s1), P(s34), P(s2))


def raster(svg_text, size, page):
    import base64
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg_text.encode()).decode()
    page.set_content('<html><body style="margin:0;background:transparent"><img id="i" src="%s" width="%d" height="%d" style="display:block"></body></html>' % (uri, size, size))
    page.wait_for_timeout(50)
    from PIL import Image
    return Image.open(io.BytesIO(page.locator("#i").screenshot(omit_background=True))).convert("RGBA")


def main(out):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True, exist_ok=True)
    text = svg()
    (out / "favicon.svg").write_text(text)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
        pg = b.new_page(device_scale_factor=1)
        r = {n: raster(text, n, pg) for n in (16, 32, 48, 126, 192, 512)}
        mk = {n: raster(text, round(n * 0.56), pg) for n in (192, 512)}
        b.close()
    for n in (16, 32, 48):
        r[n].save(out / ("favicon-%d.png" % n))
    # one .ico carrying the exact 16/32/48 rasters (not resampled from a large one)
    r[48].save(out / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[r[16], r[32]])
    r[192].save(out / "icon-192.png"); r[512].save(out / "icon-512.png")
    # Apple touch icon must be opaque (iOS fills transparency with black): white tile, mark inset
    at = Image.new("RGBA", (180, 180), (255, 255, 255, 255)); at.alpha_composite(r[126], (27, 27))
    at.convert("RGB").save(out / "apple-touch-icon.png")
    # Android install icons (manifest purpose "maskable"): the launcher crops to a circle or squircle and would otherwise
    # fill the transparent corners itself; an opaque white tile with the W inside the safe zone always looks right
    for n in (192, 512):
        m = Image.new("RGBA", (n, n), (255, 255, 255, 255)); k = mk[n]
        m.alpha_composite(k, ((n - k.size[0]) // 2, (n - k.size[1]) // 2))
        m.convert("RGB").save(out / ("icon-maskable-%d.png" % n))
    print("favicon set written to", out)


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "src" / "brand")
