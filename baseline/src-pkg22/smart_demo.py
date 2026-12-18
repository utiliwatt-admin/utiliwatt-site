"""Smart-form WORKING DEMO (owner order 17/12 ~19:03 EST): demo/smart-form.html.

A test page. It is not linked from the nav, the sitemap or any page, and it is noindex. The flow:
  1. The visitor types an address (Photon autocomplete, shared with the site).
  2. The page geocodes it with the MassGIS statewide locator and pulls the matching assessor parcel from
     MassGIS's statewide property tax parcels: living area, units, lot size and use code. It requests
     only those fields, never owner fields.
  3. Town, utility and program come from the 351-town matrix (towns.py). The parcel's TOWN_ID maps through
     data/massgis-town-ids.json.
  4. The demo sizing rule (DEMO_SIZING, which is NOT approved loads) picks the best-fit tier. Three cards
     follow (Good / Better / Best) from GG's equipment database v2.0, with the town's incentive and no prices.

Internal-only rule: the pulled house data feeds the calculation and is never shown to the visitor.
Fallback: if the lookup misses, the page asks for house size and existing solar (brand, panels, watts),
and still gives three cards.
Solar layer: a plug point (SOLAR) for the Google Solar API. It is OFF while no key is configured, and the
demo never waits for it.
"""
import json, pathlib, html
import equipment as EQ
import towns as TW
import facts as F

ROOT = pathlib.Path(__file__).resolve().parent.parent
E = html.escape

# Public MassGIS services. Both CORS-open (Access-Control-Allow-Origin: *), checked 2026-12-18.
MASSGIS = {
    "geocode": "https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/MassGISStatewideGeocodeService/GeocodeServer/findAddressCandidates",
    "parcels": "https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query",
    "fields": "TOWN_ID,ADDR_NUM,FULL_STR,RES_AREA,BLD_AREA,UNITS,LOT_SIZE,LOT_UNITS,USE_CODE",   # never owner fields
}

# Google Solar API plug point. The key is supplied later and must be a browser key restricted to utiliwatt.com.
# While key is None the layer is OFF and nothing calls Google.
SOLAR = {"provider": "google-solar", "key": None,
         "url": "https://solar.googleapis.com/v1/buildingInsights:findClosest"}

# DEMO sizing rule. These are NOT the approved loads (equipment.LOADS_APPROVED is still None); listed for GG's gate.
DEMO_SIZING = {
    "area_good_max": 1800,      # living area (sq ft per unit) below this -> Good
    "area_better_max": 3000,    # up to this -> Better; above -> Best
    "lot_bump_acres": 1.0,      # lot >= 1 acre -> one tier up (assumed well / septic pumps)
    "solar_bump_kw": 10.0,      # existing solar >= 10 kW -> one tier up (more to store)
    "unknown_area": "better",   # house size unknown -> Better
    "manual_sizes": [("lt1500", "Under 1,500 sq ft", 1200), ("1500-2500", "1,500 to 2,500 sq ft", 2000),
                     ("2500-3500", "2,500 to 3,500 sq ft", 3000), ("gt3500", "Over 3,500 sq ft", 4000), ("dk", "Not sure", None)],
}

# Tier configs per GG's tiering note v2.0 (routing rules 1-2, plus the EG4 + Sol-Ark GOOD pick).
# (product id, units). Two products in one config = battery + inverter.
DEMO_ROUTES = {
    "enphase":  {"good": [("enphase-5p", 2)], "better": [("enphase-10c", 2)], "best": [("enphase-10c", 3)]},
    "retrofit": {"good": [("eg4-wm314-in", 1), ("solark-12k2pll", 1)], "better": [("franklin-apower2", 1)], "best": [("franklin-apower2", 2)]},
    "new":      {"good": [("eg4-wm314-in", 1), ("solark-12k2pll", 1)], "better": [("tesla-pw3", 1)], "best": [("tesla-pw3", 2)]},
}
TIERS = [("good", "Good", "Essentials backup", "Fridge, heating system, some lights, Wi-Fi, sump pump and phone charging."),
         ("better", "Better", "Expanded home comfort", "The essentials plus a well pump, more circuits and some cooling, for longer outages."),
         ("best", "Best", "Whole-home backup", "Your whole panel, including central AC and electric cooking, with room to grow.")]
