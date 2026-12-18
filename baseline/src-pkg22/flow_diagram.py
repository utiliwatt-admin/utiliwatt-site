"""How Home Backup Works -- energy-flow diagram, rebuilt (owner rejected v1 on 17/12: "poor, weak, confusing").

Clarity first. The visitor controls two things, and the picture answers:
  * Normal day / Power outage      (radiogroup)
  * Solar panels on / off          (toggle; solar is optional for a battery)
Four states, each with one plain-English caption and a status line (Grid / Battery / Home):
  normal          grid -> home, grid -> battery (keeps it charged)
  normal + solar  solar -> home, solar -> battery, grid -> home (fills in)
  outage          battery -> home ONLY; grid wires dashed + cut marks; nothing flows toward the grid
  outage + solar  solar -> home, solar -> battery, battery -> home; grid cut
Binding physics: no path toward the grid exists in the drawing at all, and in an outage every grid wire is OFF.
Direction reads twice: moving dots along the wire AND an arrowhead at the receiving end (so it still reads
with reduced motion, where the dots stop and the diagram shows the outage state, still fully switchable).
A one-time guided tour (normal -> outage -> normal+solar -> outage+solar) plays when the section first comes
into view, stops on any touch of the controls, and never runs with reduced motion. Paused off-screen.
Three compositions drawn for their width class: phone <600 vertical, tablet 600-1023, desktop >=1024.
Only opacity, transform and stroke-dashoffset animate. Inline SVG, no assets. API: CSS, html(), JS.
"""

NAVY, GREEN, BG, CUT = "#09283E", "#087C33", "#F4F7F5", "#B42318"
FLOWS = ("s2h", "s2b", "g2h", "g2b", "b2h")
# state -> flows that are ON
ACTIVE = {"normal": ("g2h", "g2b"), "normal-solar": ("s2h", "s2b", "g2h"),
          "outage": ("b2h",), "outage-solar": ("s2h", "s2b", "b2h")}
CAPTION = {
    "normal": ("Normal day.", "The grid powers your home and keeps the battery charged, ready for an outage."),
    "normal-solar": ("Normal day with solar.", "The sun powers your home and charges the battery. The grid fills in when needed."),
    "outage": ("Power outage.", "The gateway disconnects your home from the grid automatically, and the battery keeps your home on. Nothing flows back to the grid."),
    "outage-solar": ("Power outage with solar.", "The battery and the sun keep your home on, and the sun recharges the battery. Nothing flows back to the grid."),
}
STATUS = {  # Grid, Battery, Home (+ Solar when on)
    "normal": ("Connected", "Charging", "Powered by the grid"),
    "normal-solar": ("Connected, fills in as needed", "Charging from the sun", "Powered by the sun"),
    "outage": ("Down, disconnected", "Powering your home", "Powered by the battery"),
    "outage-solar": ("Down, disconnected", "Powering your home", "Powered by the battery and the sun"),
}


def _f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


# ---------------------------------------------------------------- nodes (architectural line-art, navy outlines)
def _solar(x, y, s):
    w, h, k = 58 * s, 30 * s, 9 * s
    pts = [(x - w / 2 + k, y - h / 2), (x + w / 2 + k, y - h / 2), (x + w / 2 - k, y + h / 2), (x - w / 2 - k, y + h / 2)]
    d = "M" + "L".join("%s %s" % (_f(a), _f(b)) for a, b in pts) + "Z"
    cells = "".join("M%s %sL%s %s" % (_f(x - w / 2 + k + w * t), _f(y - h / 2), _f(x - w / 2 - k + w * t), _f(y + h / 2)) for t in (.25, .5, .75))
    cells += "M%s %sH%s" % (_f(x - w / 2), _f(y), _f(x + w / 2))
    sx, sy = x - 34 * s, y - 30 * s
    rays = "".join("M%s %sL%s %s" % (_f(sx + a * 10 * s), _f(sy + b * 10 * s), _f(sx + a * 14 * s), _f(sy + b * 14 * s))
                   for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (.71, .71), (-.71, .71), (.71, -.71), (-.71, -.71)))
    return ('<g class="fd-solar"><g class="fd-sun"><circle cx="%s" cy="%s" r="%s"/><path d="%s"/></g>'
            '<path class="fd-panel" d="%s"/><path class="fd-d" d="%s"/><path class="fd-d" d="M%s %sV%s"/></g>') % (
        _f(sx), _f(sy), _f(6.5 * s), rays, d, cells, _f(x), _f(y + h / 2), _f(y + h / 2 + 9 * s))


