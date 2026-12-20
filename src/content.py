"""Copy for the twelve homepage blocks. Facts (contacts, figures, dates, cities, equipment) are NOT typed here:
they come from the baseline single sources (facts.py, cities.py, equipment.py). Every operational promise carries
approval="GG" and is listed in the handoff report; staging shows a small 'GG approval' marker next to each."""

# Dot's final copy (UtiliWatt_Website_Copy_Final.md, Dec 18). Each general promise has one source and one placement.
BENEFITS = [   # S01 trust strip: one line each; the key line is the only ownership claim
    ("bolt", "Automatic switchover on supported systems"),
    ("key", "You own your system from installation day"),
    ("sun", "Solar is optional"),
    ("pin", "Based in East Bridgewater and Dedham, MA"),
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
MEDICAL = "Keep a separate emergency plan for medical equipment. A home battery cannot replace life-safety support."

# S05: heading, tabs, copy, image descriptions and the Illustration label come only from Dot's seasons.html (vendor/seasons).
SEASON_KEYS = ["winter", "spring", "summer", "fall"]

INSTALL = {  # S06: Garage / Exterior views are Dot's C_03 set
    "garage": ("Garage", "A garage can shelter the battery and shorten the wiring run."),
    "wall": ("Exterior", "An outdoor-rated battery on a suitable wall saves indoor space."),
}
INSTALL_NOTE = "The location must meet local code and the manufacturer\u2019s installation requirements."
INSTALL_POINTS = ["Clear access to the shutoff and equipment", "Space to park and open car doors", "Required distance from doors and windows",
                  "A mounting area away from standing water"]

# S08: six steps; step 3 is the only general quote promise, step 4 the only installer responsibility statement
STEPS = [
    ("Tell us about your home", "You", "Enter your address and tell us what you need during an outage."),
    ("Review your options", "UtiliWatt", "We suggest a backup level and identify programs that may apply to your home."),
    ("Get a written quote", "UtiliWatt", "After reviewing your panel, we itemize the equipment, labor and fees. You see the total and when the offer expires."),
    ("Install and inspect", "Installing contractor", "An independent licensed electrical contractor obtains the permit and installs the system. A local inspector checks the work."),
    ("Activate backup", "Utility and installer", "Your installer turns the system on after any required utility approval."),
    ("Set up monitoring", "UtiliWatt", "We help you use the app and enroll in ConnectedSolutions."),
]
STEPS_NOTE = "Timing varies with the work your home needs and local review schedules."

# S07: three planning examples; the 1-2-3 tier marks are decorative (not battery count or runtime)
LEVELS = [
    ("Essential", "Start with a few circuits for the refrigerator, lights, router and heating controls."),
    ("Expanded", "Add larger loads, such as a well pump or a room air conditioner."),
    ("Whole-home", "Plan for the full panel. A load assessment determines which appliances can run together."),
]

# FAQ: fifteen entries (GG, Dec 18: "15 revised FAQs"). (question, answer, related destination or None)
FAQ = [
    ("What affects the cost?", "Battery capacity, electrical upgrades and the distance between components can all affect cost.", "#steps"),
    ("How long will backup last?", "A full battery lasts longer when fewer appliances run. The charge remaining when the outage starts also matters.", None),
    ("How does a battery recharge without solar?", "It can recharge from the grid when utility power is available.", "#how-it-works"),
    ("Can I run heating or air conditioning?", "A blower and a large heat pump have very different power needs. Check the startup and running requirements for your model.", None),
    ("How many batteries will I need?", "The answer depends on both your peak demand and how many hours of backup you want.", "#systems"),
    ("Can I charge my EV during an outage?", "Some systems support limited EV charging. Delaying a charge can leave more energy for a well pump.", "#protect"),
    ("Why can nearby homes get different incentive results?", "A street can cross a program boundary. Two neighbors may also have different utilities or equipment.", "#incentives"),
    ("What should I prepare for a site visit?", "Identify the electrical panel and any equipment you want the installer to look at. Leave all covers in place.", "#installation"),
    ("How can I check the installer\u2019s credentials?", "Ask for the electrician\u2019s name and license number so you can verify them with the state.", "#steps"),
    ("What if I sell my home?", "Before closing, check whether financing, warranty registration or program enrollment requires action.", None),
    ("What does the warranty cover?", "Coverage varies by model. Check the warranty period, capacity limits, exclusions and whether labor is included.", None),
    ("What should I ask before signing?", "Ask which circuits will be backed up, what could change the scope and who handles service after installation.", None),
    ("Is financing available?", "Mass Save offers 0% financing up to $25,000 for residential batteries enrolled in ConnectedSolutions, subject to lender approval.", "#own-or-lease"),
    ("Does a battery need maintenance?", "Follow the maintenance and software guidance for your model.", None),
    ("What happens to my information?", "We use your details to prepare your plan and respond to your requests. Our Privacy Policy explains how we use and share them.", "privacy-policy.html"),
]
# named links for the related destinations (each points at the section that already answers it; nothing is copied)
FAQ_LINKS = {"#steps": "From your address to a working battery", "#how-it-works": "How home backup works", "#systems": "Explore battery systems",
             "#protect": "Plan around what you rely on", "#incentives": "Massachusetts battery incentives", "#installation": "Where the battery goes",
             "#contact": "Talk to our local team", "#own-or-lease": "Ways to pay"}
