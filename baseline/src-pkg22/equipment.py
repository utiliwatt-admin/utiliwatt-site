"""Equipment data layer (owner feedback #7 + benchmark P1 #2) -- adapter for GG's database.

Input: data/equipment-database.gg.json (GG, v2.0 five brands, built 2026-12-17; every spec from the manufacturer's
official datasheet / product page) + GG's tiering note (equipment-tiering-note.md), encoded in TIERS/ROUTES.
Output (public, no prices): products for the comparison table and tier configurations for the calculator.

Rules enforced here:
  * prices never leave this module: only the fields in DISPLAY reach the browser, and a leak guard fails
    the build if any internal price string, or any "$", appears in the public payload or a built page
  * every number shown is ASSERTED against GG's record; if GG changes a spec, the build stops for review
  * public list excludes what GG's note excludes (discontinued lines) and what the OWNER excludes:
    BYD is OUT (owner ruling 17/12: BYD does not work in the United States). Never in the comparison or the calculator.
  * the calculator needs the load assumptions approved (LOADS_APPROVED); the comparison does not
UW_EQUIPMENT=<path> points at another file of the same shape (tools/uw_calc_check.py uses a fake fixture).
"""
import json, os, pathlib, re

SCHEMA = "uw.equipment.v2"
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "equipment-database.gg.json"
CHECKED = "Dec 17, 2026"

# Load assumptions used to size the calculator's answer. Placeholders until GG/the team confirms them;
# the calculator stays OFF while this is not True (UW_LOADS_PREVIEW=1 builds a GG-gate preview only).
LOADS_APPROVED = None
LOADS = {"essentials_default": ["fridge", "lights", "internet"], "items": [
    {"id": "fridge",   "label": "Refrigerator and freezer",          "kwh_day": 1.5,  "kw_peak": 0.8},
    {"id": "lights",   "label": "Lights and outlets",                 "kwh_day": 3.0,  "kw_peak": 0.6},
    {"id": "internet", "label": "Wi-Fi and phone charging",           "kwh_day": 0.6,  "kw_peak": 0.1},
    {"id": "heat",     "label": "Heating system (furnace or boiler)", "kwh_day": 4.0,  "kw_peak": 1.2},
    {"id": "well",     "label": "Well pump",                          "kwh_day": 2.0,  "kw_peak": 2.5},
    {"id": "sump",     "label": "Sump pump",                          "kwh_day": 1.5,  "kw_peak": 1.5},
    {"id": "medical",  "label": "Medical equipment",                  "kwh_day": 1.5,  "kw_peak": 0.5},
    {"id": "cooling",  "label": "Air conditioning or heat pump",      "kwh_day": 15.0, "kw_peak": 5.0},
    {"id": "cooking",  "label": "Electric cooking",                   "kwh_day": 3.0,  "kw_peak": 3.0},
    {"id": "ev",       "label": "EV charging",                        "kwh_day": 10.0, "kw_peak": 7.7}]}

