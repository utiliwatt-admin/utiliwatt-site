"""Copy for the twelve homepage blocks. Facts (contacts, figures, dates, cities, equipment) are NOT typed here:
they come from the baseline single sources (facts.py, cities.py, equipment.py). Every operational promise carries
approval="GG" and is listed in the handoff report; staging shows a small 'GG approval' marker next to each."""

BENEFITS = [
    ("bolt", "Automatic backup", "Switches on by itself when the grid goes down."),
    ("key", "Yours from day one", "When you buy, you own it outright from installation."),
    ("sun", "With or without solar", "Works on its own or alongside compatible solar."),
    ("pin", "Local Massachusetts support", "Based in East Bridgewater and Dedham."),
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
    "winter": ("Winter", "Nor'easters and ice can take lines down for days. Backup keeps the heating system's controls and blower, the fridge and the lights on while the roads are cleared."),
    "spring": ("Spring", "Heavy rain raises the water table. A sump pump that keeps running during an outage protects the basement when it matters most."),
    "summer": ("Summer", "Thunderstorms and heat waves strain the grid. Backup keeps the essentials and the Wi-Fi going, and summer is also when battery programs pay for performance."),
    "fall": ("Fall", "Wind and falling branches bring early-season outages. A battery is ready before the first storm, with no fuel to store and no generator to start."),
}

INSTALL = {  # tab key -> (label, text). Views are Dot's C_03 set (GG Brand Book PASS, Dec 18).
    "wall": ('Outside wall', 'Some systems are rated for outdoor mounting. An exterior wall works when the manufacturer allows it, with room around the unit, away from windows and doors that open, and above areas where water collects.'),
    "garage": ('Garage', 'An attached garage is often the simplest place: protected from weather and close to the electrical panel. We plan the location around how you use the space, so your car can still move in and out and the doors open freely.'),
    "technical": ('Utility room', 'When the manufacturer allows indoor installation, a clear section of basement or utility room wall near the electrical panel keeps the system out of the weather, with room left for service.'),
}
INSTALL_NOTE = "Every location follows the manufacturer's installation requirements and local code. You never need to open electrical equipment yourself."

INSTALL_POINTS = ["Access for service and the shutoff", "Room to park and open car doors", "Distance from openings, as the manufacturer requires",
                  "A dry, well-drained spot"]


STEPS = [
    ("Check your home", "Your address shows which utility and programs apply."),
    ("Choose what stays on", "Pick the loads that matter to you."),
    ("Review your backup options", "See three configurations sized for your home."),
    ("Confirm your design and written proposal", "Design, equipment and total, together in one document."),
    ("Coordinate permits and licensed installation", "We schedule each visit with you."),
    ("Activate and receive support", "We turn it on with you."),
]

CREDENTIALS = [
    ("permit", "Licensed electrical work", "Licensed independent contractors install it. UtiliWatt sells, designs, coordinates and supports your system."),
    ("doc", "Permits and inspections", "Every installation is permitted and inspected."),
    ("listed", "Listed equipment", "Batteries and inverters from five established manufacturers."),
    ("shield", "Warranty support", "We help you register and use the manufacturer's warranty."),
]
COMMITMENTS = [
    ("One named contact who keeps you updated", "people"),
    ("Your total, including any fees, in writing", "doc"),
    ("Clear answers on what incentives your address can and can't get", "info"),
    ("Your project milestones come with dates", "calendar"),
    ("Time to think it over, without pressure", "clock"),
]
MORE_COMMITMENTS = [
    "We respond to your inquiry promptly.",
    "You'll know who your installer is before work starts.",
    "Copies of every filing we make for you.",
    "Your warranty documents, organized and handed over.",
    "We check in after activation and follow up on monitoring.",
]

FAQ = [
    ("How much does a home battery cost?", "It depends on the equipment, how many batteries you need and your home's wiring. We don't publish prices because every home is different. Your written proposal shows the full total before you decide."),
    ("How long will the battery run my home?", "That depends on what you keep on and how much energy the system stores. Your plan gives a realistic range for your home. No battery runs forever, and we won't say otherwise."),
    ("Do I need solar?", "No. A battery works on its own and recharges from the grid. With compatible solar, it can also recharge during an outage."),
    ("Can it run my heating or air conditioning?", "Often, yes, with the right system. Heating controls and blowers are common choices. Large heat pumps and central air need more power, so we size for them on purpose."),
    ("How many batteries do I need?", "It depends on the loads you choose and how long you want them to run. The check on this page gives a starting point, and a professional review confirms it."),
    ("Can it back up my whole home?", "Sometimes. Whole-home backup takes more capacity and depends on your panel and largest loads. Many homeowners choose the essentials instead."),
    ("What happens if I sell my home?", "An owned system is part of the home, like other equipment you own. Talk with your real estate agent about how it's presented in the sale."),
    ("What should I ask before signing?", "Ask for the total in writing, what's included, who installs it, what permits are needed and what the warranty covers. You'll get all of that from us."),
    ("Is financing available?", "Ask us. We'll explain your options honestly, including what any loan means for ownership."),
    ("Does a battery need maintenance?", "Very little. The system monitors itself, and software updates usually arrive automatically. We help if anything needs attention."),
    ("What do you do with my information?", None),  # filled from facts.PRIVACY_FAQ
]
