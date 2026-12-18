"""Builds out/assets/brand by COPYING official files only (no redrawing, no rendering).
usage: python3 build_brand.py <extracted logo package dir> <Dot's verified favicon set dir>
 - utiliwatt-logo.svg       = UtiliWatt_Signature_Premium.svg (header, light backgrounds)
 - utiliwatt-logo-white.svg = UtiliWatt_White.svg (footer, dark background)
 - favicon.ico/.svg, favicon-16/32/48.png, apple-touch-icon.png, icon-192/512.png, site.webmanifest
   = Dot's verified W-with-bolt set (OFFICIAL ASSETS, verified by GG 17/12), byte for byte."""
import pathlib, shutil, sys

PKG, FAV = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
D = pathlib.Path(__file__).parent.parent / "out" / "assets" / "brand"
D.mkdir(parents=True, exist_ok=True)
for old in D.iterdir():
    old.unlink()
shutil.copyfile(PKG / "UtiliWatt_Signature_Premium.svg", D / "utiliwatt-logo.svg")
shutil.copyfile(PKG / "UtiliWatt_White.svg", D / "utiliwatt-logo-white.svg")
for f in ["favicon.ico", "favicon.svg", "favicon-16.png", "favicon-32.png", "favicon-48.png",
          "apple-touch-icon.png", "icon-192.png", "icon-512.png", "site.webmanifest"]:
    shutil.copyfile(FAV / f, D / f)
print("brand set:", sorted(x.name for x in D.iterdir()))
