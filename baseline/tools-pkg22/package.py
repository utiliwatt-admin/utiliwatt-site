"""Assemble a deployable package from site/out.

- copies out/ -> <dest>/
- QA #1: the W-with-bolt favicon set is ALSO served at the standard root locations
  (/favicon.ico, /favicon.svg, /apple-touch-icon.png, /site.webmanifest, /icon-192.png, /icon-512.png),
  because browsers and crawlers request /favicon.ico without reading the page.
- adds CNAME (utiliwatt.com) and .nojekyll
- drops build-only files (assets/img/manifest.json)

Usage: python3 tools/package.py <out_dir> <dest_dir>
"""
import shutil, sys, pathlib

out, dest = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
if dest.exists():
    shutil.rmtree(dest)
shutil.copytree(out, dest)
(dest / "assets" / "img" / "manifest.json").unlink(missing_ok=True)
brand = dest / "assets" / "brand"
for f in ["favicon.ico", "favicon.svg", "apple-touch-icon.png", "icon-192.png", "icon-512.png"]:
    shutil.copy2(brand / f, dest / f)
# root manifest: icons referenced from the root
m = (brand / "site.webmanifest").read_text()
(dest / "site.webmanifest").write_text(m)
(dest / "CNAME").write_text("utiliwatt.com\n")
(dest / ".nojekyll").write_text("")
print("packaged", sum(1 for _ in dest.rglob("*") if _.is_file()), "files ->", dest)
