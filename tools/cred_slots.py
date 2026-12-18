"""Proves the prepared credential slots. Never ships anything.

1. The real staging build (empty slots) renders no credential markup, text or structured data.
2. A throwaway build in a temp dir, with obviously fake TEST values, drops each value into exactly
   the prepared places (trust line, footer, JSON-LD) on home and all 15 cities.
3. The guard rejects a credential claim in copy while its slot is empty.
Usage: python3 tools/cred_slots.py
"""
import sys, re, json, runpy, tempfile, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
KEEP = "--keep" in sys.argv
import credentials as CR

ok = []
def check(cond, msg):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + msg)

# 1. empty slots in the real staging output
for f in [ROOT / "out/staging/index.html"] + sorted((ROOT / "out/staging/cities").glob("*.html")):
    h = f.read_text(); body = h.split("</style>")[-1]
    check(all(CR.CREDS[k] is None for k in CR.SLOTS) and "cr-reg" not in body and "ft-cred" not in body
          and "legalName" not in h and '"identifier"' not in h, "empty slots render nothing: " + f.name)

# 2. throwaway build with fake values
TEST = {"legal_name": "TEST NAME ONLY", "sos_id": "000000001", "hic": "000001", "csl": "CS-000002",
        "electrical": "A-000003", "insurance": "TESTPOL-0004"}
for k, v in TEST.items():
    CR.CREDS[k] = {"value": v, "doc": "TEST", "issued": "2000-01-01"}
CR._check()
tmp = pathlib.Path(tempfile.mkdtemp(prefix="credslots-", dir=ROOT.parent))
sys.argv = ["build.py", "staging", "--cities=v2", "--out=%s" % tmp]
runpy.run_path(str(SRC / "build.py"), run_name="__main__")
pages = [tmp / "index.html"] + sorted((tmp / "cities").glob("*.html"))
for f in pages:
    h = f.read_text(); body = h.split("</style>")[-1]
    trust = re.search(r'<p class="cr-reg">(.*?)</p>', body); foot = re.search(r'<p class="ft-cred">(.*?)</p>', body)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h).group(1))
    ids = {i["name"]: i["value"] for i in ld.get("identifier", [])}
    want_t = {k for k in TEST if "trust" in CR.SLOTS[k][1]}; want_f = {k for k in TEST if "footer" in CR.SLOTS[k][1]}
    tv = lambda place: " · ".join(TEST[k] for k in TEST if place in CR.SLOTS[k][1])   # SLOTS order = render order
    check(trust and trust.group(1) == tv("trust") and foot and foot.group(1) == tv("footer")
          and ld.get("legalName") == TEST["legal_name"] and ids == {CR.SLOTS[k][0]: TEST[k] for k in TEST if "ld" in CR.SLOTS[k][1] and k != "legal_name"}
          and TEST["legal_name"] not in body.split('<script type="application/ld+json">')[0]
          and not re.search(r"(?i)Reg\.|License|insurance|business ID", (trust.group(1) + foot.group(1))),
          "filled slots show ONLY the document numbers, in the prepared places only (no label, icon or words): " + f.name)

# 3. guard rejects an invented claim while the slot is empty
for k in CR.SLOTS:
    CR.CREDS[k] = None
g = runpy.run_path(str(SRC / "build.py"), run_name="cred_probe")
base = (ROOT / "out/staging/index.html").read_text()
for k, phrase in {"hic": "Registered home improvement contractor", "insurance": "Fully insured", "csl": "Construction supervisor on every job",
                  "electrical": "Master electrician on staff", "legal_name": "UtiliWatt LLC", "sos_id": "Business ID 1234567"}.items():
    bad = base.replace("<main id=\"main\" tabindex=\"-1\">", "<main id=\"main\" tabindex=\"-1\"><p>%s</p>" % phrase, 1)
    try:
        g["guard"](bad, "probe"); caught = False
    except AssertionError:
        caught = True
    check(caught, "guard blocks invented '%s' claim" % k)
# 4. Drayton's rule: internal "awaiting document" tag, never public; no standalone Safety & Credentials section
import subprocess
log = subprocess.run([sys.executable, str(SRC / "build.py"), "staging", "--cities=v2"], capture_output=True, text=True, cwd=ROOT).stdout
check(all(v == CR.AWAITING for v in CR.status().values()) and ("%s: %s" % (CR.AWAITING, ", ".join(CR.SLOTS))) in log,
      "every empty slot carries the internal tag '%s' (build log)" % CR.AWAITING)
served = [p for p in (ROOT / "out/staging").rglob("*") if p.is_file() and p.suffix in (".html", ".js", ".json", ".css", ".txt", ".xml", ".vcf")]
check(served and not any(CR.AWAITING in p.read_text(errors="ignore").lower() for p in served), "the tag never reaches a served file (%d files)" % len(served))
check(not any(re.search(r'(?i)<section[^>]*id="[^"]*(?:safety|credential)|<h2[^>]*>[^<]*(?:safety|credential)', p.read_text()) for p in served if p.suffix == ".html"),
      "no standalone Safety & Credentials section on any page")
import shutil; shutil.rmtree(tmp) if not KEEP else print("KEPT", tmp)
print("CRED SLOTS", "PASS" if all(ok) else "FAIL", "%d/%d" % (sum(ok), len(ok)))
sys.exit(0 if all(ok) else 1)
