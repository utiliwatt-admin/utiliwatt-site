"""How it works, premium scene (Drayton, Dec 19: "muito pobrezinha", wants a beautiful, premium animation).
Frontend-authored light illustration that replaces Dot's line drawing in the page; Dot's energy-light.svg stays vendored
untouched and may come back or be refined by her. Same contract as before: root svg#dg with data-grid / data-solar,
<title>/<desc>, and the state classes .connected .isolated .mains .using .charging .waiting .pv .flow.
Motion: energy moves continuously along the active routes and the battery level rises (charging) or falls (in use),
only while the scene is on screen (class "live", set by app.js) and never under prefers-reduced-motion."""

CSS = """
#dg{display:block;width:100%;height:auto;overflow:visible;font-family:inherit}
#dg .pv,#dg .isolated,#dg .using,#dg .charging{display:none}
#dg[data-grid="off"] .connected,#dg[data-solar="on"] .mains,#dg[data-grid="off"] .mains,#dg[data-grid="off"] .waiting,#dg[data-solar="on"] .waiting{display:none}
#dg[data-solar="on"] .pv,#dg[data-solar="on"] .charging,#dg[data-grid="off"] .isolated,#dg[data-grid="off"][data-solar="off"] .using{display:inline}
#dg .sky-out{opacity:0;transition:opacity .6s ease}
#dg[data-grid="off"] .sky-out{opacity:1}
#dg .tower{transition:opacity .5s ease}
#dg[data-grid="off"] .tower{opacity:.38}
#dg[data-grid="off"] .wire-grid{stroke:#C3CDD5;stroke-dasharray:2 9}
#dg .ln{fill:none;stroke:#0E2D47;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
#dg .track{fill:none;stroke:#D5DEE5;stroke-width:5;stroke-linecap:round}
#dg .flow{fill:none;stroke:url(#dg-fg);stroke-width:5;stroke-linecap:round;stroke-dasharray:3 15;filter:url(#dg-glow)}
#dg .beam{fill:none;stroke:#F5B83D;stroke-width:3;stroke-linecap:round;stroke-dasharray:2 12;opacity:.9}
#dg .win{fill:url(#dg-win)}
#dg .halo{fill:#FFD978;opacity:.35;filter:url(#dg-blur)}
#dg .lvl{fill:url(#dg-lv)}
#dg .lvl-c,#dg .lvl-u{transform-box:fill-box;transform-origin:50% 100%}
#dg .lvl-c{transform:scaleY(.62)}#dg .lvl-u{transform:scaleY(.55)}
#dg .pill{fill:#fff;stroke:#E1E8ED;stroke-width:1.5;filter:url(#dg-sh)}
#dg text{text-anchor:middle;fill:#0E2D47;font-weight:700;font-size:21px;letter-spacing:.2px}
#dg text.st{font-size:16.5px;font-weight:600;fill:#087C33;letter-spacing:.3px}
#dg text.st.isolated{fill:#A04E00}#dg text.st.waiting{fill:#4B6273}
#dg .dot{fill:#2FBF62}
#dg[data-grid="off"] .dot.g{fill:#C9832E}
#dg .brk{stroke:#C9832E}
@media(max-width:599px){#dg text{font-size:24px}#dg text.st{font-size:20px}#dg .pill-w{transform:translateY(-34px) scale(1.5);transform-box:fill-box;transform-origin:50% 0}#dg .flow{stroke-width:7}#dg .ln{stroke-width:4}}
#dg .pv-off{display:inline}#dg[data-solar="on"] .pv-off{display:none}
#dg .ghost{fill:none;stroke:#8CA3B5;stroke-width:2;stroke-dasharray:5 5}
#dg .arr{fill:none;stroke:#0A8F3C;stroke-width:4.5;stroke-linecap:round;stroke-linejoin:round}
#dg .xm circle{fill:#fff;stroke:#B3261E;stroke-width:3}#dg .xm path{stroke:#B3261E;stroke-width:3.5;stroke-linecap:round}
#dg .storm{opacity:0;transition:opacity .7s ease}
#dg[data-grid="off"] .storm{opacity:1}
#dg .rain{stroke:#9DB0C0;stroke-width:2.5;stroke-linecap:round}
#dg .bolt-f{opacity:0;fill:#FFD24D}
#dg .cloud-l{transition:transform .8s ease}
#dg .tree-c{fill:#CFE5D4}#dg .tree-d{fill:#B5D7BD}
#dg .shrub{fill:#BFDDC6}
#dg[data-grid="off"] .lamp{opacity:0}
#dg.flick .win,#dg.flick .halo{animation:dg-flick .9s ease 1}
@keyframes dg-flick{0%{opacity:1}18%{opacity:.15}30%{opacity:.9}42%{opacity:.2}70%,100%{opacity:1}}
@keyframes dg-rain{to{transform:translate(-14px,46px)}}
@keyframes dg-flash{0%,86%,100%{opacity:0}88%{opacity:1}90%{opacity:.2}92%{opacity:.9}95%{opacity:0}}
@keyframes dg-drift{0%,100%{transform:translateX(0)}50%{transform:translateX(26px)}}
@keyframes dg-sway{0%,100%{transform:rotate(-1.2deg)}50%{transform:rotate(1.2deg)}}
@keyframes dg-run{to{stroke-dashoffset:-72}}
@keyframes dg-beam{to{stroke-dashoffset:-56}}
@keyframes dg-spin{to{transform:rotate(360deg)}}
@keyframes dg-up{0%{transform:scaleY(.3)}100%{transform:scaleY(.95)}}
@keyframes dg-down{0%{transform:scaleY(.92)}100%{transform:scaleY(.32)}}
@keyframes dg-breathe{0%,100%{opacity:.25}50%{opacity:.5}}
@media(prefers-reduced-motion:no-preference){
 #dg.live .flow{animation:dg-run 1.6s linear infinite}
 #dg.live .beam{animation:dg-beam 1.4s linear infinite}
 #dg.live .rays{animation:dg-spin 28s linear infinite;transform-box:view-box;transform-origin:742px 74px}
 #dg.live .lvl-c{animation:dg-up 6s ease-in-out infinite alternate}
 #dg.live .lvl-u{animation:dg-down 7s ease-in-out infinite alternate}
 #dg.live .halo{animation:dg-breathe 4s ease-in-out infinite}
 #dg.live .rain{animation:dg-rain .7s linear infinite}
 #dg.live .rain:nth-child(2n){animation-delay:-.35s}
 #dg.live .bolt-f{animation:dg-flash 4.2s linear infinite}
 #dg.live .cloud-l{animation:dg-drift 14s ease-in-out infinite}
 #dg.live .tree-s{animation:dg-sway 6s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}
}
"""