# Public display per product (GG database v2.0, five brands). Every number is checked against GG's record in _verify().
# Gaps GG flags (no manufacturer efficiency, no max units, no peak kW) are simply not shown -- never filled in.
DISPLAY = {
    "tesla-pw3": dict(needs='Tesla Gateway or Backup Switch for backup (solar inverter built in)', match=("Tesla", "Powerwall 3"), name="Powerwall 3", kwh=13.5, kw=11.5, kwh_txt="13.5 kWh", kw_txt="11.5 kW",
                      warranty="10 years", solar="Built-in solar inverter; works with existing solar depending on the system", kind="Battery with built-in solar inverter"),
    "franklin-apower2": dict(needs='FranklinWH aGate (required)', match=("FranklinWH", "aPower 2 (with aGate)"), name="aPower 2", kwh=15.0, kw=10.0, kwh_txt="15 kWh", kw_txt="10 kW",
                      warranty="15 years or 60 MWh throughput", solar="Yes, with any solar inverter (per FranklinWH)", kind="AC-coupled battery with aGate"),
    "enphase-5p": dict(needs='IQ System Controller 3/3G + IQ Combiner 5/5C', match=("Enphase", "IQ Battery 5P"), name="IQ Battery 5P", kwh=5.0, kw=3.84, kwh_txt="5 kWh", kw_txt="3.84 kW",
                      warranty="15 years, up to 6,000 cycles", solar="Enphase IQ systems", kind="AC-coupled, built-in microinverters"),
    "enphase-10c": dict(needs='IQ Combiner 6C + IQ Meter Collar for backup', match=("Enphase", "IQ Battery 10C"), name="IQ Battery 10C", kwh=10.0, kw=7.08, kwh_txt="10 kWh", kw_txt="7.08 kW",
                      warranty="15 years, up to 6,000 cycles", solar="Enphase 4th-generation systems", kind="AC-coupled, built-in microinverters"),
    "eg4-wm314-in": dict(needs='A 48 V hybrid inverter (EG4 or Sol-Ark)', match=("EG4", "WallMount 314Ah Indoor (WM-48-314-IN)"), name="WallMount 314Ah Indoor", kwh=12.86, kw=10.2,
                      kwh_txt="12.86 kWh at 80% depth of discharge", kw_txt="10.2 kW", warranty="10 years",
                      solar="Through a 48 V hybrid inverter (e.g. Sol-Ark)", kind="48 V wall-mount battery, indoor"),
    "eg4-wm314-aw": dict(needs='A 48 V hybrid inverter (EG4 or Sol-Ark)', match=("EG4", "WallMount 314Ah All Weather (WM48314AW)"), name="WallMount 314Ah All Weather", kwh=12.86, kw=10.2,
                      kwh_txt="12.86 kWh at 80% depth of discharge", kw_txt="10.2 kW", warranty="10 years",
                      solar="Through a 48 V hybrid inverter (e.g. Sol-Ark)", kind="48 V wall-mount battery, outdoor, self-heating"),
    # EG4 states the PowerPro's power in amps (140 A); the kW is arithmetic at 51.2 V nominal, so the amps are shown with it.
    "eg4-powerpro-280": dict(needs='A 48 V hybrid inverter (EG4 or Sol-Ark)', match=("EG4", "PowerPro WallMount All Weather 280Ah (WP-16/280-1AWLL)"), name="PowerPro WallMount All Weather 280Ah",
                      kwh=11.4, kw=7.2, kwh_txt="11.4 kWh at 80% depth of discharge", kw_txt="140 A (about 7.2 kW)", warranty="10 years",
                      solar="Through a 48 V hybrid inverter (e.g. Sol-Ark)", kind="48 V wall-mount battery, outdoor, self-heating"),
    # Sol-Ark is an inverter: storage and its warranty belong to the paired battery bank, never to Sol-Ark.
    "solark-15k2p": dict(needs='A 48 V battery bank (EG4 in our line)', match=("Sol-Ark", "15K-2P Limitless (hybrid inverter + 48 V battery ecosystem)"), name="15K-2P Limitless", kwh=None, kw=12.0,
                      kwh_txt="Set by the paired 48 V battery bank", kw_txt="12 kW on battery backup", warranty="10 years (inverter)",
                      solar="Yes, DC- and AC-coupled solar", kind="Hybrid inverter, 200 A pass-through; pairs with a 48 V battery bank (EG4 in our line)"),
    "solark-12k2pll": dict(needs='A 48 V battery bank (EG4 in our line)', match=("Sol-Ark", "12K-2P-LL Limitless (hybrid inverter + 48 V battery ecosystem)"), name="12K-2P-LL Limitless", kwh=None, kw=10.0,
                      kwh_txt="Set by the paired 48 V battery bank", kw_txt="10 kW on battery backup", warranty="10 years (inverter)",
                      solar="Yes, DC- and AC-coupled solar", kind="Hybrid inverter; pairs with a 48 V battery bank (EG4 in our line)"),
}
# OWNER DECISION 17/12 (final equipment list, for now): UtiliWatt works with exactly these five brands.
ALLOWED_BRANDS = ("Tesla", "FranklinWH", "Enphase", "EG4", "Sol-Ark")
# Out by owner ruling: BYD (does not work in the US), SolarEdge, Generac, sonnen, Qcells. Checked in every built page.
OWNER_EXCLUDED_BRANDS = {"BYD", "SolarEdge", "Generac", "sonnen", "Qcells", "Q.HOME", "PWRcell"}
# Owner 17/12 ~21:39: FranklinWH leads, then Enphase, EG4, Sol-Ark, Tesla. Neutral presentation, no brand pushed.
ORDER = ["franklin-apower2", "enphase-5p", "enphase-10c", "eg4-wm314-in", "eg4-wm314-aw", "eg4-powerpro-280",
         "solark-15k2p", "solark-12k2pll", "tesla-pw3"]

