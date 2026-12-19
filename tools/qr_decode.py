"""Independent QR decoder (no code shared with tools/qr_encode.py).

decode_matrix(M) reads format and version info (nearest valid codeword, so damaged copies are tolerated), unmasks,
reads codewords in zigzag order, de-interleaves the RS blocks, CORRECTS errors per block (Berlekamp-Massey, Chien,
Forney), parses the byte segment and returns (payload, info). info["errors"] lists the corrected errors per block.

decode_image(img) works on an upright screen capture: it binarizes the pixels, takes the symbol's dark extent (the outer
edges of the finder patterns), reads the module pitch from the top-left finder's 7-module edge, samples every module
centre and calls decode_matrix. Nothing about the page or the DOM is used."""

# RS block structure, ISO/IEC 18004 table 9: version -> ECL -> [(count, total codewords, data codewords)]
BLOCKS = {
    14: {"L": [(3, 145, 115), (1, 146, 116)]},
    22: {"H": [(34, 37, 13)]},
    23: {"H": [(16, 45, 15), (14, 46, 16)], "Q": [(11, 54, 24), (16, 55, 25)]},
    24: {"H": [(30, 46, 16), (2, 47, 17)]},
    25: {"H": [(22, 45, 15), (13, 46, 16)]},   # ISO/IEC 18004 table 9 (Dec 19: vCard gained YouTube)
}
# alignment pattern centres, ISO/IEC 18004 annex E
ALIGN = {14: [6, 26, 46, 66], 20: [6, 34, 62, 90], 21: [6, 28, 50, 72, 94], 22: [6, 26, 50, 74, 98], 23: [6, 30, 54, 78, 102],
         24: [6, 28, 54, 80, 106], 25: [6, 32, 58, 84, 110], 26: [6, 30, 58, 86, 114], 27: [6, 34, 62, 90, 118]}
