"""Per-size image versions (Drayton 17/12): each slot has a phone / tablet / desktop file,
each composed (art-directed crop) for that size from Dot's official masters.
The page boxes use the SAME aspect ratio as each file, so CSS never crops or squeezes.
When Dot delivers her own per-size variants, they replace these files 1:1 (same names)."""
import sys, json
from pathlib import Path
from PIL import Image
RAW = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
# slot: source, {size: (x, y, w, h, max_out_width)}
SPEC = {
 # hero-main: Dot v3 "night comfort" set (GG LIVE-IMAGE-AUDIT 2026-12-17 mapping, QA 30/30 PASS). Full frame per size.
 # Replaces the old phone file that showed the battery inside a furnished room (owner 17/12 ~21:39).
 "hero-main":      ({"phone": "../v3/hero-night-comfort-mobile.webp", "tablet": "../v3/hero-night-comfort-tablet.webp", "desktop": "../v3/hero-night-comfort-desktop.webp"},
                    {"phone": (0, 0, 941, 1672, 800), "tablet": (0, 0, 1448, 1086, 1448), "desktop": (0, 0, 1672, 941, 1672)}),
 "hero-christmas": ({"phone": "../v3/section-winter-v3-mobile.webp", "tablet": "../v3/section-winter-v3-tablet.webp", "desktop": "../v3/section-winter-v3-desktop.webp"},  # GG UPDATE 1: hero-christmas -> section-winter-v3
                    {"phone": (0, 230, 941, 1176, 753), "tablet": (0, 0, 1448, 1086, 1255), "desktop": (575, 0, 847, 941, 847)}),
 "install-garage": ({"phone": "../v3/install-garage-v2-mobile.webp", "tablet": "../v3/install-garage-v2-tablet.webp", "desktop": "../v3/install-garage-v2-desktop.webp"},
                    {"phone": (0, 420, 941, 941, 800), "tablet": (0, 0, 1448, 1086, 1200), "desktop": (180, 0, 1411, 941, 1200)}),
 "install-exterior": ({"phone": "../v3/install-exterior-v2-mobile.webp", "tablet": "../v3/install-exterior-v2-tablet.webp", "desktop": "../v3/install-exterior-v2-desktop.webp"},
                    {"phone": (0, 700, 941, 941, 520), "tablet": (0, 0, 1448, 1086, 640), "desktop": (261, 0, 1411, 941, 720)}),
 "product-set":    ("set-detail.png",            {"phone": (290, 0, 1129, 941, 900), "tablet": (83, 0, 1506, 941, 1400), "desktop": (245, 0, 1176, 941, 1176)}),
}
man = {}
for slot, (src, sizes) in SPEC.items():
    for size, (x, y, w, h, mw) in sizes.items():
        s = src[size] if isinstance(src, dict) else src
        im = Image.open(RAW / s).convert("RGB")
        assert x >= 0 and y >= 0 and x + w <= im.width and y + h <= im.height, (slot, size)
        c = im.crop((x, y, x + w, y + h))
        if c.width > mw:
            c = c.resize((mw, round(h * mw / w)), Image.LANCZOS)
        name = "%s-%s.webp" % (slot, size)
        c.save(OUT / name, "WEBP", quality=82, method=6)
        man[name] = {"source": s, "crop": [x, y, w, h], "size": list(c.size), "bytes": (OUT / name).stat().st_size}
(OUT / "manifest.json").write_text(json.dumps(man, indent=1))
for k, v in man.items(): print(k, v["size"], round(v["size"][0] / v["size"][1], 3), v["bytes"])
