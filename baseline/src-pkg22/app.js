(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var behavior = reduce ? "auto" : "smooth";
  var REVIEW = false; /* production build (launch 17/12). true = review build: nothing is sent, draft labels shown */
  if (!REVIEW) $$("[data-review-only]").forEach(function (n) { n.remove(); });

  /* ---------- S04 deadline gate (Super Plan §6.4) ---------- */
  var now = new Date();
  var dl = $("#deadline");
  /* deadline date from the single source (facts.DEADLINE_ISO via data-deadline) */
  var dp = (dl ? dl.getAttribute("data-deadline") : "2026-12-31").split("-");
  var end = new Date(+dp[0], +dp[1] - 1, +dp[2], 23, 59, 59);
  var deadlineLive = now <= end;
  if (!deadlineLive) { if (dl) dl.remove(); }
  else {
    /* calendar days between today and the deadline date (QA #6: Dec 17 -> Dec 31 = 14 days) */
    var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    var days = Math.round((new Date(+dp[0], +dp[1] - 1, +dp[2]) - today) / 86400000);
    $("#daysLeft").textContent = days > 1 ? " (" + days + " days left)" : days === 1 ? " (1 day left)" : " (last day)";
  }

  /* S02 header, menu, bottom bar, back-to-top: shared chrome script (chrome.py) */

  /* scrollspy (desktop): a link is current only while a reading line just under the header is inside its section */
  var navLinks = $$(".hnav a"), spyT = navLinks.map(function (a) { return $(a.getAttribute("href")); }), hdrEl = $("#hdr"), spyRaf = 0;
  function spy() {
    spyRaf = 0;
    var line = hdrEl.getBoundingClientRect().bottom + window.innerHeight * 0.3, cur = -1;
    spyT.forEach(function (t, k) { if (!t) return; var r = t.getBoundingClientRect(); if (r.top <= line && r.bottom > line) cur = k; });
    navLinks.forEach(function (a, k) { a.setAttribute("aria-current", k === cur ? "true" : "false"); });
  }
  window.addEventListener("scroll", function () { if (!spyRaf) spyRaf = requestAnimationFrame(spy); }, { passive: true });
  window.addEventListener("resize", spy); spy();

  /* ---------- data ---------- */
  var STAY = [
    ["Heating & cooling", "Furnace fan, boiler controls or a heat pump, sized to your system.", "flame"],
    ["Refrigerator", "Food stays cold through a long outage.", "fridge"],
    ["Internet & Wi-Fi", "Stay reachable, keep working, check on family.", "wifi"],
    ["Lighting", "The rooms you actually use, without a flashlight.", "bulb"],
    ["Home office", "Laptop, monitor and router through the workday.", "monitor"],
    ["Sump pump", "Keeps water out of the basement in a storm.", "drop"],
    ["Kitchen", "Microwave, coffee maker, the outlets on the counter.", "cup"],
    ["Garage door", "Get the car in and out when the power's down.", "garage"],
    ["Entertainment", "TV and chargers, so the evening feels normal.", "tv"]
  ];
  var ICONS = window.__ICONS || {};

  /* S06 cards (they double as pre-selection for planner Screen 3) */
  var stayCards = $("#stayCards"), stayTaps = $("#stayTaps");
  STAY.forEach(function (s) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "card"; b.setAttribute("aria-pressed", "false"); b.dataset.v = s[0];
    b.innerHTML = '<span class="pick" aria-hidden="true"></span>' + (ICONS[s[2]] || "") + "<h3></h3><p></p>";
    b.querySelector("h3").textContent = s[0]; b.querySelector("p").textContent = s[1];
    b.querySelector("svg") && b.querySelector("svg").setAttribute("class", "ic");
    stayCards.appendChild(b);
    var t = document.createElement("button");
    t.type = "button"; t.className = "tap"; t.setAttribute("aria-pressed", "false"); t.dataset.v = s[0];
    t.innerHTML = (ICONS[s[2]] || "") + "<span></span>"; t.querySelector("span").textContent = s[0].replace("Wi-Fi", "Wi\u2011Fi");
    stayTaps.appendChild(t);
  });
  var extra = document.createElement("button");
  extra.type = "button"; extra.className = "tap"; extra.setAttribute("aria-pressed", "false"); extra.dataset.v = "Whole house";
  extra.innerHTML = (ICONS.home || "") + "<span>Whole house</span>"; stayTaps.appendChild(extra);
  var med = document.createElement("button");
  med.type = "button"; med.className = "tap"; med.setAttribute("aria-pressed", "false"); med.dataset.v = "Medical equipment"; med.dataset.medical = "1";
  med.innerHTML = (ICONS.heart || "") + "<span>Medical equipment</span>"; stayTaps.insertBefore(med, stayTaps.children[6]);

  function toggle(btn) { btn.setAttribute("aria-pressed", btn.getAttribute("aria-pressed") === "true" ? "false" : "true"); }
  stayCards.addEventListener("click", function (e) {
    var b = e.target.closest(".card"); if (!b) return; toggle(b);
    var twin = stayTaps.querySelector('[data-v="' + b.dataset.v + '"]'); if (twin) twin.setAttribute("aria-pressed", b.getAttribute("aria-pressed"));
  });

  /* footer service areas are rendered at build time (chrome.py) */

  /* city pages not published yet (launch 17/12) -> a town opens the checker prefilled with that town.
     The build writes href="#check" + data-slug on every town link (homepage list and footer). */
  $$("a[data-city][data-slug]").forEach(function (a) {
    a.addEventListener("click", function (e) { e.preventDefault(); startCheck(a.dataset.city + ", MA", "city-" + a.dataset.slug); });
  });

  /* ---------- S07 outage toggle: real radiogroup, no auto-demo, starts on "Grid on" ---------- */
  (function () {
    var seg = $(".og-seg"), dg = $(".dg"), og = $(".outage-grid"); if (!seg || !dg) return;
    var bs = $$(".og-seg button");
    function set(v, focus) {
      bs.forEach(function (x) { var on = x.getAttribute("data-state") === v; x.setAttribute("aria-checked", on ? "true" : "false"); x.tabIndex = on ? 0 : -1; if (on && focus) x.focus(); });
      seg.setAttribute("data-v", v); dg.setAttribute("data-state", v); if (og) og.setAttribute("data-state", v);
    }
    bs.forEach(function (b) {
      b.addEventListener("click", function () { set(b.getAttribute("data-state")); });
      b.addEventListener("keydown", function (e) {
        if (["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End"].indexOf(e.key) < 0) return;
        e.preventDefault(); set(b.getAttribute("data-state") === "on" ? "down" : "on", true);
      });
    });
  })();

  /* ---------- S08 seasons: featured = the real current season (facts.SEASONS); manual pick, no carousel ---------- */
  (function () {
    var grid = $("#seasonsGrid"); if (!grid) return;
    var F0 = window.__F || {}, mo = now.getMonth() + 1, cur = "winter";
    (F0.seasons || []).forEach(function (x) { if (x[1].indexOf(mo) > -1) cur = x[0]; });
    var back = $(".s-back"), rm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    var badge = $('.season[data-s="' + cur + '"] .now'); if (badge) badge.hidden = false;
    grid.setAttribute("data-current", cur);
    function show(k, anim) {
      function apply() {
        $$(".season").forEach(function (c) {
          var on = c.getAttribute("data-s") === k; c.classList.toggle("is-feat", on);
          var b = c.querySelector(".s-pick"); if (b) b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        grid.setAttribute("data-feat", k); if (back) back.hidden = (k === cur);
      }
      if (!anim || rm) { apply(); return; }
      grid.classList.add("is-swap");
      setTimeout(function () { apply(); grid.classList.remove("is-swap"); }, 250);
    }
    show(cur, false);
    $$(".s-pick").forEach(function (b) { b.addEventListener("click", function () { show(b.parentNode.getAttribute("data-s"), true); }); });
    var bb = $("#seasonBack"); if (bb) bb.addEventListener("click", function () { show(cur, true); });
  })();

  /* ---------- Planner (S03, lead engine screens 1–7) ---------- */
  var card = $("#check");
  var state = { address: "", zipMode: false, source: "hero" };
  /* ---------- Connection points (Addition 11/12): front end → lead service → CRM / agents. Phase 2 is NOT built here. ---------- */
  /* Phase 1: POST https://<lead-service>/v1/leads (Lead Engine §5.2), set in <meta name="uw-lead-endpoint">.
     Empty = no lead service yet: the visitor sends the plan by text/email from their own phone (never a silent drop). */
  var LEAD_ENDPOINT = (($('meta[name="uw-lead-endpoint"]') || {}).content || "").trim() || null;
  var F = window.__F, F_DL = F.deadline, TEL = F.tel, MAIL = F.email, PHONE = F.phone; /* single source: facts.py */
  function smsHref(body) { return "sms:" + TEL + "?body=" + encodeURIComponent(body); }
  /* Real submission (GG functional test 17/12 #1): awaited POST with a timeout. Resolves true (server accepted),
     false (server unreachable or refused) or null (no lead service configured yet). Never claims success it didn't get. */
  function postLead(p) {
    if (REVIEW || !LEAD_ENDPOINT) return Promise.resolve(null);
    var t = new Promise(function (res) { setTimeout(function () { res(false); }, 9000); });
    var f;
    try { f = fetch(LEAD_ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p), keepalive: true })
      .then(function (r) { return !!(r && r.ok); }, function () { return false; }); } catch (e) { f = Promise.resolve(false); }
    return Promise.race([f, t]);
  }
  function planText(p) {
    var L = ["Hi UtiliWatt, I'd like my home backup plan reviewed."];
    if (p.contact.first_name) L.push("Name: " + p.contact.first_name);
    if (p.contact.mobile) L.push("Mobile: " + p.contact.mobile);
    if (p.contact.email) L.push("Email: " + p.contact.email);
    if (p.address) L.push((p.address_precision === "zip" ? "ZIP: " : "Address: ") + p.address);
    if (p.backup_priorities.length) L.push("Must stay on: " + p.backup_priorities.join(", "));
    if (p.why.length) L.push("Why: " + p.why.join(", "));
    if (p.utility) L.push("Electric company: " + p.utility);
    if (p.solar) L.push("Solar: " + p.solar);
    if (p.owns_home) L.push("Own the home: " + p.owns_home);
    return L.join("\n");
  }
  var UTM = (function () { var o = {}; location.search.replace(/[?&](utm_[a-z]+|gclid)=([^&]*)/g, function (_, k, v) { o[k] = decodeURIComponent(v); }); return o; })();
  window.UW = window.UW || { events: [] };
  window.UW.emit = function (name, data) {
    var ev = { event: name, at: new Date().toISOString(), data: data || {} };
    window.UW.events.push(ev);
    try { document.dispatchEvent(new CustomEvent("uw:event", { detail: ev })); } catch (e) {}
  };
  function sel(group) { return $$('[data-group="' + group + '"] .tap, ' + (group === "stay" ? "#stayTaps .tap" : "#none"), card).filter(function (t) { return t.getAttribute("aria-pressed") === "true"; }).map(function (t) { return t.dataset.v; }); }
  function radio(n) { var r = card.querySelector('input[name="' + n + '"]:checked'); return r ? r.value : null; }
  window.UW.leadPayload = function (kind) {
    return {
      schema: "uw.lead.v1", kind: kind, source: state.source, page: location.pathname, created_at: new Date().toISOString(),
      address: state.address, address_precision: state.zipMode ? "zip" : "address",
      why: sel("why"), backup_priorities: sel("stay"), medical_priority: sel("why").indexOf("Medical equipment") !== -1 || sel("stay").indexOf("Medical equipment") !== -1,
      owns_home: radio("own"), utility: radio("util"), solar: radio("solar"), checker_variant: state.variant || null,
      contact: { first_name: ($("#fname") || {}).value || "", mobile: ($("#mob") || {}).value || "", email: ($("#em") || {}).value || "" },
      consent: { automated_calls_texts: !!card.querySelector('input[name="consent_auto"]:checked'), wording_version: "LE-8.3-v1", shown_at: new Date().toISOString() },
      battery_calc: window.UWCALC ? window.UWCALC.data() : null,
      attribution: UTM
    };
  };
  function sendLead(kind) {
    var p = window.UW.leadPayload(kind);
    window.UW.emit(kind === "partial" ? "partial_lead_save" : "lead_submit", { source: p.source, variant: p.checker_variant });
    p.__sent = postLead(p);
    return p;
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest('a[href^="tel:"],a[href^="sms:"]');
    if (a) window.UW.emit(a.getAttribute("href").indexOf("tel:") === 0 ? "call_click" : "text_click", { where: (a.closest("section,header,footer,nav") || {}).id || "" });
  });

  var screens = $$(".pl-s", card);
  function skipLabels() {
    $$("[data-skip]", card).forEach(function (b) {
      var s = b.closest(".pl-s"), any = $$('.tap[aria-pressed="true"], input:checked', s).length > 0;
      b.textContent = any ? "Next" : "Skip"; b.setAttribute("aria-label", any ? "Next step" : "Skip this step");
    });
  }
  var curStep = 1;
  function show(n, fromHistory) {
    if (!fromHistory && n !== curStep) { try { history.pushState({ uwStep: n }, ""); } catch (e) {} }
    curStep = n;
    screens.forEach(function (s) { s.hidden = s.dataset.s !== String(n); });
    var scr = screens[n - 1];
    if (n === 5) buildResult();
    /* screen 7 content is built by buildDone() on submit */
    var h = scr.querySelector("h3") || scr.querySelector("input");
    var top = card.getBoundingClientRect().top;
    if (top < 60 || top > window.innerHeight * 0.6) card.scrollIntoView({ behavior: behavior, block: "start" });
    if (h) h.focus({ preventScroll: true });
    try { sessionStorage.setItem("uw-step", String(n)); } catch (e) {}
    savePlan();
    window.UW.emit(n === 5 ? "result_view" : "planner_step", { step: n });
  }
  /* GG live test 18/12 #2: an in-page anchor (#how-it-works…) creates a history entry with no step in it.
     That entry now inherits the current step instead of meaning "step 1", so anchors never move the planner. */
  try { if (!(history.state && history.state.uwStep)) history.replaceState({ uwStep: 1 }, ""); } catch (e) {}
  window.addEventListener("popstate", function (e) {
    if (!(e.state && e.state.uwStep)) { try { history.replaceState({ uwStep: curStep }, ""); } catch (x) {} return; }
    var n = e.state.uwStep;
    if (n !== curStep) show(n, true);   /* everything typed or tapped stays in place */
  });
  card.addEventListener("click", function (e) {
    var go = e.target.closest("[data-go]");
    if (go) { e.preventDefault(); show(+go.dataset.go); return; }
    var tap = e.target.closest(".tap");
    if (tap) {
      toggle(tap); setTimeout(skipLabels, 0);
      if (tap.hasAttribute("data-medical")) {
        var anyMed = $$(".tap[data-medical]", card).some(function (t) { return t.getAttribute("aria-pressed") === "true"; });
        $("#medAlert").hidden = !anyMed;
      }
      if (tap.closest("#stayTaps")) {
        var twin = stayCards.querySelector('[data-v="' + tap.dataset.v + '"]'); if (twin) twin.setAttribute("aria-pressed", tap.getAttribute("aria-pressed"));
      }
    }
  });
  card.addEventListener("change", function () { skipLabels(); savePlan(); });
  card.addEventListener("click", function (e) { if (e.target.closest(".tap")) setTimeout(savePlan, 0); });
  /* GG live test 18/12 pass 2: the planner (step + answers, never name/phone/email) is kept for this tab,
     so an anchor, a reload or back/forward never sends the visitor back to Step 1 with answers lost */
  function savePlan() {
    try {
      if (curStep >= 7) { sessionStorage.setItem("uw-plan", "null"); return; }
      var taps = {};
      $$(".tap[data-v]", card).forEach(function (t) {
        var g = t.closest("[data-group]"), k = g ? g.getAttribute("data-group") : (t.closest("#stayTaps") ? "stay" : "");
        if (k && t.getAttribute("aria-pressed") === "true") (taps[k] = taps[k] || []).push(t.dataset.v);
      });
      sessionStorage.setItem("uw-plan", JSON.stringify({ v: 1, step: curStep, address: state.address || "", zip: !!state.zipMode,
        source: state.source, taps: taps, own: radio("own"), util: radio("util"), solar: radio("solar") }));
    } catch (e) {}
  }
  function q1(scope, v) { try { return scope.querySelector('[data-v="' + (window.CSS && CSS.escape ? CSS.escape(v) : v) + '"]'); } catch (e) { return null; } }
  function restorePlan() {
    var d; try { d = JSON.parse(sessionStorage.getItem("uw-plan") || "null"); } catch (e) { d = null; }
    if (!d || d.v !== 1 || !(d.step >= 2 && d.step <= 6) || !d.address) return false;
    if (d.zip && !state.zipMode) $("#zipToggle").click();
    state.address = d.address; state.source = d.source || "hero"; addr.value = d.address; if (addr._clrSync) addr._clrSync();
    Object.keys(d.taps || {}).forEach(function (k) {
      var scope = k === "stay" ? $("#stayTaps") : card.querySelector('[data-group="' + k + '"]');
      if (!scope) return;
      d.taps[k].forEach(function (v) {
        var t = q1(scope, v); if (t) t.setAttribute("aria-pressed", "true");
        if (k === "stay" && stayCards) { var tw = q1(stayCards, v); if (tw) tw.setAttribute("aria-pressed", "true"); }
      });
    });
    ["own", "util", "solar"].forEach(function (n) {
      if (!d[n]) return; var r = card.querySelector('input[name="' + n + '"][value="' + (window.CSS && CSS.escape ? CSS.escape(d[n]) : d[n]) + '"]');
      if (r) { r.checked = true; r.dispatchEvent(new Event("change", { bubbles: true })); }
    });
    var med = $("#medAlert"); if (med) med.hidden = !$$(".tap[data-medical]", card).some(function (t) { return t.getAttribute("aria-pressed") === "true"; });
    skipLabels(); renderElig("#eligNow");
    curStep = 0; show(d.step, true); try { history.replaceState({ uwStep: d.step }, ""); } catch (e) {}
    return true;
  }
  card.addEventListener("change", function (e) {
    if (e.target.name === "own") $("#renterNote").hidden = e.target.value !== "no";
  });

  var addr = $("#addr");
  addr.addEventListener("uw:place", function (e) { state.place = e.detail; });
  addr.addEventListener("input", function () { if (!addr._place) state.place = null; });
  $("#zipToggle").addEventListener("click", function () {
    state.saved = state.saved || {};
    state.saved[state.zipMode ? "zip" : "addr"] = addr.value;
    state.zipMode = !state.zipMode;
    addr.value = state.saved[state.zipMode ? "zip" : "addr"] || "";
    if (window.UWF) window.UWF.show(addr, "");
    addr.placeholder = state.zipMode ? "5-digit ZIP code" : "e.g. 12 Main St, Medford";
    addr.setAttribute("inputmode", state.zipMode ? "numeric" : "text");
    addr.setAttribute("autocomplete", state.zipMode ? "postal-code" : "street-address");
    $("#addrLabel").textContent = state.zipMode ? "Enter your ZIP code" : "Enter your home address";
    this.textContent = state.zipMode ? "Use my full address instead" : "Prefer to use your ZIP code?";
    addr.focus();
  });
  $("#s1").addEventListener("submit", function (e) {
    e.preventDefault();
    if (this.company.value) return; /* honeypot */
    var v = addr.value.trim(), btn = this.querySelector("button[type=submit]");
    addr.setAttribute("data-rule", state.zipMode ? "zip" : "address");
    if (!window.UWF.check(addr)) { addr.focus(); return; }
    if (!window.UWF.busy(btn, true, "Checking\u2026")) return;   /* double-submit lock */
    requestAnimationFrame(function () { requestAnimationFrame(function () { window.UWF.busy(btn, false); }); });
    state.address = v;
    if (!state.zipMode) window.UWF.mem.set(v);
    window.UW.emit("address_start", { source: state.source, precision: state.zipMode ? "zip" : "address" });
    renderElig("#eligNow");     /* owner #6: the answer, on the spot */
    show(2);
  });

  function startCheck(value, source) {
    /* GG functional test #8: a "Check My Home" link never wipes a planner already in progress */
    if (!value && curStep > 1 && curStep < 7) {
      card.scrollIntoView({ behavior: behavior, block: "start" });
      var hh = screens[curStep - 1] && screens[curStep - 1].querySelector("h3"); if (hh) setTimeout(function () { hh.focus({ preventScroll: true }); }, reduce ? 0 : 450);
      return;
    }
    state.source = source || "hero";
    show(1);
    if (value) { addr.value = value; addr._place = null; state.place = null; }
    if (addr._clrSync) addr._clrSync();
    card.scrollIntoView({ behavior: behavior, block: "center" });
    setTimeout(function () { addr.focus({ preventScroll: true }); }, reduce ? 0 : 450);
  }
  $$(".js-check").forEach(function (a) {
    a.addEventListener("click", function (e) { e.preventDefault(); startCheck("", a.id === "stayGo" ? "home-backup" : "cta"); });
  });
  $("#stayGo").addEventListener("click", function () {
    /* carry the cards picked in S06 into Screen 3 (already mirrored) */
  });
  [["#incForm", "#incAddr", "incentives"], ["#finForm", "#finAddr", "final"]].forEach(function (x) {
    $(x[0]).addEventListener("submit", function (e) {
      e.preventDefault(); var f = $(x[1]), btn = this.querySelector("button[type=submit]");
      if (f.value.trim() && !window.UWF.check(f)) { f.focus(); return; }   /* typed something: check it here, keep what they typed */
      if (!window.UWF.busy(btn, true)) return;
      requestAnimationFrame(function () { window.UWF.busy(btn, false); });
      var v = f.value.trim();
      if (!v) { startCheck("", x[2]); return; }
      window.UWF.mem.set(v);
      /* GG functional test #4: a valid address always gets its answer (it used to only scroll to the hero) */
      state.source = x[2]; state.zipMode = false; state.address = v; state.place = f._place || null;
      addr.value = v; addr._place = f._place || null; if (addr._clrSync) addr._clrSync();
      window.UW.emit("address_start", { source: x[2], precision: "address" });
      if (x[2] === "incentives") {
        var box = $("#incResult"), e2 = eligibility(); state.variant = e2.variant; state.town = e2.town;
        box.innerHTML = e2.html + '<p class="inc-next"><button type="button" class="btn" id="incGo">Continue to my backup plan</button></p>';
        box.hidden = false; box.setAttribute("data-variant", e2.variant);
        window.UW.emit("eligibility_view", { variant: e2.variant, town: e2.town || null, source: "incentives" });
        $("#incGo").addEventListener("click", function () { renderElig("#eligNow"); show(2); card.scrollIntoView({ behavior: behavior, block: "start" }); });
        try { box.focus({ preventScroll: true }); } catch (x2) {}
        box.scrollIntoView({ behavior: behavior, block: "nearest" });
        return;
      }
      renderElig("#eligNow"); show(2); card.scrollIntoView({ behavior: behavior, block: "start" });
    });
    $(x[1]).addEventListener("input", function () { if (x[2] === "incentives") { var b = $("#incResult"); if (b) b.hidden = true; } });
  });

  /* ---------- Live eligibility (owner #6): ONE data file, window.__TOWNS (uw.towns.v1, built from src/towns.py) ---------- */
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
    } else if (r && r.program === "none" && r.utility && r.utility !== "Unitil") {
      out.variant = "E"; out.html = "<h4>" + esc(r.name) + " is served by its own municipal light plant. Here's the honest picture.</h4><p>We couldn't find a residential battery incentive from your light plant, so we won't invent one. A battery still protects your home in every outage, and your plan shows exactly what that looks like. If your plant adds a program, we'll tell you.</p>";
    } else if (u === "Unitil" || (r && r.program === "none")) {
      out.variant = "E"; out.html = "<h4>Your home is in Unitil territory. Here's the honest picture.</h4><p>Unitil doesn't currently offer a residential battery incentive we can verify, so we won't invent one. A battery still protects your home in every outage, and your plan shows exactly what that looks like.</p>";
    } else if (u === "Municipal light plant" || (r && r.program === "mlp")) {
      out.variant = "D"; out.html = "<h4>" + (r ? esc(r.name) + " is served by its own municipal light plant." : "Your town runs its own light plant.") + "</h4><p>Municipal light plants aren't part of Mass Save's ConnectedSolutions, and each one has its own rules. We'll check your plant's battery program directly and tell you what we find.</p>";
    } else if (r && r.program === "csplus" && r.status === "verified") {
      var parts = [];
      if (r.upfront_max) parts.push("a rebate of <strong>up to " + esc(r.upfront_max) + "</strong>");
      if (r.rate_per_kw) parts.push("performance payments of <strong>up to " + esc(r.rate_per_kw) + "/kW</strong> each summer");
      out.variant = "A";
      out.html = "<h4>Good news: parts of " + esc(r.name) + " are in a ConnectedSolutions+ area.</h4><p>In selected areas of " + esc(r.name) + ", National Grid's ConnectedSolutions+ program offers " + parts.join(" plus ") + ", based on the battery's average performance during summer events." +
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
  function buildDone(p, ok) {
    var n = $("#fname").value.trim();
    var manual = ok !== true;
    $("#doneSend").hidden = !manual; $("#doneSent").hidden = manual;
    if (manual) {
      /* No lead service yet: say so plainly and hand the visitor a ready-made message. */
      $("#doneHead").innerHTML = ok === false ? "We couldn't send it just now" + (n ? ", " + esc(n) : "") + ". One tap sends it instead." : "Your plan is ready" + (n ? ", " + esc(n) : "") + ". One tap sends it to us.";
      $("#nextLine").textContent = "Text or email it from your phone. A person on our team answers within one business day. Rather talk? Call " + PHONE + ".";
      var body = planText(p);
      $("#sendSms").href = smsHref(body);
      $("#sendMail").href = "mailto:" + MAIL + "?subject=" + encodeURIComponent("My home backup plan") + "&body=" + encodeURIComponent(body);
      return;
    }
    $("#cName").textContent = n ? ", " + n : "";
    $("#nextLine").textContent = "A person on our team will call you within one business day. If we don't know something yet, we'll tell you, and when we will.";
  }
  $("#s6").addEventListener("submit", function (e) {
    e.preventDefault();
    if (!window.UWF.checkAll([$("#fname"), $("#mob"), $("#em")])) return;
    var btn = this.querySelector('button[type=submit]');
    if (!window.UWF.busy(btn, true, "Sending…")) return;      /* double-submit protection */
    var p = sendLead("full");
    p.__sent.then(function (ok) { delete p.__sent; buildDone(p, ok); show(7); window.UWF.busy(btn, false); });
  });
  $("#shortForm").addEventListener("submit", function (e) {
    e.preventDefault();
    var nm = $("#sfName").value.trim(), mb = $("#sfMob").value.trim(), zp = $("#sfZip").value.trim();
    if (!window.UWF.checkAll([$("#sfMob"), $("#sfZip")])) return;
    var sbtn = this.querySelector('button[type=submit]');
    if (!window.UWF.busy(sbtn, true, "Sending…")) return;      /* double-submit protection */
    window.UW.emit("short_form_submit", { source: "short-form" });
    var d = $("#sfDone");
    var cp = { schema: "uw.lead.v1", kind: "callback", source: "short-form", page: location.pathname, created_at: new Date().toISOString(),
      address: zp, address_precision: "zip", contact: { first_name: nm, mobile: mb, email: "" },
      consent: { automated_calls_texts: !!$("#shortForm input[type=checkbox]").checked, wording_version: "LE-8.3-v1", shown_at: new Date().toISOString() }, attribution: UTM };
    /* the button stays on "Sending…" for at least 0.25 s, so a second tap can never send twice */
    Promise.all([postLead(cp), new Promise(function (r) { setTimeout(r, 250); })]).then(function (rr) { var ok = rr[0];
      window.UWF.busy(sbtn, false); d.hidden = false;
      if (ok === true) {
        d.className = "sf-done ok";
        d.innerHTML = "<strong>Request received" + (nm ? ", " + esc(nm) : "") + ".</strong><span>A person on our team will call " + esc(mb) + " during business hours.</span>";
      } else {
        var msg = "Hi UtiliWatt, please call me." + (nm ? "\nName: " + nm : "") + "\nMobile: " + mb + (zp ? "\nZIP: " + zp : "");
        d.className = "sf-done manual";
        d.innerHTML = "<strong>" + (ok === false ? "We couldn't send it just now." : "Almost done: send it to us in one tap.") + "</strong>" +
          "<span>Your request is written for you. Send it by text, or call us now.</span>" +
          '<span class="sf-act"><a class="btn" href="' + smsHref(msg) + '">Text my request</a><a class="btn btn-line" href="tel:' + TEL + '">Call ' + esc(PHONE) + "</a></span>";
      }
      try { d.focus(); } catch (x) {}
    });
  });
  $("#mob").addEventListener("blur", function () { if (window.UWF.digits(this.value).length === 10) sendLead("partial"); });

  /* bottom bar behaviour lives in the shared chrome script */

  /* arrival from a city page: ?addr=…&src=city-<slug> starts the planner at Screen 2 */
  (function () {
    var q = location.search.match(/[?&]addr=([^&]*)/), src = location.search.match(/[?&]src=([a-z0-9-]+)/);
    if (q && decodeURIComponent(q[1].replace(/\+/g, " ")).trim().length > 3) {
      state.address = decodeURIComponent(q[1].replace(/\+/g, " ")).trim(); state.source = src ? src[1] : "link"; addr.value = state.address; if (addr._clrSync) addr._clrSync();
      window.UW.emit("address_start", { source: state.source, precision: "address" }); renderElig("#eligNow"); show(2);
      return;
    }
    /* city page ZIP alternative: ?zip=02155&src=city-<slug> goes through the same ZIP path as the hero toggle */
    var z = location.search.match(/[?&]zip=(\d{5})(?:&|$)/);
    if (z) {
      if (!state.zipMode) $("#zipToggle").click();
      addr.value = z[1]; state.source = src ? src[1] : "link";
      /* after the shared chrome script (validation) has loaded */
      setTimeout(function () { var s1 = $("#s1"); if (s1.requestSubmit) s1.requestSubmit(); else s1.dispatchEvent(new Event("submit", { cancelable: true })); }, 0);
      return;
    }
    restorePlan();
  })();
  /* FAQ deep links */
  function openHash() { var h = location.hash; if (h.indexOf("#faq-") === 0) { var d = $(h); if (d) d.open = true; } }
  window.addEventListener("hashchange", openHash); openHash();

  /* ---------- Phone carousels (QA #12): dots + prev/next, synced with swipe ---------- */
  function carousel(row) {
    var items = [].slice.call(row.children); if (items.length < 2) return;
    var ctl = document.createElement("div"); ctl.className = "car-ctl"; ctl.setAttribute("data-device-only", "phone");
    ctl.innerHTML = '<button type="button" class="car-btn" data-d="-1" aria-label="Previous">&#8249;</button><div class="car-dots" role="group" aria-label="' + row.getAttribute("data-carousel") + '"></div><button type="button" class="car-btn" data-d="1" aria-label="Next">&#8250;</button>';
    var dots = ctl.querySelector(".car-dots");
    items.forEach(function (it, i) {
      var d = document.createElement("button"); d.type = "button"; d.className = "car-dot";
      d.setAttribute("aria-label", (i + 1) + " of " + items.length);
      d.addEventListener("click", function () { go(i); }); dots.appendChild(d);
    });
    row.parentNode.insertBefore(ctl, row.nextSibling);
    function cur() {
      var x = row.scrollLeft, base = items[0].offsetLeft, best = 0, bd = 1e9;
      items.forEach(function (it, i) { var d = Math.abs(it.offsetLeft - base - x); if (d < bd) { bd = d; best = i; } });
      if (x + row.clientWidth >= row.scrollWidth - 2) best = items.length - 1;
      return best;
    }
    function go(i) { i = Math.max(0, Math.min(items.length - 1, i)); row.scrollTo({ left: items[i].offsetLeft - items[0].offsetLeft, behavior: behavior }); }
    function sync() {
      ctl.hidden = row.scrollWidth <= row.clientWidth + 2;
      var c = cur();
      [].forEach.call(dots.children, function (d, i) { d.setAttribute("aria-current", i === c ? "true" : "false"); });
      ctl.querySelector('[data-d="-1"]').disabled = c === 0;
      ctl.querySelector('[data-d="1"]').disabled = c === items.length - 1;
    }
    ctl.addEventListener("click", function (e) { var b = e.target.closest("[data-d]"); if (b) go(cur() + +b.dataset.d); });
    var tm; row.addEventListener("scroll", function () { clearTimeout(tm); tm = setTimeout(sync, 60); }, { passive: true });
    window.addEventListener("resize", sync); sync();
  }
  $$("[data-carousel]").forEach(carousel);
})();
