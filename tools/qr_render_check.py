"""Decode the contact QR from the RENDERED page, at native size, on phone and tablet (Drayton's gate, Dec 18).

For each device profile the page is opened, #contact .qr is captured at the device's own pixel density (no upscaling),
and tools/qr_decode.decode_image() finds the three finder patterns in the pixels, samples the grid and corrects errors.
PASS needs, on every profile: the decoded text equals the vCard download byte for byte, and no RS block uses more than
60% of its correction capacity (the logo badge must leave headroom for a real camera).
Usage: python3 tools/qr_render_check.py out/staging [shots_dir]"""
import io, json, os, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from qr_decode import decode_image   # noqa: E402

OUT = pathlib.Path(sys.argv[1]).resolve()
SHOTS = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
PROFILES = [("phone 390 @3x", dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True)),
            ("phone 390 @2x", dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)),
            ("phone 360 @2x", dict(viewport={"width": 360, "height": 780}, device_scale_factor=2, is_mobile=True, has_touch=True)),
            ("tablet 768 @2x", dict(viewport={"width": 768, "height": 1024}, device_scale_factor=2, is_mobile=True, has_touch=True)),
            ("tablet 820 @2x", dict(viewport={"width": 820, "height": 1180}, device_scale_factor=2, is_mobile=True, has_touch=True)),
            ("tablet 768 @1x", dict(viewport={"width": 768, "height": 1024}, device_scale_factor=1)),
            ("desktop 1440 @1x", dict(viewport={"width": 1440, "height": 900}, device_scale_factor=1)),
            ("desktop 1440 @1.25x", dict(viewport={"width": 1440, "height": 900}, device_scale_factor=1.25)),
            ("desktop 1440 @1.5x", dict(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)),
            ("desktop 1440 @2x", dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2))]
vcf = (OUT / "assets" / "utiliwatt.vcf").read_bytes().decode("utf-8")
fails = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"])
    for name, opt in PROFILES:
        ctx = b.new_context(**opt); pg = ctx.new_page()
        pg.goto((OUT / "index.html").as_uri()); pg.wait_for_load_state("networkidle")
        el = pg.locator("#contact .qr"); el.scroll_into_view_if_needed(); pg.wait_for_timeout(150)
        css = el.bounding_box()["width"]
        png = el.screenshot(scale="device", animations="disabled")
        img = Image.open(io.BytesIO(png))
        if SHOTS:
            SHOTS.mkdir(parents=True, exist_ok=True); img.save(SHOTS / ("qr-%s.png" % name.replace(" ", "_").replace("@", "")))
        try:
            text, info, _ = decode_image(img)
            worst = max(e / c for e, c in zip(info["errors"], info["capacity"]))
            ok = text == vcf and worst <= 0.6
            print("%s %s: %dpx css, %dx%d device px, %.2f px/module, v%d-%s, RS errors max %d/%d per block (%.0f%%), total %d"
                  % ("PASS" if ok else "FAIL", name, css, img.size[0], img.size[1], info["module_px"], info["version"], info["ecl"],
                     max(info["errors"]), info["capacity"][0], 100 * worst, sum(info["errors"])))
            if not ok:
                fails.append(name)
        except Exception as ex:   # noqa: BLE001
            print("FAIL %s: %s" % (name, ex)); fails.append(name)
        ctx.close()
    b.close()
print("QR RENDER CHECK %s (%d profiles)" % ("FAIL: " + ", ".join(fails) if fails else "PASS", len(PROFILES)))
sys.exit(1 if fails else 0)