DEFS = """<defs>
<linearGradient id="dg-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E6F2FB"/><stop offset=".72" stop-color="#F7FBFE"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>
<linearGradient id="dg-sky2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E3E8EF"/><stop offset=".72" stop-color="#F5F7FA"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>
<linearGradient id="dg-fg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="960" y2="0"><stop offset="0" stop-color="#2FBF62"/><stop offset="1" stop-color="#0A8F3C"/></linearGradient>
<linearGradient id="dg-win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9A6"/><stop offset="1" stop-color="#FFC95C"/></linearGradient>
<linearGradient id="dg-lv" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0A8F3C"/><stop offset="1" stop-color="#4FD07D"/></linearGradient>
<linearGradient id="dg-pnl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2B5A80"/><stop offset="1" stop-color="#0E2D47"/></linearGradient>
<linearGradient id="dg-roof" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B3E5C"/><stop offset="1" stop-color="#0E2D47"/></linearGradient>
<radialGradient id="dg-sun"><stop offset="0" stop-color="#FFE48A"/><stop offset="1" stop-color="#FFC23D"/></radialGradient>
<filter id="dg-glow" filterUnits="userSpaceOnUse" x="0" y="0" width="960" height="420"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="dg-blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="dg-sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#09283E" flood-opacity=".10"/></filter>
<clipPath id="dg-card"><rect width="960" height="420" rx="28"/></clipPath>
</defs>"""

