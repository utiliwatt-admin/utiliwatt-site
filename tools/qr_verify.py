"""Verify the pinned contact QR matrix (src/vendor/contact-qr.json) with the independent decoder (tools/qr_decode.py,
no code shared with tools/qr_encode.py).

Checks (Drayton's final spec, Dec 18):
1. the clean matrix decodes to the expected vCard with zero corrected errors, ECL H;
2. worst case for the centred logo: every module under the logo badge INVERTED still decodes, and no RS block needs
   more than 60% of its correction capacity (headroom for a real camera). The rendered page is gated separately by
   tools/qr_render_check.py at native size on phone, tablet and desktop densities.
Usage: python3 -I tools/qr_verify.py src/vendor/contact-qr.json"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from qr_decode import decode_matrix   # noqa: E402

d = json.load(open(sys.argv[1]))
M = [[c == "1" for c in row] for row in d["modules"]]
n = len(M)
payload, info = decode_matrix(M)
assert payload == d["payload"], "decoded payload differs from expected"
assert info["ecl"] == "H", "final spec: high error correction (H), got " + info["ecl"]
assert not any(info["errors"]), "clean matrix needed corrections"
assert info["format_bit_errors"] == 0, "format info damaged"

# logo badge, as build.qr_svg() draws it: logo_w x round(logo_w * 195 / 817) modules, plus one module of white padding
lw = d["logo_w"]; lh = round(lw * 195 / 817); bw, bh = lw + 2, lh + 2
r0, c0 = (n - bh) // 2, (n - bw) // 2
W = [row[:] for row in M]
for r in range(r0, r0 + bh):
    for c in range(c0, c0 + bw):
        W[r][c] = not W[r][c]
p2, i2 = decode_matrix(W)
worst = max(e / c for e, c in zip(i2["errors"], i2["capacity"]))
assert p2 == d["payload"] and worst <= 0.6, "logo badge too large for ECL H headroom (worst block %.0f%%): lower logo_w" % (100 * worst)
print("QR VERIFY PASS: version %d, ECL %s, mask %d, %d modules, %d bytes, all %d RS blocks clean; logo badge %dx%d modules "
      "(%.1f%% of the symbol), worst case all inverted: max %d/%d errors per block (%.0f%%)"
      % (info["version"], info["ecl"], info["mask"], n, len(payload.encode()), len(info["errors"]), bw, bh, 100.0 * bw * bh / n / n,
         max(i2["errors"]), i2["capacity"][0], 100 * worst))
print(payload.replace("\r\n", " | "))