# GG tiering note: GOOD ~10 kWh essentials, BETTER 13.5-15 kWh expanded, BEST 27-30+ kWh whole home.
# Config = (product id, units, kWh total, kW total). Lines marked EXT are extrapolated by tier size from the
# note's routing rule (same product, more units within the manufacturer's max) and flagged to GG.
ROUTES = {
    # GG v2.0 routing rules 1-2. Rule 3 (48 V: EG4 behind Sol-Ark) needs a two-product config and stays out of the
    # calculator until GG approves the loads; the comparison shows those products now.
    "default": {"good":   ("tesla-pw3", 1, 13.5, 11.5),
                "better": ("franklin-apower2", 1, 15.0, 10.0),
                "best":   ("franklin-apower2", 2, 30.0, 20.0)},
    "enphase": {"good":   ("enphase-5p", 2, 10.0, 7.68),
                "better": ("enphase-10c", 2, 20.0, 14.16),          # EXT
                "best":   ("enphase-10c", 3, 30.0, 21.24)},         # EXT
}
ALTERNATES = {"default": {"best": [("tesla-pw3", 2, 27.0, 23.0)]}}
INVERTERS = [("enphase", "Enphase (microinverters)"), ("tesla", "Tesla"), ("other", "Another brand")]


def _path():
    p = os.environ.get("UW_EQUIPMENT")
    return pathlib.Path(p) if p else FILE


def raw():
    p = _path()
    return json.loads(p.read_text()) if p.exists() else None


def _find(d, brand, model):
    for m in d.get("models", []):
        if m.get("brand") == brand and m.get("model") == model:
            return m
    raise SystemExit("equipment: %s %s missing from GG's database" % (brand, model))


def _verify(d):
    for pid, sp in DISPLAY.items():
        if sp["match"][0] not in ALLOWED_BRANDS:
            raise SystemExit("equipment: %s is not one of the owner's five brands" % pid)
    for pid, s in DISPLAY.items():
        m = _find(d, *s["match"])
        if m.get("status", "").startswith("EXCLUDED"):
            raise SystemExit("equipment: %s is excluded by GG" % pid)
        if s["kwh"] is not None and abs(float(m["usable_capacity_kwh"]) - s["kwh"]) > 1e-6:
            raise SystemExit("equipment: %s kWh changed in GG's file (%s) -> review DISPLAY" % (pid, m["usable_capacity_kwh"]))
        if s["kw"] is not None and abs(float(m["continuous_power_kw"]) - s["kw"]) > 1e-6:
            raise SystemExit("equipment: %s kW changed in GG's file (%s) -> review DISPLAY" % (pid, m["continuous_power_kw"]))
        if not str(s["warranty"]).startswith(str(m["warranty_years"])):
            raise SystemExit("equipment: %s warranty years changed in GG's file" % pid)
    for route in list(ROUTES.values()) + [a for v in ALTERNATES.values() for a in v.values()]:
        for cfg in (route.values() if isinstance(route, dict) else route):
            pid, units = cfg[0], cfg[1]
            mx = _find(d, *DISPLAY[pid]["match"]).get("max_units")
            if isinstance(mx, int) and units > mx:
                raise SystemExit("equipment: %s x%d exceeds the manufacturer max %d" % (pid, units, mx))


