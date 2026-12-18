import re, shutil, pathlib, sys
from PIL import Image
S = pathlib.Path("/tmp/claude-0/s/313363064073/scratchpad")
src, dst = S / "uw2/out/staging", S / "c4/heroprev"
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(src, dst)
for n in ("desktop", "tablet", "mobile"):
    Image.open(S / ("c4/hero/v62-%s.jpg" % n)).save(dst / ("assets/img/v62-%s.webp" % n), quality=92)
h = (dst / "index.html").read_text()
pic = ('<picture class="hero-img"><source media="(max-width: 599px)" srcset="assets/img/v62-mobile.webp">'
       '<source media="(max-width: 1099px)" srcset="assets/img/v62-tablet.webp">'
       '<img src="assets/img/v62-desktop.webp" alt="A New England shingle home at dusk by the water, the family relaxing inside, with a UtiliWatt battery on the side wall" fetchpriority="high"></picture>')
h, n = re.subn(r'<picture class="hero-img">.*?</picture>', pic, h, count=1, flags=re.S); assert n == 1
h = h.replace('<h1 id="h1">Power goes out.<br>Your life goes on.</h1>', '<h1 id="h1">Power goes out.<br><span class="h1-g">Your life goes on.</span></h1>')
css = (S / "c4/hero-v62.css").read_text()
h = h.replace("</head>", "<style>%s</style></head>" % css, 1)
(dst / "index.html").write_text(h)
print("preview ok")
