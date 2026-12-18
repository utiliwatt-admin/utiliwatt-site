"""Block 03 interim layered SVG (frontend placeholder until Dot delivers the approved layered SVG).
Layers keep stable ids so Dot's art can replace the drawing while the controls, captions and states stay:
  #d-grid  utility side      #d-iso   isolation marker (outage only)
  #d-solar roof array        #d-batt  battery + gateway     #d-loads  chosen loads
  flows:  .f-grid (grid -> home)   .f-sh (solar -> home)   .f-sb (solar -> battery)   .f-bh (battery -> home)
State lives on the root: data-grid="on|off" data-solar="on|off". No export flow exists in any state.
Motion runs only after a user changes the state, and never under prefers-reduced-motion."""

STATES = {
    ("on", "off"):  ("Grid on, no solar",
                     "The utility powers your home and the battery stays charged and ready."),
    ("on", "on"):   ("Grid on, with solar",
                     "Solar supplies your home first and charges the battery as sunlight allows. The grid covers the rest."),
    ("off", "off"): ("Power outage, no solar",
                     "Your home disconnects from the grid automatically, and the battery powers the loads you chose while its stored energy lasts."),
    ("off", "on"):  ("Power outage, with solar",
                     "Your home stays disconnected from the grid. Compatible solar helps run the chosen loads and recharges the battery with any surplus. Nothing is sent to the grid."),
}
QUALIFIER = ("The solar views assume compatible solar and controls with enough sunlight. "
             "Actual backup depends on your system design and the energy stored in the battery.")


def svg():
    """cp9: light line drawing on the page ground (C_01 line language; replaces the dark C_02 square). Root id dg."""
    import pathlib
    return (pathlib.Path(__file__).parent / "vendor" / "energy-light.svg").read_text().strip()


def controls():
    return ("""<div class="dg-ctl" role="group" aria-label="Choose a situation">
<div class="seg" role="radiogroup" aria-label="Utility grid">
 <button type="button" role="radio" aria-checked="true" data-dg="grid" data-v="on">Grid on</button>
 <button type="button" role="radio" aria-checked="false" data-dg="grid" data-v="off">Power outage</button>
</div>
<div class="seg" role="radiogroup" aria-label="Solar">
 <button type="button" role="radio" aria-checked="true" data-dg="solar" data-v="off">No solar</button>
 <button type="button" role="radio" aria-checked="false" data-dg="solar" data-v="on">With solar</button>
</div></div>""")


def caption():
    t, d = STATES[("on", "off")]
    return '<p class="dg-cap" id="dg-cap" aria-live="polite"><strong>%s.</strong> %s</p><p class="fine">%s</p>' % (t, d, QUALIFIER)


def states_json():
    return {"%s|%s" % k: [v[0], v[1]] for k, v in STATES.items()}
