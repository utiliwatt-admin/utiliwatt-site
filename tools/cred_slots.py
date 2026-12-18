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
        "electrical": "A-000003", "insurance": "TEST CARRIER ONLY"}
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
    check(trust and all(TEST[k] in trust.group(1) for k in want_t) and not any(TEST[k] in trust.group(1) for k in set(TEST) - want_t)
          and foot and all(TEST[k] in foot.group(1) for k in want_f) and not any(TEST[k] in foot.group(1) for k in set(TEST) - want_f)
          and ld.get("legalName") == TEST["legal_name"] and ids == {CR.SLOTS[k][0]: TEST[k] for k in TEST if "ld" in CR.SLOTS[k][1] and k != "legal_name"}
          and body.count("Reg. #000001") == len({"trust", "footer"} & set(CR.SLOTS["hic"][1])), "slots filled in the prepared places only: " + f.name)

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
import shutil; shutil.rmtree(tmp) if not KEEP else print("KEPT", tmp)
print("CRED SLOTS", "PASS" if all(ok) else "FAIL", "%d/%d" % (sum(ok), len(ok)))
sys.exit(0 if all(ok) else 1)