def _battery(x, y, s):
    """Tall white unit (display, thin green line, LED, charge window) + the gateway beside it."""
    w, h = 40 * s, 72 * s
    L, T = x - w / 2, y - h / 2
    o = '<rect class="fd-unit" x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (_f(L), _f(T), _f(w), _f(h), _f(7 * s))
    o += '<path class="fd-gline" d="M%s %sH%s"/>' % (_f(L + 8 * s), _f(T + 11 * s), _f(L + w - 8 * s))
    # charge window: the green fill rises while charging and falls while it powers the home
    cx, cy, cw, ch = L + 11 * s, T + 20 * s, w - 22 * s, h - 34 * s
    o += '<rect class="fd-win2" x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (_f(cx), _f(cy), _f(cw), _f(ch), _f(2.5 * s))
    o += ('<rect class="fd-lvl" x="%s" y="%s" width="%s" height="%s" rx="%s" style="transform-origin:%spx %spx"/>'
          % (_f(cx + 2 * s), _f(cy + 2 * s), _f(cw - 4 * s), _f(ch - 4 * s), _f(1.5 * s), _f(cx), _f(cy + ch - 2 * s)))
    o += '<circle class="fd-led" cx="%s" cy="%s" r="%s"/>' % (_f(L + w - 4 * s), _f(y - 4 * s), _f(1.5 * s))
    gx, gw, gh = x + w / 2 + 9 * s, 24 * s, 30 * s
    o += '<rect class="fd-unit" x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (_f(gx), _f(y - 8 * s), _f(gw), _f(gh), _f(4.5 * s))
    o += '<path class="fd-gline" d="M%s %sH%s"/>' % (_f(gx + 7 * s), _f(y + 1 * s), _f(gx + gw - 7 * s))
    o += '<path class="fd-d" d="M%s %sH%s"/>' % (_f(x + w / 2), _f(y + 10 * s), _f(gx))
    return '<g class="fd-bat">%s</g>' % o


def _home(x, y, s):
    w, h = 64 * s, 40 * s
    L, R, B, T = x - w / 2, x + w / 2, y + h / 2, y - h / 2
    roof = "M%s %sL%s %sL%s %s" % (_f(L - 8 * s), _f(T + 4 * s), _f(x), _f(T - 24 * s), _f(R + 8 * s), _f(T + 4 * s))
    chim = "M%s %sV%sH%sV%s" % (_f(R - 16 * s), _f(T - 12 * s), _f(T - 20 * s), _f(R - 8 * s), _f(T - 6 * s))
    body = "M%s %sV%sH%sV%s" % (_f(L), _f(T + 1 * s), _f(B), _f(R), _f(T + 1 * s))
    win = "".join('<rect class="fd-light" x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (_f(a), _f(y - 8 * s), _f(13 * s), _f(11 * s), _f(1.5 * s))
                  for a in (L + 8 * s, x - 6.5 * s))
    door = '<path d="M%s %sV%sH%sV%s"/>' % (_f(R - 20 * s), _f(B), _f(y - 4 * s), _f(R - 8 * s), _f(B))
    return '<g class="fd-home"><path class="fd-hfill" d="%s"/><path d="%s"/><path class="fd-d" d="%s"/><path d="%s"/>%s%s</g>' % (
        body + "Z", roof, chim, body, win, door)


def _grid(x, y, s):
    d = ("M%s %sL%s %sL%s %s" % (_f(x - 16 * s), _f(y + 32 * s), _f(x), _f(y - 32 * s), _f(x + 16 * s), _f(y + 32 * s)) +
         "M%s %sH%sM%s %sH%s" % (_f(x - 18 * s), _f(y - 18 * s), _f(x + 18 * s), _f(x - 12 * s), _f(y - 4 * s), _f(x + 12 * s)))
    lat = "M%s %sL%s %sL%s %sL%s %s" % (_f(x - 10 * s), _f(y + 6 * s), _f(x + 7 * s), _f(y + 16 * s), _f(x - 7 * s), _f(y + 22 * s), _f(x + 13 * s), _f(y + 32 * s))
    return '<g class="fd-grid"><path d="%s"/><path class="fd-d" d="%s"/></g>' % (d, lat)


