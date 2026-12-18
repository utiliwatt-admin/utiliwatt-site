"""Independent decode of the pinned contact QR matrix (no shared code with the encoder).
Reads format and version info, unmasks, reads codewords in zigzag order, de-interleaves the RS blocks,
checks every Reed-Solomon syndrome is zero, parses the byte segment and compares with the expected payload.
Usage: python3 tools/qr_verify.py src/vendor/contact-qr.json"""
import json, sys

d = json.load(open(sys.argv[1]))
M = [[c == "1" for c in row] for row in d["modules"]]
n = len(M); ver = (n - 17) // 4
assert n == 17 + 4 * ver

# RS block structure (ISO/IEC 18004 table 9): version -> ECL -> list of (count, total, data)
BLOCKS = {14: {"L": [(3, 145, 115), (1, 146, 116)]}, 13: {"L": [(4, 133, 107)], "M": [(4, 79, 47)]}, 9: {"L": [(2, 121, 97)]}, 8: {"L": [(2, 121, 97)]}}
ALIGN = {14: [6, 26, 46, 66], 13: [6, 34, 62], 9: [6, 26, 46], 8: [6, 24, 42]}
ECL_BITS = {"L": 1, "M": 0, "Q": 3, "H": 2}

# ---- function-pattern map
F = [[False] * n for _ in range(n)]
def box(r0, c0, r1, c1):
    for r in range(max(0, r0), min(n, r1)):
        for c in range(max(0, c0), min(n, c1)):
            F[r][c] = True
box(0, 0, 9, 9); box(0, n - 8, 9, n); box(n - 8, 0, n, 9)
for i in range(n):
    F[6][i] = F[i][6] = True
for r in ALIGN[ver]:
    for c in ALIGN[ver]:
        if (r, c) in ((6, 6), (6, ALIGN[ver][-1]), (ALIGN[ver][-1], 6)):
            continue
        box(r - 2, c - 2, r + 3, c + 3)
if ver >= 7:
    box(0, n - 11, 6, n - 8); box(n - 11, 0, n - 8, 6)

# ---- finder pattern sanity
for (r0, c0) in ((0, 0), (0, n - 7), (n - 7, 0)):
    for r in range(7):
        for c in range(7):
            ring = max(abs(r - 3), abs(c - 3))
            assert M[r0 + r][c0 + c] == (ring != 2), "finder pattern damaged"
assert all(M[6][i] == (i % 2 == 0) for i in range(8, n - 8)), "timing row"
assert M[n - 8][8], "dark module"

# ---- format info (BCH 15,5; mask 0x5412)
def bch(v, poly, deg):
    x = v << deg
    while x.bit_length() > deg:
        x ^= poly << (x.bit_length() - poly.bit_length())
    return (v << deg) | x
def fmt_cells():
    a, b = [], []
    for i in range(15):
        a.append((i, 8) if i < 6 else (i + 1, 8) if i < 8 else (n - 15 + i, 8))
        b.append((8, n - 1 - i) if i < 8 else (8, 15 - i) if i == 8 else (8, 14 - i))
    return a, b
fa, fb = fmt_cells()
found = None
for ecl, eb in ECL_BITS.items():
    for mask in range(8):
        bits = bch((eb << 3) | mask, 0x537, 10) ^ 0x5412
        if all(M[r][c] == bool((bits >> i) & 1) for i, (r, c) in enumerate(fa)) and \
           all(M[r][c] == bool((bits >> i) & 1) for i, (r, c) in enumerate(fb)):
            found = (ecl, mask)
assert found, "format info unreadable"
ecl, mask = found

if ver >= 7:   # version info (BCH 18,6)
    vb = bch(ver, 0x1F25, 12)
    for i in range(18):
        bit = bool((vb >> i) & 1)
        assert M[i // 3][n - 11 + i % 3] == bit and M[n - 11 + i % 3][i // 3] == bit, "version info"

MASK = [lambda i, j: (i + j) % 2 == 0, lambda i, j: i % 2 == 0, lambda i, j: j % 3 == 0, lambda i, j: (i + j) % 3 == 0,
        lambda i, j: (i // 2 + j // 3) % 2 == 0, lambda i, j: (i * j) % 2 + (i * j) % 3 == 0,
        lambda i, j: ((i * j) % 2 + (i * j) % 3) % 2 == 0, lambda i, j: ((i * j) % 3 + (i + j) % 2) % 2 == 0][mask]

# ---- zigzag read
bits = []
col, up = n - 1, True
while col > 0:
    if col == 6:
        col -= 1
    rows = range(n - 1, -1, -1) if up else range(n)
    for r in rows:
        for c in (col, col - 1):
            if not F[r][c]:
                bits.append(int(M[r][c] ^ MASK(r, c)))
    col -= 2; up = not up
blocks = [(t, k) for cnt, t, k in BLOCKS[ver][ecl] for _ in range(cnt)]
total = sum(t for t, _ in blocks)
cw = [int("".join(map(str, bits[i * 8:i * 8 + 8])), 2) for i in range(total)]

# ---- de-interleave
data = [[] for _ in blocks]; ecc = [[] for _ in blocks]; p = 0
for i in range(max(k for _, k in blocks)):
    for b, (t, k) in enumerate(blocks):
        if i < k: data[b].append(cw[p]); p += 1
for i in range(max(t - k for t, k in blocks)):
    for b, (t, k) in enumerate(blocks):
        if i < t - k: ecc[b].append(cw[p]); p += 1
assert p == total

# ---- GF(256) syndromes, primitive 0x11d
EXP = [0] * 512; LOG = [0] * 256; x = 1
for i in range(255):
    EXP[i] = x; LOG[x] = i; x <<= 1
    if x & 0x100: x ^= 0x11D
for i in range(255, 512): EXP[i] = EXP[i - 255]
def mul(a, b): return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]
for b, (t, k) in enumerate(blocks):
    msg = data[b] + ecc[b]
    for j in range(t - k):
        s = 0
        for v in msg:
            s = mul(s, EXP[j]) ^ v
        assert s == 0, "RS syndrome nonzero in block %d" % b

# ---- parse
stream = "".join(format(v, "08b") for blk in data for v in blk)
mode = stream[:4]; assert mode == "0100", "expected byte mode, got " + mode
cl = 8 if ver < 10 else 16
cnt = int(stream[4:4 + cl], 2)
payload = bytes(int(stream[4 + cl + 8 * i: 12 + cl + 8 * i], 2) for i in range(cnt)).decode("utf-8")
assert payload == d["payload"], "decoded payload differs from expected"
print("QR VERIFY PASS: version %d, ECL %s, mask %d, %d modules, %d bytes, all %d RS blocks clean" % (ver, ecl, mask, n, cnt, len(blocks)))
print(payload.replace("\r\n", " | "))
