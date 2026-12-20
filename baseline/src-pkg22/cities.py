# City data — one record per city. Sources: TOP-15-FOCUS-AREAS.md (utility, ACS 2020–2024 census facts, flags)
# and Super Plan §6.1 (incentives verified Dec 16, 2026 on official National Grid pages).
# To add a city: append one record. Every fact here must have a source; leave a field out rather than guess.
from facts import VERIFIED  # single source (facts.py)
# pending=True: the city’s figures could not be re-confirmed on its own official National Grid page on 17/12
# (Lynn: conflicting sources; Bridgewater, Plainville: no dedicated city page found). Those pages show NO dollar
# figures until the owner/GG confirm them; remove the flag once confirmed.
CITIES = [
 dict(slug="medford", name="Medford", utility="National Grid", program="csplus", up="$7,500", rate="$300", deadline=False,
      region="north of Boston",
      intro="Medford is one of the few places in Massachusetts where National Grid offers its top ConnectedSolutions+ rebate. If your home is in one of the selected areas, a battery here can qualify for more incentive money than almost anywhere else in the state.",
      local="In Medford, the goal is usually the same: keep the heat, the fridge and the Wi-Fi on, and find out exactly what the address qualifies for.",
      facts=[],
      reasons=["One of the few towns with National Grid’s top ConnectedSolutions+ rebate.", 'Keep the heat, the fridge and the Wi-Fi on through an outage.', 'We check exactly what your address qualifies for.'],
      nearby=["malden", "winchester", "lexington"]),
 dict(slug="bridgewater", name="Bridgewater", utility="National Grid (some addresses Eversource)", program="csplus", up="$7,500", rate="$300", deadline=True, pending=True,
      region="next door to our base",
      intro="Bridgewater is about ten minutes from our East Bridgewater base, so this is home ground for us. Bridgewater is served by National Grid, and selected areas of town are on the ConnectedSolutions+ list. We check whether your street is in one of them before we talk numbers.",
      local="National Grid addresses in selected areas can qualify for the top ConnectedSolutions+ offer.",
      facts=[("Owner-occupied homes (Census)", "75.6%")],
      reasons=['About ten minutes from our East Bridgewater base: home ground for us.', 'Served by National Grid, with ConnectedSolutions+ in selected areas.', 'We confirm whether your street qualifies before we talk numbers.'],
      nearby=["east-bridgewater", "plainville", "foxborough"]),
 dict(slug="malden", name="Malden", utility="National Grid", program="csplus", up="$5,000", rate="$300", deadline=True,
      region="north of Boston",
      intro="Malden is on National Grid’s ConnectedSolutions+ list, with a rebate of up to $5,000 plus a performance rate in selected areas. Whether you own a single-family or a multi-family house, we start with the electrical panel and what has to stay on.",
      local="If more than one unit shares the building, tell us early. It changes how the system is wired and which circuits make sense to back up.",
      facts=[],
      reasons=["On National Grid’s ConnectedSolutions+ list, in selected areas.", 'Single- or multi-family: we start with the panel and what stays on.', 'Shared building? Tell us early. It changes how the system is wired.'],
      nearby=["medford", "lynn", "winchester"]),
 dict(slug="lynn", name="Lynn", utility="National Grid", program="csplus", up="$5,000", rate="$300", deadline=False, pending=True,
      region="on the North Shore",
      intro="Lynn sits on the North Shore coast, where a strong nor’easter can take out power to whole neighborhoods. Homes served by National Grid in selected areas of Lynn can qualify for ConnectedSolutions+, one of the stronger battery offers in the state.",
      local="ConnectedSolutions+ pays on how your battery performs during summer events. We walk you through how those events affect your payments, with the current figures for your address.",
      facts=[],
      reasons=["North Shore nor’easters can take out power to whole neighborhoods.", 'One of the stronger battery offers in the state, in selected areas.', 'We explain how summer events affect your payments.'],
      nearby=["malden", "medford", "winchester"]),
 dict(slug="plainville", name="Plainville", utility="National Grid", program="csplus", up="$5,000", rate="$300", deadline=True, pending=True,
      region="in Norfolk County",
      intro="Plainville is a smaller town served by National Grid, and it’s on the ConnectedSolutions+ list. It’s a good fit for homeowners who want reliable backup and want the incentive picture checked properly, not estimated.",
      local="About 70% of Plainville homes are owner-occupied, according to the Census. If yours has a garage, that is usually the simplest place to install the battery and gateway.",
      facts=[("Owner-occupied homes (Census)", "about 70%")],
      reasons=["On National Grid’s ConnectedSolutions+ list.", 'Your incentive picture checked properly, not estimated.', 'A garage is usually the simplest place for the battery and gateway.'],
      nearby=["foxborough", "bridgewater", "dover"]),
 dict(slug="worcester", name="Worcester", utility="National Grid", program="csplus", up="$5,000", rate="$300", deadline=False,
      region="in central Massachusetts",
      intro="Worcester is the second-largest city in New England, and central Massachusetts winters are hard on power lines. The December 2008 ice storm left much of the region dark for days. Homes in selected National Grid areas of Worcester can qualify for ConnectedSolutions+.",
      local="Ice on the lines is the classic Worcester outage. A battery sized for heat, the fridge and the sump pump covers what matters most while crews work.",
      facts=[],
      reasons=['Central Massachusetts winters are hard on power lines.', 'Ice on the lines is the classic Worcester outage.', 'Sized for heat, the fridge and the sump pump while crews work.'],
      nearby=["plainville", "foxborough", "weston"]),
 dict(slug="foxborough", name="Foxborough", utility="National Grid", program="csplus", up=None, rate=None, deadline=False, pending=True, hold=True,
      region="between Boston and Providence",
      intro="Foxborough has its own version of National Grid’s ConnectedSolutions+. There’s no upfront rebate: the money comes from summer performance. We confirm the current rate for your address.",
      local="Because the money here comes from summer performance rather than a one-time rebate, we size the system with both backup and summer events in mind.",
      facts=[("Owner-occupied homes (Census)", "74%")],
      reasons=['Foxborough has its own version of ConnectedSolutions+.', 'No upfront rebate: the money comes from summer performance.', 'We size for both backup and summer events.'],
      nearby=["plainville", "bridgewater", "dover"]),
 dict(slug="nantucket", name="Nantucket", utility="National Grid (Nantucket Electric)", program="csplus", up=None, rate=None, deadline=False, pending=True, hold=True,
      region="30 miles out to sea",
      intro="On Nantucket, power reaches the island through undersea cables from the mainland, and the island has its own ConnectedSolutions+ offer. We confirm the current rate for your address. We serve Nantucket selectively and plan each job around ferry logistics, so tell us your timing early.",
      local="Many island homes are seasonal. If the house sits empty part of the year, a battery keeps the essentials and monitoring running while you’re away.",
      facts=[("Home solar systems on record (MA SMART list)", "158")],
      reasons=['Island power arrives through undersea cables from the mainland.', "Seasonal home? Keep the essentials and monitoring running while you’re away.", 'Jobs planned around ferry logistics. Tell us your timing early.'],
      nearby=["cohasset", "bridgewater", "foxborough"]),
 dict(slug="weston", name="Weston", utility="Eversource", program="base", deadline=False,
      region="west of Boston",
      intro="Weston homes are served by Eversource and can take part in Mass Save’s ConnectedSolutions program. Larger homes often carry bigger loads, so whole-home backup is worth sizing carefully.",
      local="If you’re weighing a generator against a battery, we’ll give you a straight comparison for your house: noise, fuel, maintenance and what each can actually run.",
      facts=[],
      reasons=['Larger homes carry bigger loads. We size whole-home backup honestly.', 'A straight battery-versus-generator comparison for your house.', 'Noise, fuel, maintenance and what each can actually run.'],
      nearby=["newton", "needham", "dover"]),
 dict(slug="dover", name="Dover", utility="Eversource", program="base", deadline=False,
      region="southwest of Boston",
      intro="Dover is a quiet, heavily wooded town served by Eversource. Tree-lined roads are beautiful right up until a storm brings branches down on the lines, which is exactly when a battery earns its place.",
      local="If your home is on a well, put the well pump on your list. No power means no water, and that’s usually the first thing people miss.",
      facts=[],
      reasons=['Tree-lined roads: storms bring branches down on the lines.', 'On a well? No power means no water. Put the pump on your list.', 'A battery covers the essentials until the lines are back.'],
      nearby=["dedham", "needham", "weston"]),
 dict(slug="winchester", name="Winchester", utility="Eversource", program="base", deadline=False,
      region="north of Boston",
      intro="Winchester is served by Eversource, and about 82% of homes are owner-occupied, according to the Census. Most are single-family houses close to Boston, a natural fit for an essentials-first battery system.",
      local="Older homes sometimes need panel work before a battery goes in. We look at that during the assessment and put it in writing, so there are no surprises.",
      facts=[("Owner-occupied homes (Census)", "81.7%")],
      reasons=['Mostly single-family homes close to Boston.', 'A natural fit for an essentials-first battery system.', 'Older panels checked during the assessment, in writing.'],
      nearby=["medford", "lexington", "malden"]),
 dict(slug="cohasset", name="Cohasset", utility="National Grid", program="base", deadline=False,
      region="on the South Shore coast",
      intro="Cohasset sits right on the South Shore coast, where nor’easters bring wind, surge and outages most winters. It’s served by National Grid and can take part in Mass Save’s ConnectedSolutions program.",
      local="Near the water, we pay extra attention to where the equipment goes: garage or a sheltered outside wall, rated for the conditions.",
      facts=[],
      reasons=["Nor’easters bring wind, surge and outages most winters.", 'Garage or a sheltered outside wall, rated for the conditions.', 'Placement near the water gets extra attention.'],
      nearby=["east-bridgewater", "bridgewater", "dedham"]),
 dict(slug="needham", name="Needham", utility="Eversource", program="base", deadline=False,
      region="southwest of Boston",
      intro="Needham is served by Eversource, and about 83% of homes are owner-occupied, according to the Census. The plan starts the same way for every house here: your address and what has to stay on.",
      local="If you have solar already, including panels from another company, a battery can usually be added. We confirm compatibility during the assessment.",
      facts=[("Owner-occupied homes (Census)", "83%")],
      reasons=['Already have solar, even from another company? A battery can usually be added.', 'Compatibility confirmed during the assessment.', 'The plan starts with your address and what has to stay on.'],
      nearby=["dedham", "dover", "newton"]),
 dict(slug="lexington", name="Lexington", utility="Eversource", program="base", deadline=False,
      region="northwest of Boston",
      intro="Lexington is served by Eversource and can take part in Mass Save’s ConnectedSolutions program. Larger homes often have central air or electric heat, so we size the system to what you actually want running, not to a brochure.",
      local="If you heat or cool with a heat pump, it can be backed up, but it needs the right battery capacity. We’ll show you the numbers for your house.",
      facts=[],
      reasons=['Heat pumps can be backed up with the right battery capacity.', 'Sized to what you actually want running, not to a brochure.', 'Central air or electric heat? We show the numbers for your house.'],
      nearby=["winchester", "newton", "weston"]),
 dict(slug="newton", name="Newton", utility="Eversource", program="base", deadline=False,
      region="just west of Boston",
      intro="Newton is the largest city on our list, with more than 32,000 households across its villages, served by Eversource. Whether you’re near a village center or on a quiet side street, the plan starts with your address and what has to stay on.",
      local="If you work from home, put the home office and the router on your list. They need very little power to keep running.",
      facts=[("Households (Census)", "32,000+")],
      reasons=['Work from home? The office and router need very little power.', 'From village centers to quiet side streets, the plan starts with your address.', "More than 32,000 households across Newton’s villages."],
      nearby=["needham", "weston", "lexington"]),
]


