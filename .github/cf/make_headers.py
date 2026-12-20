#!/usr/bin/env python3
"""Write <dist>/_headers for Cloudflare Pages: security headers for every page.

The Content-Security-Policy allows scripts only from this site plus the exact inline scripts found in the HTML
being deployed (sha256 hashes computed here, at deploy time, so they always match). Data goes only to this site and
api.utiliwatt.com. Usage: make_headers.py <dist dir>"""
import base64, glob, hashlib, os, re, sys

API = "https://api.utiliwatt.com"


def inline_hashes(dist):
    out = set()
    for f in glob.glob(os.path.join(dist, "**", "*.html"), recursive=True):
        s = open(f, encoding="utf-8").read()
        if re.search(r"<[^>]+\son[a-z]+\s*=", s):
            sys.exit("inline event handler in %s: not allowed by the policy" % f)
        for attrs, body in re.findall(r"<script(\b[^>]*)>(.*?)</script>", s, re.S):
            if "src=" in attrs:
                continue
            t = re.search(r'type="([^"]+)"', attrs)
            if t and t.group(1) not in ("text/javascript", "module"):
                continue          # JSON data blocks are never executed
            out.add("'sha256-%s'" % base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode())
    return sorted(out)


def build(dist):
    csp = "; ".join([
        "default-src 'self'",
        "script-src 'self' " + " ".join(inline_hashes(dist)),
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob:",
        "font-src 'self'",
        "connect-src 'self' " + API,
        "form-action 'self' " + API,
        "frame-ancestors 'none'",
        "frame-src 'none'",
        "object-src 'none'",
        "base-uri 'self'",
        "manifest-src 'self'",
        "worker-src 'self'",
        "upgrade-insecure-requests",
    ])
    lines = [
        "/*",
        "  Content-Security-Policy: " + csp,
        # includeSubDomains only after the DNS inventory confirms every subdomain is HTTPS (runbook step 2)
        "  Strict-Transport-Security: max-age=31536000",
        "  X-Content-Type-Options: nosniff",
        "  X-Frame-Options: DENY",
        "  Referrer-Policy: strict-origin-when-cross-origin",
        "  Permissions-Policy: camera=(), microphone=(), payment=(), usb=(), geolocation=(self)",
        "  Cross-Origin-Opener-Policy: same-origin",
        "",
        "/sw.js",
        "  Cache-Control: no-cache",
        "",
        "/assets/style.*.css",
        "  Cache-Control: public, max-age=31536000, immutable",
        "",
        "https://:project.pages.dev/*",       # the pages.dev addresses (production alias and previews) stay out of search
        "  X-Robots-Tag: noindex",
        "",
        "https://:version.:project.pages.dev/*",
        "  X-Robots-Tag: noindex",
        "",
    ]
    if any(len(l) > 2000 for l in lines):
        sys.exit("a header line is over Cloudflare's 2000-character limit")
    return "\n".join(lines)


if __name__ == "__main__":
    d = sys.argv[1]
    txt = build(d)
    with open(os.path.join(d, "_headers"), "w", encoding="utf-8") as f:
        f.write(txt)
    print(txt)
