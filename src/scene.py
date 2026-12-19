"""How it works, premium scene (Drayton, Dec 19: "muito pobrezinha", wants a beautiful, premium animation).
Frontend-authored light illustration that replaces Dot's line drawing in the page; Dot's energy-light.svg stays vendored
untouched and may come back or be refined by her. Same contract as before: root svg#dg with data-grid / data-solar,
<title>/<desc>, and the state classes .connected .isolated .mains .using .charging .waiting .pv .flow.
Motion: energy moves continuously along the active routes and the battery level rises (charging) or falls (in use),
only while the scene is on screen (class "live", set by app.js) and never under prefers-reduced-motion."""

CSS = """
#dg{display:block;width:100%;height:auto;overflow:visible;font-family:inherit}
#dg .pv,#dg .isolated,#dg .using,#dg .charging{display:none}
#dg .cell{fill:url(#dg-pnl);stroke:#5C88AD;stroke-width:1}
#dg text.tag{text-anchor:end;font-size:16px;font-weight:600;fill:#4B6273;letter-spacing:.3px}
#dg .cond{stroke:#DCE6DE;stroke-dasharray:1 8;stroke-width:3}
#dg[data-grid="off"] .connected,#dg[data-solar="on"] .mains,#dg[data-grid="off"] .mains,#dg[data-grid="off"] .waiting,#dg[data-solar="on"] .waiting{display:none}
#dg[data-solar="on"] .pv,#dg[data-solar="on"] .charging,#dg[data-grid="off"] .isolated,#dg[data-grid="off"][data-solar="off"] .using{display:inline}
#dg .sky-out{opacity:0;transition:opacity .6s ease}
#dg[data-grid="off"] .sky-out{opacity:1}
#dg .tower{transition:opacity .5s ease}
#dg[data-grid="off"] .tower{opacity:.38}
#dg[data-grid="off"] .wire-grid{stroke:#C3CDD5;stroke-dasharray:2 9}
#dg .ln{fill:none;stroke:#0E2D47;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
#dg .track{fill:none;stroke:#D5DEE5;stroke-width:5;stroke-linecap:round}
#dg .flow{fill:none;stroke:url(#dg-fg);stroke-width:7.5;stroke-linecap:round;stroke-dasharray:0 18;filter:url(#dg-glow)}
#dg .export,#dg .full{display:none}#dg[data-phase=full] .export,#dg[data-phase=full] .full{display:inline}#dg[data-phase=full] .charging{display:none}
#dg[data-phase=storm] .charging,#dg[data-phase=evening] .using{display:inline}
#dg[data-phase=storm] .waiting,#dg[data-phase=evening] .waiting,#dg[data-phase=evening] .mains{display:none}
#dg[data-phase=storm] .storm{opacity:.6}#dg[data-phase=storm] .rain{display:none}
#dg .dusk,#dg .moon{opacity:0;transition:opacity .8s ease}#dg[data-phase=evening] .dusk,#dg[data-phase=evening] .moon{opacity:1}
#dg[data-phase=evening] .cloud-l{opacity:.5}
#dg[data-phase=storm] .mains{display:inline}
#dg[data-phase=evening] .sun-g,#dg[data-phase=evening] .pvf,#dg[data-phase=evening] .charging,#dg[data-phase=evening] .sheen{display:none}
@keyframes dg-in{from{opacity:0}to{opacity:1}}
#dg .beam{fill:none;stroke:#F5B83D;stroke-width:3;stroke-linecap:round;stroke-dasharray:2 12;opacity:.9}
#dg .win{fill:url(#dg-win)}
#dg .halo{fill:#FFD978;opacity:.35;filter:url(#dg-blur)}
#dg .lvl{fill:url(#dg-lv)}
#dg .lvl-c,#dg .lvl-u{transform-box:fill-box;transform-origin:50% 100%}
#dg .lvl-c{transform:scaleY(.62)}#dg .lvl-u{transform:scaleY(.55)}
#dg text{text-anchor:middle;fill:#0E2D47;font-weight:700;font-size:21px;letter-spacing:.2px}
#dg .dot{fill:#2FBF62}
@media(max-width:599px){#dg text.tag{display:none}#dg .flow{stroke-width:10}#dg .ln{stroke-width:4}#dg .track{stroke-width:6}}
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
@keyframes dg-sheen{0%{transform:translateX(0)}60%,100%{transform:translateX(320px)}}
@keyframes dg-run{to{stroke-dashoffset:-72}}
@keyframes dg-beam{to{stroke-dashoffset:-56}}
@keyframes dg-spin{to{transform:rotate(360deg)}}
@keyframes dg-up{0%{transform:scaleY(.3)}100%{transform:scaleY(.95)}}
@keyframes dg-down{0%{transform:scaleY(.92)}100%{transform:scaleY(.32)}}
@keyframes dg-breathe{0%,100%{opacity:.25}50%{opacity:.5}}
@media(prefers-reduced-motion:no-preference){
 #dg.live .flow{animation:dg-in .6s ease both,dg-run 1.6s linear infinite}
 #dg.live .beam{animation:dg-beam 1.4s linear infinite}
 #dg.live .rays{animation:dg-spin 28s linear infinite;transform-box:view-box;transform-origin:836px 70px}
 #dg.live .sheen{animation:dg-sheen 3.6s ease-in-out infinite}
 #dg.live .lvl-c{animation:dg-up 6s ease-in-out infinite alternate}
 #dg.live .lvl-u{animation:dg-down 7s ease-in-out infinite alternate}
 #dg.live .halo{animation:dg-breathe 4s ease-in-out infinite}
 #dg.live .rain{animation:dg-rain .7s linear infinite}
 #dg.live .rain:nth-child(2n){animation-delay:-.35s}
 #dg.live .bolt-f{animation:dg-flash 4.2s linear infinite}
 #dg.live .cloud-l{animation:dg-drift 14s ease-in-out infinite}
 #dg.live .tree-s{animation:dg-sway 6s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}
}

/* v10 (Drayton, Dec 19): a more finished scene */
#dg .sky-flash{opacity:0;pointer-events:none}
#dg .night{opacity:0;transition:opacity .8s ease}#dg[data-phase=evening] .night{opacity:.10}
#dg[data-phase=evening] .halo{opacity:.62}
#dg .stars circle{opacity:.85}
#dg .aura{opacity:.9}
@keyframes dg-sky-flash{0%,86%,100%{opacity:0}88%{opacity:.32}90%{opacity:.06}92%{opacity:.22}95%{opacity:0}}
@keyframes dg-twinkle{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes dg-aura{0%,100%{opacity:.55;transform:scale(.96)}50%{opacity:1;transform:scale(1.04)}}
@keyframes dg-led{0%,100%{opacity:1}50%{opacity:.45}}
@media(prefers-reduced-motion:no-preference){
 #dg.live[data-grid="off"] .sky-flash{animation:dg-sky-flash 4.2s linear infinite}
 #dg.live .stars circle{animation:dg-twinkle 3.2s ease-in-out infinite}
 #dg.live .stars circle:nth-child(2n){animation-delay:-1.1s}#dg.live .stars circle:nth-child(3n){animation-delay:-2.2s}
 #dg.live .aura{animation:dg-aura 3.4s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 50%}
 #dg.live .led{animation:dg-led 2.4s ease-in-out infinite}
}

/* v11 (Drayton, Dec 19): summer grid event + evening that starts in late afternoon */
#dg[data-phase=event] .using,#dg[data-phase=event] .export{display:inline}
#dg[data-phase=event] .mains,#dg[data-phase=event] .waiting,#dg[data-phase=event] .charging,#dg[data-phase=event] .full{display:none}
#dg .heat{opacity:0;transition:opacity 1s ease}#dg[data-phase=event] .heat{opacity:1}
#dg .tower-ring{opacity:0}#dg[data-phase=event] .tower-ring{opacity:1}
#dg .sunset{opacity:0}
#dg[data-phase=evening] .dusk{transition:opacity 2.8s ease .2s}
#dg[data-phase=evening] .moon{transition:opacity 1.4s ease 2.2s}
#dg[data-phase=evening] .night{transition:opacity 2.6s ease .4s}
@keyframes dg-set{0%{opacity:1;transform:translate(0,0)}85%{opacity:1}100%{opacity:0;transform:translate(-18px,262px)}}
@keyframes dg-ring{0%{opacity:.7;transform:scale(.6)}100%{opacity:0;transform:scale(1.6)}}
@media(prefers-reduced-motion:no-preference){
 #dg.live[data-phase=evening] .sunset{animation:dg-set 3s cubic-bezier(.45,.05,.55,.95) both}
 #dg.live[data-phase=event] .tower-ring circle{animation:dg-ring 2.2s ease-out infinite;transform-box:fill-box;transform-origin:50% 50%}
 #dg.live[data-phase=event] .tower-ring circle+circle{animation-delay:-1.1s}
}

/* v13 (Drayton, Dec 19): late afternoon -> sunset -> real night, about 8 s; the house lights come on as it gets dark */
#dg .nsky,#dg .dim,#dg .lit,#dg .whl{opacity:0}
#dg .win{fill:#DCE7EF}
#dg .lit{fill:url(#dg-win)}
#dg[data-phase=evening] .dusk{opacity:1;transition:opacity 1.6s ease}
#dg[data-phase=evening] .nsky{opacity:1;transition:opacity 3.4s ease 3.2s}
#dg[data-phase=evening] .dim{opacity:1;transition:opacity 3.4s ease 3.4s}
#dg[data-phase=evening] .lit{opacity:1;transition:opacity 1.2s ease 4.2s}
#dg[data-phase=evening] .whl{opacity:.85;transition:opacity 1.6s ease 4.4s}
#dg[data-phase=evening] .lamp{opacity:1}
#dg[data-phase=evening] .moon{opacity:1;transition:opacity 2s ease 5.6s}
#dg[data-phase=evening] .night{opacity:0}
#dg text{transition:fill 2s ease}#dg[data-phase=evening] text{fill:#E6ECF5;transition:fill 2s ease 3.6s}
#dg .tower .ln{transition:stroke 2s ease}#dg[data-phase=evening] .tower .ln{stroke:#8FA2C2;transition:stroke 2s ease 3.6s}
#dg[data-phase=evening] .cloud-l{opacity:.28;transition:opacity 3s ease 3s,transform .8s ease}
#dg .whl{fill:#FFD978;filter:url(#dg-blur)}
@keyframes dg-set2{0%{opacity:1;transform:translate(0,0)}70%{opacity:1}100%{opacity:0;transform:translate(-30px,250px)}}
@keyframes dg-glowset{0%{fill:#FFD08A}100%{fill:#EE6A2C}}
@media(prefers-reduced-motion:no-preference){
 #dg.live[data-phase=evening] .sunset{animation:dg-set2 5.6s cubic-bezier(.4,0,.6,1) both}
}
@media(prefers-reduced-motion:reduce){#dg[data-phase=evening] *{transition-delay:0s!important;transition-duration:.01s!important}}
"""

