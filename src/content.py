"""Copy for the twelve homepage blocks. Facts (contacts, figures, dates, cities, equipment) are NOT typed here:
they come from the baseline single sources (facts.py, cities.py, equipment.py). Every operational promise carries
approval="GG" and is listed in the handoff report; staging shows a small 'GG approval' marker next to each."""

BENEFITS = [
    ("bolt", "Automatic backup", "Switches on by itself when the grid goes down."),
    ("key", "Yours from day one", "You own the system from installation. No rental, no lease."),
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

INSTALL = {
    "garage": ("Garage", "An attached garage is often the simplest place: protected from weather and close to the electrical panel. We plan the location around how you use the space, so your car can still move in and out and the doors open freely."),
    "wall": ("Outside wall", "Some systems are rated for outdoor mounting. An exterior wall works when the manufacturer allows it, with room around the unit, away from windows and doors that open, and above areas where water collects."),
    "plan": ("Placement and clearances", "Every location follows the manufacturer's installation requirements and local code. Licensed independent contractors do the electrical work, pull the permits and arrange the inspection. You never need to open electrical equipment yourself."),
}
INSTALL_POINTS = ["Access for service and the shutoff", "Room to park and open car doors", "Distance from openings, as the manufacturer requires",
                  "A dry, well-drained spot", "Permits and inspection before the system turns on"]

OWNERSHIP = [  # (topic, you own, rent or lease)
    ("Who owns the system", "You do, from the day it's installed.", "The provider owns the equipment."),
    ("Ongoing obligations", "No rental or lease payments.", "Payments set by the agreement, which may increase over time."),
    ("Program incentives", "Paid to the enrolled owner, under program rules.", "May go to the provider, depending on the agreement."),
    ("Selling your home", "Owned equipment is part of the home sale discussion with your buyer.", "The buyer may need to take over the agreement, or it may need to be paid off, depending on its terms."),
    ("End of term", "There's no term to end.", "Removal, renewal or purchase, depending on the agreement."),
]

STEPS = [
    ("Check your home", "Your address shows which utility and programs apply."),
    ("Choose what stays on", "Pick the loads that matter to you."),
    ("Review your backup options", "See three configurations sized for your home."),
    ("Confirm your design and written proposal", "Everything in writing before you sign."),
    ("Coordinate permits and licensed installation", "Licensed independent contractors do the work."),
    ("Activate and receive support", "We turn it on with you and stay in touch."),
]

CREDENTIALS = [
    ("permit", "Licensed electrical work", "Installation is done by licensed independent contractors."),
    ("doc", "Permits and inspections", "Every installation is permitted and inspected."),
    ("listed", "Listed equipment", "Batteries and inverters from five established manufacturers."),
    ("shield", "Warranty support", "We help you register and use the manufacturer's warranty."),
]
COMMITMENTS = [
    ("One named contact who keeps you updated", "people"),
    ("Your total, including any fees, in writing", "doc"),
    ("The system is yours from the day it's installed", "key"),
    ("Clear answers on what incentives your address can and can't get", "info"),
    ("Local support from East Bridgewater and Dedham", "pin"),
]
MORE_COMMITMENTS = [
    "We respond to your inquiry promptly.",
    "Your project milestones come with dates.",
    "No lease and no payment escalator.",
    "Every promise we make is in writing.",
    "Time to think it over, without pressure.",
    "Copies of every filing we make for you.",
    "Your warranty documents, organized and handed over.",
    "You'll know who your installer is before work starts.",
    "We check in after activation and follow up on monitoring.",
    "Ongoing service coordination when you need it.",
    "Only genuine reviews, never placeholders.",
]

FAQ = [
    ("How much does a home battery cost?", "It depends on the equipment, how many batteries you need and your home's wiring. We don't publish prices because every home is different. Your written proposal shows the full total before you decide."),
    ("How long will the battery run my home?", "That depends on what you keep on and how much energy the system stores. Your plan gives a realistic range for your home. No battery runs forever, and we won't say otherwise."),
    ("Do I need solar?", "No. A battery works on its own and recharges from the grid. With compatible solar, it can also recharge during an outage."),
    ("Can it run my heating or air conditioning?", "Often, yes, with the right system. Heating controls and blowers are common choices. Large heat pumps and central air need more power, so we size for them on purpose."),
    ("How many batteries do I need?", "It depends on the loads you choose and how long you want them to run. The check on this page gives a starting point, and a professional review confirms it."),
    ("Can it back up my whole home?", "Sometimes. Whole-home backup takes more capacity and depends on your panel and largest loads. Many homeowners choose the essentials instead."),
    ("What incentives can I get?", "That depends on your address and utility. Massachusetts programs pay battery owners, and some areas have extra rebates. We check your exact address. Nothing is guaranteed until the program confirms it."),
    ("Where is the battery installed?", "Usually in a garage or on an outside wall, following the manufacturer's requirements and local code. We plan it with you."),
    ("Who installs it?", "Licensed independent contractors do the installation and electrical work. UtiliWatt sells, designs, coordinates and supports your system."),
    ("What happens if I sell my home?", "An owned system is part of the home, like other equipment you own. Talk with your real estate agent about how it's presented in the sale."),
    ("What about warranty and support?", "Each manufacturer's warranty applies, with its own terms. We help you register it and coordinate service when you need it."),
    ("What should I ask before signing?", "Ask for the total in writing, what's included, who installs it, what permits are needed and what the warranty covers. You'll get all of that from us."),
    ("Is financing available?", "Ask us. We'll explain your options honestly, including what any loan means for ownership."),
    ("Does a battery need maintenance?", "Very little. The system monitors itself, and software updates usually arrive automatically. We help if anything needs attention."),
    ("What do you do with my information?", None),  # filled from facts.PRIVACY_FAQ
]