# GG’s 351-town matrix is the single source for status and deadlines (Dec 17, 2026). Amounts must already agree:
# a mismatch stops the build for review instead of silently changing a city page.
def _overlay():
    try:
        import towns
        T = towns.gg351()
    except Exception:
        T = None
    if not T:
        return
    import json, pathlib
    RAW = {r["city"].lower(): r for r in json.loads((pathlib.Path(__file__).parent.parent / "data" / "towns-matrix-351.gg.json").read_text())["towns"]}
    for c in CITIES:
        r = T.get(c["name"].lower())
        if not r:
            continue
        if c.get("hold"):                      # owner hold: keep the source/scope, never the figure
            raw = RAW.get(c["name"].lower(), {})
            c["pending"] = True
            c["src_url"] = raw.get("official_source_url")
            c["src_date"] = raw.get("date_last_verified")
            c["scope"] = raw.get("eligibility_scope")
            continue
        rate = c.get("rate") or ("$275" if c["program"] == "base" else None)
        if r["status"] == "verified":
            if (c.get("up"), rate, c["program"]) != (r["upfront_max"], r["rate_per_kw"], r["program"]):
                raise SystemExit("cities: %s differs from GG’s matrix: %s vs %s" % (c["name"], (c.get("up"), rate), (r["upfront_max"], r["rate_per_kw"])))
            c["pending"] = False
            c["deadline"] = bool(r["deadline"])
            raw = RAW.get(c["name"].lower(), {})
            notes = raw.get("notes") or ""
            c["src_url"] = raw.get("official_source_url")
            c["src_date"] = raw.get("date_last_verified")
            c["scope"] = raw.get("eligibility_scope")
            # Show the deadline only where GG quoted it from the town page ("program pattern" = not quoted: held for GG)
            c["deadline_quoted"] = c["deadline"] and "program pattern" not in notes
        else:
            c["pending"] = True
_overlay()


# GG verification, Dec 20, 2026: Plainville's offer confirmed on its official town page ($5,000 rebate, $300/kW).
for _c in CITIES:
    if _c["slug"] == "plainville":
        _c.update(pending=False, deadline=True, deadline_quoted=False, scope="selected areas", src_date="2026-12-20",
                  src_url="https://www.nationalgrid.com/us/ma/connectedsolutionsplus-plainville")
