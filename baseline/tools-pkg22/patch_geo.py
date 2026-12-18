"""Owner feedback #2 + #5 (17/12): address AUTOCOMPLETE + 'USE MY LOCATION' on every address field, every page.

Provider-agnostic: the provider is one entry in facts.py (GEO). Default = Photon (OpenStreetMap data,
key-free, no account, no billing). Swapping to a keyed provider later = new adapter + facts entry, after the
owner's decision. If the provider is unreachable, the field simply works as a normal text field (no dead end).
ARIA combobox pattern: arrow keys, Enter, Escape, screen-reader announcements; 44px option rows.
"""
import pathlib
SRC = pathlib.Path(__file__).resolve().parent.parent / "src"

FACTS = '''
# ---- Address lookup (owner #2/#5) ----------------------------------------------------------
# Key-free provider (no sign-up, no billing). Typed address text is sent to it to fetch suggestions:
# the Privacy Policy must name this (flagged to the council/legal review).
GEO = {"provider": "photon", "search": "https://photon.komoot.io/api/", "reverse": "https://photon.komoot.io/reverse",
       "bbox": "-73.51,41.23,-69.92,42.89"}   # Massachusetts
'''

CSS = '''
/* Address autocomplete + use-my-location (owner #2/#5) */
.ac{position:relative}
.ac-list{position:absolute;left:0;right:0;top:calc(100% + 6px);z-index:70;margin:0;padding:6px;list-style:none;background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 18px 40px rgba(9,40,62,.16);max-height:min(320px,50vh);overflow:auto}
.ac-list[hidden]{display:none}
.ac-opt{display:flex;flex-direction:column;justify-content:center;min-height:44px;padding:8px 12px;border-radius:10px;cursor:pointer;color:var(--navy);line-height:1.3}
.ac-opt b{font-weight:700}
.ac-opt span{font-size:.84rem;color:var(--muted)}
.ac-opt[aria-selected=true],.ac-opt:hover{background:#EEF6F1}
.ac-foot{padding:6px 12px 2px;font-size:.72rem;color:var(--muted)}
.geo-btn{display:inline-flex;align-items:center;gap:6px;margin-top:10px;padding:8px 12px 8px 10px;min-height:40px;border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--navy);font:inherit;font-size:.9rem;font-weight:700;cursor:pointer;transition:border-color .2s,background .2s}
.geo-btn:hover{border-color:var(--green);background:#F6FBF8}
.geo-btn:focus-visible{outline:2px solid var(--green);outline-offset:2px}
.geo-btn svg{width:18px;height:18px;color:var(--green)}
.geo-btn[aria-busy=true]{opacity:.7;cursor:progress}
.tone-navy .geo-btn,.final .geo-btn{background:transparent;color:#fff;border-color:rgba(255,255,255,.35)}
.tone-navy .geo-btn svg,.final .geo-btn svg{color:#7FD6A0}
.geo-msg{margin:6px 0 0;font-size:.86rem;color:var(--muted)}
'''

