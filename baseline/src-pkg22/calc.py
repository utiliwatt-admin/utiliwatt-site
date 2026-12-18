"""Battery calculator section (owner feedback #7) -- for homeowners who have solar and no battery.

Few taps: solar size -> what to keep running -> hours of backup -> (optional) existing equipment
-> Good / Better / Best from the equipment database -> send the plan.
Rules: no prices ever; every step skippable ("Don't know" / Skip); "See my recommendation" is
available from the first step (no dead ends); everything entered goes to the team as structured
lead data (lead.battery_calc). The section renders only when equipment.public() is not None.
"""
import json
import equipment

SOLAR = [("lt5", "Under 5 kW"), ("5-8", "5 to 8 kW"), ("8-12", "8 to 12 kW"), ("12+", "Over 12 kW"), ("dk", "Don't know")]
HOURS = [("12", "About 12 hours"), ("24", "1 day"), ("48", "2 days"), ("72", "3 days or more"), ("dk", "Don't know")]


def _taps(name, opts, multi=False):
    return "".join('<button type="button" class="tap" data-calc="%s" data-v="%s" aria-pressed="false"%s>%s</button>'
                   % (name, v, ' data-multi' if multi else "", t) for v, t in opts)


GEN = [("yes", "Yes"), ("no", "No")]


def _select(id_, label, opts):
    o = '<option value="">Skip / don\'t know</option>' + "".join('<option value="%s">%s</option>' % (v, x) for v, x in opts)
    return '<label class="calc-f" for="%s"><span>%s <em>optional</em></span><select id="%s" name="%s">%s</select></label>' % (id_, label, id_, id_, o)


CSS = """
.calc{max-width:760px}.calc [hidden]{display:none!important}
.calc .back{min-height:48px;padding:0 16px;border-radius:12px;border:1.5px solid var(--line);background:#fff;font:inherit;font-weight:700;color:var(--ink);cursor:pointer}.calc .back:hover{border-color:#A9C9B5}
.calc-card{margin-top:22px;background:#fff;border:1px solid var(--line);border-radius:var(--r2);padding:18px}
.calc-prog{display:flex;gap:6px;margin-bottom:14px}.calc-prog i{flex:1;height:4px;border-radius:2px;background:var(--line)}.calc-prog i.on{background:var(--green)}
.calc-s h3{font-size:1.12rem;margin-bottom:4px}.calc-s .sub{color:var(--muted);font-size:.94rem;margin-bottom:12px}
.calc-s .taps{display:grid;grid-template-columns:1fr;gap:8px}
@media (min-width:600px){.calc-s .taps{grid-template-columns:1fr 1fr}.calc-card{padding:24px}}
.calc-q{font-weight:700;font-size:.92rem;margin:16px 0 8px}.calc-q em{font-style:normal;font-weight:600;color:var(--muted)}
.calc-f{display:block;margin-top:12px}.calc-f span{display:block;font-weight:700;font-size:.92rem;margin-bottom:6px}.calc-f em{font-style:normal;font-weight:600;color:var(--muted)}
.calc-f select,.calc-f input{width:100%;min-height:52px;border:1.5px solid var(--line);border-radius:12px;padding:0 12px;font:inherit;background:#fff}
.calc-nav{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:16px}.calc-nav .grow{flex:1}
.calc .link{background:none;border:0;color:var(--green);font-weight:800;min-height:48px;padding:0 6px;cursor:pointer;text-decoration:underline}
.calc-res{display:grid;gap:12px;margin-top:12px}@media (min-width:900px){.calc-res{grid-template-columns:repeat(3,1fr)}}
.calc-opt{border:1.5px solid var(--line);border-radius:14px;padding:16px}.calc-opt.rec{border-color:var(--green);box-shadow:inset 0 0 0 1px var(--green)}
.calc-opt .tier{font-size:.78rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--green)}
.calc-opt h4{font-size:1.05rem;margin:4px 0 8px}.calc-opt ul{margin:0;padding-left:18px;font-size:.94rem}
.calc-sum{font-size:.96rem;color:var(--muted);margin-top:4px}.calc-note{font-size:.86rem;color:var(--muted);margin-top:12px}
.calc-lead{margin-top:18px;border-top:1px solid var(--line);padding-top:16px}
"""