def _cut(x, y, r):
    a = r * .45
    return '<g class="fd-cut"><circle cx="%s" cy="%s" r="%s"/><path d="M%s %sL%s %sM%s %sL%s %s"/></g>' % (
        _f(x), _f(y), _f(r), _f(x - a), _f(y - a), _f(x + a), _f(y + a), _f(x + a), _f(y - a), _f(x - a), _f(y + a))


def _text(x, y, t, a="middle", cls=""):
    return '<text x="%s" y="%s" text-anchor="%s"%s>%s</text>' % (_f(x), _f(y), a, ' class="%s"' % cls if cls else "", t)


def _label(x, y, title, sub_by_state=None, a="middle", alt=None, lh=18):
    """Node label; the sub-line changes with the state (only the matching one is shown)."""
    out = ""
    if alt:   # title that changes in an outage (The grid -> Grid down)
        out += _text(x, y, title, a, "fd-t fd-ok") + _text(x, y, alt, a, "fd-t fd-bad")
    else:
        out += _text(x, y, title, a, "fd-t")
    for cls, sub in (sub_by_state or []):
        out += _text(x, y + lh, sub, a, "fd-sub " + cls)
    return out


def _svg(v, vb, nodes, P, cuts, labels):
    mk = ('<defs><marker id="fdA-%s" viewBox="0 0 10 10" refX="5" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto">'
          '<path d="M0 0L10 5L0 10z" fill="%s"/></marker></defs>') % (v, GREEN)
    wires = "".join('<path class="fd-wire fd-w-%s" d="%s"/>' % (k, P[k]) for k in FLOWS)
    dots = "".join('<path class="fd-dots fd-p-%s" d="%s" marker-end="url(#fdA-%s)"/>' % (k, P[k], v) for k in FLOWS)
    return ('<svg class="fd-svg" data-flow="%s" viewBox="%s" role="img" aria-labelledby="fdT-%s fdD-%s">'
            '<title id="fdT-%s">How home backup works</title><desc id="fdD-%s" class="fd-desc">%s</desc>%s'
            '<g class="fd-wires">%s</g><g class="fd-flow">%s</g><g class="fd-ico">%s%s</g><g class="fd-lab">%s</g></svg>') % (
        v, vb, v, v, v, v, " ".join(CAPTION["outage"]), mk, wires, dots, nodes, cuts, labels)


BAT_SUB = [("fd-on-normal", "Charging"), ("fd-on-outage", "Powering your home")]
HOME_SUB = [("fd-on-any", "Stays powered")]


def _desktop():
    s = 1.2
    nodes = _grid(120, 196, s) + _home(480, 200, s) + _battery(800, 200, s) + _solar(640, 74, s)
    P = {"g2h": "M152 204 H418", "b2h": "M770 204 H546",
         "s2h": "M618 98 C 600 132, 572 152, 534 166", "s2b": "M664 98 C 696 128, 752 140, 786 152",
         "g2b": "M150 214 C 240 330, 690 330, 768 238"}
    cuts = _cut(236, 204, 12) + _cut(200, 254, 12)
    lab = (_label(120, 272, "The grid", alt="Grid down") +
           _label(480, 252, "Your home", HOME_SUB) +
           _label(812, 272, "Battery + gateway", BAT_SUB) +
           _label(700, 64, "Solar panels", [("fd-on-any", "Optional")], "start"))
    return _svg("desktop", "0 0 960 330", nodes, P, cuts, lab)


def _tablet():
    s = 1.05
    nodes = _grid(80, 236, s) + _home(320, 240, s) + _battery(526, 240, s) + _solar(424, 92, s)
    P = {"g2h": "M108 244 H274", "b2h": "M500 244 H366",
         "s2h": "M402 114 C 386 146, 372 166, 360 190", "s2b": "M446 114 C 474 146, 500 168, 514 196",
         "g2b": "M100 254 C 160 370, 440 370, 498 274"}
    cuts = _cut(176, 244, 11) + _cut(179, 318, 11)
    lab = (_label(80, 310, "The grid", alt="Grid down", lh=19) +
           _label(320, 292, "Your home", HOME_SUB, lh=19) +
           _label(536, 312, "Battery + gateway", BAT_SUB, lh=19) +
           _label(468, 84, "Solar panels", [("fd-on-any", "Optional")], "start", lh=19))
    return _svg("tablet", "0 40 640 360", nodes, P, cuts, lab)