SHAPE = {"tesla-pw3": "tower", "franklin-apower2": "tower", "enphase-5p": "wall", "enphase-10c": "wall",
         "eg4-wm314-in": "wall", "eg4-wm314-aw": "wall", "eg4-powerpro-280": "wall", "solark-15k2p": "inverter", "solark-12k2pll": "inverter"}


def _configs():
    rows = {r["id"]: r for r in EQ.comparison()}          # verified against GG's database, no prices
    out = {}
    for route, tiers in DEMO_ROUTES.items():
        out[route] = {}
        for t, parts in tiers.items():
            kwh = sum(EQ.DISPLAY[p]["kwh"] * n for p, n in parts if EQ.DISPLAY[p]["kwh"])
            kws = [EQ.DISPLAY[p]["kw"] * n for p, n in parts]
            kw = min(kws) if len(parts) > 1 else kws[0]     # battery + inverter: the smaller one limits backup power
            for p, n in parts:
                mx = EQ._find(EQ.raw(), *EQ.DISPLAY[p]["match"]).get("max_units")
                assert not isinstance(mx, int) or n <= mx, (p, n, mx)
            dod = any(p.startswith("eg4") for p, _ in parts)
            title = " + ".join("%s %s%s" % (rows[p]["brand"], rows[p]["model"], (" \u00d7 %d" % n) if n > 1 else "") for p, n in parts)
            out[route][t] = {"title": title, "kwh": round(kwh, 2), "kw": round(kw, 2), "dod": dod,
                             "shapes": [[SHAPE[p], n] for p, n in parts],
                             "warranty": " / ".join("%s: %s" % (rows[p]["brand"], rows[p]["warranty"]) for p, _ in parts) if len(parts) > 1 else rows[parts[0][0]]["warranty"]}
    blob = json.dumps(out)
    assert "$" not in blob and all(b not in blob for b in EQ.OWNER_EXCLUDED_BRANDS)
    return out


def data():
    ids = json.loads((ROOT / "data" / "massgis-town-ids.json").read_text())
    return {"massgis": MASSGIS, "solar": SOLAR, "sizing": DEMO_SIZING, "configs": _configs(),
            "tiers": TIERS, "town_ids": ids["ids"], "tel": F.PHONE_TEL, "phone": F.PHONE_TXT}


