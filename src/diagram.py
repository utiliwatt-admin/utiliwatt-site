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
    ("off", "on"):  ("Power outage, with solar",
                     "Your home stays isolated from the grid. Solar powers selected circuits and charges the battery with any surplus it can store."),
}
QUALIFIER = "These examples assume enough sunlight and compatible controls."   # Dot: shown only for the solar states, beneath the illustration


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


def caption_only():
    t, d = STATES[("on", "off")]
    return '<p class="dg-cap" id="dg-cap" aria-live="polite"><strong>%s.</strong> %s</p>' % (t, d)


def states_json():
    return {"%s|%s" % k: [v[0], v[1]] for k, v in STATES.items()}
