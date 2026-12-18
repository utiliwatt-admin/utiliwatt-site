"""Encode the contact vCard as a QR matrix and pin it in src/vendor/contact-qr.json.

Drayton's final QR spec (via GG, Dec 18): high error correction (ECL H) with the UtiliWatt logo in the middle of the
code. The logo size is stored with the matrix ("logo_w", in modules); tools/qr_verify.py and tools/qr_render_check.py
are the gates: if the logo degrades the decode, lower --logo-w until both pass. The decode is the gate; the logo stays.

Byte mode, smallest version that holds the payload at the chosen ECL, mask chosen by the ISO/IEC 18004 penalty rules.
Usage: python3 tools/qr_encode.py [--ecl H] [--logo-w 30]"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

ECC_PER_BLOCK = {
    "L": [-1, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    "M": [-1, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28],
    "Q": [-1, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30, 28, 30, 30, 30, 30, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    "H": [-1, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28, 24, 28, 22, 24, 24, 30, 28, 28, 26, 28, 30, 24, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30]}
NUM_BLOCKS = {
    "L": [-1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 4, 6, 6, 6, 6, 7, 8, 8, 9, 9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25],
    "M": [-1, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49],
    "Q": [-1, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8, 8, 10, 12, 16, 12, 17, 16, 18, 21, 20, 23, 23, 25, 27, 29, 34, 34, 35, 38, 40, 43, 45, 48, 51, 53, 56, 59, 62, 65, 68],
    "H": [-1, 1, 1, 2, 4, 4, 4, 5, 6, 8, 8, 11, 11, 16, 16, 18, 16, 19, 21, 25, 25, 25, 34, 30, 32, 35, 37, 40, 42, 45, 48, 51, 54, 57, 60, 63, 66, 70, 74, 77, 81]}
ECL_FMT = {"L": 1, "M": 0, "Q": 3, "H": 2}


def raw_modules(v):
    r = (16 * v + 128) * v + 64
    if v >= 2:
        na = v // 7 + 2
        r -= (25 * na - 10) * na - 55
        if v >= 7:
            r -= 36
    return r


def data_codewords(v, ecl):
    return raw_modules(v) // 8 - ECC_PER_BLOCK[ecl][v] * NUM_BLOCKS[ecl][v]


def align_pos(v):
    if v == 1:
        return []
    na = v // 7 + 2
    step = (v * 8 + na * 3 + 5) // (na * 4 - 4) * 2
    return [6] + [v * 4 + 10 - i * step for i in range(na - 1)][::-1]


# GF(256), primitive 0x11D
def gmul(x, y):
    z = 0
    for i in range(7, -1, -1):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z & 0xFF


def rs_divisor(deg):
    res = [0] * (deg - 1) + [1]
    root = 1
    for _ in range(deg):
        for j in range(deg):
            res[j] = gmul(res[j], root)
            if j + 1 < deg:
                res[j] ^= res[j + 1]
        root = gmul(root, 0x02)
    return res


def rs_remainder(data, div):
    res = [0] * len(div)
    for b in data:
        f = b ^ res.pop(0)
        res.append(0)
        for i, c in enumerate(div):
            res[i] ^= gmul(c, f)
    return res


def encode(payload: bytes, ecl="H"):
    for v in range(1, 41):
        cap = data_codewords(v, ecl) * 8
        need = 4 + (8 if v < 10 else 16) + 8 * len(payload)
        if need <= cap:
            break
    else:
        raise SystemExit("payload too long")
    bits = [0, 1, 0, 0] + [int(c) for c in format(len(payload), "0%db" % (8 if v < 10 else 16))]
    for b in payload:
        bits += [int(c) for c in format(b, "08b")]
    bits += [0] * min(4, cap - len(bits))
    bits += [0] * (-len(bits) % 8)
    pad = 0xEC
    while len(bits) < cap:
        bits += [int(c) for c in format(pad, "08b")]
        pad ^= 0xEC ^ 0x11
    data = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    # split into blocks, add ECC, interleave
    nb, eb = NUM_BLOCKS[ecl][v], ECC_PER_BLOCK[ecl][v]
    raw = raw_modules(v) // 8
    nshort, slen = nb - raw % nb, raw // nb
    div = rs_divisor(eb)
    blocks, k = [], 0
    for i in range(nb):
        dl = slen - eb + (0 if i < nshort else 1)
        d = data[k:k + dl]; k += dl
        e = rs_remainder(d, div)
        if i < nshort:
            d = d + [None]
        blocks.append(d + e)
    cws = [blk[i] for i in range(len(blocks[0])) for blk in blocks if blk[i] is not None]
    assert len(cws) == raw
    return v, cws


def build_matrix(v, cws, ecl, mask):
    n = 17 + 4 * v
    M = [[False] * n for _ in range(n)]
    F = [[False] * n for _ in range(n)]

    def put(r, c, dark):
        M[r][c] = dark; F[r][c] = True
    for i in range(n):
        put(6, i, i % 2 == 0); put(i, 6, i % 2 == 0)
    for (r0, c0) in ((3, 3), (3, n - 4), (n - 4, 3)):
        for dr in range(-4, 5):
            for dc in range(-4, 5):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < n and 0 <= c < n:
                    put(r, c, max(abs(dr), abs(dc)) not in (2, 4))
    ap = align_pos(v)
    for i in ap:
        for j in ap:
            if (i, j) in ((6, 6), (6, ap[-1]), (ap[-1], 6)):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    put(i + dr, j + dc, max(abs(dr), abs(dc)) != 1)
    # format (reserve, filled after masking) and version
    fbits = (ECL_FMT[ecl] << 3) | mask
    rem = fbits
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    fbits = ((fbits << 10) | rem) ^ 0x5412
    for i in range(6):
        put(i, 8, (fbits >> i) & 1)
    put(7, 8, (fbits >> 6) & 1); put(8, 8, (fbits >> 7) & 1); put(8, 7, (fbits >> 8) & 1)
    for i in range(9, 15):
        put(8, 14 - i, (fbits >> i) & 1)
    for i in range(8):
        put(8, n - 1 - i, (fbits >> i) & 1)
    for i in range(8, 15):
        put(n - 15 + i, 8, (fbits >> i) & 1)
    put(n - 8, 8, True)
    if v >= 7:
        rem = v
        for _ in range(12):
            rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
        vb = (v << 12) | rem
        for i in range(18):
            bit = (vb >> i) & 1
            put(n - 11 + i % 3, i // 3, bit); put(i // 3, n - 11 + i % 3, bit)
    # data, zigzag
    bits = [(b >> (7 - i)) & 1 for b in cws for i in range(8)]
    k = 0
    right = n - 1
    while right >= 1:
        if right == 6:
            right = 5
        for vert in range(n):
            for j in range(2):
                c = right - j
                up = ((right + 1) & 2) == 0
                r = n - 1 - vert if up else vert
                if not F[r][c] and k < len(bits):
                    M[r][c] = bool(bits[k]); k += 1
        right -= 2
    assert k == len(bits)
    MASKS = [lambda r, c: (r + c) % 2 == 0, lambda r, c: r % 2 == 0, lambda r, c: c % 3 == 0, lambda r, c: (r + c) % 3 == 0,
             lambda r, c: (r // 2 + c // 3) % 2 == 0, lambda r, c: r * c % 2 + r * c % 3 == 0,
             lambda r, c: (r * c % 2 + r * c % 3) % 2 == 0, lambda r, c: ((r + c) % 2 + r * c % 3) % 2 == 0]
    for r in range(n):
        for c in range(n):
            if not F[r][c] and MASKS[mask](r, c):
                M[r][c] = not M[r][c]
    return M


def penalty(M):
    n, p = len(M), 0
    for lines in (M, [list(x) for x in zip(*M)]):
        for row in lines:
            run, prev = 0, None
            for x in row:
                if x == prev:
                    run += 1
                else:
                    if run >= 5:
                        p += run - 2
                    run, prev = 1, x
            if run >= 5:
                p += run - 2
            s = "".join("1" if x else "0" for x in row)
            for pat in ("10111010000", "00001011101"):
                i = s.find(pat)
                while i != -1:
                    p += 40; i = s.find(pat, i + 1)
    for r in range(n - 1):
        for c in range(n - 1):
            if M[r][c] == M[r][c + 1] == M[r + 1][c] == M[r + 1][c + 1]:
                p += 3
    dark = sum(map(sum, M))
    k = (abs(dark * 20 - n * n * 10) + n * n - 1) // (n * n) - 1
    return p + k * 10


def main():
    args = sys.argv[1:]
    sys.argv = sys.argv[:1]
    import build   # the vCard comes from the build (single source)
    ecl = args[args.index("--ecl") + 1] if "--ecl" in args else "H"
    payload = build.vcard_text()
    v, cws = encode(payload.encode("utf-8"), ecl)
    best = min(range(8), key=lambda m: penalty(build_matrix(v, cws, ecl, m)))
    M = build_matrix(v, cws, ecl, best)
    n = len(M)
    logo_w = int(args[args.index("--logo-w") + 1]) if "--logo-w" in args else 30
    out = {"payload": payload, "ecl": ecl, "version": v, "size": n, "mask": best, "logo_w": logo_w,
           "modules": ["".join("1" if x else "0" for x in row) for row in M]}
    (ROOT / "src" / "vendor" / "contact-qr.json").write_text(json.dumps(out, indent=0) + "\n")
    print("encoded version %d, ECL %s, mask %d, %d modules, %d bytes, logo %d modules wide" % (v, ecl, best, n, len(payload.encode()), logo_w))


if __name__ == "__main__":
    main()
