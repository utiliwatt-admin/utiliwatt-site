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
QUALIFIER = "These examples assume enough sunlight and compatible controls."   # Dot: shown only for the solar states, beneath the illustration


def svg():
    """Dec 19: the premium scene (scene.py) replaces Dot's light line drawing on the page; her file stays vendored."""
    import scene
    t, d = STATES[("on", "off")]
    return scene.svg(t, d)


def controls():
    return ("""<div class="dg-ctl" role="group" aria-label="Choose a situation">
<div class="seg" role="radiogroup" aria-label="Utility grid">
 <button type="button" role="radio" aria-checked="true" data-dg="grid" data-v="on">%s<span>Grid on</span></button>
 <button type="button" role="radio" aria-checked="false" data-dg="grid" data-v="off">%s<span>Power outage</span></button>
</div>
<div class="seg" role="radiogroup" aria-label="Solar">
 <button type="button" role="radio" aria-checked="true" data-dg="solar" data-v="off">%s<span>No solar</span></button>
 <button type="button" role="radio" aria-checked="false" data-dg="solar" data-v="on">%s<span>With solar</span></button>
</div></div>""") % (icon("bolt", "ic sg-i"), icon("storm", "ic sg-i"), icon("sun-off", "ic sg-i"), icon("sun", "ic sg-i"))


def caption_only():
    t, d = STATES[("on", "off")]
    return '<p class="dg-cap" id="dg-cap" aria-live="polite"><strong>%s.</strong> %s</p>' % (t, d)


def states_json():
    return {"|".join(k): [v[0], v[1]] for k, v in STATES.items()}


# Status cards beneath the scene (Drayton, Dec 19, from the live reference): one word or short phrase per node.
# aria-hidden: the live caption above already states the situation, so screen readers do not hear it twice.
CARDS = [("grid", "Grid", [("Connected", "k-onoff"), ("Charging battery", "k-storm"), ("On standby", "k-onon k-evening"), ("Receiving extra solar", "k-full"), ("Disconnected", "k-offoff k-offon off")]),
         ("home", "Home", [("On grid power", "k-onoff k-storm"), ("On solar power", "k-onon k-offon k-full"), ("On battery power", "k-offoff k-evening")]),
         ("battery", "Battery", [("Ready", "k-onoff"), ("Charging", "k-onon k-offon k-storm"), ("Full", "k-full"), ("Powering home", "k-offoff k-evening")])]


def cards():
    out = []
    for ic, name, vals in CARDS:
        vs = "".join('<span class="v %s">%s</span>' % (k, t) for t, k in vals)
        out.append('<li class="dg-s">%s<span class="dg-n">%s</span>%s</li>' % (icon(ic, "ic dg-si"), name, vs))
    return '<ul class="dg-st" aria-hidden="true">%s</ul>' % "".join(out)