def _phone():
    s = 1.0
    nodes = _grid(70, 100, s) + _solar(245, 104, s) + _home(122, 320, s) + _battery(122, 496, s)
    P = {"g2h": "M80 138 C 86 200, 96 240, 104 274", "s2h": "M236 124 C 226 200, 182 246, 152 276",
         "b2h": "M122 456 V350", "s2b": "M266 124 C 330 250, 300 420, 176 478",
         "g2b": "M56 138 C 10 244, 20 440, 96 478"}
    cuts = _cut(91, 217, 10) + _cut(30, 251, 10)
    lab = (_label(70, 34, "The grid", alt="Grid down") +
           _label(245, 34, "Solar (optional)") +
           _label(176, 316, "Your home", HOME_SUB, "start") +
           _label(182, 494, "Battery +", [], "start") + _label(182, 512, "gateway", BAT_SUB, "start"))
    return _svg("phone", "0 10 320 535", nodes, P, cuts, lab)


def html():
    t0, c0 = CAPTION["outage"]
    g0, b0, h0 = STATUS["outage"]
    return ('<figure class="flow fd-outage" id="flowDiagram" data-mode="outage" data-solar="off">'
            '<div class="fd-ctl">'
            '<div class="fd-seg" role="radiogroup" aria-label="Show the energy flow on">'
            '<button type="button" role="radio" aria-checked="false" data-m="normal" tabindex="-1"><span class="fd-ic fd-ic-sun" aria-hidden="true"></span>Normal day</button>'
            '<button type="button" role="radio" aria-checked="true" data-m="outage" tabindex="0"><span class="fd-ic fd-ic-out" aria-hidden="true"></span>Power outage</button>'
            '<span class="fd-thumb" aria-hidden="true"></span></div>'
            '<button type="button" class="fd-sw" aria-pressed="false"><span class="fd-knob" aria-hidden="true"></span>Solar panels</button>'
            '</div>'
            '<div class="fd-stage">%s%s%s</div>'
            '<figcaption class="fd-cap" aria-live="polite"><b class="fd-cap-t">%s</b> <span class="fd-cap-c">%s</span></figcaption>'
            '<ul class="fd-stat" aria-label="Status">'
            '<li><span class="fd-k">Grid</span><span class="fd-v" data-k="g">%s</span></li>'
            '<li><span class="fd-k">Battery</span><span class="fd-v" data-k="b">%s</span></li>'
            '<li><span class="fd-k">Home</span><span class="fd-v" data-k="h">%s</span></li></ul>'
            '<p class="fd-tour" hidden>Showing each case in turn. Tap a button to explore on your own.</p>'
            '</figure>') % (_desktop(), _tablet(), _phone(), t0, c0, g0, b0, h0)