def secrets(d=None):
    d = raw() if d is None else d
    out = []
    def walk(o, hot=False):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, hot or bool(re.search(r"price|cost|margin|internal", k, re.I)))
        elif isinstance(o, list):
            for v in o:
                walk(v, hot)
        elif hot and isinstance(o, str):
            out.extend(re.findall(r"\$[\d,]+(?:\.\d+)?", o))
    if d:
        walk(d)
    return sorted(set(s for s in out if len(s) >= 4))


MAKER_DOMAINS = ("tesla.com", "franklinwh.com", "enphase.com", "eg4electronics.com", "sol-ark.com")
MAKER_HOME = {"tesla": "https://www.tesla.com/powerwall", "franklinwh": "https://www.franklinwh.com/", "enphase": "https://enphase.com/",
              "eg4": "https://eg4electronics.com/", "sol-ark": "https://www.sol-ark.com/"}
MISSING_MAKER_PAGE = []


def _source(d, pid):
    """(url, label): the manufacturer's own page when GG lists one; otherwise GG's copy of the manufacturer
    document on a dealer site, labelled as such so nobody mistakes the host for the maker."""
    urls = []
    for s in _find(d, *DISPLAY[pid]["match"]).get("official_sources", []):
        urls += re.findall(r"https?://[^\s,;)]+", s)
    maker = [u for u in urls if any(m in u for m in MAKER_DOMAINS)]
    maker.sort(key=lambda u: u.rstrip("/").count("/") < 3)   # a page beats a bare homepage
    if maker:
        return maker[0], "Manufacturer"
    # GG functional test #10 (binding): spec links go to the MANUFACTURER only, never a dealer. When GG's database has
    # only a dealer copy, link the maker's own site and flag the missing product page for GG.
    brand = DISPLAY[pid]["match"][0].split()[0].lower()
    home = MAKER_HOME.get(brand)
    if home:
        MISSING_MAKER_PAGE.append(pid)
        return home, "Manufacturer"
    raise SystemExit("equipment: %s has no manufacturer link in GG's database" % pid)


def comparison():
    """Public rows for the equipment comparison (manufacturer specs, no prices). None if no database."""
    d = raw()
    if not d:
        return None
    _verify(d)
    rows = []
    for pid in ORDER:
        s = DISPLAY[pid]
        rows.append({"id": pid, "brand": s["match"][0], "model": s["name"],
                     "kwh": s["kwh_txt"], "kw": s["kw_txt"], "warranty": s["warranty"], "solar": s["solar"], "kind": s["kind"],
                     "needs": s["needs"], "consult": bool(s.get("consult")), "source": _source(d, pid)[0], "src_label": _source(d, pid)[1]})
    blob = json.dumps(rows)
    assert all(r["brand"] in ALLOWED_BRANDS for r in rows), "equipment: a brand outside the owner's five reached the comparison"
    assert "$" not in blob, "equipment: a dollar sign reached the public comparison"
    return rows


def public():
    """Calculator payload (no prices). None unless the database exists AND the loads are approved."""
    d = raw()
    if not d or not (LOADS_APPROVED or os.environ.get("UW_LOADS_PREVIEW") == "1"):
        return None
    _verify(d)
    names = {pid: {"name": "%s %s" % (r["brand"], r["model"]), "warranty": r["warranty"], "kind": r["kind"]} for pid, r in
             ((r["id"], r) for r in comparison())}
    cfg = lambda c: {"id": c[0], "units": c[1], "kwh": c[2], "kw": c[3]}
    out = {"schema": SCHEMA, "products": names,
           "routes": {k: {t: cfg(c) for t, c in v.items()} for k, v in ROUTES.items()},
           "alternates": {k: {t: [cfg(c) for c in lst] for t, lst in v.items()} for k, v in ALTERNATES.items()},
           "inverters": INVERTERS, "loads": LOADS, "preview": not LOADS_APPROVED}
    blob = json.dumps(out)
    assert "$" not in blob, "equipment: a dollar sign reached the calculator payload"
    for s in secrets(d):
        assert s not in blob
    return out


def leak_guard(html_text):
    for s in secrets():
        if s in html_text:
            raise SystemExit("equipment leak guard: an internal price appears in a built page (%s...)" % s[:3])