CSS = """
.sf-test{background:#FFF7E0;border-bottom:1px solid #F0D58A;color:#5B4300;font-size:.88rem;font-weight:700;padding:10px 0}
.sf-test .wrap{display:flex;gap:8px;align-items:flex-start}
.sf-hero{padding:28px 0 18px;background:linear-gradient(180deg,#fff,var(--mist))}
.sf-hero h1{font-size:clamp(1.9rem,6vw,2.9rem);letter-spacing:-.025em;max-width:20ch}
.sf-hero .sub{margin-top:10px;color:var(--ink-2);max-width:60ch;font-size:1.04rem}
.sf-form{margin-top:18px;max-width:640px;display:grid;gap:10px}
.sf-row{display:flex;gap:10px;flex-wrap:wrap}
.sf-row>.ac,.sf-row>.clr,.sf-row>input{flex:1 1 280px;min-width:0}
.sf-form input,.sf-form select{width:100%;min-height:52px;border:1.5px solid var(--line);border-radius:12px;padding:0 14px;font:inherit;font-size:1rem;background:#fff;color:var(--ink)}
.sf-form input:focus,.sf-form select:focus{outline:none;border-color:var(--green);box-shadow:0 0 0 3px rgba(31,157,85,.18)}
.sf-form .btn{min-height:52px}
.sf-fine{font-size:.84rem;color:var(--muted);max-width:60ch;margin:0}
.sf-status{min-height:1.5em;margin:4px 0 0;font-weight:700;color:var(--navy)}
.sf-status.is-busy::before{content:"";display:inline-block;width:14px;height:14px;margin-right:8px;vertical-align:-2px;border-radius:50%;border:2px solid var(--green);border-right-color:transparent;animation:sfspin .8s linear infinite}
@keyframes sfspin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.sf-status.is-busy::before{animation:none}}
.sf-manual{margin-top:8px;max-width:640px;background:#fff;border:1px solid var(--line);border-radius:var(--r2);padding:18px;display:grid;gap:14px}
.sf-manual[hidden],.sf-sol[hidden],.sf-out[hidden]{display:none}
.sf-manual h2{font-size:1.15rem}
.sf-manual label,.sf-manual legend{font-weight:800;color:var(--navy);font-size:.95rem}
.sf-manual fieldset{border:0;padding:0;margin:0}
.sf-seg{display:flex;gap:8px;margin-top:8px}
.sf-seg label{flex:1;display:flex;align-items:center;justify-content:center;gap:8px;min-height:48px;border:1.5px solid var(--line);border-radius:12px;cursor:pointer;font-weight:700}
.sf-seg input{width:18px;height:18px;min-height:0;accent-color:var(--green)}
.sf-seg label:has(input:checked){border-color:var(--green);background:#F1FAF4}
.sf-sol{display:grid;gap:12px;grid-template-columns:1fr}
@media (min-width:600px){.sf-sol{grid-template-columns:1.2fr 1fr 1fr}}
.sf-sol label span{display:block;margin-bottom:6px}
.sf-out{padding:28px 0 56px}
.sf-out h2{font-size:clamp(1.4rem,4.6vw,2rem)}
.sf-cards{display:grid;gap:16px;margin-top:18px}
@media (min-width:900px){.sf-cards{grid-template-columns:repeat(3,minmax(0,1fr));align-items:stretch}}
.sf-card{position:relative;background:#fff;border:1.5px solid var(--line);border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:10px}
.sf-card.is-fit{border-color:var(--green);box-shadow:0 14px 36px rgba(31,157,85,.14)}
.sf-badge{align-self:flex-start;background:var(--green);color:#fff;font-size:.75rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;border-radius:999px;padding:5px 10px}
.sf-tier{font-size:.78rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.sf-card h3{font-size:1.12rem;line-height:1.3}
.sf-art{background:var(--mist);border-radius:12px;display:grid;place-items:center;padding:10px;aspect-ratio:16/9}
.sf-art svg{width:100%;height:100%;max-height:150px}
.sf-art-cap{font-size:.72rem;color:var(--muted);text-align:center;margin-top:-4px}
.sf-big{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.sf-big div{min-width:0}
.sf-big b{display:block;font-size:1.5rem;font-weight:800;color:var(--navy);letter-spacing:-.02em;line-height:1.1}
.sf-big span{font-size:.84rem;color:var(--muted);font-weight:600}
.sf-card p{margin:0;color:var(--ink-2);font-size:.95rem}
.sf-inc{background:#F1FAF4;border:1px solid var(--green-line);border-radius:12px;padding:10px 12px;font-size:.92rem;color:var(--navy)}
.sf-inc a{color:var(--green);font-weight:700}
.sf-np{font-size:.84rem;color:var(--muted)}
.sf-cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.sf-refine{margin-top:22px;max-width:640px}
.sf-refine summary{cursor:pointer;font-weight:800;color:var(--green);min-height:44px;display:flex;align-items:center}
"""