DEFS = """<defs>
<linearGradient id="dg-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E6F2FB"/><stop offset=".72" stop-color="#F7FBFE"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>
<linearGradient id="dg-sky2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E3E8EF"/><stop offset=".72" stop-color="#F5F7FA"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>
<linearGradient id="dg-sky3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9C9B4"/><stop offset=".5" stop-color="#F6D7B4"/><stop offset=".85" stop-color="#FCE6C6"/><stop offset="1" stop-color="#FFF1DC"/></linearGradient>
<linearGradient id="dg-nsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1D2A57"/><stop offset=".5" stop-color="#34407A"/><stop offset=".78" stop-color="#6A6A9E"/><stop offset="1" stop-color="#B49AAE"/></linearGradient><linearGradient id="dg-dim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121B45" stop-opacity="0"/><stop offset=".26" stop-color="#121B45" stop-opacity="0"/><stop offset=".4" stop-color="#121B45" stop-opacity=".34"/><stop offset="1" stop-color="#121B45" stop-opacity=".46"/></linearGradient><mask id="dg-moon"><rect width="960" height="380" fill="#fff"/><circle cx="849" cy="61" r="20" fill="#000"/></mask>
<radialGradient id="dg-aura"><stop offset="0" stop-color="#2FBF62" stop-opacity=".45"/><stop offset="1" stop-color="#2FBF62" stop-opacity="0"/></radialGradient>
<linearGradient id="dg-fg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="960" y2="0"><stop offset="0" stop-color="#2FBF62"/><stop offset="1" stop-color="#0A8F3C"/></linearGradient>
<linearGradient id="dg-win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9A6"/><stop offset="1" stop-color="#FFC95C"/></linearGradient>
<linearGradient id="dg-lv" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0A8F3C"/><stop offset="1" stop-color="#4FD07D"/></linearGradient>
<linearGradient id="dg-pnl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2B5A80"/><stop offset="1" stop-color="#0E2D47"/></linearGradient>
<linearGradient id="dg-roof" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B3E5C"/><stop offset="1" stop-color="#0E2D47"/></linearGradient>
<radialGradient id="dg-sunset"><stop offset="0" stop-color="#FFD08A"/><stop offset="1" stop-color="#F28C3A"/></radialGradient>
<linearGradient id="dg-heat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FCE7C8" stop-opacity=".75"/><stop offset=".7" stop-color="#FFF6E8" stop-opacity=".35"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<radialGradient id="dg-sun"><stop offset="0" stop-color="#FFE48A"/><stop offset="1" stop-color="#FFC23D"/></radialGradient>
<filter id="dg-glow" filterUnits="userSpaceOnUse" x="0" y="0" width="960" height="380"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="dg-blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="dg-sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#09283E" flood-opacity=".10"/></filter>
<clipPath id="dg-card"><rect width="960" height="380" rx="28"/></clipPath><clipPath id="dg-arr"><path d="M398.0 130.0 552.0 130.0 584.0 194.0 366.0 194.0z"/></clipPath>
<marker id="dg-ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3.4" markerHeight="3.4" orient="auto"><path d="M1.5 1.5 7.5 5 1.5 8.5" fill="none" stroke="#0A8F3C" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></marker>
</defs>"""