def section():
    pub = equipment.public()
    if not pub:
        return ""
    loads = pub["loads"]["items"]
    keep = [(it["id"], it["label"]) for it in loads]
    return """
<section id="battery-calculator" aria-labelledby="h-calc">
  <div class="wrap calc">
    <p class="kicker">Already have solar?</p>
    <h2 class="t" id="h-calc">Which battery fits your home?</h2>
    <p class="lede">Answer what you know and skip the rest. You get three options sized to your list.</p>
    <div class="calc-card" id="calc" aria-live="polite">
      <div class="calc-prog" aria-hidden="true"><i class="on"></i><i></i><i></i><i></i></div>
      <div class="calc-s" data-cs="1">
        <h3 tabindex="-1">How big is your solar system?</h3><p class="sub">It is on your solar contract or monitoring app.</p>
        <div class="taps">%(solar)s</div>
      </div>
      <div class="calc-s" data-cs="2" hidden>
        <h3 tabindex="-1">What should keep running in an outage?</h3><p class="sub">Pick as many as you like.</p>
        <div class="taps">%(keep)s</div>
      </div>
      <div class="calc-s" data-cs="3" hidden>
        <h3 tabindex="-1">For how long?</h3><p class="sub">Most outages here last hours; big storms can last days.</p>
        <div class="taps">%(hours)s</div>
      </div>
      <div class="calc-s" data-cs="4" hidden>
        <h3 tabindex="-1">Your current equipment</h3><p class="sub">Optional. It helps us check compatibility before we call.</p>
        %(inv)s
        <p class="calc-q">Do you have a standby generator? <em>optional</em></p>
        <div class="taps">%(gen)s</div>
        <label class="calc-f" for="calcPanelW"><span>Solar panel size in watts <em>optional</em></span><input id="calcPanelW" name="calcPanelW" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="4" autocomplete="off" enterkeyhint="next" placeholder="For example, 400"></label>
        <label class="calc-f" for="calcPanelN"><span>Number of panels <em>optional</em></span><input id="calcPanelN" name="calcPanelN" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="3" autocomplete="off" enterkeyhint="done"></label>
      </div>
      <div class="calc-s" data-cs="5" hidden>
        <h3 tabindex="-1">Your three options</h3><p class="calc-sum"><span id="calcSum"></span> <button type="button" class="link" id="calcEdit">Change my answers</button></p>
        <div class="calc-res" id="calcRes"></div>
        <p class="calc-note">Estimates from typical use. Your plan confirms the numbers for your home before anything is installed.</p>
        <form class="calc-lead" id="calcForm" novalidate>
          <h3>Send me this plan</h3><p class="sub">We call or text to go over it. No pressure, no obligation.</p>
          <label class="calc-f" for="calcName"><span>First name <em>optional</em></span><input id="calcName" name="given-name" type="text" autocomplete="given-name" autocapitalize="words" spellcheck="false" enterkeyhint="next"></label>
          <label class="calc-f" for="calcMob"><span>Mobile number</span><input id="calcMob" name="tel-national" type="tel" inputmode="tel" autocomplete="tel-national" maxlength="16" enterkeyhint="next" required aria-required="true" data-rule="phone" data-msg-empty="Please enter your mobile number so we can send your plan."></label>
          <label class="calc-f" for="calcAddr"><span>Home address <em>optional</em></span><input id="calcAddr" name="street-address" type="text" autocomplete="street-address" autocapitalize="words" spellcheck="false" enterkeyhint="send" data-rule="address" data-optional></label>
          <div class="calc-nav"><button type="submit" class="btn">Send my plan</button></div>
          <p class="calc-done" id="calcDone" role="status" hidden></p>
        </form>
      </div>
      <div class="calc-nav" id="calcNav">
        <button type="button" class="back" id="calcBack" hidden>Back</button><span class="grow"></span>
        <button type="button" class="link" id="calcNow">See my options now</button>
        <button type="button" class="btn" id="calcNext">Skip</button>
      </div>
    </div>
  </div>
</section>
""" % {"solar": _taps("solar", SOLAR), "keep": _taps("keep", keep, True), "hours": _taps("hours", HOURS),
       "inv": _select("calcInv", "Solar inverter brand", pub["inverters"]),
       "gen": _taps("gen", GEN)}


