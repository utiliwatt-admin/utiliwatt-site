"""Owner feedback #6 (17/12): LIVE eligibility answer right after the address step, driven by ONE town data file
(src/towns.py -> window.__TOWNS, schema uw.towns.v1). Replaces the old hard-coded CSP/BASE/MLP/UNITIL lists.
Unverified or unknown towns get the honest 'we'll verify your exact numbers' answer -- never a figure.
Also QA #15: optional steps say 'Skip' until something is picked (no dead ends, nothing forced)."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent / "src"

NEW = r'''  /* ---------- Live eligibility (owner #6): ONE data file, window.__TOWNS (uw.towns.v1, built from src/towns.py) ---------- */
  var TD = window.__TOWNS || { towns: {} }, TOWNS = TD.towns;
  var TOWN_KEYS = Object.keys(TOWNS).sort(function (x, y) { return y.length - x.length; });
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function findCity(a) {
    if (state.place && state.place.town) { var k0 = state.place.town.toLowerCase(); if (TOWNS[k0]) return k0; }
    var t = " " + a.toLowerCase().replace(/[^a-z0-9 ]/g, " ").replace(/\s+/g, " ") + " ";
    for (var i = 0; i < TOWN_KEYS.length; i++) {
      var k = TOWN_KEYS[i], at = t.indexOf(" " + k + " ");
      if (at === -1) continue;
      /* "East Bridgewater" is not "Bridgewater": a compass word or "new" in front makes it a different town */
      if (/ (east|west|north|south|new)$/.test(t.slice(0, at))) continue;
      return k;
    }
    return null;
  }
  function townName(a) {   /* best guess at the town the visitor typed, for the honest fallback */
    if (state.place && state.place.town) return state.place.town;
    var m = a.split(",").map(function (s) { return s.trim(); }).filter(Boolean);
    return m.length > 1 ? m[1].replace(/\b(ma|massachusetts)\b.*$/i, "").replace(/\d{5}.*/, "").trim() : "";
  }
  function utilChosen() { var r = card.querySelector('input[name="util"]:checked'); return r ? r.value : ""; }
  function verifiedLine(r) { return r.verified ? " Source: " + esc(r.source) + ". Verified " + esc(r.verified) + "." : ""; }
  function eligibility() {
    var a = state.address, zip = (state.place && state.place.zip) || (a.match(/\b(\d{5})\b/) || [])[1], c = findCity(a), r = c ? TOWNS[c] : null, u = utilChosen();
    var out = { variant: "F", town: r ? r.name : townName(a), html: "" };
    var honest = function (name) {
      return "<h4>" + (name ? "We'll verify your exact numbers for " + esc(name) + "." : "We'll verify your exact numbers.") + "</h4><p>Incentives in Massachusetts depend on your town and on which company serves your home. We check your address with the utility and show you exactly what applies, with the source, before anyone quotes you anything.</p>";
    };
    if (zip && !/^0[12]/.test(zip)) {
      out.variant = "G"; out.html = "<h4>We currently serve Massachusetts homes.</h4><p>Your address appears to be outside our service area, so we can't check incentives for it. If we expand to your area, we'll let you know.</p>";
    } else if (u === "Unitil" || (r && r.program === "none")) {
      out.variant = "E"; out.html = "<h4>Your home is in Unitil territory. Here's the honest picture.</h4><p>Unitil doesn't currently offer a residential battery incentive we can verify, so we won't invent one. A battery still protects your home in every outage, and your plan shows exactly what that looks like.</p>";
    } else if (u === "Municipal light plant" || (r && r.program === "mlp")) {
      out.variant = "D"; out.html = "<h4>" + (r ? esc(r.name) + " is served by its own municipal light plant." : "Your town runs its own light plant.") + "</h4><p>Municipal light plants aren't part of Mass Save's ConnectedSolutions, and each one has its own rules. We'll check your plant's battery program directly and tell you what we find.</p>";
    } else if (r && r.program === "csplus" && r.status === "verified") {
      var parts = [];
      if (r.upfront_max) parts.push("a rebate of <strong>up to " + esc(r.upfront_max) + "</strong>");
      if (r.rate_per_kw) parts.push("performance payments of <strong>up to " + esc(r.rate_per_kw) + "/kW</strong> each summer");
      out.variant = "A";
      out.html = "<h4>Good news: " + esc(r.name) + " is in a ConnectedSolutions+ area.</h4><p>In selected areas of " + esc(r.name) + ", National Grid's ConnectedSolutions+ program offers " + parts.join(" plus ") + ", based on the battery's average performance during summer events." +
        (r.avg_per_summer ? " National Grid publishes a typical average of about <strong>" + esc(r.avg_per_summer) + " per summer</strong> for this program." : "") + "</p>" +
        (r.upfront_max && r.deadline && deadlineLive ? "<p>The enhanced rebate requires the interconnection process to start by <strong>" + F_DL + "</strong>.</p>" : "") +
        (r.mixed ? "<p>Some " + esc(r.name) + " addresses are served by Eversource instead, so we confirm which company serves yours.</p>" : "") +
        "<p class='fine'>Selected areas · amounts are “up to” · eligibility is confirmed for your exact address with National Grid before anything is final." + verifiedLine(r) + "</p>";
    } else if (r && r.program === "csplus") {
      out.variant = "A0";
      out.html = "<h4>" + esc(r.name) + " may be in a ConnectedSolutions+ area.</h4><p>Selected areas of " + esc(r.name) + " are part of National Grid's ConnectedSolutions+ program: an upfront rebate plus performance payments for summer events. The amounts differ from area to area, so we confirm the current offer for your exact address before anything is quoted.</p>" +
        (r.mixed ? "<p>Some " + esc(r.name) + " addresses are served by Eversource instead, so we confirm which company serves yours.</p>" : "");
    } else if (r && r.program === "base" && r.status === "verified") {
      out.variant = "B";
      out.html = "<h4>" + esc(r.name) + " is in a ConnectedSolutions area.</h4><p>" + (r.utility ? "Electric company: <strong>" + esc(r.utility) + "</strong>. " : "") + "Through Mass Save's ConnectedSolutions program, a home battery earns <strong>" + esc(r.rate_per_kw) + "/kW per summer season</strong>, based on its average performance during summer events.</p><p class='fine'>Eligibility is confirmed for your exact address with your utility." + verifiedLine(r) + "</p>";
    } else {
      out.variant = "F"; out.html = honest(r ? r.name : out.town);
    }
    if (state.zipMode) out.html += "<p class='fine'>Based on ZIP code only, so this is a preliminary answer.</p>";
    return out;
  }
  function renderElig(where) {
    var e = eligibility(); state.variant = e.variant; state.town = e.town;
    var el = $(where); if (el) { el.innerHTML = e.html; el.hidden = false; el.setAttribute("data-variant", e.variant); }
    window.UW.emit("eligibility_view", { variant: e.variant, town: e.town || null });
    return e;
  }
  function buildResult() {
    renderElig("#result");
    var picks = $$("#stayTaps .tap", card).filter(function (t) { return t.getAttribute("aria-pressed") === "true"; }).map(function (t) { return t.dataset.v; });
    var level = picks.indexOf("Whole house") !== -1 ? "Whole-Home Backup" : picks.length > 4 || picks.indexOf("Heating & cooling") !== -1 ? "Expanded Home Comfort" : "Essential Backup";
    $("#planSum").innerHTML = "<p><strong>Your starting point:</strong> " + level + ". The final design comes after a professional look at your panel.</p>" +
      (picks.length ? "<p style='margin-top:6px'><strong>Must stay on:</strong> " + picks.map(esc).join(", ") + "</p>" : "");
  }
'''

p = ROOT / "app.js"; t = p.read_text()
i = t.index("  /* Checker — verified records")
j = t.index("  function buildDone(p)")
t = t[:i] + NEW + t[j:]
# live answer right after the address step
old = '''    window.UW.emit("address_start", { source: state.source, precision: state.zipMode ? "zip" : "address" });
    show(2);'''
assert old in t
t = t.replace(old, '''    window.UW.emit("address_start", { source: state.source, precision: state.zipMode ? "zip" : "address" });
    renderElig("#eligNow");     /* owner #6: the answer, on the spot */
    show(2);''')
# optional steps: 'Skip' until something is picked
t = t.replace('''  var screens = $$(".pl-s", card);''', '''  var screens = $$(".pl-s", card);
  function skipLabels() {
    $$("[data-skip]", card).forEach(function (b) {
      var s = b.closest(".pl-s"), any = $$('.tap[aria-pressed="true"], input:checked', s).length > 0;
      b.textContent = any ? "Next" : "Skip"; b.setAttribute("aria-label", any ? "Next step" : "Skip this step");
    });
  }''')
t = t.replace('''    var tap = e.target.closest(".tap");
    if (tap) {
      toggle(tap);''', '''    var tap = e.target.closest(".tap");
    if (tap) {
      toggle(tap); setTimeout(skipLabels, 0);''')
t = t.replace('''  card.addEventListener("change", function (e) {''', '''  card.addEventListener("change", function () { skipLabels(); });
  card.addEventListener("change", function (e) {''', 1)
p.write_text(t)

p = ROOT / "index.src.html"; t = p.read_text()
old = '''          <h3 tabindex="-1">Why do you want backup?</h3>'''
assert old in t
t = t.replace(old, '''          <div class="result elig-now" id="eligNow" hidden aria-live="polite"></div>
          <h3 tabindex="-1">Why do you want backup?</h3>''', 1)
p.write_text(t)

p = ROOT / "build.py"; t = p.read_text()
if "__TOWNS" not in t:
    t = t.replace('js = "window.__F="', 'import towns as _towns\njs = "window.__TOWNS=" + json.dumps(_towns.build(), ensure_ascii=False, separators=(",", ":")) + ";\\n" + "window.__F="')
    p.write_text(t)
print("ok")