ECL_BITS = {"L": 1, "M": 0, "Q": 3, "H": 2}
MASKS = [lambda i, j: (i + j) % 2 == 0, lambda i, j: i % 2 == 0, lambda i, j: j % 3 == 0, lambda i, j: (i + j) % 3 == 0,
         lambda i, j: (i // 2 + j // 3) % 2 == 0, lambda i, j: (i * j) % 2 + (i * j) % 3 == 0,
         lambda i, j: ((i * j) % 2 + (i * j) % 3) % 2 == 0, lambda i, j: ((i * j) % 3 + (i + j) % 2) % 2 == 0]

EXP = [0] * 512
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x; LOG[_x] = _i; _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def mul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def div(a, b):
    return 0 if a == 0 else EXP[(LOG[a] - LOG[b]) % 255]


def poly_eval(p, x):   # p lowest degree first
    y = 0
    for c in reversed(p):
        y = mul(y, x) ^ c
    return y


def rs_correct(msg, nsym):
    """msg: codewords, highest power first. Returns (corrected, number of errors) or raises ValueError."""
    n = len(msg)
    synd = []
    for j in range(nsym):
        s = 0
        for v in msg:
            s = mul(s, EXP[j]) ^ v
        synd.append(s)
    if not any(synd):
        return list(msg), 0
    # Berlekamp-Massey: error locator sigma (lowest degree first)
    C, B, L, m, b = [1], [1], 0, 1, 1
    for k in range(nsym):
        d = synd[k]
        for i in range(1, L + 1):
            if i < len(C):
                d ^= mul(C[i], synd[k - i])
        if d == 0:
            m += 1
            continue
        T = list(C)
        coef = div(d, b)
        Bs = [0] * m + B
        C = C + [0] * max(0, len(Bs) - len(C))
        for i in range(len(Bs)):
            C[i] ^= mul(coef, Bs[i])
        if 2 * L <= k:
            L, B, b, m = k + 1 - L, T, d, 1
        else:
            m += 1
    C = C[:L + 1]
    if 2 * L > nsym:
        raise ValueError("too many errors")
    # Chien search: position i (power n-1-i) is an error if sigma(X^-1) == 0, X = alpha^(n-1-i)
    pos = [i for i in range(n) if poly_eval(C, EXP[(255 - (n - 1 - i)) % 255]) == 0]
    if len(pos) != L:
        raise ValueError("locator roots mismatch")
    # Forney (first consecutive root alpha^0)
    omega = [0] * nsym
    for i in range(nsym):
        for j in range(len(C)):
            if i + j < nsym:
                omega[i + j] ^= mul(synd[i], C[j])
    omega = omega[:L]
    dC = [C[i] if i % 2 == 1 else 0 for i in range(1, len(C))]   # formal derivative
    out = list(msg)
    for i in pos:
        X = EXP[n - 1 - i]
        Xi = EXP[(255 - (n - 1 - i)) % 255]
        num = poly_eval(omega, Xi)
        den = poly_eval(dC, Xi)
        if den == 0:
            raise ValueError("Forney denominator zero")
        out[i] ^= mul(X, div(num, den))
    # re-check
    for j in range(nsym):
        s = 0
        for v in out:
            s = mul(s, EXP[j]) ^ v
        if s:
            raise ValueError("correction failed")
    return out, L


def _bch(v, poly, deg):
    x = v << deg
    while x.bit_length() > deg:
        x ^= poly << (x.bit_length() - poly.bit_length())
    return (v << deg) | x


def decode_matrix(M):
    n = len(M); ver = (n - 17) // 4
    assert n == 17 + 4 * ver, "bad size"
    F = [[False] * n for _ in range(n)]

    def box(r0, c0, r1, c1):
        for r in range(max(0, r0), min(n, r1)):
            for c in range(max(0, c0), min(n, c1)):
                F[r][c] = True
    box(0, 0, 9, 9); box(0, n - 8, 9, n); box(n - 8, 0, n, 9)
    for i in range(n):
        F[6][i] = F[i][6] = True
    A = ALIGN[ver]
    for r in A:
        for c in A:
            if (r, c) in ((6, 6), (6, A[-1]), (A[-1], 6)):
                continue
            box(r - 2, c - 2, r + 3, c + 3)
    if ver >= 7:
        box(0, n - 11, 6, n - 8); box(n - 11, 0, n - 8, 6)
    # format info: both copies, nearest valid codeword (<= 3 bit errors)
    fa = [(i, 8) if i < 6 else (i + 1, 8) if i < 8 else (n - 15 + i, 8) for i in range(15)]
    fb = [(8, n - 1 - i) if i < 8 else (8, 15 - i) if i == 8 else (8, 14 - i) for i in range(15)]
    best = None
    for ecl, eb in ECL_BITS.items():
        for mask in range(8):
            bits = _bch((eb << 3) | mask, 0x537, 10) ^ 0x5412
            for cells in (fa, fb):
                dist = sum(M[r][c] != bool((bits >> i) & 1) for i, (r, c) in enumerate(cells))
                if best is None or dist < best[0]:
                    best = (dist, ecl, mask)
    assert best[0] <= 3, "format info unreadable"
    _, ecl, mask = best
    fmt_err = best[0]
    if ver >= 7:
        vb = _bch(ver, 0x1F25, 12)
        d1 = sum(M[i // 3][n - 11 + i % 3] != bool((vb >> i) & 1) for i in range(18))
        d2 = sum(M[n - 11 + i % 3][i // 3] != bool((vb >> i) & 1) for i in range(18))
        assert min(d1, d2) <= 3, "version info unreadable"
    mk = MASKS[mask]
    bits = []
    col, up = n - 1, True
    while col > 0:
        if col == 6:
            col -= 1
        for r in (range(n - 1, -1, -1) if up else range(n)):
            for c in (col, col - 1):
                if not F[r][c]:
                    bits.append(int(M[r][c] ^ mk(r, c)))
        col -= 2; up = not up
    blocks = [(t, k) for cnt, t, k in BLOCKS[ver][ecl] for _ in range(cnt)]
    total = sum(t for t, _ in blocks)
    cw = [int("".join(map(str, bits[i * 8:i * 8 + 8])), 2) for i in range(total)]
    data = [[] for _ in blocks]; ecc = [[] for _ in blocks]; p = 0
    for i in range(max(k for _, k in blocks)):
        for b, (t, k) in enumerate(blocks):
            if i < k:
                data[b].append(cw[p]); p += 1
    for i in range(max(t - k for t, k in blocks)):
        for b, (t, k) in enumerate(blocks):
            if i < t - k:
                ecc[b].append(cw[p]); p += 1
    assert p == total
    errs, fixed = [], []
    for b, (t, k) in enumerate(blocks):
        out, e = rs_correct(data[b] + ecc[b], t - k)
        errs.append(e); fixed.append(out[:k])
    stream = "".join(format(v, "08b") for blk in fixed for v in blk)
    assert stream[:4] == "0100", "expected byte mode"
    cl = 8 if ver < 10 else 16
    cnt = int(stream[4:4 + cl], 2)
    payload = bytes(int(stream[4 + cl + 8 * i: 12 + cl + 8 * i], 2) for i in range(cnt)).decode("utf-8")
    cap = [(t - k) // 2 for t, k in blocks]
    return payload, {"version": ver, "ecl": ecl, "mask": mask, "size": n, "errors": errs, "capacity": cap, "format_bit_errors": fmt_err}


# ------------------------------------------------------------------ image side
def _runs(line):
    out, start = [], 0
    for i in range(1, len(line) + 1):
        if i == len(line) or line[i] != line[start]:
            out.append((line[start], start, i - start)); start = i
    return out


def _finder_hits(B, w, h, horizontal=True):
    hits = []
    rng = range(h) if horizontal else range(w)
    for a in rng:
        line = [B[a][x] for x in range(w)] if horizontal else [B[y][a] for y in range(h)]
        r = _runs(line)
        for i in range(len(r) - 4):
            seq = r[i:i + 5]
            if [s[0] for s in seq] != [1, 0, 1, 0, 1]:
                continue
            ls = [s[2] for s in seq]
            u = sum(ls) / 7.0
            if u < 1.2:
                continue
            if all(abs(ls[j] - u * m) <= u * 0.6 * (1.6 if m == 3 else 1) for j, m in enumerate((1, 1, 3, 1, 1))):
                cen = seq[2][1] + seq[2][2] / 2.0
                hits.append((cen, a, u) if horizontal else (a, cen, u))
    return hits


def find_finders(B, w, h):
    hh = _finder_hits(B, w, h, True)
    vv = _finder_hits(B, w, h, False)
    cands = []
    for (x, y, u) in hh:   # a centre seen both across and down
        for (x2, y2, u2) in vv:
            if abs(x - x2) <= u and abs(y - y2) <= u:
                cands.append(((x + x2) / 2, (y + y2) / 2, (u + u2) / 2))
    clusters = []
    for c in cands:
        for cl in clusters:
            if abs(cl[0][0] - c[0]) <= 3 * c[2] and abs(cl[0][1] - c[1]) <= 3 * c[2]:
                cl.append(c); break
        else:
            clusters.append([c])
    clusters.sort(key=len, reverse=True)
    pts = [tuple(sum(v[i] for v in cl) / len(cl) for i in range(3)) for cl in clusters[:3]]
    assert len(pts) == 3, "three finder patterns not found"
    # top-left = the corner opposite the longest side
    import itertools
    d = lambda a, b: ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
    a, b, c = max(itertools.permutations(pts), key=lambda t: d(t[1], t[2]))
    tl = a
    # orient: tr is the one such that cross product is positive (clockwise in image coords)
    cross = (b[0] - tl[0]) * (c[1] - tl[1]) - (b[1] - tl[1]) * (c[0] - tl[0])
    tr, bl = (b, c) if cross > 0 else (c, b)
    return tl, tr, bl


def decode_image(img):
    """img: PIL image of the QR (any size, with or without quiet zone)."""
    g = img.convert("L")
    w, h = g.size
    px = g.load()
    lo = min(px[x, y] for x in range(0, w, 2) for y in range(0, h, 2))
    hi = max(px[x, y] for x in range(0, w, 2) for y in range(0, h, 2))
    t = (lo + hi) / 2.0
    B = [[1 if px[x, y] < t else 0 for x in range(w)] for y in range(h)]
    try:
        tl, tr, bl = find_finders(B, w, h)
        assert tl[0] < tr[0] and tl[1] < bl[1], "rotated"
    except AssertionError:
        tl = tr = bl = None
    if tl is None or True:
        # Screen capture, upright: the symbol's outer edge is the outer edge of the three finder patterns. Take the dark
        # extent (the quiet zone is light), confirm the 7-module finder rings at its corners, and grid from it.
        xs = [x for x in range(w) if any(B[y][x] for y in range(h))]
        ys = [y for y in range(h) if any(B[y][x] for x in range(w))]
        x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
        # module pitch from the top-left finder: its dark outer ring is exactly 7 modules wide
        run = 0
        yy = y0 + max(1, (y1 - y0) // 400)
        while x0 + run < x1 and B[yy][x0 + run]:
            run += 1
        u7 = run   # first dark run on the finder's top edge = 7 modules
        n_est = (x1 - x0) / (u7 / 7.0)
        guess = int(round((n_est - 17) / 4.0))
        last = None
        for ver in sorted(range(guess - 2, guess + 3), key=lambda v: abs(v - guess)):   # the 7-module edge is +-1px
            if ver not in ALIGN:
                continue
            n = 17 + 4 * ver
            pxm, pym = (x1 - x0) / n, (y1 - y0) / n
            M = [[B[min(h - 1, int(y0 + (r + 0.5) * pym))][min(w - 1, int(x0 + (c + 0.5) * pxm))] == 1 for c in range(n)] for r in range(n)]
            try:
                payload, info = decode_matrix(M)
            except (AssertionError, ValueError, KeyError) as ex:
                last = ex
                continue
            info["module_px"] = round(pxm, 2)
            return payload, info, M
        raise ValueError("no version decodes: %s" % last)
    u = (tl[2] + tr[2] + bl[2]) / 3.0
    dist = ((tr[0] - tl[0]) ** 2 + (tr[1] - tl[1]) ** 2) ** 0.5
    n_est = dist / u + 7
    ver = int(round((n_est - 17) / 4.0))
    n = 17 + 4 * ver
    # affine map: module (row, col) centre -> pixel; finder centres sit at module 3.5
    ex = ((tr[0] - tl[0]) / (n - 7), (tr[1] - tl[1]) / (n - 7))
    ey = ((bl[0] - tl[0]) / (n - 7), (bl[1] - tl[1]) / (n - 7))
    M = []
    for r in range(n):
        row = []
        for c in range(n):
            x = tl[0] + (c + 0.5 - 3.5) * ex[0] + (r + 0.5 - 3.5) * ey[0]
            y = tl[1] + (c + 0.5 - 3.5) * ex[1] + (r + 0.5 - 3.5) * ey[1]
            xi, yi = int(x), int(y)
            row.append(px[min(w - 1, max(0, xi)), min(h - 1, max(0, yi))] < t)
        M.append(row)
    payload, info = decode_matrix(M)
    info["module_px"] = round((ex[0] ** 2 + ex[1] ** 2) ** 0.5, 2)
    return payload, info, M
