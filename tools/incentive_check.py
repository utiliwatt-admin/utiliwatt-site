"""Daily incentive check (owner, Dec 19): read every official source the site cites and compare its key facts with
the saved baseline. All 351 towns depend on a handful of official pages, so every source is read every day.

  python3 tools/incentive_check.py            report only; exit 0 = no change, 1 = a change, 2 = a source unreachable
  python3 tools/incentive_check.py --accept   save today's facts as the baseline (only after a person or the rules allow)
  python3 tools/incentive_check.py --stamp    no change: today's date as auto_checked, and on today's group of towns
                                              (each town has its own weekday, data/town-checks.json)
  python3 tools/incentive_check.py --stamp-manual   a person confirmed the National Grid pages today
  python3 tools/incentive_check.py --alert approval|removed|unreachable "line" ...   alert for info@ + Telegram

The facts compared are the dollar amounts on each page, and on the ConnectedSolutions+ page the towns it names.
A change never edits the site by itself: the daily job follows the three rules approved by the owner."""
import datetime, hashlib, html, json, os, re, ssl, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MATRIX = ROOT / "baseline" / "data" / "towns-matrix-351.gg.json"
BASE = ROOT / "data" / "incentive-baseline.json"
CHECKS = ROOT / "data" / "incentive-checks.json"
TOWNS = ROOT / "data" / "town-checks.json"   # owner, Dec 19: every town has its own day of the week


def auto_ok(t):
    """A town whose terms the automated sources confirm: the base program of National Grid or Eversource (Mass Save,
    Eversource and Cape Light pages state $275/kW for all sponsors), and Belmont Light (its own page)."""
    u = t["utility"]
    return (t["program"] == "ConnectedSolutions" and u.startswith(("National Grid", "Eversource"))) or u.startswith("Belmont Light")


def stamp_towns(today, manual=False):
    towns = json.loads(MATRIX.read_text())["towns"]
    d = json.loads(TOWNS.read_text()) if TOWNS.exists() else {}
    for i, t in enumerate(sorted(towns, key=lambda r: r["city"])):
        rec = d.setdefault(t["city"], {"day": i % 7, "checked": t.get("date_last_verified")})
        if manual:
            if t["program"] == "ConnectedSolutions+":
                rec["checked"] = today
        elif rec["day"] == datetime.date.fromisoformat(today).weekday() and auto_ok(t):
            rec["checked"] = today
    TOWNS.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n")
EXTRA = [   # program cards on the home page (src/build.py programs())
    "https://www.nationalgrid.com/us/ma/connectedsolutionsplus",
    "https://www.nationalgrid.com/us/ma/electric/home/ways-to-save/energy-saving-programs/connectedsolutions/battery-program",
    "https://www.eversource.com/residential/save-money-energy/energy-efficiency-programs/demand-response/battery-storage-demand-response/ema",
    "https://www.capelightcompact.org/wp-content/uploads/2025/02/ma_resi_battery_program_materials-2-28-26.pdf",
    "https://www.masssave.com/Rebates-and-Incentives/Batteries",
]
# National Grid's site answers automated reading with a Cloudflare challenge. We never get around bot protection:
# these pages are confirmed by a person (--stamp-manual), and the site shows the older date until then.
MANUAL_HOSTS = ("www.nationalgrid.com",)
# Static reference documents, not program terms: read when reachable, never block the daily stamp.
REFERENCE = ("https://www.mass.gov/doc/electric-franchises-2021/download",)
CSPLUS = "https://www.nationalgrid.com/us/ma/connectedsolutionsplus"


def sources():
    towns = json.loads(MATRIX.read_text())["towns"]
    urls = {t["official_source_url"] for t in towns if t.get("official_source_url")} | set(EXTRA)
    return sorted(urls), sorted(t["city"] for t in towns)


def fetch(url):
    ca = "/root/.ccr/ca-bundle.crt"
    ctx = ssl.create_default_context(cafile=ca if os.path.exists(ca) else None)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (incentive-check)"})
    with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
        return r.read(), r.headers.get("Content-Type", "")