BODY = """
<g clip-path="url(#dg-card)">
 <rect width="960" height="420" fill="url(#dg-sky)"/><rect class="sky-out" width="960" height="420" fill="url(#dg-sky2)"/>
 <path d="M0 300C160 278 300 286 480 296S800 282 960 292V420H0z" fill="#EAF3EC"/>
 <path d="M0 312C200 300 340 306 480 312S790 300 960 308" fill="none" stroke="#D6E7DA" stroke-width="2"/>
 <g class="cloud-l" fill="#fff" opacity=".95"><ellipse cx="300" cy="78" rx="46" ry="15"/><ellipse cx="326" cy="68" rx="28" ry="16"/><ellipse cx="282" cy="70" rx="20" ry="12"/></g>
 <g class="storm">
  <g fill="#9FB0BF"><ellipse cx="250" cy="62" rx="70" ry="22"/><ellipse cx="292" cy="46" rx="44" ry="26"/><ellipse cx="212" cy="50" rx="34" ry="20"/><ellipse cx="560" cy="44" rx="58" ry="18"/><ellipse cx="596" cy="32" rx="34" ry="20"/></g>
  <g fill="#B8C5D0"><ellipse cx="236" cy="70" rx="56" ry="14"/><ellipse cx="574" cy="52" rx="46" ry="12"/></g>
  <path class="bolt-f" d="M282 78 266 112h14l-10 30 30-42h-15l11-22z"/>
  <g class="rain"><path d="M196 92l-6 16"/><path d="M226 98l-6 16"/><path d="M256 94l-6 16"/><path d="M286 100l-6 16"/><path d="M316 92l-6 16"/><path d="M536 70l-6 16"/><path d="M566 76l-6 16"/><path d="M596 70l-6 16"/><path d="M626 76l-6 16"/></g>
 </g>
 <g class="tree-s"><rect x="268" y="268" width="7" height="36" rx="3" fill="#8A6E57"/><circle class="tree-d" cx="272" cy="262" r="22"/><circle class="tree-c" cx="263" cy="255" r="16"/><circle class="tree-c" cx="283" cy="252" r="13"/></g>
 <g class="tree-s"><rect x="34" y="262" width="7" height="42" rx="3" fill="#8A6E57"/><circle class="tree-d" cx="38" cy="252" r="26"/><circle class="tree-c" cx="28" cy="244" r="18"/><circle class="tree-c" cx="50" cy="240" r="15"/></g>
 <g class="shrub"><ellipse cx="404" cy="302" rx="20" ry="12"/><ellipse cx="560" cy="302" rx="22" ry="12"/><ellipse cx="584" cy="306" rx="14" ry="9"/></g>
 <rect x="738" y="300" width="166" height="10" rx="5" fill="#DDE5EA"/>
 <path d="M480 304l-10 26M480 304l10 26" stroke="#E2EADF" stroke-width="2"/>
</g>
<g class="pv"><circle class="halo" cx="742" cy="74" r="44"/>
 <g class="rays" stroke="#F5B83D" stroke-width="3" stroke-linecap="round"><path d="M742 30v10M742 108v10M698 74h10M776 74h10M711 43l7 7M766 98l7 7M711 105l7-7M766 50l7-7"/></g>
 <circle cx="742" cy="74" r="22" fill="url(#dg-sun)"/>
 <path class="beam" d="M720 90 566 168"/></g>
<g class="tower">
 <path class="ln" d="M118 304 142 108h16l24 196M128 210h44M123 256h54M134 158h32M128 210l44 46M172 210l-44 46M136 158l32 52M164 158l-32 52"/>
 <path class="ln" d="M104 128h92M114 146h72"/>
 <circle cx="104" cy="132" r="3.5" fill="#2FBF62"/><circle cx="196" cy="132" r="3.5" fill="#2FBF62"/>
</g>
<path class="track wire-grid" d="M196 132C270 186 330 214 392 236"/>
<g class="mains"><path class="flow" d="M196 132C270 186 330 214 392 236"/><path class="arr" d="m366 214 22 20-29 6"/></g>
<g class="isolated xm"><circle cx="292" cy="196" r="14"/><path d="m285 189 14 14m0-14-14 14"/></g>
<g filter="url(#dg-sh)">
 <path d="M392 196h176v108H392z" fill="#fff"/>
 <path d="M372 206 480 120l108 86z" fill="url(#dg-roof)"/>
 <rect x="530" y="128" width="20" height="38" rx="3" fill="#1B3E5C"/>
</g>
<g class="pv-off"><path class="ghost" d="M500 140 572 196 552 204 480 148z"/></g>
<g class="pv"><path d="M500 140 572 196 552 204 480 148z" fill="url(#dg-pnl)" stroke="#fff" stroke-width="2" stroke-linejoin="round"/><path d="M518 154 498 162M536 168 516 176M554 182 534 190M490 154l72 46" stroke="#7FA6C6" stroke-width="1.5" fill="none"/></g>
<circle class="halo" cx="430" cy="244" r="30"/><circle class="halo" cx="530" cy="244" r="30"/>
<rect class="win" x="414" y="226" width="32" height="32" rx="4"/><rect class="win" x="514" y="226" width="32" height="32" rx="4"/>
<path d="M430 226v32M414 242h32M530 226v32M514 242h32" stroke="#fff" stroke-width="2.5"/>
<rect x="462" y="250" width="36" height="54" rx="4" fill="#0E2D47"/><circle cx="490" cy="278" r="2.2" fill="#FFD978"/>
<path d="M392 214h176M392 232h0" stroke="#EEF2F5" stroke-width="2"/><circle class="halo" cx="510" cy="252" r="9"/><circle cx="510" cy="252" r="3.5" fill="#FFD978"/>
<path class="track" d="M570 268H748"/>
<g class="using"><path class="flow" d="M748 268H570"/><path class="arr" d="m594 256-14 12 14 12"/></g>
<g class="charging"><path class="flow" d="M566 196C640 150 724 140 784 166"/><path class="arr" d="m760 150 26 17-30 7"/></g>
<g class="pv"><path class="flow" d="M520 168C508 186 500 200 494 222"/><path class="arr" d="m484 206 9 18 13-15"/></g>
<g filter="url(#dg-sh)">
 <rect x="748" y="168" width="84" height="136" rx="16" fill="#fff"/>
 <rect x="850" y="206" width="48" height="66" rx="9" fill="#fff"/>
</g>
<rect x="748" y="168" width="84" height="136" rx="16" fill="none" stroke="#DDE5EB" stroke-width="1.5"/>
<rect x="850" y="206" width="48" height="66" rx="9" fill="none" stroke="#DDE5EB" stroke-width="1.5"/>
<path d="M862 226h24M862 238h16" stroke="#9FB2C0" stroke-width="3" stroke-linecap="round"/><circle class="dot g" cx="874" cy="256" r="4"/>
<path d="M832 252h18" stroke="#C9D5DE" stroke-width="3" stroke-linecap="round"/>
<rect x="772" y="188" width="36" height="96" rx="8" fill="#EEF3F6"/>
<rect class="lvl waiting" x="772" y="194" width="36" height="90" rx="8"/>
<rect class="lvl lvl-c charging" x="772" y="194" width="36" height="90" rx="8"/>
<rect class="lvl lvl-u using" x="772" y="194" width="36" height="90" rx="8"/>
<path d="m794 214-10 17h12l-10 17" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
<circle class="dot" cx="790" cy="294" r="3"/>
<g class="pill-w"><rect class="pill" x="80" y="330" width="140" height="66" rx="18"/><text x="150" y="359">Grid</text>
 <text class="st connected" x="150" y="384">Connected</text><text class="st isolated" x="150" y="384">Isolated</text></g>
<g class="pill-w"><rect class="pill" x="410" y="330" width="140" height="66" rx="18"/><text x="480" y="359">Home</text>
 <text class="st" x="480" y="384">Powered</text></g>
<g class="pill-w"><rect class="pill" x="752" y="330" width="140" height="66" rx="18"/><text x="822" y="359">Battery</text>
 <text class="st waiting" x="822" y="384">Ready</text><text class="st charging" x="822" y="384">Charging</text><text class="st using" x="822" y="384">In use</text></g>
"""


def svg(title, desc):
    return ('<svg xmlns="http://www.w3.org/2000/svg" id="dg" viewBox="0 0 960 420" role="img" aria-labelledby="dg-t dg-d" '
            'data-grid="on" data-solar="off"><title id="dg-t">Home energy flow</title><desc id="dg-d">%s. %s</desc>'
            '<style>%s</style>%s%s</svg>') % (title, desc, CSS.strip(), DEFS, BODY)