def js():
    pub = equipment.public()
    if not pub:
        return ""
    return "window.__EQUIP=" + json.dumps(pub, separators=(",", ":")) + ";\n" + JS


JS = r"""
(function(){
  var E=window.__EQUIP,root=document.getElementById("calc");if(!E||!root)return;
  var $=function(s){return root.querySelector(s)},$$=function(s){return [].slice.call(root.querySelectorAll(s))};
  var step=1,seen={1:1},skipped={};
  var L={};E.loads.items.forEach(function(it){L[it.id]=it});
  var SOLARKW={"lt5":4,"5-8":6.5,"8-12":10,"12+":13};
  function picked(n){return $$('[data-calc="'+n+'"][aria-pressed="true"]').map(function(b){return b.dataset.v})}
  root.addEventListener("click",function(e){var b=e.target.closest(".tap[data-calc]");if(!b)return;
    if(b.hasAttribute("data-multi"))b.setAttribute("aria-pressed",b.getAttribute("aria-pressed")==="true"?"false":"true");
    else{$$('[data-calc="'+b.dataset.calc+'"]').forEach(function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});if(step<4)setTimeout(function(){go(step+1)},180)}
    label()});
  function label(){var s=root.querySelector('.calc-s[data-cs="'+step+'"]'),any=s&&(s.querySelector('[aria-pressed="true"]')||[].some.call(s.querySelectorAll("select,input"),function(i){return i.value}));
    var n=$("#calcNext");n.textContent=step===4?"See my options":(any?"Next":"Skip")}
  function go(n){if(n>step&&step<5&&!root.querySelector('.calc-s[data-cs="'+step+'"] [aria-pressed="true"]')&&step!==4)skipped[step]=1;
    step=n;seen[n]=1;$$(".calc-s").forEach(function(s){s.hidden=s.dataset.cs!==String(n)});
    $$(".calc-prog i").forEach(function(i,k){i.className=k<Math.min(n,4)?"on":""});
    $("#calcBack").hidden=n===1;$("#calcNav").hidden=n===5;if(n===5)build();
    var h=root.querySelector('.calc-s[data-cs="'+n+'"] h3');if(h)h.focus({preventScroll:true});
    var t=root.getBoundingClientRect().top;if(t<60||t>innerHeight*.6)root.scrollIntoView({block:"start",behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"});
    label();if(window.UW&&UW.emit)UW.emit("calc_step",{step:n})}
  $("#calcNext").addEventListener("click",function(){go(step+1)});
  $("#calcBack").addEventListener("click",function(){go(step-1)});
  $("#calcNow").addEventListener("click",function(){go(5)});
  $("#calcEdit").addEventListener("click",function(){go(1)});
  root.addEventListener("change",label);root.addEventListener("input",label);
  function need(){
    var keep=picked("keep"),assumed=!keep.length;if(assumed)keep=E.loads.essentials_default.filter(function(k){return L[k]});
    var h=picked("hours")[0],hrs=h&&h!=="dk"?+h:24,day=0,peak=0;
    keep.forEach(function(k){day+=L[k].kwh_day;peak=Math.max(peak,L[k].kw_peak||0)});
    return {keep:keep,assumed_keep:assumed,hours:hrs,assumed_hours:!h||h==="dk",kwh:Math.round(day*hrs/24*10)/10,kw:Math.round((day/24+peak)*10)/10,per_hour:day/24}}
  var TIERNAME={good:"Good · Essentials Backup",better:"Better · Expanded Home Comfort",best:"Best · Whole-Home Backup"};
  function route(){var v=$("#calcInv").value;return v==="enphase"?"enphase":"default"}
  function cfgName(c){var p=E.products[c.id];return p.name+(c.units>1?" × "+c.units:"")}
  var last=null;
  function hrsTxt(x){return x>=48?Math.floor(x/24)+" days":x>=24?"about a day":"about "+Math.max(1,Math.round(x))+" hours"}
  function build(){var n=need(),res=$("#calcRes");res.innerHTML="";var recs=[],rt=route(),gen=picked("gen")[0],recDone=false;
    var names=n.keep.map(function(k){return L[k].label.toLowerCase()});
    $("#calcSum").textContent=(n.assumed_keep?"We started with the essentials ("+names.join(", ")+")":"For "+names.join(", "))+(n.assumed_hours?" for about a day.":" for "+hrsTxt(n.hours)+".");
    var tiers=["good","better","best"],fitIdx=-1;
    tiers.forEach(function(t,i){var c=E.routes[rt][t];if(fitIdx<0&&c.kwh>=n.kwh&&c.kw>=n.kw)fitIdx=i});
    tiers.forEach(function(t,i){var c=E.routes[rt][t],p=E.products[c.id],runs=n.per_hour?c.kwh/n.per_hour:0,fits=c.kwh>=n.kwh&&c.kw>=n.kw;
      var alts=((E.alternates[rt]||{})[t]||[]);
      recs.push({tier:t,id:c.id,units:c.units,kwh:c.kwh,kw:c.kw,covers_need:fits,alternates:alts.map(function(a){return {id:a.id,units:a.units}})});
      var rec=i===(fitIdx<0?2:fitIdx),d=document.createElement("div");d.className="calc-opt"+(rec?" rec":"");
      d.innerHTML='<p class="tier"></p><h4></h4><ul></ul>';
      d.querySelector(".tier").textContent=TIERNAME[t]+(rec?(fitIdx<0?" · closest, can be expanded":" · fits your list"):"");
      d.querySelector("h4").textContent=cfgName(c);var ul=d.querySelector("ul");
      [c.kwh+" kWh stored",c.kw+" kW of power at once",runs?"Runs your list for "+hrsTxt(runs):"",p.warranty+" warranty",p.kind,
       alts.length?"Also a fit: "+alts.map(cfgName).join(" or "):""]
        .filter(Boolean).forEach(function(s){var li=document.createElement("li");li.textContent=s;ul.appendChild(li)});res.appendChild(d)});
    var skw=SOLARKW[picked("solar")[0]];
    last={schema:"uw.calc.v2",solar_size:picked("solar")[0]||null,solar_kw_estimate:skw||null,keep_running:n.keep,keep_running_assumed:n.assumed_keep,
      hours:n.hours,hours_assumed:n.assumed_hours,need_kwh:n.kwh,need_kw:n.kw,route:rt,
      existing:{inverter:$("#calcInv").value||null,generator:gen||null,panel_watts:+$("#calcPanelW").value||null,panel_count:+$("#calcPanelN").value||null},
      recommendation:recs,recommended_tier:tiers[fitIdx<0?2:fitIdx],steps_seen:Object.keys(seen).map(Number),steps_skipped:Object.keys(skipped).map(Number)};
    window.UWCALC={data:function(){return last}};if(window.UW&&UW.emit)UW.emit("calc_result",{need_kwh:n.kwh,tier:last.recommended_tier})}
  function lead(kind){var p={schema:"uw.lead.v1",kind:kind,source:"battery-calculator",page:location.pathname,created_at:new Date().toISOString(),
      address:$("#calcAddr").value.trim(),address_precision:"address",contact:{first_name:$("#calcName").value.trim(),mobile:$("#calcMob").value.trim(),email:""},battery_calc:last};
    var ep=((document.querySelector('meta[name="uw-lead-endpoint"]')||{}).content||"").trim();
    if(ep){try{fetch(ep,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(p),keepalive:true})}catch(x){}}
    if(window.UW){UW.lastCalcLead=p;if(UW.emit)UW.emit(kind==="battery_calc"?"lead_submit":"partial_lead_save",{source:"battery-calculator"})}return {p:p,ep:ep}}
  $("#calcMob").addEventListener("blur",function(){if(window.UWF&&UWF.digits(this.value).length===10)lead("battery_calc_partial")});
  $("#calcForm").addEventListener("submit",function(e){e.preventDefault();var addr=$("#calcAddr"),f=[$("#calcMob")];if(addr.value.trim())f.push(addr);
    if(!window.UWF.checkAll(f))return;var btn=this.querySelector("button[type=submit]");if(!UWF.busy(btn,true,"Sending…"))return;setTimeout(function(){UWF.busy(btn,false)},1500);
    var r=lead("battery_calc"),d=$("#calcDone"),nm=r.p.contact.first_name;d.hidden=false;
    if(r.ep){d.textContent="Thanks"+(nm?", "+nm:"")+". Your plan is on its way to our team. We'll reach out during business hours."}
    else{var m=["Hi UtiliWatt, please review my battery options."];if(nm)m.push("Name: "+nm);if(r.p.address)m.push("Address: "+r.p.address);
      (last.recommendation||[]).forEach(function(o){m.push(o.tier+": "+E.products[o.id].name+(o.units>1?" x"+o.units:""))});
      d.innerHTML='One last step: <a></a>, or call us.';var a=d.querySelector("a");a.href="sms:"+window.__F.tel+"?&body="+encodeURIComponent(m.join("\n"));a.textContent="tap to text this plan to "+window.__F.phone}});
  label();
})();
"""