BODY = """
<g clip-path="url(#dg-card)">
 <rect width="960" height="380" fill="url(#dg-sky)"/><rect class="sky-out" width="960" height="380" fill="url(#dg-sky2)"/><rect class="dusk" width="960" height="380" fill="url(#dg-sky3)"/><rect class="nsky" width="960" height="380" fill="url(#dg-nsky)"/><rect class="sky-flash" width="960" height="380" fill="#FFFFFF"/><rect class="heat" width="960" height="380" fill="url(#dg-heat)"/>
 <g class="sunset"><circle cx="836" cy="70" r="40" fill="#FFC27A" opacity=".35" filter="url(#dg-blur)"/><circle cx="836" cy="70" r="22" fill="url(#dg-sunset)"/></g>
 <g class="moon"><circle cx="836" cy="70" r="30" fill="#FFF3D6" opacity=".45" filter="url(#dg-blur)"/><circle cx="836" cy="70" r="22" fill="#F7E7C0" mask="url(#dg-moon)"/><g class="stars" fill="#FFFFFF"><circle cx="760" cy="40" r="2"/><circle cx="700" cy="78" r="1.6"/><circle cx="900" cy="110" r="1.8"/><circle cx="640" cy="30" r="1.5"/><circle cx="420" cy="40" r="1.7"/></g></g>
 <path d="M0 304C170 290 320 296 480 304S800 292 960 300V380H0z" fill="#EAF3EC"/>
 <path d="M0 318C200 310 340 314 480 318S790 308 960 314" fill="none" stroke="#D9E9DD" stroke-width="2"/>
 <g class="cloud-l" fill="#fff" opacity=".95"><ellipse cx="600" cy="62" rx="44" ry="14"/><ellipse cx="624" cy="52" rx="26" ry="15"/><ellipse cx="584" cy="55" rx="19" ry="11"/></g>
 <g class="storm">
  <g fill="#9FB0BF"><ellipse cx="200" cy="52" rx="70" ry="22"/><ellipse cx="242" cy="36" rx="44" ry="26"/><ellipse cx="162" cy="40" rx="34" ry="20"/><ellipse cx="610" cy="44" rx="58" ry="18"/><ellipse cx="646" cy="32" rx="34" ry="20"/></g>
  <g fill="#B8C5D0"><ellipse cx="186" cy="60" rx="56" ry="14"/><ellipse cx="624" cy="52" rx="46" ry="12"/></g>
  <path class="bolt-f" d="M232 68 216 102h14l-10 30 30-42h-15l11-22z"/>
  <g class="rain"><path d="M146 82l-6 16"/><path d="M176 88l-6 16"/><path d="M206 84l-6 16"/><path d="M266 82l-6 16"/><path d="M586 70l-6 16"/><path d="M616 76l-6 16"/><path d="M646 70l-6 16"/><path d="M676 76l-6 16"/></g>
 </g>
 <g class="tree-s"><rect x="27" y="268" width="7" height="44" rx="3" fill="#8A6E57"/><circle class="tree-d" cx="31" cy="258" r="26"/><circle class="tree-c" cx="21" cy="250" r="18"/><circle class="tree-c" cx="43" cy="246" r="15"/></g>
 <g class="tree-s"><rect x="897" y="264" width="7" height="46" rx="3" fill="#8A6E57"/><circle class="tree-d" cx="901" cy="254" r="28"/><circle class="tree-c" cx="890" cy="246" r="19"/><circle class="tree-c" cx="913" cy="242" r="16"/></g>
 <ellipse cx="480" cy="320" rx="150" ry="9" fill="#DCEADF"/>
 <g class="shrub"><ellipse cx="364" cy="314" rx="20" ry="11"/><ellipse cx="600" cy="314" rx="22" ry="11"/><ellipse cx="622" cy="317" rx="13" ry="8"/></g>
 <path class="track cond" d="M726 318V336Q726 346 716 346H294Q284 346 284 336V282"/>
</g>
<g class="pv sun-g"><circle class="halo" cx="836" cy="70" r="46"/>
 <g class="rays" stroke="#F5B83D" stroke-width="3" stroke-linecap="round"><path d="M836 26v10M836 104v10M792 70h10M870 70h10M805 39l7 7M860 94l7 7M805 101l7-7M860 46l7-7"/></g>
 <circle cx="836" cy="70" r="22" fill="url(#dg-sun)"/>
 <path class="beam" d="M812 84 566 140"/></g>
<g class="tower-ring" fill="none" stroke="#2FBF62" stroke-width="3"><circle cx="106" cy="124" r="34"/><circle cx="106" cy="124" r="34"/></g>
<g class="tower">
 <path class="ln" d="M76 312 98 104h16l22 208M86 210h40M81 260h50M92 156h28M86 210l40 50M126 210l-40 50M94 156l30 54M118 156l-30 54"/>
 <path class="ln" d="M60 120h92M70 138h72"/>
 <circle cx="60" cy="124" r="3.5" fill="#2FBF62"/><circle cx="152" cy="124" r="3.5" fill="#2FBF62"/>
</g>
<path class="track wire-grid" d="M152 124C200 160 252 176 272 218"/>
<g class="mains"><path class="flow" marker-end="url(#dg-ah)" d="M152 124C200 160 252 176 272 216"/></g>
<g class="export"><path class="flow" marker-end="url(#dg-ah)" d="M272 216C252 176 200 160 156 127"/></g>
<g class="isolated xm"><circle cx="214" cy="164" r="15"/><path d="m207 157 14 14m0-14-14 14"/></g>
<g filter="url(#dg-sh)">
 <rect x="526" y="88" width="22" height="40" rx="3" fill="#1B3E5C"/>
 <path d="M360 204h240v114H360z" fill="#fff"/>
 <path d="M336 210 384 116h192l48 94z" fill="url(#dg-roof)"/>
</g>
<path d="M336 210h288" stroke="#2B5A80" stroke-width="3" stroke-linecap="round"/>
<path d="M360 232h240M360 252h240M360 272h240M360 292h240" stroke="#EEF2F5" stroke-width="1.5"/>
<path class="night" d="M360 210h240v108H360z" fill="#5B5F95"/>
<g class="pv-off"><path class="ghost" d="M398.0 130.0 552.0 130.0 584.0 194.0 366.0 194.0z"/></g>
<g class="pv pnl"><path d="M398.0 130.0 552.0 130.0 584.0 194.0 366.0 194.0z" fill="#E9EEF2" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>
 <path class="cell" d="M398.9 132.0 426.3 132.0 417.6 160.0 385.2 160.0z M430.1 132.0 457.5 132.0 454.4 160.0 422.0 160.0z M461.3 132.0 488.7 132.0 491.2 160.0 458.8 160.0z M492.5 132.0 519.9 132.0 528.0 160.0 495.6 160.0z M523.7 132.0 551.1 132.0 564.8 160.0 532.4 160.0z M383.3 164.0 416.3 164.0 407.6 192.0 369.6 192.0z M420.9 164.0 453.9 164.0 450.8 192.0 412.8 192.0z M458.5 164.0 491.5 164.0 494.0 192.0 456.0 192.0z M496.1 164.0 529.1 164.0 537.2 192.0 499.2 192.0z M533.7 164.0 566.7 164.0 580.4 192.0 542.4 192.0z"/>
 <g clip-path="url(#dg-arr)"><path class="sheen" d="M330 120h26l-40 90h-26z" fill="#fff" opacity=".16"/></g></g>
<rect class="dim" width="960" height="380" fill="url(#dg-dim)" clip-path="url(#dg-card)"/><circle class="whl" cx="402" cy="252" r="36"/><circle class="whl" cx="558" cy="252" r="36"/>
<rect class="win" x="380" y="232" width="44" height="40" rx="4"/><rect class="win" x="536" y="232" width="44" height="40" rx="4"/><rect class="lit" x="380" y="232" width="44" height="40" rx="4"/><rect class="lit" x="536" y="232" width="44" height="40" rx="4"/>
<path d="M402 232v40M380 252h44M558 232v40M536 252h44" stroke="#fff" stroke-width="2.5"/>
<path d="M376 274h52M532 274h52" stroke="#DDE5EA" stroke-width="3" stroke-linecap="round"/>
<rect x="460" y="246" width="40" height="72" rx="4" fill="#0E2D47"/><rect x="466" y="252" width="28" height="22" rx="2" fill="#1B3E5C"/><circle cx="490" cy="286" r="2.4" fill="#FFD978"/>
<circle class="halo lamp" cx="514" cy="250" r="9"/><circle class="lamp" cx="514" cy="250" r="3.5" fill="#FFD978"/>
<rect x="452" y="316" width="56" height="5" rx="2.5" fill="#DDE5EA"/>
<g class="pv pvf"><path class="track" d="M298 218C318 200 340 196 366 192"/><path class="flow" marker-end="url(#dg-ah)" d="M366 192C340 196 318 202 300 216"/></g>
<path class="track" d="M306 252H372"/>
<g class="home"><path class="flow" marker-end="url(#dg-ah)" d="M306 252H374"/></g>
<g class="using"><path class="flow" marker-end="url(#dg-ah)" d="M726 318V336Q726 346 716 346H294Q284 346 284 336V284"/></g>
<g class="charging"><path class="flow" marker-end="url(#dg-ah)" d="M284 282V336Q284 346 294 346H716Q726 346 726 336V320"/></g>
<g filter="url(#dg-sh)"><rect x="262" y="216" width="44" height="66" rx="8" fill="#fff"/></g>
<rect x="262" y="216" width="44" height="66" rx="8" fill="none" stroke="#D5DEE5" stroke-width="1.5"/>
<rect x="270" y="226" width="28" height="16" rx="3" fill="#E6EDF1"/><path d="m286 229-5 6h6l-5 5" fill="none" stroke="#0A8F3C" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<circle class="connected led" cx="284" cy="262" r="4.5" fill="#2FBF62"/><circle class="isolated led" cx="284" cy="262" r="4.5" fill="#C9832E"/>
<text class="tag" x="252" y="300">Gateway</text>
<ellipse class="aura charging" cx="726" cy="254" rx="70" ry="92" fill="url(#dg-aura)"/><ellipse class="aura using" cx="726" cy="254" rx="70" ry="92" fill="url(#dg-aura)"/>
<g filter="url(#dg-sh)"><rect x="688" y="190" width="76" height="128" rx="16" fill="#fff"/></g>
<rect x="688" y="190" width="76" height="128" rx="16" fill="none" stroke="#D5DEE5" stroke-width="1.5"/>
<path d="M692 206h68" stroke="#EEF2F5" stroke-width="2"/>
<rect x="710" y="214" width="32" height="84" rx="8" fill="#EEF3F6"/>
<rect class="lvl waiting" x="710" y="220" width="32" height="78" rx="8"/>
<rect class="lvl lvl-c charging" x="710" y="220" width="32" height="78" rx="8"/>
<rect class="lvl full" x="710" y="218" width="32" height="80" rx="8"/>
<rect class="lvl lvl-u using" x="710" y="220" width="32" height="78" rx="8"/>
<path d="m730 236-9 15h11l-9 15" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
<circle class="dot" cx="726" cy="308" r="3"/>
"""

def svg(title, desc):
    return ('<svg xmlns="http://www.w3.org/2000/svg" id="dg" viewBox="0 0 960 380" role="img" aria-labelledby="dg-t dg-d" '
            'data-grid="on" data-solar="off"><title id="dg-t">Home energy flow</title><desc id="dg-d">%s. %s</desc>'
            '<style>%s</style>%s%s</svg>') % (title, desc, CSS.strip(), DEFS, BODY)