def _form_html(d):
    sizes = "".join('<option value="%s">%s</option>' % (k, E(t)) for k, t, _ in DEMO_SIZING["manual_sizes"])
    return """
<div class="sf-test" role="note"><div class="wrap"><span aria-hidden="true">&#9888;</span><span>TEST PAGE: smart-form working demo for internal review. Not linked from the site, not indexed, and nothing you enter is saved or sent to UtiliWatt.</span></div></div>
<section class="sf-hero"><div class="wrap">
  <p class="kicker">Home battery match</p>
  <h1 class="t">See your three battery options.</h1>
  <p class="sub">Type your address. We size a Good, Better and Best system for your home and show the incentive in your town. No price tags.</p>
  <form id="sfForm" class="sf-form" novalidate>
    <label for="sfAddr" class="sr">Home address</label>
    <div class="sf-row" id="check"><input id="sfAddr" name="address" type="text" autocomplete="street-address" placeholder="e.g. 12 Main St, Lynn" data-rule="address" required data-msg-empty="Add your street and town so we can check it.">
    <button class="btn" type="submit" id="sfGo">Show my options</button></div>
    <p class="sf-fine">To size the system we look up public property records for this address (MassGIS). We use them only for the math: they are not shown or stored.</p>
    <p id="sfStatus" class="sf-status" role="status" aria-live="polite"></p>
  </form>
  <form id="sfManual" class="sf-manual sf-form" hidden novalidate>
    <h2 id="sfManualH">Tell us a little about your home.</h2>
    <p class="sf-fine" id="sfManualWhy">We couldn't find public records for this address. Two quick answers and you'll see your options.</p>
    <div id="sfSizeWrap"><label for="sfSize"><span>House size</span></label>
      <select id="sfSize" name="size">%s</select></div>
    <fieldset><legend>Do you already have solar panels?</legend>
      <div class="sf-seg"><label><input type="radio" name="solar" value="no" checked> No</label><label><input type="radio" name="solar" value="yes"> Yes</label></div></fieldset>
    <div class="sf-sol" id="sfSol" hidden>
      <label for="sfBrand"><span>Inverter brand</span><select id="sfBrand" name="brand"><option value="other">Not sure</option><option value="enphase">Enphase (microinverters)</option><option value="tesla">Tesla</option><option value="other2">Another brand</option></select></label>
      <label for="sfPanels"><span>Number of panels</span><input id="sfPanels" name="panels" type="number" inputmode="numeric" min="1" max="200" placeholder="e.g. 24"></label>
      <label for="sfWatts"><span>Watts per panel</span><input id="sfWatts" name="watts" type="number" inputmode="numeric" min="100" max="800" placeholder="e.g. 400"></label>
    </div>
    <button class="btn" type="submit">Show my options</button>
  </form>
</div></section>
<section id="sfOut" class="sf-out" hidden aria-labelledby="sfOutH"><div class="wrap">
  <h2 id="sfOutH" tabindex="-1">Your three options</h2>
  <p class="sf-fine" id="sfFor"></p>
  <div class="sf-cards" id="sfCards"></div>
  <details class="sf-refine" id="sfRefine"><summary>Already have solar? Tell us, and we'll match it.</summary><div id="sfRefineSlot"></div></details>
  <div class="sf-cta"><a class="btn" href="tel:%s">Call %s</a><a class="btn btn-ghost" href="sms:%s">Text us</a></div>
  <p class="sf-fine" style="margin-top:14px">Demo sizing: these tiers use working assumptions that are still pending GG's load approval. Specs come from each manufacturer. Incentives come from our 351-town matrix and are confirmed for your exact address.</p>
</div></section>
""" % (sizes, d["tel"], E(d["phone"]), d["tel"])


