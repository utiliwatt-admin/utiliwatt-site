"""Block 03 interim layered SVG (frontend placeholder until Dot delivers the approved layered SVG).
Layers keep stable ids so Dot's art can replace the drawing while the controls, captions and states stay:
  #d-grid  utility side      #d-iso   isolation marker (outage only)
  #d-solar roof array        #d-batt  battery + gateway     #d-loads  chosen loads
  flows:  .f-grid (grid -> home)   .f-sh (solar -> home)   .f-sb (solar -> battery)   .f-bh (battery -> home)
State lives on the root: data-grid="on|off" data-solar="on|off". No export flow exists in any state.
Motion runs only after a user changes the state, and never under prefers-reduced-motion."""

STATES = {
    ("on", "off"):  ("Grid on, no solar",
                     "The grid powers your home. In this example, your battery is ready for an outage."),
    ("on", "on"):   ("Grid on, with solar",
                     "Solar powers your home and charges the battery with surplus energy. The grid is available if needed."),
    ("off", "off"): ("Power outage, no solar",
                     "The gateway disconnects your home from the grid. Stored energy supplies your selected circuits until the usable charge runs out."),
    # Drayton, Dec 19: also show storm preparation and evening use (tour steps). Proposed copy, pending Dot's review.
    ("on", "off", "storm"): ("Storm ahead, no solar",
                     "Before a forecast storm, compatible systems can fill the battery from the grid, so it is full when an outage starts."),
    ("on", "off", "evening"): ("Evening, no solar",
                     "After sunset, your battery can power your home with stored energy, so you draw less from the grid at peak times. Savings depend on your utility plan."),
    ("on", "on", "storm"): ("Storm ahead, with solar",
                     "Before a forecast storm, compatible systems can fill the battery from solar and the grid, so it is full when an outage starts."),
    ("on", "on", "evening"): ("Evening, with solar",
                     "After sunset, your panels stop producing, so your battery powers your home with stored energy and you draw less from the grid at peak times. Savings depend on your utility plan."),
    # Drayton, Dec 19 (voice): show the normal export step. Proposed copy, pending Dot's wording review.
    ("on", "on", "full"): ("Grid on, battery full",
                     "Your battery is full, so extra solar flows to the grid where your utility allows it. During an outage, nothing is sent to the grid."),
    # Drayton, Dec 19: show the program payoff (ConnectedSolutions summer events). Proposed copy, pending Dot + Codex review.
    ("on", "off", "event"): ("Summer grid event, no solar",
                     "When your utility calls a ConnectedSolutions summer event, your enrolled battery shares stored energy to ease demand on the grid. Payments are based on its average contribution during events."),
    ("on", "on", "event"): ("Summer grid event, with solar",
                     "When your utility calls a ConnectedSolutions summer event, your enrolled battery shares stored energy while solar helps power your home. Payments are based on the battery's average contribution during events."),
    ("off", "on"):  ("Power outage, with solar",
                     "Your home stays isolated from the grid. Solar powers selected circuits and charges the battery with any surplus it can store."),
}
from icons import icon
SITS = [("day", "c-grid", "Normal day"), ("storm", "s-storm", "Storm ahead"), ("outage", "t-backup", "Outage"), ("event", "s-event", "Grid event"), ("evening", "s-evening", "Evening")]
QUALIFIER = "These examples assume enough sunlight and compatible controls."   # Dot: shown only for the solar states, beneath the illustration


def svg():
    """Dec 19: the premium scene (scene.py) replaces Dot's light line drawing on the page; her file stays vendored."""
    import scene
    t, d = STATES[("on", "off")]
    return scene.svg(t, d)


def controls():
    """Dec 19 (Drayton): a Solar panels switch and five situations; every combination is one tap away.
    Icons drawn in Dot's 48-grid line grammar (same as the FAQ topics)."""
    bs = "".join('<button type="button" role="radio" aria-checked="%s" data-sit="%s">%s<span>%s</span></button>'
                 % ("true" if i == 0 else "false", k, icon(ic, "ic sc-i"), lab) for i, (k, ic, lab) in enumerate(SITS))
    return ('<div class="dg-ctl"><button type="button" class="sol-sw" role="switch" aria-checked="false">%s<span class="sol-l">Solar panels</span>'
            '<span class="sol-t" aria-hidden="true"></span></button>'
            '<div class="sc" role="radiogroup" aria-label="Choose a situation">%s</div></div>') % (icon("s-sunny", "ic sol-i"), bs)


def caption_only():
    t, d = STATES[("on", "off")]
    return '<p class="dg-cap" id="dg-cap" aria-live="polite"><strong>%s.</strong> %s</p>' % (t, d)


def states_json():
    return {"|".join(k): [v[0], v[1]] for k, v in STATES.items()}


# Status cards beneath the scene (Drayton, Dec 19, from the live reference): one word or short phrase per node.
# aria-hidden: the live caption above already states the situation, so screen readers do not hear it twice.
# one line per card value: the states (grid|solar|phase) in which it shows
CARDS = [("c-grid", "Grid", [("Connected", "on|off"), ("Charging battery", "on|off|storm on|on|storm"),
                             ("On standby", "on|on on|off|evening on|on|evening"), ("Receiving extra solar", "on|on|full"), ("Receiving battery energy", "on|off|event on|on|event"),
                             ("Disconnected", "off|off off|on", "off")]),
         ("c-home", "Home", [("On grid power", "on|off on|off|storm"), ("On solar power", "on|on on|on|full on|on|storm off|on"),
                             ("On battery power", "off|off on|off|evening on|on|evening on|off|event"), ("On solar and battery", "on|on|event")]),
         ("t-backup", "Battery", [("Ready", "on|off"), ("Charging", "on|on on|off|storm on|on|storm off|on"), ("Full", "on|on|full"),
                                  ("Powering home", "off|off on|off|evening on|on|evening"), ("Supporting the grid", "on|off|event on|on|event")])]


def cards():
    out = []
    for ic, name, vals in CARDS:
        vs = "".join('<span class="v%s" data-k="%s"%s>%s</span>' % (" " + v[2] if len(v) > 2 else "", v[1], "" if "on|off" in v[1].split() else " hidden", v[0]) for v in vals)
        out.append('<li class="dg-s">%s<span class="dg-n">%s</span>%s</li>' % (icon(ic, "ic dg-si"), name, vs))
    return '<ul class="dg-st" aria-hidden="true">%s</ul>' % "".join(out)