JS = r'''
/* ---- address autocomplete + use my location (owner #2/#5); provider from facts.GEO ---- */
var GEO=window.__GEO||null;
function geoLabel(p){var st=p.street||(p.type==='street'?p.name:'');var line1=((p.housenumber?p.housenumber+' ':'')+(st||p.name||'')).trim();var town=p.city||p.town||p.village||p.district||'';
  return {line1:line1,town:town,zip:p.postcode||'',label:line1+(town?', '+town:'')+', MA'+(p.postcode?' '+p.postcode:''),house:!!p.housenumber}}
function geoFetch(url){var c=window.AbortController?new AbortController():null;var tm=setTimeout(function(){c&&c.abort()},4000);
  return fetch(url,c?{signal:c.signal}:{}).then(function(r){clearTimeout(tm);return r.json()})}
function geoSearch(q){return geoFetch(GEO.search+'?q='+encodeURIComponent(q)+'&limit=7&lang=en&bbox='+GEO.bbox+'&layer=house&layer=street').then(function(j){
  return (j.features||[]).map(function(f){return f.properties}).filter(function(p){return p.countrycode==='US'&&/massachusetts/i.test(p.state||'')}).map(geoLabel)})}
function geoReverse(lat,lon){return geoFetch(GEO.reverse+'?lat='+lat+'&lon='+lon+'&limit=1&lang=en').then(function(j){var f=(j.features||[])[0];return f&&/massachusetts/i.test(f.properties.state||'')?geoLabel(f.properties):(f?{outside:true}:null)})}
function acAttach(inp,opts){
  if(!GEO||inp._ac)return;inp._ac=1;opts=opts||{};
  var host=inp.closest('.clr')||inp;var box=d.createElement('div');box.className='ac';host.parentNode.insertBefore(box,host);box.appendChild(host);
  var id=(inp.id||'addr')+'-ac';var ul=d.createElement('ul');ul.className='ac-list';ul.id=id;ul.setAttribute('role','listbox');ul.hidden=true;box.appendChild(ul);
  inp.setAttribute('role','combobox');inp.setAttribute('aria-autocomplete','list');inp.setAttribute('aria-expanded','false');inp.setAttribute('aria-controls',id);
  var items=[],act=-1,tm,seq=0;
  function close(){ul.hidden=true;inp.setAttribute('aria-expanded','false');inp.removeAttribute('aria-activedescendant');act=-1}
  function mark(i){act=i;[].forEach.call(ul.querySelectorAll('.ac-opt'),function(o,k){o.setAttribute('aria-selected',k===i?'true':'false')});if(i>=0)inp.setAttribute('aria-activedescendant',id+'-'+i)}
  function pick(i){var it=items[i];if(!it)return;inp.value=it.label;inp._place=it;inp.dispatchEvent(new CustomEvent('uw:place',{bubbles:true,detail:it}));close();
    if(window.UWF)UWF.check(inp);if(opts.submitOnPick&&inp.form&&it.house){inp.form.requestSubmit?inp.form.requestSubmit():inp.form.dispatchEvent(new Event('submit',{cancelable:true}))}}
  function render(){ul.innerHTML='';items.forEach(function(it,i){var li=d.createElement('li');li.className='ac-opt';li.id=id+'-'+i;li.setAttribute('role','option');li.setAttribute('aria-selected','false');
    li.innerHTML='<b></b><span></span>';li.firstChild.textContent=it.line1;li.lastChild.textContent=(it.town?it.town+', ':'')+'MA'+(it.zip?' '+it.zip:'');
    li.addEventListener('mousedown',function(e){e.preventDefault()});li.addEventListener('click',function(){pick(i)});ul.appendChild(li)});
    var f=d.createElement('li');f.className='ac-foot';f.setAttribute('aria-hidden','true');f.textContent='Address suggestions © OpenStreetMap contributors';ul.appendChild(f);
    ul.hidden=!items.length;inp.setAttribute('aria-expanded',items.length?'true':'false');act=-1}
  inp.addEventListener('input',function(){inp._place=null;var q=inp.value.trim();clearTimeout(tm);if(q.length<4||/^\d{1,5}$/.test(q)){items=[];render();return}
    tm=setTimeout(function(){var my=++seq;geoSearch(q).then(function(r){if(my!==seq)return;items=r.slice(0,6);render()}).catch(function(){items=[];render()})},220)});
  inp.addEventListener('keydown',function(e){if(ul.hidden)return;var n=items.length;
    if(e.key==='ArrowDown'){e.preventDefault();mark((act+1)%n)}else if(e.key==='ArrowUp'){e.preventDefault();mark((act-1+n)%n)}
    else if(e.key==='Enter'&&act>=0){e.preventDefault();pick(act)}else if(e.key==='Escape'){close()}});
  inp.addEventListener('blur',function(){setTimeout(close,150)});
  if(opts.locate&&navigator.geolocation){
    var b=d.createElement('button');b.type='button';b.className='geo-btn';
    b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="3.2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/><circle cx="12" cy="12" r="7.5"/></svg><span>Use my location</span>';
    var msg=d.createElement('p');msg.className='geo-msg';msg.setAttribute('role','status');msg.hidden=true;
    var after=opts.after||box;after.parentNode.insertBefore(b,after.nextSibling);b.parentNode.insertBefore(msg,b.nextSibling);
    var say=function(t){msg.textContent=t;msg.hidden=!t};
    b.addEventListener('click',function(){if(b.getAttribute('aria-busy')==='true')return;b.setAttribute('aria-busy','true');b.lastChild.textContent='Finding your address…';say('');
      var done=function(t){b.removeAttribute('aria-busy');b.lastChild.textContent='Use my location';if(t){say(t);inp.focus()}};
      navigator.geolocation.getCurrentPosition(function(pos){geoReverse(pos.coords.latitude.toFixed(6),pos.coords.longitude.toFixed(6)).then(function(it){
          if(!it)return done("We couldn't find an address there. Please type it in.");
          if(it.outside)return done('That location is outside Massachusetts. Please type your home address.');
          inp.value=it.label;inp._place=it;inp.dispatchEvent(new CustomEvent('uw:place',{bubbles:true,detail:it}));done(it.house?'':'Please add your house number.');
          if(window.UWF)UWF.check(inp);if(!it.house){inp.focus();inp.setSelectionRange(0,0)}}).catch(function(){done("We couldn't look up your address right now. Please type it in.")})},
        function(err){done(err&&err.code===1?'No problem. Just type your address.':"We couldn't get your location. Please type your address.")},{enableHighAccuracy:true,timeout:10000,maximumAge:60000})});
  }
}
window.UWAC=acAttach;
d.querySelectorAll('input[data-rule=address]').forEach(function(f){acAttach(f,{submitOnPick:f.id==='addr',locate:f.id==='addr'||f.id==='finAddr',after:f.closest('.cap-row')||null})});
'''

p = SRC / "facts.py"; t = p.read_text()
if "GEO = {" not in t: p.write_text(t + FACTS)
p = SRC / "chrome.py"; t = p.read_text()
if ".ac-list{" not in t:
    i = t.index('/* Footer */'); t = t[:i] + CSS.strip() + "\n\n" + t[i:]
    end = t.rindex('})();"""'); t = t[:end] + JS.strip() + "\n" + t[end:]
    p.write_text(t)
# expose provider config to every page (homepage via build.py, others via build_pages.py)
p = SRC / "build.py"; t = p.read_text()
if "__GEO" not in t:
    t = t.replace('js = "window.__TOWNS="', 'js = "window.__GEO=" + json.dumps(F.GEO) + ";\\n" + "window.__TOWNS="'); p.write_text(t)
p = SRC / "build_pages.py"; t = p.read_text()
if "__GEO" not in t:
    t = t.replace('JS = chrome.JS + r"""', 'JS = "window.__GEO=" + json.dumps(F.GEO) + ";\\n" + chrome.JS + r"""'); p.write_text(t)
# planner: a picked suggestion carries the town/ZIP (no guessing from free text)
p = SRC / "app.js"; t = p.read_text()
if "uw:place" not in t:
    t = t.replace('''  var addr = $("#addr");''', '''  var addr = $("#addr");
  addr.addEventListener("uw:place", function (e) { state.place = e.detail; });
  addr.addEventListener("input", function () { if (!addr._place) state.place = null; });''')
    p.write_text(t)
print("ok")