def _css():
    act = "".join("#flowDiagram.fd-%s .fd-p-%s{opacity:1}#flowDiagram.fd-%s .fd-w-%s{stroke:#9CCBAA}" % (st.replace("-solar", "") + (".fd-solar" if st.endswith("solar") else ":not(.fd-solar)"), k,
                  st.replace("-solar", "") + (".fd-solar" if st.endswith("solar") else ":not(.fd-solar)"), k) for st, ks in ACTIVE.items() for k in ks)
    return """
.flow{margin:22px 0 0;max-width:100%%;background:%(bg)s;border:1px solid var(--line,#DCE4E1);border-radius:var(--r2,16px);padding:16px 12px 18px}
.fd-ctl{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;align-items:center;margin:0 auto 12px}
.fd-seg{position:relative;display:grid;grid-template-columns:1fr 1fr;background:#fff;border:1px solid #D3DEDA;border-radius:999px;padding:4px;min-width:0;flex:1 1 280px;max-width:380px}
.fd-seg button{position:relative;z-index:1;display:inline-flex;align-items:center;justify-content:center;gap:7px;min-height:44px;padding:0 12px;border:0;background:none;border-radius:999px;font:700 .95rem/1.1 Manrope,system-ui,sans-serif;color:%(navy)s;cursor:pointer;transition:color .3s ease;white-space:nowrap}
.fd-seg button[aria-checked=true]{color:#fff}
.fd-seg button:focus-visible,.fd-sw:focus-visible{outline:2px solid %(green)s;outline-offset:2px}
.fd-thumb{position:absolute;top:4px;bottom:4px;left:4px;width:calc(50%% - 4px);border-radius:999px;background:%(navy)s;transition:transform .45s cubic-bezier(.2,.8,.2,1)}
.fd-outage .fd-thumb{transform:translateX(100%%)}
.fd-ic{width:16px;height:16px;flex:none;background:currentColor;-webkit-mask:var(--m) center/contain no-repeat;mask:var(--m) center/contain no-repeat}
.fd-ic-sun{--m:url("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round'%%3E%%3Ccircle cx='12' cy='12' r='4.2'/%%3E%%3Cpath d='M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6'/%%3E%%3C/svg%%3E")}
.fd-ic-out{--m:url("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%%3E%%3Cpath d='M13 2.5 5 13.5h6l-1 8 8-11h-6z'/%%3E%%3Cpath d='M3 3l18 18'/%%3E%%3C/svg%%3E")}
.fd-sw{display:inline-flex;align-items:center;gap:10px;min-height:44px;padding:0 16px 0 8px;border:1px solid #D3DEDA;border-radius:999px;background:#fff;font:700 .95rem/1 Manrope,system-ui,sans-serif;color:%(navy)s;cursor:pointer}
.fd-knob{position:relative;width:40px;height:24px;border-radius:12px;background:#C9D3D7;transition:background .3s ease;flex:none}
.fd-knob::after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%%;background:#fff;box-shadow:0 1px 3px rgba(9,40,62,.3);transition:transform .3s cubic-bezier(.2,.8,.2,1)}
.fd-sw[aria-pressed=true] .fd-knob{background:%(green)s}.fd-sw[aria-pressed=true] .fd-knob::after{transform:translateX(16px)}
.fd-stage{position:relative}
.fd-svg{display:none;width:100%%;height:auto;overflow:visible}
.fd-svg[data-flow=phone]{display:block;max-width:330px;margin:0 auto;aspect-ratio:320/535}
@media (min-width:600px){.flow{padding:22px 22px 20px}.fd-svg[data-flow=phone]{display:none}.fd-svg[data-flow=tablet]{display:block;max-width:640px;margin:0 auto;aspect-ratio:640/360}}
@media (min-width:1024px){.flow{padding:26px 32px 22px}.fd-svg[data-flow=tablet]{display:none}.fd-svg[data-flow=desktop]{display:block;max-width:960px;margin:0 auto;aspect-ratio:960/330}}
.fd-ico{fill:none;stroke:%(navy)s;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.fd-ico .fd-d{stroke-width:1.1}
.fd-unit{fill:#fff}.fd-gline{stroke:%(green)s;stroke-width:1.4}.fd-led{fill:%(green)s;stroke:none}
.fd-win2{fill:#EEF3F1;stroke-width:1}
.fd-lvl{fill:%(green)s;stroke:none;opacity:.9;transform:scaleY(.82);transition:transform 1.2s ease}
.fd-hfill{fill:#fff;stroke:none}
.fd-light{fill:#FFE7A3;stroke-width:1.1}
.fd-panel{fill:#fff}
.fd-sun{stroke:#C98A00;fill:none}.fd-sun circle{fill:#FFD66B}
.fd-solar{transition:opacity .45s ease}
.flow:not(.fd-solar) .fd-solar{opacity:.38}.flow:not(.fd-solar) .fd-solar .fd-panel{stroke-dasharray:3 4}.flow:not(.fd-solar) .fd-sun,.flow:not(.fd-solar) .fd-w-s2h,.flow:not(.fd-solar) .fd-w-s2b{opacity:0}
.fd-grid{transition:opacity .45s ease}
.fd-cut{opacity:0;transform:scale(.6);transform-box:fill-box;transform-origin:center;transition:opacity .35s ease,transform .45s cubic-bezier(.2,1.4,.4,1)}
.fd-cut circle{fill:#fff;stroke:%(cut)s;stroke-width:1.6}.fd-cut path{stroke:%(cut)s;stroke-width:2}
.fd-wires path{fill:none;stroke:#D2DCDF;stroke-width:2.2;stroke-linecap:round;transition:stroke .45s ease,opacity .45s ease}
.fd-dots{fill:none;stroke:%(green)s;stroke-width:5;stroke-linecap:round;stroke-dasharray:0 15;opacity:0;transition:opacity .4s ease;animation:fd-move 1.1s linear infinite}
.fd-svg[data-flow=phone] .fd-dots{stroke-width:4.5;stroke-dasharray:0 14}
@keyframes fd-move{to{stroke-dashoffset:-30}}
.flow.fd-paused .fd-dots,.flow.fd-paused .fd-lvl{animation-play-state:paused}
.fd-lab text{fill:%(navy)s;stroke:none;font:800 15px/1 Manrope,system-ui,sans-serif}
.fd-lab .fd-sub{fill:#4A6070;font-weight:600;font-size:13px}
.fd-svg[data-flow=tablet] .fd-lab text{font-size:16.5px}.fd-svg[data-flow=tablet] .fd-lab .fd-sub{font-size:14px}
.fd-svg[data-flow=phone] .fd-lab text{font-size:15px}.fd-svg[data-flow=phone] .fd-lab .fd-sub{font-size:13.5px}
.fd-bad,.fd-on-outage{display:none}
.fd-outage .fd-ok,.fd-outage .fd-on-normal{display:none}.fd-outage .fd-bad,.fd-outage .fd-on-outage{display:inline}
.fd-lab .fd-bad{fill:%(cut)s}
/* outage: grid wires dashed + cut, grid icon dimmed, no flow on any grid wire (binding) */
.fd-outage .fd-w-g2h,.fd-outage .fd-w-g2b{stroke-dasharray:4 7;stroke:#C9D3D7}
.fd-outage .fd-p-g2h,.fd-outage .fd-p-g2b{opacity:0!important}
.fd-outage .fd-grid{opacity:.35}.fd-outage .fd-cut{opacity:1;transform:none}
/* battery level: rises while charging, falls while powering the home */
.fd-normal .fd-lvl{animation:fd-chg 3.2s ease-in-out infinite}
.fd-outage:not(.fd-solar) .fd-lvl{animation:fd-dis 6s ease-in-out infinite}
@keyframes fd-chg{0%%{transform:scaleY(.45)}70%%,100%%{transform:scaleY(.95)}}
@keyframes fd-dis{0%%{transform:scaleY(.9)}100%%{transform:scaleY(.55)}}
%(act)s
.fd-cap{margin:12px auto 0;max-width:62ch;text-align:center;font-size:1rem;line-height:1.5;color:var(--ink,#10222F);min-height:4.5em}
.fd-cap-t{color:%(navy)s}
.fd-outage .fd-cap-t{color:%(cut)s}
.fd-stat{list-style:none;margin:12px auto 0;padding:0;display:grid;grid-template-columns:1fr;gap:6px;max-width:760px}
.fd-stat li{display:flex;justify-content:space-between;gap:12px;align-items:baseline;background:#fff;border:1px solid #DFE7E4;border-radius:12px;padding:9px 14px;font-size:.92rem}
.fd-k{font-weight:800;color:%(navy)s;font-size:.78rem;letter-spacing:.08em;text-transform:uppercase}
.fd-v{font-weight:700;color:#2C4556;text-align:right}
@media (min-width:600px){.fd-stat{grid-template-columns:repeat(3,minmax(0,1fr))}.fd-stat li{flex-direction:column;justify-content:flex-start;gap:4px;align-items:flex-start}.fd-v{text-align:left}.fd-cap{min-height:3em}}
.fd-tour{margin:10px 0 0;text-align:center;font-size:.84rem;color:var(--muted,#566A79)}
.fd-tour[hidden]{display:block;visibility:hidden}
@media (max-width:599px){.fd-cap{min-height:6em}}
@media (max-width:379px){.fd-cap{min-height:7.5em}.fd-stat{min-height:190px;align-content:start}}
@media (max-width:359px){.fd-seg button{padding:0 8px;font-size:.9rem;gap:5px}.fd-ic{width:14px;height:14px}}
@media (prefers-reduced-motion:reduce){
 .fd-dots,.fd-lvl{animation:none!important}
 .fd-wires path,.fd-dots,.fd-solar,.fd-grid,.fd-cut,.fd-thumb,.fd-knob,.fd-knob::after,.fd-lvl,.fd-seg button{transition:none}
 .fd-dots{stroke-dasharray:none;stroke-width:3}
}
""" % {"bg": BG, "navy": NAVY, "green": GREEN, "cut": CUT, "act": act}


