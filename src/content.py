"""Copy for the twelve homepage blocks. Facts (contacts, figures, dates, cities, equipment) are NOT typed here:
they come from the baseline single sources (facts.py, cities.py, equipment.py). Every operational promise carries
approval="GG" and is listed in the handoff report; staging shows a small 'GG approval' marker next to each."""

BENEFITS = [   # V2.1 confidence strip: four statements, no leasing contrast, no other claims
    ("bolt", "Automatic switch-over", "Takes over on its own in an outage, when the system is designed for it."),
    ("key", "Own your home backup system", "When you buy, you own it outright from installation."),
    ("pin", "Local team", "Based in East Bridgewater and Dedham, MA."),
]

# Block 02 and wizard step 2 share these ids (one state).
LOADS = [
    ("heating_cooling", "heat", "Heating and cooling"),
    ("refrigerator", "fridge", "Refrigerator"),
    ("well_pump", "well", "Well pump"),
    ("sump_pump", "sump", "Sump pump"),
    ("medical", "medical", "Medical equipment"),
    ("lights", "bulb", "Lights"),
    ("internet", "wifi", "Internet"),
    ("garage_door", "garage", "Garage door"),
    ("ev", "ev", "EV charging"),
]

SEASONS = {
    "winter": ("Winter", "Nor'easters and ice can take lines down for days. Backup keeps the heating system's controls and blower on while the roads are cleared."),
    "spring": ("Spring", "Heavy rain raises the water table. A sump pump that keeps running during an outage protects the basement when it matters most."),
    "summer": ("Summer", "Thunderstorms and heat waves strain the grid."),
    "fall": ("Fall", "Wind and falling branches bring early-season outages. A battery is ready before the first storm, with no fuel to store and no generator to start."),
}

INSTALL = {  # V2.1: one Garage / Exterior view (technical area held: not shown until supported). Views are Dot's C_03 set.
    "garage": ('Garage', 'An attached garage is often the simplest place: protected from weather and close to the electrical panel.'),
    "wall": ('Exterior', 'Some systems are rated for outdoor mounting on an exterior wall.'),
}
INSTALL_NOTE = "Every location follows the manufacturer's installation requirements and local code. You never need to open electrical equipment yourself."

INSTALL_POINTS = ["Access for service and the shutoff", "Room to park and open car doors", "Distance from openings",
                  "A dry, well-drained spot"]


HOW_STEPS = ["The grid loses power.", "The gateway isolates your home from the grid.", "The loads your system was designed for stay on."]

# V2.1 project journey: six stages, who does what, no implied schedule.
STEPS = [
    ("Home details", "You", "Your address and what should stay on. No contact details needed to see a starting point."),
    ("Preliminary plan", "UtiliWatt", "A suggested backup level and the programs that may apply. A starting point, not a price or a load study."),
    ("Assessment and written price", "UtiliWatt", "We review your home and panel, then give you one written quote with the scope and the total."),
    ("Permit, installation and inspection", "Independent contractor", "The contractor files the permit and installs the system; the local inspector checks the work."),
    ("Utility approval and activation", "Your utility", "Where applicable, the utility reviews the interconnection and approves the system before it is switched on."),
    ("Support and enrollment", "UtiliWatt", "We set up the app with you and help you enroll in the programs your home qualifies for."),
]

# V2.1 ownership: three positive starting points, subject to design and load assessment.
# Self-review rework (Drayton, Dec 18): each level carries a one-line promise and the loads it typically covers
# (Dot's C_01 load icons). Wording for GG check.
OWN_SUB = "Choose how much of your home stays powered. Every level is designed around your home and confirmed by a load assessment."
LEVELS = [
    ("Essential", "The essentials stay on.", [("fridge", "Refrigerator"), ("bulb", "Lights"), ("wifi", "Internet"), ("heat", "Heating controls")]),
    ("Expanded", "Essentials, plus bigger loads.", [("tier-1", "Everything in Essential"), ("well", "Well pump"), ("sump", "Sump pump"), ("heat", "Some cooling, where the design allows")]),
    ("Whole-Home", "Most of your home, as usual.", [("tier-2", "Everything in Expanded"), ("panel", "Most circuits on your panel"), ("battery", "Sized to your largest loads")]),
]

FAQ = [   # Drayton, Dec 18: only questions the page does not already answer elsewhere (no duplicated information)
    ("How much does a home battery cost?", "It depends on the equipment, how many batteries you need and your home's wiring. We don't publish prices because every home is different."),
    ("How long will the battery run my home?", "That depends on what you keep on and how much energy the system stores. Your plan gives a realistic range for your home. No battery runs forever, and we won't say otherwise."),
    ("What happens if I sell my home?", "An owned system is part of the home, like other equipment you own. The warranty registration and any program enrollment may need to be checked, and your real estate agent can advise on how it's presented in the sale."),
    ("What warranty and support do I get?", "The manufacturer's warranty, under its documented terms. We help you register it, hand over the documents and check in after activation."),
    ("Is financing available?", "Ask us. We'll explain your options honestly, including what any loan means for ownership."),
    ("Does a battery need maintenance?", "Very little. The system monitors itself, and software updates usually arrive automatically. We help if anything needs attention."),
    ("What do you do with my information?", None),  # filled from facts.PRIVACY_FAQ
]