def text_of(body, ctype):
    if "pdf" in ctype or body[:4] == b"%PDF":
        try:
            from pypdf import PdfReader   # optional; without it a PDF is compared by its bytes
            import io
            return " ".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(body)).pages)
        except Exception:
            return None
    s = body.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", s)
    s = html.unescape(re.sub(r"(?s)<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s)


def facts(url, body, ctype, towns):
    t = text_of(body, ctype)
    if t is None:
        return {"bytes_sha256": hashlib.sha256(body).hexdigest()}
    money = sorted(set(re.findall(r"\$\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:/|per)\s?kW)?", t)), key=str)
    f = {"amounts": [re.sub(r"\s", "", m) for m in money]}
    if url == CSPLUS:
        f["towns_named"] = [c for c in towns if re.search(r"\b%s\b" % re.escape(c), t)]
    return f


ALERT = ROOT / "data" / "incentive-alert.json"


def write_alert(kind, lines):
    """Owner, Dec 19: approval requests, removed towns and unreachable sources go to info@ and the Telegram group.
    Commit and push this file to site-source, then POST https://api.utiliwatt.com/v1/ops/incentive-alert (no body)."""
    assert kind in ("approval", "removed", "unreachable") and lines
    today = datetime.date.today().isoformat()
    aid = "%s-%s-%s" % (today, kind, hashlib.sha256("\n".join(lines).encode()).hexdigest()[:10])
    ALERT.write_text(json.dumps({"id": aid, "kind": kind, "lines": [l[:400] for l in lines[:30]]}, indent=1) + "\n")
    return aid


def main(argv):
    if argv[:1] == ["--alert"]:   # --alert KIND "line" "line" ...
        print(write_alert(argv[1], argv[2:])); return 0
    urls, towns = sources()
    today = datetime.date.today().isoformat()
    base = json.loads(BASE.read_text()) if BASE.exists() else {}
    now, report, worst = {}, [], 0
    for u in urls:
        if u.split("/")[2] in MANUAL_HOSTS:
            report.append({"url": u, "status": "manual (site blocks automated reading; a person confirms)"}); continue
        try:
            body, ct = fetch(u)
            now[u] = facts(u, body, ct, towns)
        except Exception as ex:   # unreachable is reported, never read as "program ended"
            report.append({"url": u, "status": "unreachable", "error": str(ex)[:200]})
            if u not in REFERENCE:
                worst = max(worst, 2)
            continue
        old = base.get(u)
        if old is None:
            report.append({"url": u, "status": "new (no baseline yet)"}); worst = max(worst, 1)
        elif old != now[u]:
            d = {"url": u, "status": "changed"}
            for k in set(old) | set(now[u]):
                a, b = old.get(k), now[u].get(k)
                if a != b:
                    d[k] = {"removed": sorted(set(a or []) - set(b or [])) if isinstance(a, list) else a,
                            "added": sorted(set(b or []) - set(a or [])) if isinstance(b, list) else b}
            report.append(d); worst = max(worst, 1)
        else:
            report.append({"url": u, "status": "unchanged"})
    if "--accept" in argv:
        BASE.parent.mkdir(exist_ok=True)
        BASE.write_text(json.dumps({**base, **now}, indent=1, sort_keys=True) + "\n")
    if "--stamp" in argv:
        if worst:
            print("refusing --stamp: not every source was read and unchanged", file=sys.stderr); return 3
        CHECKS.parent.mkdir(exist_ok=True)
        d = json.loads(CHECKS.read_text()); d["auto_checked"] = today
        CHECKS.write_text(json.dumps(d, indent=1) + "\n")
        stamp_towns(today)   # today's group of towns (about 50), when its terms are confirmed by the automated sources
    if "--stamp-manual" in argv:   # only when a person has looked at every National Grid page in a normal browser
        d = json.loads(CHECKS.read_text()); d["manual_checked"] = today
        CHECKS.write_text(json.dumps(d, indent=1) + "\n")
        stamp_towns(today, manual=True)   # every ConnectedSolutions+ town
    print(json.dumps({"date": today, "result": ["no change", "change", "unreachable"][worst], "sources": report}, indent=1))
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
