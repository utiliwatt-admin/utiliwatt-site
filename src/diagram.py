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
    ("on", "off", "storm"): ("Storm ahead",
                     "Before a forecast storm, compatible systems can fill the battery from the grid, so it is full when an outage starts."),
    ("on", "off", "evening"): ("Evening, grid on",
                     "After sunset, your battery can power your home with stored energy, so you draw less from the grid at peak times. Savings depend on your utility plan."),
    # Drayton, Dec 19 (voice): show the normal export step. Proposed copy, pending Dot's wording review.
    ("on", "on", "full"): ("Grid on, battery full",
                     "Your battery is full, so extra solar flows to the grid where your utility allows it. During an outage, nothing is sent to the grid."),
    ("off", "on"):  ("Power outage, with solar",
                     "Your home stays isolated from the grid. Solar powers selected circuits and charges the battery with any surplus it can store."),
}
from icons import icon
SCENES = [("on|off|", "c-grid", "Normal day"), ("on|off|storm", "s-storm", "Storm ahead"), ("off|off|", "t-backup", "Outage"),
          ("off|on|", "s-outsun", "Outage + sun"), ("on|on|", "s-sunny", "Sunny day"), ("on|off|evening", "s-evening", "Evening")]
QUALIFIER = "These examples assume enough sunlight and compatible controls."   # Dot: shown only for the solar states, beneath the illustration


def svg():
    """Dec 19: the premium scene (scene.py) replaces Dot's light line drawing on the page; her file stays vendored."""
    import scene
    t, d = STATES[("on", "off")]
    return scene.svg(t, d)


def controls():
    """Dec 19 (Drayton): every situation is one tap away, so the tour's six steps can also be chosen by hand.
    Icons drawn in Dot's 48-grid line grammar (same as the FAQ topics)."""
    bs = "".join('<button type="button" role="radio" aria-checked="%s" data-sc="%s">%s<span>%s</span></button>'
                 % ("true" if i == 0 else "false", k, icon(ic, "ic sc-i"), lab) for i, (k, ic, lab) in enumerate(SCENES))
    return '<div class="dg-ctl"><div class="sc" role="radiogroup" aria-label="Choose a situation">%s</div></div>' % bs


def caption_only():
    t, d = STATES[("on", "off")]
    return '<p class="dg-cap" id="dg-cap" aria-live="polite"><strong>%s.</strong> %s</p>' % (t, d)


def states_json():
    return {"|".join(k): [v[0], v[1]] for k, v in STATES.items()}


# Status cards beneath the scene (Drayton, Dec 19, from the live reference): one word or short phrase per node.
# aria-hidden: the live caption above already states the situation, so screen readers do not hear it twice.
CARDS = [("c-grid", "Grid", [("Connected", "k-onoff"), ("Charging battery", "k-storm"), ("On standby", "k-onon k-evening"), ("Receiving extra solar", "k-full"), ("Disconnected", "k-offoff k-offon off")]),
         ("c-home", "Home", [("On grid power", "k-onoff k-storm"), ("On solar power", "k-onon k-offon k-full"), ("On battery power", "k-offoff k-evening")]),
         ("t-backup", "Battery", [("Ready", "k-onoff"), ("Charging", "k-onon k-offon k-storm"), ("Full", "k-full"), ("Powering home", "k-offoff k-evening")])]


def cards():
    out = []
    for ic, name, vals in CARDS:
        vs = "".join('<span class="v %s">%s</span>' % (k, t) for t, k in vals)
        out.append('<li class="dg-s">%s<span class="dg-n">%s</span>%s</li>' % (icon(ic, "ic dg-si"), name, vs))
    return '<ul class="dg-st" aria-hidden="true">%s</ul>' % "".join(out)