COMPARE_CSS = """
.cmp{margin-top:22px;width:100%;border-collapse:separate;border-spacing:0;font-size:.95rem}
.cmp th,.cmp td{text-align:left;padding:12px 14px;border-bottom:1px solid var(--line);vertical-align:top}
.cmp thead th{font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:800;border-bottom:1.5px solid var(--line)}
.cmp tbody th{font-weight:800;color:var(--ink)}.cmp tbody th small{display:block;font-weight:600;color:var(--muted);font-size:.84rem;margin-top:2px}
.cmp a{color:var(--green);font-weight:700}
.cmp-note{margin-top:14px;font-size:.86rem;color:var(--muted);max-width:72ch}
@media (max-width:899px){.cmp thead{display:none}.cmp,.cmp tbody,.cmp tr,.cmp th,.cmp td{display:block}
 .cmp tr{border:1px solid var(--line);border-radius:14px;padding:6px 0;margin-top:10px;background:#fff}
 .cmp th,.cmp td{border:0;padding:6px 16px}.cmp td{display:flex;justify-content:space-between;gap:16px}
 .cmp td::before{content:attr(data-l);color:var(--muted);font-weight:700;flex:none}.cmp td span{text-align:right}}
"""


def compare_section():
    rows = equipment.comparison()
    if not rows:
        return ""
    import html as H
    tr = "".join(
        '<tr><th scope="row">%s %s<small>%s</small></th><td data-l="Stores"><span>%s</span></td><td data-l="Power at once"><span>%s</span></td>'
        '<td data-l="Warranty"><span>%s</span></td><td data-l="Also needs"><span>%s</span></td><td data-l="With existing solar"><span>%s</span></td>'
        '<td data-l="Specs"><span><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></span></td></tr>'
        % tuple(H.escape(x) for x in (r["brand"], r["model"], r["kind"] + (" (on request)" if r["consult"] else ""), r["kwh"], r["kw"], r["warranty"], r["needs"], r["solar"], r["source"], r["src_label"])) for r in rows)
    return """<style>%s</style>
<section id="batteries" class="tone-mist" aria-labelledby="h-bat">
  <div class="wrap">
    <p class="kicker">Equipment</p>
    <h2 class="t" id="h-bat">The batteries we recommend, side by side.</h2>
    <p class="lede">Real specs from each manufacturer, and no price tags. Your plan recommends one after we look at your panel and your list.</p>
    <table class="cmp"><thead data-device-only="desktop: the same labels show on each card below 900px"><tr><th scope="col">Battery</th><th scope="col">Stores</th><th scope="col">Power at once</th><th scope="col">Warranty</th><th scope="col">Also needs</th><th scope="col">With existing solar</th><th scope="col">Specs</th></tr></thead>
    <tbody>%s</tbody></table>
    <p class="cmp-note">Usable energy and continuous power as stated by each manufacturer, checked %s. EG4 figures are at EG4's recommended 80%% depth of discharge. Sol-Ark makes the inverter: storage comes from the 48 V battery bank paired with it. Many systems stack more than one unit. Your plan sizes yours.</p>
  </div>
</section>
""" % (COMPARE_CSS, tr, equipment.CHECKED)