CSS = _css()

JS = r"""
(function(){
  var f=document.getElementById("flowDiagram");if(!f)return;
  var C=%(cap)s,S=%(stat)s;
  var seg=f.querySelector(".fd-seg"),R=[].slice.call(seg.querySelectorAll("[role=radio]")),sw=f.querySelector(".fd-sw"),
      ct=f.querySelector(".fd-cap-t"),cc=f.querySelector(".fd-cap-c"),tour=f.querySelector(".fd-tour"),
      V={g:f.querySelector('[data-k=g]'),b:f.querySelector('[data-k=b]'),h:f.querySelector('[data-k=h]')},
      D=[].slice.call(f.querySelectorAll(".fd-desc"));
  var mq=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)");
  var mode="outage",solar=false,seen=false,touched=false,timer=null,step=0,
      TOUR=[["normal",false],["outage",false],["normal",true],["outage",true]];
  function key(){return mode+(solar?"-solar":"")}
  function paint(){
    f.classList.toggle("fd-normal",mode==="normal");f.classList.toggle("fd-outage",mode==="outage");f.classList.toggle("fd-solar",solar);
    f.setAttribute("data-mode",mode);f.setAttribute("data-solar",solar?"on":"off");
    R.forEach(function(b){var on=b.getAttribute("data-m")===mode;b.setAttribute("aria-checked",on?"true":"false");b.tabIndex=on?0:-1});
    sw.setAttribute("aria-pressed",solar?"true":"false");
    var k=key();ct.textContent=C[k][0];cc.textContent=C[k][1];V.g.textContent=S[k][0];V.b.textContent=S[k][1];V.h.textContent=S[k][2];
    D.forEach(function(d){d.textContent=C[k][0]+" "+C[k][1]});
  }
  function stopTour(){touched=true;clearTimeout(timer);timer=null;tour.hidden=true}
  function next(){if(touched)return;var t=TOUR[step];mode=t[0];solar=t[1];paint();step++;
    if(step<TOUR.length){timer=setTimeout(next,mode==="outage"?5600:4400)}else{tour.hidden=true;touched=true}}
  function vis(){var run=seen&&!document.hidden&&!(mq&&mq.matches);f.classList.toggle("fd-paused",!run);
    if(run&&!touched&&!timer&&step===0){tour.hidden=false;next()}}
  R.forEach(function(b){b.addEventListener("click",function(){stopTour();mode=b.getAttribute("data-m");paint()})});
  seg.addEventListener("keydown",function(e){var i=R.indexOf(document.activeElement);if(i<0)return;
    if(e.key==="ArrowRight"||e.key==="ArrowDown"||e.key==="ArrowLeft"||e.key==="ArrowUp"){e.preventDefault();stopTour();
      var n=R[(i+1)%%R.length];mode=n.getAttribute("data-m");paint();n.focus()}});
  sw.addEventListener("click",function(){stopTour();solar=!solar;paint()});
  paint();
  if(mq&&mq.matches){touched=true}
  if(mq&&mq.addEventListener)mq.addEventListener("change",function(){if(mq.matches)stopTour();vis()});
  if("IntersectionObserver" in window){new IntersectionObserver(function(es){seen=es[0].isIntersecting;vis()},{threshold:.35}).observe(f)}else{seen=true;vis()}
  document.addEventListener("visibilitychange",vis);
})();
"""


def _js():
    import json
    return JS % {"cap": json.dumps(CAPTION), "stat": json.dumps(STATUS)}


JS = _js()
