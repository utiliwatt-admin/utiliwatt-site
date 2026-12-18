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
QUALIFIER = "Actual backup depends on your system design and the energy stored in the battery."


def svg():
    return """<svg class="dg" id="dg" data-grid="on" data-solar="off" viewBox="0 0 360 230" role="img" aria-labelledby="dg-t dg-d">
<title id="dg-t">How home battery backup works</title><desc id="dg-d">Diagram of a home with a utility line, a battery and optional rooftop solar. The caption below describes the selected state.</desc>
<g id="d-grid" class="d-grid">
  <path d="M34 196 48 92l14 104M38 128h20M36 150h24M42 110h12" />
  <path d="M30 92h36" />
  <text x="48" y="214" text-anchor="middle">Utility</text>
</g>
<path class="wire" d="M66 92 Q120 100 176 128"/>
<g id="d-iso" class="d-iso">
  <circle cx="122" cy="104" r="11"/>
  <path d="m116 98 12 12M128 98l-12 12"/>
  <text x="122" y="84" text-anchor="middle">Isolated</text>
</g>
<g class="d-house">
  <path d="M168 196V122l84-58 84 58v74z" />
  <path d="M156 128 252 60l96 68" />
  <path d="M160 196h192" />
</g>
<g id="d-solar" class="d-solar">
  <path d="m262 74 46 32M270 68l46 32M278 63l46 32" />
  <path d="m258 77 22-15 48 34-22 15z" />
</g>
<g id="d-batt" class="d-batt">
  <rect x="186" y="140" width="26" height="44" rx="4"/>
  <path d="m201 150-5 9h7l-5 9"/>
  <rect x="180" y="128" width="12" height="8" rx="1.5" class="gw"/>
  <text x="199" y="208" text-anchor="middle">Battery</text>
</g>
<g id="d-loads" class="d-loads">
  <rect x="240" y="140" width="22" height="38" rx="3"/><path d="M240 154h22"/>
  <path d="M290 146a9 9 0 1 1 10 0v6h-10z M292 158h6"/>
  <path d="M322 178c-6 0-9-4-9-8 0-5 5-7 5-12 3 2 5 4 5 7 2-1 2-2 3-4 3 2 4 6 4 9 0 4-3 8-8 8z"/>
  <text x="284" y="208" text-anchor="middle">Your chosen loads</text>
</g>
<path class="fl f-grid" d="M66 92 Q120 100 176 128 L226 150"/>
<path class="fl f-sh" d="M290 100 Q286 124 282 140"/>
<path class="fl f-sb" d="M276 96 Q236 112 206 138"/>
<path class="fl f-bh" d="M212 162 H236"/>
</svg>"""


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


PLAN = """<svg class="plan" viewBox="0 0 360 230" role="img" aria-labelledby="pl-t pl-d">
<title id="pl-t">Simplified garage plan</title>
<desc id="pl-d">Top-down sketch of a garage with a car, a wall-mounted battery beside the electrical panel, the overhead door and a house door. Labels mark the areas to keep clear. Illustrative only, not to scale.</desc>
<rect x="20" y="18" width="320" height="190" rx="4" class="pl-wall"/>
<path d="M120 208h120" class="pl-door"/><text x="180" y="224" text-anchor="middle">Overhead door</text>
<path d="M20 70v46" class="pl-door"/><text x="28" y="64">House door</text>
<rect x="122" y="82" width="118" height="62" rx="14" class="pl-car"/><text x="181" y="118" text-anchor="middle">Car</text>
<path d="M118 150h126" class="pl-clear"/><text x="181" y="166" text-anchor="middle">Room to park and open doors</text>
<rect x="270" y="24" width="24" height="12" class="pl-batt"/><rect x="300" y="24" width="16" height="12" class="pl-panel"/>
<text x="292" y="52" text-anchor="middle">Battery and panel</text>
<path d="M258 40h70v34h-70z" class="pl-zone"/><text x="293" y="88" text-anchor="middle">Keep clear</text>
<text x="180" y="40" text-anchor="middle" class="pl-note">Illustrative, not to scale</text>
</svg>"""