JS = r"""
(function(){
var d=document,SF=window.__SF,TOWNS=(window.__TOWNS||{towns:{}}).towns,M=SF.massgis;
var form=d.getElementById('sfForm'),inp=d.getElementById('sfAddr'),st=d.getElementById('sfStatus'),man=d.getElementById('sfManual'),
    out=d.getElementById('sfOut'),cards=d.getElementById('sfCards'),forEl=d.getElementById('sfFor'),go=d.getElementById('sfGo');
var home=null;   /* internal only: never rendered */
function say(t,busy){st.textContent=t||'';st.classList.toggle('is-busy',!!busy)}
function get(url,params,ms){var q=Object.keys(params).map(function(k){return k+'='+encodeURIComponent(params[k])}).join('&');
  var c=window.AbortController?new AbortController():null,tm=setTimeout(function(){c&&c.abort()},ms||9000);
  return fetch(url+'?'+q,c?{signal:c.signal}:{}).then(function(r){clearTimeout(tm);if(!r.ok)throw new Error('http '+r.status);return r.json()})}
var ABBR={STREET:'ST',AVENUE:'AV',AVE:'AV',ROAD:'RD',DRIVE:'DR',LANE:'LN',COURT:'CT',CIRCLE:'CIR',PLACE:'PL',TERRACE:'TER',BOULEVARD:'BLVD',PARKWAY:'PKWY',HIGHWAY:'HWY',SQUARE:'SQ',WAY:'WAY'};
function normStreet(s){return String(s||'').toUpperCase().replace(/[.,]/g,'').split(/\s+/).map(function(w){return ABBR[w]||w}).join(' ').trim()}
function splitLine(l){var m=String(l||'').trim().match(/^(\d+[A-Z]?)(?:-\d+[A-Z]?)?\s+(.+)$/i);return m?{num:m[1].toUpperCase(),street:normStreet(m[2])}:null}
function numMatch(a,num){a=String(a||'').toUpperCase().trim();if(!a)return false;if(a===num||a.replace(/[A-Z]$/,'')===num.replace(/[A-Z]$/,''))return true;
  var r=a.match(/^(\d+)\s*-\s*(\d+)$/);if(r){var n=parseInt(num,10);return n>=+r[1]&&n<=+r[2]}return false}
function townFromName(n){n=String(n||'').toLowerCase().trim();return TOWNS[n]?n:null}
/* 1) geocode with the MassGIS statewide locator; 2) pull the matching parcel (no owner fields) */
function lookup(label,place){
  return get(M.geocode,{SingleLine:label,outSR:4326,maxLocations:1,f:'json'}).then(function(g){
    var c=(g.candidates||[])[0],pt=null,addr=null;
    if(c&&c.score>=90&&/^\d/.test(c.address)){pt=[c.location.x,c.location.y];addr=splitLine(c.address.split(',')[0]);}
    if(!pt&&place&&place.ll){pt=place.ll;addr=splitLine(place.line1)}
    if(!pt||!addr)return {miss:'geocode',town:place&&townFromName(place.town)};
    return get(M.parcels,{where:'1=1',geometry:JSON.stringify({x:pt[0],y:pt[1],spatialReference:{wkid:4326}}),geometryType:'esriGeometryPoint',
      spatialRel:'esriSpatialRelIntersects',distance:80,units:'esriSRUnit_Meter',outFields:M.fields,returnGeometry:false,f:'json'}).then(function(p){
      var fs=(p.features||[]).map(function(f){return f.attributes}).filter(function(a){return numMatch(a.ADDR_NUM,addr.num)&&normStreet(a.FULL_STR)===addr.street});
      var a=fs[0],town=a?SF.town_ids[String(a.TOWN_ID)]:null;
      if(!town&&c)town=townFromName((c.address.split(',')[1]||''));
      if(!town&&place)town=townFromName(place.town);
      if(!a)return {miss:'parcel',town:town,ll:pt};
      var code=String(a.USE_CODE||''),res=/^1/.test(code)||/^01/.test(code);
      var units=Math.max(1,parseInt(a.UNITS,10)||1),area=(a.RES_AREA>0?a.RES_AREA:(a.BLD_AREA>0?a.BLD_AREA:null));
      if(area)area=area/units;if(area&&(area<300||area>20000))area=null;
      var lot=a.LOT_SIZE>0?(/acre/i.test(a.LOT_UNITS||'')?a.LOT_SIZE:a.LOT_SIZE/43560):null;
      return {town:town,ll:pt,area:area,lotAcres:lot,residential:res,miss:res?null:'not-residential'}})})}
/* Google Solar plug point: OFF until a key is configured. Feeds sizing only, never shown. */
function solarLayer(ll){if(!SF.solar.key||!ll)return Promise.resolve(null);
  return get(SF.solar.url,{'location.latitude':ll[1],'location.longitude':ll[0],requiredQuality:'HIGH',key:SF.solar.key},6000)
    .then(function(j){var sp=j&&j.solarPotential;return sp?{maxPanels:sp.maxArrayPanelsCount||0,panelW:sp.panelCapacityWatts||0}:null}).catch(function(){return null})}
var ORDER=['good','better','best'];
function size(h){var S=SF.sizing,i;
  if(h.area==null)i=ORDER.indexOf(S.unknown_area);else i=h.area<S.area_good_max?0:(h.area<=S.area_better_max?1:2);
  if(h.lotAcres!=null&&h.lotAcres>=S.lot_bump_acres)i++;if(h.solarKw!=null&&h.solarKw>=S.solar_bump_kw)i++;return ORDER[Math.min(2,i)]}
function route(h){return h.solar?(h.brand==='enphase'?'enphase':'retrofit'):'new'}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function incentive(key){var r=key&&TOWNS[key];
  if(!r)return 'We confirm the incentives for your exact address.';
  var n=esc(r.name);
  if(r.status==='verified'&&r.program==='csplus'){var dl=r.deadline&&new Date()<=new Date(r.deadline+'T23:59:59');
    return 'In '+n+': '+(r.upfront_max?'a rebate of <b>up to '+esc(r.upfront_max)+'</b>'+(dl?' (start interconnection by '+esc(window.__F&&__F.deadline||r.deadline)+')':'')+', plus ':'')+'<b>up to '+esc(r.rate_per_kw)+'/kW</b> each summer through National Grid ConnectedSolutions+.'}
  if(r.status==='verified'&&r.program==='base'&&r.rate_per_kw)return 'In '+n+': <b>'+esc(r.rate_per_kw)+'/kW</b> each summer through Mass Save ConnectedSolutions'+(r.utility?' ('+esc(r.utility)+')':'')+'.';
  if(r.status==='verified'&&(r.program==='none'||r.program==='mlp'))return n+' has a municipal electric company. We check its local battery programs for your address.';
  return n+(r.utility?' ('+esc(r.utility)+')':'')+': we confirm the current incentive for your exact address.'}
function art(shapes){var x=10,g='';shapes.forEach(function(s){for(var k=0;k<Math.min(s[1],3);k++){
  if(s[0]==='tower'){g+='<rect x="'+x+'" y="14" width="44" height="76" rx="8" fill="#fff" stroke="#09283E" stroke-width="2.5"/><rect x="'+(x+18)+'" y="24" width="8" height="2.5" rx="1" fill="#1F9D55"/>';x+=56}
  else if(s[0]==='wall'){g+='<rect x="'+x+'" y="22" width="46" height="60" rx="5" fill="#fff" stroke="#09283E" stroke-width="2.5"/><path d="M'+(x+8)+' 34h30M'+(x+8)+' 42h30" stroke="#C9D6DE" stroke-width="2"/><circle cx="'+(x+23)+'" cy="70" r="3" fill="#1F9D55"/>';x+=58}
  else{g+='<rect x="'+x+'" y="26" width="40" height="52" rx="4" fill="#fff" stroke="#09283E" stroke-width="2.5"/><rect x="'+(x+8)+'" y="34" width="24" height="12" rx="2" fill="#E6EEF3" stroke="#09283E" stroke-width="1.5"/><path d="M'+(x+10)+' 62h20" stroke="#1F9D55" stroke-width="3"/>';x+=52}}});
  return '<svg viewBox="0 0 '+(x+10)+' 100" role="img" aria-label="Illustration"><path d="M0 92h'+(x+10)+'" stroke="#C9D6DE" stroke-width="2"/>'+g+'</svg>'}
function render(h){
  var rt=route(h),fit=size(h),C=SF.configs[rt],inc=incentive(h.town);
  cards.innerHTML=SF.tiers.map(function(t){var c=C[t[0]],is=t[0]===fit;
    return '<article class="sf-card'+(is?' is-fit':'')+'" data-tier="'+t[0]+'">'+(is?'<span class="sf-badge">Best fit for your home</span>':'')+
      '<p class="sf-tier">'+t[1]+' \u00b7 '+t[2]+'</p><h3>'+esc(c.title)+'</h3>'+
      '<div class="sf-art">'+art(c.shapes)+'</div><p class="sf-art-cap">Illustration. Official product photo coming.</p>'+
      '<div class="sf-big"><div><b>'+c.kwh+' kWh</b><span>stored</span></div><div><b>'+c.kw+' kW</b><span>of power at once</span></div></div>'+
      (c.dod?'<p class="sf-np">EG4 storage is at its recommended 80% depth of discharge.</p>':'')+'<p>'+t[3]+'</p><p class="sf-np">Warranty: '+esc(c.warranty)+'</p>'+
      '<div class="sf-inc">'+inc+'</div>'+
      '<p class="sf-np">No final price here. We confirm your plan after a free look at your panel.</p></article>'}).join('');
  var tn=h.town&&TOWNS[h.town]?TOWNS[h.town].name:'';
  forEl.textContent=(h.source==='records'?'Sized for your home':'Sized from your answers')+(tn?' in '+tn:'')+'. The highlighted option fits best.';
  out.hidden=false;var hd=d.getElementById('sfOutH');setTimeout(function(){hd.focus({preventScroll:true});hd.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'})},30);
  window.UWSF={tier:fit,route:rt,town:h.town||null,source:h.source};   /* for the automated gate: no house data */
}
function manual(why,town,ll){home={town:town||null,ll:ll||null,source:'answers'};man.hidden=false;
  d.getElementById('sfManualWhy').textContent=why;d.getElementById('sfSizeWrap').hidden=false;out.hidden=true;
  setTimeout(function(){d.getElementById('sfManualH').scrollIntoView({block:'start',behavior:'auto'});d.getElementById('sfSize').focus({preventScroll:true})},30)}
var solarYes=function(f){return f.querySelector('input[name=solar]:checked').value==='yes'};
function solarFrom(f){var y=solarYes(f),p=+f.querySelector('[name=panels]').value||0,w=+f.querySelector('[name=watts]').value||0;
  return {solar:y,brand:y?f.querySelector('[name=brand]').value:null,solarKw:y&&p&&w?p*w/1000:null}}
var busy=false;
function run(place){if(busy)return;var v=inp.value.trim();if(!window.UWF.check(inp)){inp.focus();return}
  busy=true;window.UWF.busy(go,true,'Looking up\u2026');say('Looking up your home\u2026',true);man.hidden=true;out.hidden=true;
  var label=/,/.test(v)?v:v+', MA';
  lookup(label,place||inp._place).then(function(r){
    if(r.miss==='geocode')return manual("We couldn't place that address on the map. Two quick answers and you'll see your options.",r.town,null);
    if(r.miss==='parcel')return manual("We couldn't find public records for this address. Two quick answers and you'll see your options.",r.town,r.ll);
    if(r.miss==='not-residential')return manual("Public records list this address as non-residential. Tell us about the home and you'll see your options.",r.town,r.ll);
    home={town:r.town,ll:r.ll,area:r.area,lotAcres:r.lotAcres,solar:false,brand:null,solarKw:null,source:'records'};
    return solarLayer(r.ll).then(function(s){home.roof=s;if(home.area==null){manual('One quick answer and you\u2019ll see your options.',r.town,r.ll);return}render(home)})
  }).catch(function(){manual("Public records didn't answer just now. Two quick answers and you'll see your options.",null,null)})
  .then(function(){busy=false;window.UWF.busy(go,false);say('')})}
form.addEventListener('submit',function(e){e.preventDefault();run()});
inp.addEventListener('uw:place',function(e){if(e.detail&&e.detail.house)run(e.detail)});
man.addEventListener('change',function(e){if(e.target.name==='solar')d.getElementById('sfSol').hidden=!solarYes(man)});
man.addEventListener('submit',function(e){e.preventDefault();var s=solarFrom(man),opt=SF.sizing.manual_sizes.filter(function(o){return o[0]===man.size.value})[0];
  home=home||{source:'answers'};home.solar=s.solar;home.brand=s.brand;home.solarKw=s.solarKw;
  if(!d.getElementById('sfSizeWrap').hidden||home.area==null)home.area=opt?opt[2]:null;render(home)});
/* refine after a records match: the same solar questions, moved under the cards */
var rf=d.getElementById('sfRefine');rf.addEventListener('toggle',function(){if(!rf.open)return;var slot=d.getElementById('sfRefineSlot');if(slot.firstChild)return;
  var f=d.createElement('form');f.className='sf-manual sf-form';f.noValidate=true;
  f.innerHTML=man.querySelector('fieldset').outerHTML+man.querySelector('#sfSol').outerHTML.replace(/id="sf(\w+)"/g,'id="sfR$1"').replace(/for="sf(\w+)"/g,'for="sfR$1"')+'<button class="btn" type="submit">Update my options</button>';
  slot.appendChild(f);f.addEventListener('change',function(e){if(e.target.name==='solar')f.querySelector('#sfRSol').hidden=!solarYes(f)});
  f.addEventListener('submit',function(e){e.preventDefault();var s=solarFrom(f);home.solar=s.solar;home.brand=s.brand;home.solarKw=s.solarKw;render(home)})});
})();
"""


def page_body():
    return _form_html(data())


def script():
    return "window.__SF=" + json.dumps(data(), separators=(",", ":")) + ";\nwindow.__TOWNS=" + json.dumps(TW.build(), ensure_ascii=False, separators=(",", ":")) + \
           ";\nwindow.__F=" + json.dumps({"deadline": F.DEADLINE_TXT}) + ";\n" + JS
