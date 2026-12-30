/* UtiliWatt v2 frontend (staging prototype). One app state, one form, one wizard.
   Business results come only from Codex's API (live) or isolated synthetic fixtures (staging). No sizing,
   catalog, incentive or send logic lives here. Contact details never touch storage or URLs. */
(function () {
  'use strict';
  var CFG = window.UW || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; }); };
  var LOADNAME = {}; (CFG.loads || []).forEach(function (l) { LOADNAME[l[0]] = l[1]; });

  /* ------------------------------------------------------------------ guard: fixtures never in production */
  var PROD_HOST = /(^|\.)utiliwatt\.com$/i.test(location.hostname);
  var FIXTURE_BLOCKED = CFG.mode === 'fixture' && (PROD_HOST || CFG.build === 'production');
  var CO = false, coGen = 0, INFLIGHT = [], CORE = /^\/(sessions|address\/|incentives\/|sizing|recommendations)/;
  function HALT() { return new Promise(function () {}); }   // a superseded operation: its handlers never run
  function isDown(e) { return !!e && e.name !== 'AbortError' && (e.code === 'UNAVAILABLE' || e.code === 'TIMEOUT' || /^HTTP_5/.test(e.code || '')); }
  try { if (sessionStorage.getItem('uw-co') === '1') CO = true; } catch (x) {}
  if (FIXTURE_BLOCKED || CFG.offline) CO = true;   // offline build: no API yet, the form shows call / text / email only

  /* ------------------------------------------------------------------ state (tab-scoped session only) */
  var MEM = ['addrText', 'display'];   // the address stays in memory only: never written to sessionStorage
  function strip(o) { var c = {}; Object.keys(o).forEach(function (k) { if (MEM.indexOf(k) < 0) c[k] = o[k]; }); return c; }
  var KEY = 'uw-v2';
  var S = load() || fresh();
  function fresh() { return {v: 1, step: 1, max: 1, loads: [], details: {}, home: {}, solar: {}, season: null}; }
  function load() { try { var s = JSON.parse(sessionStorage.getItem(KEY)); if (s && MEM.some(function (k) { return k in s; })) { s = strip(s); sessionStorage.setItem(KEY, JSON.stringify(s)); } return s && s.v === 1 ? s : null; } catch (e) { return null; } }
  function save() { try { sessionStorage.setItem(KEY, JSON.stringify(strip(S))); } catch (e) {  } }
  // Contact fields live only in this object (memory) so a failed send keeps them; never saved.
  var CONTACT = {};

  /* ------------------------------------------------------------------ API adapter: live | fixture */
  var API = (function () {
    var fx = null;
    function fixtures() {
      if (fx) return Promise.resolve(fx);
      return fetch((window.UW.root || '') + 'fixtures/v1.json', {cache: 'no-store'}).then(function (r) { if (!r.ok) throw new Error('fixtures'); return r.json(); }).then(function (j) { fx = j; return j; });
    }
    function wait(ms, signal) {
      return new Promise(function (res, rej) {
        var t = setTimeout(res, ms);
        if (signal) signal.addEventListener('abort', function () { clearTimeout(t); rej(new DOMException('aborted', 'AbortError')); });
      });
    }
    function scenario() { try { return sessionStorage.getItem('uw-fx') || ''; } catch (e) { return ''; } }
    function err(code, msg, retry) { var e = new Error(msg); e.code = code; e.retryable = !!retry; return e; }
    function fixture(path, body, opt) {
      var sc = scenario();
      return fixtures().then(function (F) {
        return wait(path === '/leads' ? 700 : 350, opt.signal).then(function () {
          if (sc === 'down') throw err('UNAVAILABLE', 'The service is not responding.', true);
          if (sc === 'inc-down' && path === '/incentives/check') throw err('UNAVAILABLE', 'The service is not responding.', true);
          switch (path) {
            case '/sessions': return {session_ref: 's_fx_' + Math.random().toString(36).slice(2, 10)};
            case '/address/suggest':
              var q = (body.text || '').toLowerCase().replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(Boolean);
              var list = F.addresses.filter(function (a) {
                var hay = (a.line1 + ' ' + a.town + ' ' + a.zip).toLowerCase();
                return q.every(function (w) { return hay.indexOf(w) >= 0; });
              }).slice(0, body.max || 5);
              return {suggestions: list.map(strip), no_exact_match: !list.some(function (a) { return a.precision === 'address'; }), provider: 'fixture'};
            case '/address/reverse':
              if (sc === 'reverse-fail') throw err('NO_ADDRESS_HERE', 'We could not find an address at your location.', false);
              return {candidates: [strip(byRef(F, F.reverse.candidate_ref))], outside_ma: false};
            case '/address/confirm':
              var a = body.candidate_ref ? byRef(F, body.candidate_ref) : null;
              if (a) return {property_ref: 'p_' + a.candidate_ref, display: a.line1 + ', ' + a.town + ', MA ' + a.zip, town: a.town, zip: a.zip, utility: {name: a.utility, confidence: 'verified'}, match: a.precision === 'address' ? 'exact' : 'street', roof: a.roof || null};
              var m = body.manual || {};
              return {property_ref: 'p_fx_manual', display: m.line1, town: '', zip: '', utility: {name: null, confidence: 'unknown'}, match: 'manual_unverified'};
            case '/incentives/check':
              var c = byRef(F, String(body.property_ref).replace(/^p_/, ''));
              if (!c) return {status: 'pending', programs: [], data_version: F.data_version};
              return {status: c.status, programs: c.programs.map(function (id) { return {program_id: id, amount_text: (c.amounts || {})[id] || ''}; }), data_version: F.data_version};
            case '/sizing':
              var z = JSON.parse(JSON.stringify(F.sizing));
              z.sizing_ref = 'z_fx_1';
              z.supported_loads = body.loads.selected.filter(function (l) { return l !== 'ev'; });
              z.conditional_loads = body.loads.selected.indexOf('ev') >= 0 ? [{load: 'ev', reason: 'EV charging during an outage needs a larger system or a charging limit.'}] : [];
              if (body.loads.selected.indexOf('medical') >= 0) z.review_flags.push('Medical equipment: keep an independent emergency plan. A battery is not a medical backup.');
              if (body.solar.status !== 'existing') delete z.runtime_hours.with_solar;
              return z;
            case '/recommendations':
              return {reco_ref: 'r_fx_1', options: F.options, names: F.component_names};
            case '/leads':
              if (window.__uwTest) window.__uwTest.push(JSON.parse(JSON.stringify(body)));   // staging gate hook (fixture mode only)
              if (sc === 'lead-fail') throw err('PERSIST_FAILED', 'We could not save your request.', true);
              return {receipt_id: 'L-FX-' + (1000 + Math.floor(Math.random() * 9000)), accepted_at: new Date().toISOString(), notification: sc === 'notify-pending' ? 'queued' : 'sent', _status: 201};
            case '/progress':
              return {ok: true};
            case '/content/programs':
              return {programs: F.programs, data_version: F.data_version};
            case '/content/reviews':   // synthetic reviews only under the 'reviews' scenario; default: none, so nothing renders
              return sc === 'reviews' ? F.reviews : {source: 'google', total: 0, reviews: []};
          }
          throw err('NOT_FOUND', 'Unknown fixture ' + path, false);
        });
      });
    }
    function strip(a) { return {candidate_ref: a.candidate_ref, line1: a.line1, town: a.town, zip: a.zip, precision: a.precision}; }
    function byRef(F, ref) { for (var i = 0; i < F.addresses.length; i++) if (F.addresses[i].candidate_ref === ref) return F.addresses[i]; return null; }
    function live(path, body, opt) {
      var ctl = new AbortController(); INFLIGHT.push(ctl);
      var to = setTimeout(function () { ctl.abort(); }, opt.timeout || 8000);
      if (opt.signal) opt.signal.addEventListener('abort', function () { ctl.abort(); });
      var h = {'Content-Type': 'application/json', 'Accept': 'application/json'};
      if (opt.idem) h['Idempotency-Key'] = opt.idem;
      return fetch(CFG.api + path, {method: body ? 'POST' : 'GET', headers: h, body: body ? JSON.stringify(body) : undefined, signal: ctl.signal, credentials: 'omit'})
        .then(function (r) {
          clearTimeout(to); INFLIGHT.splice(INFLIGHT.indexOf(ctl) >>> 0, 1);
          return r.json().catch(function () { return {}; }).then(function (j) {
            if (r.ok) { j._status = r.status; return j; }
            var e = (j && j.error) || {};
            throw err(e.code || ('HTTP_' + r.status), e.message || 'Something went wrong.', e.retryable != null ? e.retryable : r.status >= 500);
          });
        }, function (e) { clearTimeout(to); if (opt.signal && opt.signal.aborted) throw e; throw err('TIMEOUT', 'The service took too long to respond.', true); });
    }
    return {
      call: function (path, body, opt) {
        opt = opt || {};
        if (FIXTURE_BLOCKED || CFG.offline) return Promise.reject(err('UNAVAILABLE', 'This service is not available right now.', false));
        var content = /^\/content\//.test(path);
        if (CO && !opt.probe && !content) return HALT();   // contact-only: no new operation starts
        if (path !== '/sessions' && !content && body && !body.session_ref) {
          return session().then(function (ref) { body.session_ref = ref; return API.call(path, body, opt); });
        }
        var g = coGen, p = CFG.mode === 'live' ? live(path, body, opt) : fixture(path, body, opt);
        if (opt.probe || content) return p;
        /* Dot, Dec 19: a core call that finds the service down switches the whole form to contact-only, and any
           operation still pending when that happens never reaches its handlers (no half-rendered steps). /leads keeps
           its own retry card so typed contact details are not lost. */
        return p.then(function (r) { return g !== coGen ? HALT() : r; },
          function (e) { if (g !== coGen) return HALT(); if (CORE.test(path) && isDown(e)) { contactOnly(); return HALT(); } throw e; });
      }
    };
  })();
  function session() {
    if (S.session_ref) return Promise.resolve(S.session_ref);
    return API.call('/sessions', {}, {timeout: 4000}).then(function (r) { S.session_ref = r.session_ref; save(); return r.session_ref; });
  }
  /* Contact-only state (council item 5; Dot, Dec 19): a persistent application state. Entering it stops pending
     operations, blocks every normal step from rendering and survives a reload in this tab; Try again first asks the
     service for a new session and leaves the state only when that succeeds. Nothing is simulated. */
  function enterCO() { CO = true; coGen++; INFLIGHT.splice(0).forEach(function (c) { try { c.abort(); } catch (x) {} }); clearTimeout(sugT); try { sessionStorage.setItem('uw-co', '1'); } catch (x) {} }
  function contactOnly() { var had = form.contains(document.activeElement); if (!CO) enterCO(); paintCO(had); }
  function paintCO(had) {
    var c = CFG.contact || {}, t = esc(c.tel || ''), m = esc(c.email || '');
    $('.wz-top').hidden = true; $('.wz-nav').hidden = true; say('');
    $('#check').classList.add('co-on');   // the hero's "Prefer to talk?" line would repeat these actions
    body.innerHTML = '<div class="co" data-focus><div class="co-h"><span class="co-i">' + ico('phone') + '</span>' +
      '<div><h3>Online checks are temporarily unavailable.</h3><p>Call or text us about your home.</p></div></div>' +
      '<div class="co-a"><a class="btn primary" href="tel:' + t + '">' + ico('phone') + 'Call ' + esc(c.txt || '') + '</a>' +
      '<a class="btn ghost" href="sms:' + t + '">' + ico('text') + 'Text us</a>' +
      '<a class="btn ghost" href="mailto:' + m + '">' + ico('mail') + 'Email</a></div>' +
      (FIXTURE_BLOCKED || CFG.offline ? '' : '<button type="button" class="co-r">' + ico('restart') + '<span>Try again</span></button><p class="co-m" role="status" aria-live="polite"></p>') + '</div>';
    var r = $('.co-r', body); if (r) r.addEventListener('click', retryCO);
    var h = $('.co h3', body); if (had && h) { h.tabIndex = -1; h.focus({preventScroll: true}); }   // keep keyboard users in place; never steal focus on load
  }
  function retryCO() {
    var r = $('.co-r', body), m = $('.co-m', body); if (!r || r.disabled) return;
    busy(r, true); $('span', r).textContent = 'Checking\u2026'; m.textContent = '';
    API.call('/sessions', {}, {timeout: 5000, probe: true}).then(function (x) {
      if (!x || !x.session_ref) throw new Error('no session');
      CO = false; coGen++; try { sessionStorage.removeItem('uw-co'); } catch (y) {}
      S.session_ref = x.session_ref; save(); $('#check').classList.remove('co-on');
      if (typeof loadPrograms === 'function') loadPrograms();   // statuses that failed during the outage are fetched again
      render(); var f = body.querySelector('#addr,h3,[data-focus]'); if (f) { if (f.tagName !== 'INPUT') f.tabIndex = -1; f.focus(); }
    }, function () {
      if (!$('.co-r', body)) return;
      busy(r, false); $('span', r).textContent = 'Try again'; m.textContent = 'Still unavailable. Please call or text us.';
    });
  }
  function uuid() { return (crypto.randomUUID && crypto.randomUUID()) || 'k' + Date.now() + Math.random().toString(16).slice(2); }

  /* ------------------------------------------------------------------ helpers */
  var form = $('#uwf'), body = $('#wz-body'), status = $('#wz-status');
  var STEP1 = body.innerHTML;
  var sayT = 0;   // a newer message (or a clear) always cancels a pending one
  function say(t) { clearTimeout(sayT); status.textContent = ''; if (t && CO) return; if (t) sayT = setTimeout(function () { status.textContent = t; }, 30); }
  function msg(tone, html) { return '<p class="msg ' + tone + '">' + html + '</p>'; }
  function ico(n) { return '<svg class="ic" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; }
  /* Choice tiles (owner, Dec 20: professional icons, compact). An option is [value, label, icon]; with icons the
     choices become tiles: 2 options side by side, 3 or 4 in one row, 5 or more three per row. */
  function opts(name, list, val, type) {
    var ig = list.some(function (o) { return o[2]; }), n = list.length;
    var cls = ig ? ' ig ig' + (n === 2 ? '2' : n === 3 ? '3' : n === 4 ? '4' : n === 5 ? '5' : 'm') : '';
    return '<div class="opts' + cls + '">' + list.map(function (o) {
      var on = type === 'checkbox' ? (val || []).indexOf(o[0]) >= 0 : val === o[0];
      return '<label class="opt"><input type="' + (type || 'radio') + '" name="' + name + '" value="' + o[0] + '"' + (on ? ' checked' : '') + '><span>' + (o[2] ? ico(o[2]) : '') + '<b>' + esc(o[1]) + '</b></span></label>';
    }).join('') + '</div>';
  }
  function fs(legend, inner, id) { return '<fieldset' + (id ? ' id="' + id + '"' : '') + '><legend>' + legend + '</legend>' + inner + '</fieldset>'; }
  function val(name) { var el = form.querySelector('[name="' + name + '"]:checked'); return el ? el.value : null; }
  function vals(name) { return $$('[name="' + name + '"]:checked', form).map(function (x) { return x.value; }); }
  function range(o, unit) { return o ? (o.min === o.max ? o.min : o.min + '–' + o.max) + ' ' + unit : '—'; }

  /* ------------------------------------------------------------------ navigation shell */
  var top = $('.wz-top'), nav = $('.wz-nav'), prog = $('.prog'), stepTxt = $('#wz-step');
  // Short flow (Dec 19, owner): five steps, no estimate screen; the team sizes the system at the site visit.
  // It needs only sessions, address, incentives, programs and leads from the backend.
  var SHORT = CFG.flow === 'short', NSTEPS = SHORT ? 5 : 6;
  prog.innerHTML = Array.apply(null, Array(NSTEPS)).map(function (x, i) { return '<li><span>' + (i + 1) + '</span></li>'; }).join('');
  var TITLES = SHORT ? ['Your home', 'What stays on', 'Your home details', 'Solar', 'How to reach you'] : ['Your home', 'What stays on', 'Your home details', 'Solar', 'Your backup estimate', 'Your options'];

  function go(n, opt) {
    opt = opt || {};
    n = Math.max(1, Math.min(n, S.max));
    S.step = n; save();
    track(n);
    if (!opt.fromPop) history.pushState({uwStep: n}, '', location.pathname + location.search + location.hash);
    render();
    /* Form v3 (owner, Dec 20): every step opens with the form's top under the header, so the step fits the screen. */
    var wzc = $('#check'), hd = $('header'), off = (hd ? hd.getBoundingClientRect().height : 64) + 8;
    if (wzc && n > 1) { var y = wzc.getBoundingClientRect().top + pageYOffset - off; if (Math.abs(y - pageYOffset) > 4) window.scrollTo({top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'}); }
    if (opt.focus !== false) { var h = body.querySelector('h3,[data-focus]'); if (h) { h.setAttribute('tabindex', '-1'); h.focus({preventScroll: true}); } }
  }
  /* Funnel (owner, Dec 19): tell the API the furthest step reached, so the team sees where visitors stop. Anonymous
     (session ref + step only), fire-and-forget, never blocks the form or switches it to contact-only. */
  function track(n) {
    if (!S.property_ref || n <= (S.rep || 1) || CFG.offline) return;
    S.rep = n; save();
    API.call('/progress', {step: n, step_name: TITLES[n - 1].toLowerCase()}, {probe: true, timeout: 4000}).catch(function () {});
  }
  function render() {
    if (CO) return paintCO(false);   // contact-only: no normal step renders
    var n = S.step;
    top.hidden = n === 1 && !S.property_ref;
    $$('li', prog).forEach(function (li, i) { li.className = i + 1 < n ? 'done' : (i + 1 === n ? 'cur' : ''); li.firstChild.innerHTML = i + 1 < n ? ico('check') : String(i + 1); if (i + 1 === n) li.setAttribute('aria-current', 'step'); else li.removeAttribute('aria-current'); });
    leaveAsk(false);
    stepTxt.textContent = 'Step ' + n + ' of ' + NSTEPS + ' · ' + TITLES[n - 1];
    if (S.receipt) { $$('li', prog).forEach(function (li) { li.className = 'done'; li.firstChild.innerHTML = ico('check'); li.removeAttribute('aria-current'); }); stepTxt.textContent = 'Request received'; }
    nav.hidden = n === 1 || S.receipt;
    var next = nav.querySelector('[data-act=next]');
    next.textContent = SHORT ? (n === 5 ? 'Send my request' : 'Continue') : (n === 5 ? 'See my options' : (n === 6 ? 'Send my request' : 'Continue'));
    ready(SHORT || (n !== 5 && n !== 6));
    say('');
    (SHORT ? [null, r1, r2, r3, r4, rContact] : [null, r1, r2, r3, r4, r5, r6])[n]();
  }
  function ready(on) { var b = nav.querySelector('[data-act=next]'); if (!b) return; b.disabled = !on; if (on) b.removeAttribute('aria-disabled'); else b.setAttribute('aria-disabled', 'true'); }
  /* X close (owner, Dec 20): a soft confirm, then the exit is reported at once (anonymous: session + step only),
     and the form starts over. Nothing typed is kept or sent. */
  var leave = $('#wz-leave');
  function leaveAsk(on) { if (!leave) return; leave.hidden = !on; var x = $('.wz-x'); if (x) x.setAttribute('aria-expanded', on ? 'true' : 'false'); if (on) { var k = leave.querySelector('[data-act=stay]'); if (k) k.focus(); } }
  function leaveNow() {
    if (S.property_ref && !S.receipt && !CFG.offline) API.call('/progress', {step: S.step, step_name: TITLES[S.step - 1].toLowerCase(), closed: true}, {probe: true, timeout: 4000}).catch(function () {});
    S = fresh(); CONTACT = {}; picked = null; save(); syncToggles(); lvMark();
    history.replaceState({uwStep: 1}, '', location.pathname + location.search + location.hash);
    leaveAsk(false); render(); say('You left the form. Nothing was sent.');
    var a = $('#addr'); if (a) a.focus();
  }
  form.addEventListener('click', function (e) {
    var b = e.target.closest('[data-act]'); if (!b) return;
    if (b.dataset.act === 'close') { e.preventDefault(); leaveAsk(leave.hidden); }
    else if (b.dataset.act === 'stay') { e.preventDefault(); leaveAsk(false); var x = $('.wz-x'); if (x) x.focus(); }
    else if (b.dataset.act === 'leave') { e.preventDefault(); leaveNow(); }
  });
  form.addEventListener('keydown', function (e) { if (e.key === 'Escape' && leave && !leave.hidden) { e.preventDefault(); leaveAsk(false); var x = $('.wz-x'); if (x) x.focus(); } });
  function collectCur() { if (CO || S.receipt) return; if ($('#fn') && $('#ph')) { var e1 = $('#em'); CONTACT = {fn: $('#fn').value.trim(), ph: $('#ph').value.trim(), em: e1 ? e1.value.trim() : '', pref: val('pref'), cb: val('cb'), auth: $('#auth').checked, auto: $('#auto').checked}; } if (S.step === 2) collect2(); if (S.step === 3) collect3(); if (S.step === 4) collect4(); }
  window.addEventListener('popstate', function (e) {
    /* Audit Dec 20: keep this step's answers on browser Back/Forward; after a send the receipt stays put. */
    if (S.receipt) { history.replaceState({uwStep: S.step}, '', location.pathname + location.search + location.hash); return; }
    if (e.state && e.state.uwStep) { collectCur(); go(e.state.uwStep, {fromPop: true, focus: false}); }
    // A hash-only entry has no uwStep: the wizard keeps its current step (never resets).
  });

  /* ------------------------------------------------------------------ step 1: address */
  var sugCtl = null, sugT = null, picked = null, active = -1, lastList = [];
  function r1() {
    if (S.property_ref) return r1Result();
    body.innerHTML = STEP1;
    var inp = $('#addr');
    if (S.addrText) inp.value = S.addrText;
    bindStep1();
  }
  function bindStep1() {
    var inp = $('#addr'), list = $('#sug');
    inp.addEventListener('input', function () {
      picked = null; S.addrText = inp.value; save(); inp.removeAttribute('aria-invalid');
      clearTimeout(sugT); if (sugCtl) sugCtl.abort();
      if (inp.value.trim().length < 3) return closeSug();
      sugT = setTimeout(function () { suggest(inp.value); }, 250);
    });
    inp.addEventListener('keydown', function (e) {
      var items = $$('li', list);
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        if (list.hidden || !items.length) return;
        e.preventDefault(); active = (active + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length; mark(items);
      } else if (e.key === 'Enter' && !list.hidden && active >= 0) { e.preventDefault(); choose(active); }
      else if (e.key === 'Escape' && !list.hidden) { e.preventDefault(); closeSug(); }
    });
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });
    list.addEventListener('click', function (e) { var li = e.target.closest('li'); if (li) choose(+li.dataset.i); });
    $('#geo').addEventListener('click', locate);
  }
  function suggest(text) {
    var ctl = sugCtl = new AbortController();
    return API.call('/address/suggest', {text: text, max: 5}, {signal: ctl.signal, timeout: 4000}).then(function (r) {
      if (ctl !== sugCtl) return;
      lastList = r.suggestions || [];
      showSug(lastList, r.no_exact_match);
      return r;
    }, function (e) { if (e.name !== 'AbortError') { closeSug(); say('Address suggestions are unavailable. You can type your full address and continue.'); } });
  }
  function showSug(list, noExact) {
    var ul = $('#sug'), inp = $('#addr');
    active = -1;
    if (!list.length) { ul.innerHTML = '<li role="option" aria-disabled="true" class="none">No match yet. Keep typing, or continue with the address as typed.</li>'; }
    else ul.innerHTML = list.map(function (s, i) { return '<li role="option" id="sg-' + i + '" data-i="' + i + '" aria-selected="false">' + esc(s.line1) + '<span class="s2">' + esc(s.town + ', MA ' + s.zip) + (s.precision !== 'address' ? ' · street only' : '') + '</span></li>'; }).join('');
    ul.hidden = false; inp.setAttribute('aria-expanded', 'true');
    say(list.length ? list.length + (list.length === 1 ? ' suggestion. ' : ' suggestions. ') + (matchMedia('(pointer: coarse)').matches ? 'Tap your address.' : 'Use the arrow keys to choose.') : 'No matching addresses yet.');
  }
  function mark(items) { items.forEach(function (li, i) { li.setAttribute('aria-selected', i === active ? 'true' : 'false'); }); $('#addr').setAttribute('aria-activedescendant', active >= 0 ? 'sg-' + active : ''); }
  function closeSug() { var ul = $('#sug'), inp = $('#addr'); if (!ul) return; ul.hidden = true; ul.innerHTML = ''; inp.setAttribute('aria-expanded', 'false'); inp.removeAttribute('aria-activedescendant'); active = -1; }
  function choose(i) {
    var s = lastList[i]; if (!s) return;
    picked = s; var inp = $('#addr');
    inp.value = s.line1 + ', ' + s.town + ', MA ' + s.zip; S.addrText = inp.value; save();
    closeSug(); say('Selected ' + inp.value + '.');
  }
  function submit1() {
    var inp = $('#addr');
    if (!inp.value.trim()) { inp.setAttribute('aria-invalid', 'true'); say('Enter your home address to continue.'); inp.focus(); return; }
    if (picked) return confirmAddr({candidate_ref: picked.candidate_ref});
    // Nothing picked: show matches (if any) and offer to continue as typed.
    var btn = form.querySelector('.cta-main'); busy(btn, true);
    suggest(inp.value).then(function (r) {
      busy(btn, false);
      var list = (r && r.suggestions) || [];
      var exact = list.filter(function (s) { return s.precision === 'address'; });
      if (exact.length === 1 && list.length === 1) { picked = exact[0]; return confirmAddr({candidate_ref: picked.candidate_ref}); }
      manualOffer(list.length ? 'Choose your address from the list above, or use it exactly as typed.' : 'We couldn\u2019t find this address in the state\u2019s list. A new home may be missing there. You can use it as typed, and we\u2019ll verify it.');
    }, function () { busy(btn, false); manualOffer('Address lookup is unavailable right now. You can use the address as typed.'); });
  }
  function manualOffer(text) {
    var old = $('#manual'); if (old) old.remove();
    var d = document.createElement('div'); d.id = 'manual';
    d.innerHTML = msg('warn', ico('info') + '<span>' + esc(text) + '</span>') + '<button type="button" class="btn ghost" style="width:100%;margin-top:8px" id="use-typed">Use the address as typed</button>';
    $('.st1').appendChild(d);
    $('#use-typed').addEventListener('click', function () { confirmAddr({manual: {line1: $('#addr').value.trim()}}); });
    say(text);
  }
  function confirmAddr(req) {
    var btn = form.querySelector('.cta-main'); busy(btn, true);
    API.call('/address/confirm', req, {timeout: 6000}).then(function (r) {
      S.property_ref = r.property_ref; S.display = r.display; S.town = r.town; S.utility = r.utility; S.match = r.match;
      // Optional, from the backend's roof lookup: only a yes/no hint is shown, and only to pre-select the solar answer.
      S.roof = r.roof && r.roof.solar_detected === true ? {solar_detected: true} : null;
      save();
      return API.call('/incentives/check', {property_ref: r.property_ref}, {timeout: 6000}).then(function (x) { S.inc = x; }, function () { S.inc = {status: 'unknown', programs: []}; });
    }).then(function () { busy(btn, false); S.max = Math.max(S.max, 1); save(); render(); var h = body.querySelector('h3'); if (h) { h.setAttribute('tabindex', '-1'); h.focus(); } },
      function (e) { busy(btn, false); say(e.message + ' Please try again, or call or text us.'); });
  }
  function r1Result() {
    var inc = S.inc || {status: 'unknown', programs: []};
    var P = {}; (CFG.programs || []).forEach(function (p) { P[p.id] = p; });
    var progs = (inc.programs || []).map(function (p) { return P[p.program_id]; }).filter(Boolean).filter(function (p) { return !expired(p); });
    var ok = inc.status === 'verified' && S.match !== 'manual_unverified';
    var AMT = {}; (inc.programs || []).forEach(function (p) { if (p && p.program_id) AMT[p.program_id] = p.amount_text || ''; });
    if (!ok) progs = [];
    var head = ok && progs.length ? 'Programs that may apply to your home' : 'Incentives: verification pending';
    var listHtml = progs.length ? '<ul class="cfgs">' + progs.map(function (p) {
      var amt = AMT[p.id];
      return '<li class="cfg"><h4>' + esc(p.name) + '</h4>' + (amt ? '<p>' + esc(amt) + '</p>' : '<p>Amount confirmed for your address during your review.</p>') + '<p>' + esc(p.geo) + '</p><p><a href="' + esc(p.source) + '" target="_blank" rel="noopener">Source: ' + esc(p.src_label) + '</a>, verified ' + esc(p.verified) + '</p></li>';
    }).join('') + '</ul>' : msg('', ico('info') + '<span>We\u2019ll confirm which programs apply to this address during your review. No figure is shown until it\u2019s verified.</span>');
    body.innerHTML = '<div class="st" data-step="1">' + (CFG.mode === 'fixture' ? '<span class="syn">SYNTHETIC RESULT</span>' : '') +
      '<h3>' + esc(head) + '</h3><p class="hint">' + [esc(S.display || (S.town ? S.town + ', MA' : '')), S.utility && S.utility.name ? esc(S.utility.name) : '', S.match === 'manual_unverified' ? 'address not yet verified' : ''].filter(Boolean).join(' · ') + '</p>' +
      (S.geoAuto ? '<p class="geo-auto">' + ico('locate') + '<span>Found from your location. <button type="button" class="lnk" id="chg-geo">Not your address? Change</button></span></p>' : '') + listHtml +
      '<p class="fine">Not guaranteed until the program confirms it. Sending this form doesn\u2019t start interconnection or enrollment.</p>' +
      '<div class="row1"><button type="button" class="btn ghost" id="chg">Change address</button><button type="button" class="btn primary cta-main" id="go2">Continue</button></div></div>';
    top.hidden = false;
    var chg = function () { ['property_ref', 'display', 'town', 'utility', 'match', 'inc', 'geoAuto'].forEach(function (k) { delete S[k]; }); save(); picked = null; render(); $('#addr').focus(); };
    $('#chg').addEventListener('click', chg);
    if ($('#chg-geo')) $('#chg-geo').addEventListener('click', function () { S.addrText = ''; chg(); var a = $('#addr'); if (a) a.value = ''; });
    $('#go2').addEventListener('click', function () { S.max = Math.max(S.max, 2); go(2); });
  }
  function busy(btn, on) { if (!btn) return; btn.setAttribute('aria-busy', on ? 'true' : 'false'); btn.disabled = !!on; }

  /* GPS: every state is announced in #geo-msg (live region) and shown as text, never by color alone. */
  function geo(tone, text) { var m = $('#geo-msg'); if (!m) return; m.hidden = false; m.dataset.tone = tone; m.innerHTML = ico(tone === 'ok' ? 'check' : tone === 'warn' ? 'warn' : 'locate') + '<span>' + esc(text) + '</span>'; }
  function locate() {
    var b = $('#geo');
    if (!('geolocation' in navigator)) return geo('warn', 'Location isn\u2019t available in this browser. Type your address instead.');
    busy(b, true); geo('busy', 'Finding your location\u2026');
    if (navigator.permissions && navigator.permissions.query) {
      navigator.permissions.query({name: 'geolocation'}).then(function (p) { if (p.state === 'prompt') geo('busy', 'We use your location once, only to find your address. Your browser will ask: choose Allow to continue.'); }).catch(function () {});
    }
    var t0 = Date.now();
    var done = function (fn) { var d = Math.max(0, 700 - (Date.now() - t0)); setTimeout(function () { busy(b, false); fn(); }, d); };
    try {
      navigator.geolocation.getCurrentPosition(function (pos) {
        geo('busy', 'Location found. Looking up the address\u2026');
        API.call('/address/reverse', {lat: pos.coords.latitude, lon: pos.coords.longitude, accuracy_m: Math.round(pos.coords.accuracy || 0)}, {timeout: 6000}).then(function (r) {
          done(function () {
            if (r.outside_ma) return geo('warn', 'That location looks outside Massachusetts. Type your home address instead.');
            var c = (r.candidates || [])[0];
            if (!c) return geo('warn', 'We couldn\u2019t find an address at your location. Type it instead.');
            lastList = r.candidates; choose(0);
            // Precise fix and one exact address: confirm it for them (owner, Dec 20), with a one-tap way to change it.
            if (r.candidates.length === 1 && c.precision === 'address' && c.candidate_ref && (pos.coords.accuracy || 999) <= 50) {
              geo('ok', 'Found ' + c.line1 + ', ' + c.town + '. Checking your incentives\u2026');
              S.geoAuto = true; save();
              return confirmAddr({candidate_ref: c.candidate_ref});
            }
            geo('ok', 'Found ' + c.line1 + ', ' + c.town + '. Check it, then tap Check My Incentives.');
          });
        }, function () { done(function () { geo('warn', 'We found your location but couldn\u2019t look up the address. Type it instead.'); }); });
      }, function (e) {
        done(function () {
          if (e.code === 1) geo('warn', 'Location is turned off for this site in your browser. Type your address above instead.');
          else if (e.code === 3) geo('warn', 'Finding your location took too long. Try again, or type your address.');
          else geo('warn', 'Your location isn\u2019t available right now. Type your address instead.');
        });
      }, {enableHighAccuracy: true, timeout: 12000, maximumAge: 60000});
    } catch (e) { done(function () { geo('warn', 'Your location isn\u2019t available right now. Type your address instead.'); }); }
  }

  /* ------------------------------------------------------------------ step 2: loads (shared with block 02) */
  function toggles() {
    return '<ul class="tgs" aria-label="What should stay on">' + (CFG.loads || []).map(function (l) {
      /* Audit Dec 20: city pages have no #protect block, so the tile is built from config when there is none to copy. */
      var src = document.querySelector('#protect .tg[data-load="' + l[0] + '"]');
      if (src) return '<li>' + src.outerHTML + '</li>';
      return '<li><button type="button" class="tg" data-load="' + l[0] + '" aria-pressed="false">' + ico(l[2] || 'check') + '<span class="tg-l">' + esc(l[1]) + '</span><span class="tg-s" aria-hidden="true"><svg class="ic ck"><use href="#i-check"/></svg></span></button></li>';
    }).join('') + '</ul>';
  }
  function r2() {
    var d = S.details;
    var extra = '';
    if (S.loads.indexOf('heating_cooling') >= 0) extra += fs('What heats your home?', opts('heat', [['gas_forced_air', 'Gas, forced air', 'flame'], ['gas_boiler', 'Gas or oil boiler', 'boiler'], ['oil', 'Oil furnace', 'furnace'], ['heat_pump', 'Heat pump', 'heat-pump'], ['electric_baseboard', 'Electric baseboard', 'baseboard'], ['unknown', 'I\u2019m not sure', 'unsure']], d.heat));
    if (S.loads.indexOf('well_pump') >= 0) extra += fs('Well pump size, if you know it', opts('well', [['small', 'Under 1 HP', 'pump-s'], ['large', '1 HP or more', 'pump-l'], ['unknown', 'I\u2019m not sure', 'unsure']], d.well));
    if (S.loads.indexOf('ev') >= 0) extra += fs('EV charging during an outage', opts('ev', [['overnight_only', 'Some charging overnight', 'moon'], ['full', 'Normal charging', 'bolt'], ['unknown', 'I\u2019m not sure', 'unsure']], d.ev));
    if (S.loads.indexOf('medical') >= 0) extra += '<p class="msg warn">' + ($('#protect .pr-med') ? $('#protect .pr-med').innerHTML : ico('medical') + '<span>' + esc(CFG.medical || '') + '</span>') + '</p>';   // same component as the page (Dot, S02)
    body.innerHTML = '<div class="st" data-step="2"><h3>What should stay on?</h3><p class="tg-count" aria-live="polite"></p>' + toggles() + extra + '</div>';
    syncToggles();
  }
  function collect2() { var d = S.details; ['heat', 'well', 'ev'].forEach(function (k) { var v = val(k); if (v) d[k] = v; }); save(); }
  function setLoad(id, on, inForm) {
    var i = S.loads.indexOf(id);
    if (on && i < 0) S.loads.push(id); if (!on && i >= 0) S.loads.splice(i, 1);
    save(); syncToggles();
    if (S.step === 2 && !S.receipt) { collect2(); r2(); if (inForm) { var b = body.querySelector('.tg[data-load="' + id + '"]'); if (b) b.focus(); } }
  }
  function syncToggles() {
    $$('.tg[data-load]').forEach(function (b) { b.setAttribute('aria-pressed', S.loads.indexOf(b.dataset.load) >= 0 ? 'true' : 'false'); });
    var t = S.loads.length ? S.loads.length + ' selected: ' + S.loads.map(function (k) { return LOADNAME[k]; }).join(', ') + '.' : 'Nothing selected yet.';
    $$('.tg-count').forEach(function (p) { p.textContent = t; });
    $$('[data-med]').forEach(function (p) { p.hidden = S.loads.indexOf('medical') < 0; });   // safety message at the point of selection
  }
  document.addEventListener('click', function (e) { var b = e.target.closest('.tg[data-load]'); if (b) setLoad(b.dataset.load, b.getAttribute('aria-pressed') !== 'true', body.contains(b)); });

  /* ------------------------------------------------------------------ step 3: home */
  function r3() {
    var h = S.home, askHeat = S.loads.indexOf('heating_cooling') < 0;
    body.innerHTML = '<div class="st" data-step="3"><h3>About your home</h3><p class="hint">Answer what you know. \u201cI\u2019m not sure\u201d is always fine.</p>' +
      fs('How long should backup last?', opts('hours', [['overnight', 'Overnight', 'moon'], ['1_day', 'About a day', 'sun'], ['2_3_days', '2 to 3 days', 'calendar'], ['unknown', 'I\u2019m not sure', 'unsure']], h.hours)) +
      fs('What matters most?', opts('prio', [['essentials', 'The essentials', 'tier-1'], ['most', 'Most of the home', 'tier-2'], ['whole', 'The whole home', 'tier-3'], ['unknown', 'I\u2019m not sure', 'unsure']], h.prio)) +
      fs('Do you own this home?', opts('own', [['yes', 'I own it', 'key'], ['no', 'I rent', 'door']], S.own)) + '<p class="msg" id="own-note"' + (S.own === 'no' ? '' : ' hidden') + '>' + ico('info') + '<span>The property owner needs to approve a battery. You can still continue, and we\u2019ll explain what the owner needs.</span></p>' +
      fs('Home type', opts('htype', [['single_family', 'Single-family', 'home'], ['multi', 'Multi-family', 'building'], ['condo', 'Condo or town\u00ADhouse', 'townhouse'], ['unknown', 'I\u2019m not sure', 'unsure']], h.type)) +
      (askHeat ? fs('Heating', opts('hheat', [['gas', 'Gas', 'flame'], ['oil', 'Oil or propane', 'drop'], ['heat_pump', 'Heat pump', 'heat-pump'], ['electric', 'Electric', 'baseboard'], ['unknown', 'I\u2019m not sure', 'unsure']], h.heat)) : '') +
      fs('Cooling', opts('cool', [['central', 'Central air', 'snow'], ['heat_pump', 'Heat pump', 'heat-pump'], ['window', 'Window units', 'window-ac'], ['none', 'None', 'none'], ['unknown', 'I\u2019m not sure', 'unsure']], h.cool)) +
      '<details class="more"' + (h.amps || (h.big && h.big.length) ? ' open' : '') + '><summary>' + ico('plus') + '<span>Electrical panel and large equipment</span><em>Optional</em></summary>' +
      fs('Main electrical panel', opts('amps', [['100', '100 amps', 'g-1'], ['150', '150 amps', 'g-2'], ['200', '200 amps', 'g-3'], ['unknown', 'I\u2019m not sure', 'unsure']], h.amps) + '<p class="hint">Only if you already know. Please don\u2019t open electrical equipment to check.</p>') +
      fs('Other large equipment', opts('big', [['range', 'Electric range', 'range'], ['dryer', 'Electric dryer', 'dryer'], ['water_heater', 'Electric water heater', 'water-heater'], ['pool', 'Pool or spa pump', 'pool']], h.big, 'checkbox')) +
      '</details></div>';
  }
  function collect3() { S.own = val('own') || S.own; var h = S.home; h.type = val('htype') || h.type; h.heat = val('hheat') || h.heat; h.cool = val('cool') || h.cool; h.amps = val('amps') || h.amps; h.big = vals('big'); h.hours = val('hours') || h.hours; h.prio = val('prio') || h.prio; save(); }

  body.addEventListener('change', function (ev) { if (ev.target && ev.target.name === 'own') { var n = $('#own-note'); if (n) n.hidden = ev.target.value !== 'no'; } });

  /* ------------------------------------------------------------------ step 4: solar */
  function r4() {
    var s = S.solar, hint = !s.status && S.roof && S.roof.solar_detected;
    if (hint) s.status = 'existing';
    body.innerHTML = '<div class="st" data-step="4"><h3>Solar</h3>' + (hint ? '<p class="msg" id="roof-note">' + ico('info') + '<span>Aerial imagery suggests solar panels on this roof. Please confirm or change your answer.<small class="attr">Includes data from Google Maps</small></span></p>' : '') + fs('Do you have solar panels?', opts('sol', [['existing', 'Yes, I have solar', 'panel'], ['planned', 'I\u2019m planning solar', 'clipboard'], ['none', 'No solar', 'sun-off']], s.status), 'f-sol') +
      '<div id="sol-more"></div></div>';
    var more = function () {
      var v = val('sol') || s.status, m = $('#sol-more');
      m.innerHTML = v === 'existing' ? fs('Solar inverter brand', opts('inv', [['enphase', 'Enphase', 'inverter'], ['tesla', 'Tesla', 'inverter'], ['other', 'Another brand', 'inverter'], ['unknown', 'I\u2019m not sure', 'unsure']], s.inverter)) +
        '<div class="q"><label class="lbl" for="kwdc">System size in kW, if you know it</label><input id="kwdc" name="kwdc" type="number" inputmode="decimal" min="0" max="50" step="0.1" value="' + (s.kw_dc || '') + '"><p class="hint nb">Leave it blank if you\u2019re not sure.</p></div>' : '';
    };
    $('#f-sol').addEventListener('change', more); more();
  }
  function collect4() { var s = S.solar; s.status = val('sol') || s.status;
    if (s.status !== 'existing') { delete s.inverter; s.kw_dc = null; save(); return; }
    s.inverter = val('inv') || s.inverter; var k = $('#kwdc');
    if (k) { var v = parseFloat(k.value); s.kw_dc = isFinite(v) && v > 0 && v <= 50 ? Math.round(v * 100) / 100 : null; }
    save(); }

  /* ------------------------------------------------------------------ step 5: sizing (Codex only) */
  var seq5 = 0, seq6 = 0;
  function r5() {
    body.innerHTML = '<div class="st" data-step="5"><h3>Your backup estimate</h3><p class="hint" data-focus>Calculating from your answers\u2026</p></div>';
    var my = ++seq5, DK = {heat: 'heating_cooling', well: 'well_pump', ev: 'ev'}, det = {};
    Object.keys(S.details || {}).forEach(function (k) { if (!DK[k] || S.loads.indexOf(DK[k]) >= 0) det[k] = S.details[k]; });
    var sol = S.solar.status === 'existing' ? S.solar : {status: S.solar.status};
    var req = {property_ref: S.property_ref, loads: {selected: S.loads.slice(), details: det}, home: S.home, solar: sol};
    API.call('/sizing', req, {timeout: 10000}).then(function (z) {
      if (my !== seq5) return;
      S.sizing = z; S.sizing_ref = z.sizing_ref; save();
      if (S.step !== 5) return;
      var rt = z.runtime_hours || {};
      var rows = [['Power to run your loads together', range(z.kw, 'kW')], ['Stored energy needed', range(z.kwh_required, 'kWh')], ['Runtime without solar', range(rt.no_solar, 'hours')]];
      var solar = rt.with_solar ? '<h4 class="h3 res-sh">' + ico('sun') + 'With your solar</h4><dl class="res res-s"><div><dt>Runtime with solar</dt><dd>' + range(rt.with_solar, 'hours') + '</dd></div></dl><p class="hint">' + esc(rt.with_solar.basis || '') + '</p>' : '';
      body.innerHTML = '<div class="st" data-step="5">' + (CFG.mode === 'fixture' ? '<span class="syn">SYNTHETIC RESULT</span>' : '') + '<h3>Your backup estimate</h3>' +
        (z.status === 'professional_review' ? msg('warn', ico('info') + '<span>Your home needs a professional review before we can size it.</span>') : '') +
        '<dl class="res res-t">' + rows.map(function (r, i) { return '<div>' + ico(['bolt', 'battery', 'clock'][i]) + '<dt>' + r[0] + '</dt><dd>' + r[1] + '</dd></div>'; }).join('') + '</dl>' + solar +
        (z.supported_loads && z.supported_loads.length ? '<p class="fine"><strong>Supported:</strong> ' + z.supported_loads.map(function (k) { return esc(LOADNAME[k] || k); }).join(', ') + '.</p>' : '') +
        (z.conditional_loads || []).map(function (c) { return msg('warn', ico('info') + '<span><strong>' + esc(LOADNAME[c.load] || c.load) + ':</strong> ' + esc(c.reason) + '</span>'); }).join('') +
        (z.review_flags || []).map(function (f) { return msg('warn', ico('warn') + '<span>' + esc(f) + '</span>'); }).join('') +
        '<p class="fine">' + (z.assumptions || []).map(esc).join(' ') + ' Estimates, not guarantees.</p></div>';
      S.max = Math.max(S.max, 6); save(); ready(true);
    }, function (e) {
      if (my !== seq5 || S.step !== 5) return;
      body.innerHTML = '<div class="st" data-step="5"><h3>Your backup estimate</h3>' + msg('err', ico('warn') + '<span>' + esc(e.message) + ' Your answers are saved.</span>') + '<button type="button" class="btn ghost" id="retry5" style="width:100%;margin-top:10px">Try again</button></div>';
      $('#retry5').addEventListener('click', r5);
    });
  }

  /* ------------------------------------------------------------------ step 6: options + contact + receipt */
  function r6() {
    if (S.receipt) return receipt(S.receipt);
    body.innerHTML = '<div class="st" data-step="6"><h3>Your options</h3><p class="hint" data-focus>Checking your options\u2026</p></div>';
    var my = ++seq6;
    API.call('/recommendations', {sizing_ref: S.sizing_ref}, {timeout: 10000}).then(function (r) {
      if (my !== seq6) return;
      S.reco_ref = r.reco_ref; save();
      if (S.step !== 6) return;
      var list = (r.options || []).slice(0, 3);
      var cards = list.map(function (o, k) {
        var comp = o.components.map(function (c) { return c.qty + ' \u00d7 ' + esc((r.names || {})[c.model_id] || c.model_id); }).join(', ');
        return '<li><label class="opt cfg-o"><input type="radio" name="opt" value="' + o.option_id + '"' + (S.chosen === o.option_id ? ' checked' : '') + '><span class="cfg-c">' + ico('tier-' + (k + 1)) +
          '<span class="cfg-b"><span class="cfg-h"><strong>' + esc(o.title) + '</strong><span class="cfg-k">' + o.usable_kwh + ' kWh usable · ' + o.continuous_kw_ac + ' kW</span></span>' +
          '<span class="cfg-p">' + comp + '</span><em>' + esc(o.why) + '</em></span></span></label></li>';
      }).join('');
      body.innerHTML = '<div class="st" data-step="6">' + (CFG.mode === 'fixture' ? '<span class="syn">SYNTHETIC RESULT</span>' : '') + '<h3>Your options</h3>' +
        (list.length < 3 ? msg('', ico('info') + '<span>Fewer than three systems fit your home as described. We\u2019ll explain why in your review.</span>') : '') +
        fs('Choose one to discuss (optional)', '<ul class="cfgs">' + cards + '</ul>') +
        '<h3 class="h3 wz-sub">How should we reach you?</h3>' + contactFields() + '</div>';
      ready(true); refill();
    }, function (e) {
      if (my !== seq6 || S.step !== 6) return;
      ready(false);
      body.innerHTML = '<div class="st" data-step="6"><h3>Your options</h3>' + msg('err', ico('warn') + '<span>' + esc(e.message) + '</span>') + '<button type="button" class="btn ghost" id="retry6" style="width:100%;margin-top:10px">Try again</button></div>';
      $('#retry6').addEventListener('click', r6);
    });
  }
  function contactFields() {
    return '<div class="nx"><p class="nx-h">What happens next</p><ol><li>Our local team reviews your answers.</li><li>We contact you, the way you chose, to plan a site visit.</li><li>After the visit, you get a written quote. You decide from there.</li></ol></div>' +
        '<div class="q"><label class="lbl" for="fn">First name</label><input id="fn" name="first_name" type="text" autocomplete="given-name" required></div>' +
        '<div class="q-row"><div class="q"><label class="lbl" for="ph">Mobile phone</label><input id="ph" name="mobile" type="tel" autocomplete="tel-national" inputmode="tel" required></div>' +
        '<div class="q"><label class="lbl" for="em">Email <span class="opt-t">optional</span></label><input id="em" name="email" type="email" autocomplete="email" inputmode="email" maxlength="120" aria-describedby="em-h"><p class="hint" id="em-h">Used only for this request.</p></div></div>' +
        fs('Preferred response', opts('pref', [['call', 'Call me', 'phone'], ['text', 'Text me', 'text']], CONTACT.pref || 'call')) +
        fs('Best time', opts('cb', [['asap', 'Right away', 'bolt'], ['morning', 'Morning', 'sunrise'], ['afternoon', 'Afternoon', 'sun'], ['evening', 'Evening', 'moon']], CONTACT.cb || 'asap')) +
        '<label class="chk"><input type="checkbox" name="auth" id="auth" required> <span>I ask UtiliWatt to contact me about my home battery plan at the number above. Required.</span></label>' +
        '<label class="chk"><input type="checkbox" name="auto" id="auto"> <span>Optional: UtiliWatt may also send automated calls and texts about my plan. Consent isn\u2019t required to buy anything. Message frequency varies. Message and data rates may apply. Reply HELP for help, STOP to opt out.</span></label>' +
        '<p class="fine">When you confirm an address, we review public property records and use data providers, including a contact data provider, as our <a href="' + CFG.root + 'privacy-policy.html">Privacy Policy</a> explains. <a href="' + CFG.root + 'terms.html">Terms</a>. Prefer not to use the form? <a href="tel:' + CFG.contact.tel + '">Call</a>, <a href="sms:' + CFG.contact.tel + '">text</a> or <a href="mailto:' + CFG.contact.email + '">email us</a>.</p>' +
        '<div id="send-err"></div>';
  }
  function refill() { if (CONTACT.fn || CONTACT.ph || CONTACT.em) { $('#fn').value = CONTACT.fn; $('#ph').value = CONTACT.ph || ''; if ($('#em')) $('#em').value = CONTACT.em || ''; $('#auth').checked = !!CONTACT.auth; $('#auto').checked = !!CONTACT.auto; } }
  function rContact() {   // short flow, step 5
    if (S.receipt) return receipt(S.receipt);
    body.innerHTML = '<div class="st" data-step="5"><h3>How should we reach you?</h3>' + contactFields() + '</div>';
    ready(true); refill();
  }
  var idemKey = null, sending = false;
  function send() {
    if (sending) return;
    var fn = $('#fn'), ph = $('#ph'), em = $('#em'), auth = $('#auth');
    if (!fn || !ph || !auth) return;
    CONTACT = {fn: fn.value.trim(), ph: ph.value.trim(), em: em ? em.value.trim() : '', pref: val('pref'), cb: val('cb'), auth: auth.checked, auto: $('#auto').checked};
    S.chosen = val('opt'); save();
    var bad = [];
    $$('.f-err', body).forEach(function (x) { x.remove(); }); [fn, ph, auth].concat(em ? [em] : []).forEach(function (x) { x.removeAttribute('aria-invalid'); x.removeAttribute('aria-describedby'); }); if (em) em.setAttribute('aria-describedby', 'em-h');
    if (!CONTACT.fn) { fn.setAttribute('aria-invalid', 'true'); bad.push([fn, 'Enter your first name.']); }
    if (CONTACT.ph.replace(/\D/g, '').replace(/^1/, '').length !== 10) { ph.setAttribute('aria-invalid', 'true'); bad.push([ph, 'Enter a 10-digit US mobile number.']); }
    if (CONTACT.em && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(CONTACT.em)) { em.setAttribute('aria-invalid', 'true'); bad.push([em, 'Check the email address, or leave it empty.']); }
    if (!CONTACT.auth) { auth.setAttribute('aria-invalid', 'true'); bad.push([auth, 'Check the box so we may contact you.']); }
    if (bad.length) { bad.forEach(function (b) { var p = document.createElement('p'), id = b[0].id + '-err', at = b[0].closest('.chk') || b[0]; p.className = 'f-err'; p.id = id; p.textContent = b[1]; at.insertAdjacentElement('afterend', p); b[0].setAttribute('aria-describedby', id); }); say(bad.length === 1 ? bad[0][1] : bad.length + ' answers are missing or need a check.'); bad[0][0].focus({preventScroll: true}); (bad[0][0].closest('.q, .chk') || bad[0][0]).scrollIntoView({block: 'center'}); return; }
    idemKey = idemKey || uuid();   // one key per request: retries and double taps replay, never duplicate
    var btn = nav.querySelector('[data-act=next]'); sending = true; busy(btn, true); say('Sending your request\u2026');
    var req = SHORT ? {property_ref: S.property_ref, answers: answers()} : {property_ref: S.property_ref, sizing_ref: S.sizing_ref, reco_ref: S.reco_ref, selected_option_id: S.chosen,
      contact: {first_name: CONTACT.fn, mobile: CONTACT.ph, email: CONTACT.em || undefined, response_preference: CONTACT.pref, callback: CONTACT.cb},
      authorization: {request_contact: true, text_shown: auth.parentNode.textContent.trim(), version: 'REQ-1'},
      consent_automated: {granted: CONTACT.auto, text_shown: $('#auto').parentNode.textContent.trim(), version: 'AUTO-2'}, page: location.pathname};
    if (SHORT) { req.contact = {first_name: CONTACT.fn, mobile: CONTACT.ph, email: CONTACT.em || undefined, response_preference: CONTACT.pref, callback: CONTACT.cb};
      req.authorization = {request_contact: true, text_shown: auth.parentNode.textContent.trim(), version: 'REQ-1'};
      req.consent_automated = {granted: CONTACT.auto, text_shown: $('#auto').parentNode.textContent.trim(), version: 'AUTO-2'}; req.page = location.pathname; }
    var hpi = $('#uw-cw'); req.company_website = hpi ? hpi.value : '';   // hidden bot trap: people never see it, so it stays empty
    API.call('/leads', req, {idem: idemKey, timeout: 12000}).then(function (r) {
      sending = false; busy(btn, false);
      if (!r.receipt_id || (r._status !== 201 && r._status !== 200)) throw Object.assign(new Error('We couldn\u2019t confirm your request was saved.'), {retryable: true});
      S.receipt = {id: r.receipt_id, at: r.accepted_at, notification: r.notification}; save();
      var snap = doneSummary(); CONTACT = {}; idemKey = null; say(''); receipt(S.receipt); showDone(S.receipt, snap);   // the receipt replaces the sending notice
    }).catch(function (e) {
      sending = false; busy(btn, false);
      var em = (e.code === 'TIMEOUT' || /confirm/i.test(e.message || '')) ? 'We couldn\u2019t confirm your request.' : (e.message || 'Your request didn\u2019t go through.');
      $('#send-err').innerHTML = msg('err', ico('warn') + '<span>' + esc(em) + ' Please retry or call us.</span>') +
        '<div class="alt-acts"><button type="button" class="btn primary" id="retry-send">Retry</button><a class="btn ghost" href="tel:' + CFG.contact.tel + '">Call</a><a class="btn ghost" href="sms:' + CFG.contact.tel + '">Text</a></div>' +
        '<p class="hint"><a href="mailto:' + CFG.contact.email + '">Email ' + CFG.contact.email + '</a></p>'; var rb = $('#retry-send'); if (rb) rb.focus();
      $('#retry-send').addEventListener('click', send);
      say('Your request didn\u2019t go through. Retry, call, text or email.');
    });
  }
  function answers() {   // short flow: what the homeowner told us, for the site visit (same shapes as the sizing request)
    var DK = {heat: 'heating_cooling', well: 'well_pump', ev: 'ev'}, det = {};
    Object.keys(S.details || {}).forEach(function (k) { if (!DK[k] || S.loads.indexOf(DK[k]) >= 0) det[k] = S.details[k]; });
    return {own: S.own || null, loads: {selected: S.loads.slice(), details: det}, home: S.home, solar: S.solar.status === 'existing' ? S.solar : {status: S.solar.status}};
  }
  function receipt(r) {
    $$('li', prog).forEach(function (li) { li.className = 'done'; li.firstChild.innerHTML = ico('check'); li.removeAttribute('aria-current'); }); stepTxt.textContent = 'Request received';
    nav.hidden = true;
    var note = r.notification === 'sent' ? 'Our team has been notified.' : 'Your request is saved. Our team will be notified shortly.';
    body.innerHTML = '<div class="st receipt" data-step="6">' + (CFG.mode === 'fixture' ? '<span class="syn">SYNTHETIC RECEIPT · no real request was sent</span>' : '') +
      '<span class="ok-b">' + ico('check') + '</span><h3>Request received</h3><p>Reference <strong>' + esc(r.id) + '</strong>. ' + esc(note) + '</p>' +
      '<p class="hint">We\u2019ll reach out as you asked. Questions now? Call or text ' + esc(CFG.contact.txt) + '.</p>' +
      '<button type="button" class="btn ghost" data-restart style="width:100%;margin-top:14px">Start over</button></div>';
  }

  /* Success window (owner, Dec 20): a calm, professional confirmation with what the homeowner told us and what happens next. */
  function doneSummary() {
    var L = {}; (CFG.loads || []).forEach(function (l) { L[l[0]] = l[1]; });
    var M = {overnight: 'Overnight', '1_day': 'About a day', '2_3_days': '2 to 3 days', essentials: 'The essentials', most: 'Most of the home', whole: 'The whole home',
      single_family: 'Single-family', multi: 'Multi-family', condo: 'Condo or townhouse', existing: 'Has solar', planned: 'Planning solar', none: 'No solar',
      call: 'Call', text: 'Text', asap: 'Right away', morning: 'Morning', afternoon: 'Afternoon', evening: 'Evening', yes: 'Owns the home', no: 'Rents', unknown: 'Not sure yet', not_sure: 'Not sure yet'};
    var h = S.home || {}, rows = [];
    function add(k, v) { if (v) rows.push([k, v]); }
    add('Address', S.display || S.addrText);
    add('Keep on', (S.loads || []).map(function (x) { return L[x] || x; }).join(', '));
    add('Backup', M[h.hours]); add('Priority', M[h.prio]);
    add('Home', [M[h.type], M[S.own]].filter(Boolean).join(' \u00b7 '));
    add('Solar', M[(S.solar || {}).status]);
    add('Contact', [CONTACT.fn, M[CONTACT.pref], M[CONTACT.cb]].filter(Boolean).join(' \u00b7 '));
    return {rows: rows, email: CONTACT.em || '', name: CONTACT.fn || ''};
  }
  function showDone(r, snap) {
    var old = $('#done'); if (old) old.remove();
    var last = document.activeElement, d = document.createElement('div');
    d.id = 'done'; d.className = 'dn'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true'); d.setAttribute('aria-labelledby', 'dn-h');
    d.innerHTML = '<div class="dn-bg" data-dn-x></div><div class="dn-c" tabindex="-1">' +
      '<svg class="dn-ok" viewBox="0 0 64 64" aria-hidden="true"><circle class="dn-r" cx="32" cy="32" r="29"/><path class="dn-t" d="M20 33l8 8 16-17"/></svg>' +
      '<h2 id="dn-h">Request received</h2>' +
      '<p class="dn-ref">Reference <strong>' + esc(r.id) + '</strong></p>' +
      '<p class="dn-lead">Thank you' + (snap.name ? ', ' + esc(snap.name) : '') + '. Our local team ' + (r.notification === 'sent' ? 'has your request' : 'will have your request shortly') + ' and will reach out the way you chose.' +
      (snap.email ? ' A confirmation copy will be sent to <strong>' + esc(snap.email) + '</strong>.' : '') + '</p>' +
      '<dl class="dn-s">' + snap.rows.map(function (x) { return '<div><dt>' + esc(x[0]) + '</dt><dd>' + esc(x[1]) + '</dd></div>'; }).join('') + '</dl>' +
      '<ol class="dn-n"><li><b>1</b><span>We review your answers.</span></li><li><b>2</b><span>We contact you to plan a site visit.</span></li><li><b>3</b><span>You get a written quote. You decide.</span></li></ol>' +
      '<div class="dn-a"><button type="button" class="btn primary" data-dn-x>Done</button><a class="btn ghost" href="tel:' + CFG.contact.tel + '">' + ico('phone') + '<span>' + esc(CFG.contact.txt) + '</span></a></div>' +
      '<button type="button" class="dn-x" data-dn-x aria-label="Close">' + ico('close') + '</button></div>';
    document.body.appendChild(d); document.documentElement.classList.add('dn-open');
    requestAnimationFrame(function () { d.classList.add('in'); });
    var c = d.querySelector('.dn-c'); c.focus();
    function close() { d.classList.remove('in'); document.documentElement.classList.remove('dn-open'); setTimeout(function () { d.remove(); }, 220); var t = $('#wz-body h3') || last; if (t && t.focus) { t.setAttribute('tabindex', '-1'); t.focus(); } }
    d.addEventListener('click', function (e) { if (e.target.closest('[data-dn-x]')) close(); });
    d.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') return close();
      if (e.key !== 'Tab') return;
      var f = $$('button, a[href]', d); if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    });
  }

  /* ------------------------------------------------------------------ form submit / back */
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var n = S.step;
    if (n === 1) return S.property_ref ? go(2) : submit1();
    if (n === 2) { if (!S.loads.length) { say('Choose at least one thing to keep on.'); var f = body.querySelector('.tg'); if (f) f.focus(); return; } collect2(); S.max = Math.max(S.max, 3); return go(3); }
    if (n === 3) { collect3(); S.max = Math.max(S.max, 4); return go(4); }
    if (n === 4) { collect4(); if (!S.solar.status) { say('Choose one solar option.'); var r0 = body.querySelector('input[name=sol]'); if (r0) r0.focus(); return; } S.max = Math.max(S.max, 5); delete S.sizing_ref; return go(5); }
    if (SHORT && n === 5) return send();
    if (n === 5) { if (!S.sizing_ref) { say('Your estimate isn\u2019t ready yet.'); return; } return go(6); }
    if (n === 6) return send();
  });
  nav.querySelector('[data-act=back]').addEventListener('click', function () {
    if (S.step === 2) collect2(); if (S.step === 3) collect3(); if (S.step === 4) collect4();
    if ($('#fn')) { var em0 = $('#em'); CONTACT = {fn: $('#fn').value.trim(), ph: $('#ph').value.trim(), em: em0 ? em0.value.trim() : '', pref: val('pref'), cb: val('cb'), auth: $('#auth').checked, auto: $('#auto').checked}; }   // audit: Back keeps what was typed
    go(S.step - 1);
  });

  /* ------------------------------------------------------------------ CTAs return to the current step */
  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-cta]'); if (!a) return;
    e.preventDefault(); closeMenu();
    if (a.dataset.prio) {   // a backup level card presets "What matters most?" (step 3); nothing else changes
      S.home.prio = a.dataset.prio; save(); lvMark();
      var pr = body.querySelector('input[name="prio"][value="' + a.dataset.prio + '"]'); if (pr) pr.checked = true;
    }
    var wz = $('#check'); wz.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start'});
    var f = S.step === 1 && !S.property_ref ? $('#addr') : body.querySelector('h3');
    if (f) { if (f.tagName === 'H3') f.setAttribute('tabindex', '-1'); setTimeout(function () { f.focus({preventScroll: true}); }, 350); }
  });

  function lvMark() { $$('.lv-go[data-prio]').forEach(function (g) { var on = S.home.prio === g.dataset.prio; g.closest('.lv').classList.toggle('sel', on); if (on) g.setAttribute('aria-current', 'true'); else g.removeAttribute('aria-current'); }); }
  lvMark();
  document.addEventListener('change', function (e) { if (e.target.name === 'prio') { S.home.prio = e.target.value; lvMark(); } });
  body.addEventListener('change', function (e) { if (e.target.matches('input[type=radio],input[type=checkbox],#kwdc') && [2, 3, 4].indexOf(S.step) >= 0) collectCur(); });
  body.addEventListener('input', function (e) { if (e.target.id === 'kwdc' && S.step === 4) collectCur(); });

  /* ------------------------------------------------------------------ start over (confirmed) */
  var dlg = $('#dlg-restart'), dlgFrom = null;
  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-restart]')) { closeMenu(); if (!S.property_ref && !S.loads.length && !S.addrText && S.step === 1 && !S.receipt) { $('#check').scrollIntoView(); var a0 = $('#addr'); if (a0) a0.focus(); return; } dlgFrom = document.activeElement; openDlg(); }
    var d = e.target.closest('[data-dlg]'); if (!d) return;
    setDlg(false);
    if (d.dataset.dlg === 'yes') {
      try { sessionStorage.removeItem(KEY); } catch (x) {}
      S = fresh(); CONTACT = {}; idemKey = null; picked = null; save(); syncToggles(); lvMark();
      history.replaceState({uwStep: 1}, '', location.pathname + location.search);
      render(); $('#check').scrollIntoView(); $('#addr').focus(); say('Started over. Your answers were cleared.');
    } else if (dlgFrom) dlgFrom.focus();
  });
  /* GG retest: the dialog closes on backdrop tap, Back/hash change, rotation and Escape, wherever focus is.
     While it is open the page behind is inert, so focus cannot leave it. */
  var dlgBg = $$('#hd, #menu, #main, .ft, .bbar');
  function setDlg(open) { dlg.hidden = !open; dlgBg.forEach(function (n) { if (open) n.setAttribute('inert', ''); else n.removeAttribute('inert'); }); }
  function openDlg() { setDlg(true); dlg.querySelector('[data-dlg=no]').focus(); }
  function closeDlg(restore) { if (dlg.hidden) return; setDlg(false); if (restore && dlgFrom && document.contains(dlgFrom)) dlgFrom.focus(); }
  dlg.addEventListener('click', function (e) { if (e.target === dlg) closeDlg(true); });          // backdrop tap
  window.addEventListener('keydown', function (e) { if ((e.key === 'Escape' || e.key === 'Esc') && !dlg.hidden) { e.preventDefault(); closeDlg(true); } }, true);  // capture: Escape wherever focus is
  document.addEventListener('focusin', function (e) { if (!dlg.hidden && !dlg.contains(e.target)) dlg.querySelector('[data-dlg=no]').focus(); });
  window.addEventListener('hashchange', function () { closeDlg(false); });
  window.addEventListener('popstate', function () { closeDlg(false); }, true);                   // Back button
  var dlgOri = window.matchMedia && matchMedia('(orientation: portrait)');
  if (dlgOri) { if (dlgOri.addEventListener) dlgOri.addEventListener('change', function () { closeDlg(false); }); else if (dlgOri.addListener) dlgOri.addListener(function () { closeDlg(false); }); }
  window.addEventListener('orientationchange', function () { closeDlg(false); });                // rotation
  window.addEventListener('pageshow', function (e) { if (e.persisted) { closeDlg(false); closeMenu(false); } });  // bfcache restore
  dlg.addEventListener('keydown', function (e) {
    if (e.key === 'Tab') { var b = $$('button', dlg); var i = b.indexOf(document.activeElement); if (e.shiftKey && i === 0) { e.preventDefault(); b[b.length - 1].focus(); } else if (!e.shiftKey && i === b.length - 1) { e.preventDefault(); b[0].focus(); } }
  });

  /* ------------------------------------------------------------------ menu */
  var mb = $('#menu-b'), menu = $('#menu');
  function closeMenu(restore) { if (menu.hidden) return; menu.hidden = true; inertBg(false); mb.setAttribute('aria-expanded', 'false'); mb.querySelector('span').textContent = 'Menu'; if (restore) mb.focus(); }
  function inertBg(on) { $$('body > *').forEach(function (el) { if (!el.contains(menu) && el.tagName !== 'SCRIPT') { if (on) el.setAttribute('inert', ''); else el.removeAttribute('inert'); } }); }
  mb.addEventListener('click', function () { var open = menu.hidden; menu.hidden = !open; inertBg(open); mb.setAttribute('aria-expanded', String(open)); mb.querySelector('span').textContent = open ? 'Close' : 'Menu'; if (open) menu.querySelector('a').focus(); });
  menu.addEventListener('click', function (e) { if (e.target.closest('a')) closeMenu(false); });
  document.addEventListener('click', function (e) { if (!menu.hidden && !e.target.closest('#hd')) { e.preventDefault(); e.stopPropagation(); closeMenu(false); } }, true);   // the dimmed page closes the sheet
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) closeMenu(true); });
  window.addEventListener('hashchange', function () { closeMenu(false); });

  /* ------------------------------------------------------------------ one floating back-to-top (Drayton, Dec 19: the footer link is gone) */
  /* GG live audit, Dec 19: on phones and tablets the button sits in the header (#totop-h), never over content */
  var tts = $$('#totop, #totop-h');
  if (tts.length) {
    var ttY = 0, ttS = function () { var y = window.scrollY, on = y > window.innerHeight * 1.2 && y < ttY; if (Math.abs(y - ttY) < 4 && y > 0) return; ttY = y;
      tts.forEach(function (t) { t.classList.toggle('on', on); if (t.id === 'totop-h') { t.tabIndex = on ? 0 : -1; t.setAttribute('aria-hidden', on ? 'false' : 'true'); } }); };
    window.addEventListener('scroll', ttS, { passive: true }); ttS();
    tts.forEach(function (tt) { tt.addEventListener('click', function (e) {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      var mn = $('#main'); if (mn) mn.focus({ preventScroll: true });
    }); });
  }

  /* GG live audit, Dec 19 (the bar was approved only if it never covers fields or content): the quick-actions bar steps
     aside while the form card (same actions) is on screen, and whenever a control, heading or text sits in the band it
     would cover. It hides at once and comes back only after scrolling settles over a clear band. */
  var bb = null;   /* owner, Dec 20: the bar stays visible on phones (no step-aside) */
  if (bb) {
    var BLOCK = 'a,button,input,select,textarea,label,summary,legend,[role=tab],[role=button],h1,h2,h3,h4,h5,p,dt,dd,figcaption,img,svg,picture,video,canvas,iframe,small,strong,blockquote';
    var bbShowT = 0, bbRaf = 0;
    var bbBlocked = function () {
      if (window.innerWidth >= 900) return false;
      var ck = $('#check'); if (ck && !ck.closest('[hidden]')) { var r = ck.getBoundingClientRect(); if (r.bottom > 0 && r.top < window.innerHeight) return true; }
      var h = bb.offsetHeight || 64, W = window.innerWidth, H = window.innerHeight, ys = [H - h - 2, H - h / 2, H - 3];
      for (var yi = 0; yi < ys.length; yi++) for (var k = 0; k <= 10; k++) {
        var st = document.elementsFromPoint(4 + (W - 8) * k / 10, ys[yi]);
        for (var i = 0; i < st.length; i++) { if (bb.contains(st[i])) continue; if (st[i].closest(BLOCK)) return true; break; }
      }
      return false;
    };
    var bbOff = function (off) { bb.classList.toggle('off', off); document.body.classList.toggle('bb-off', off); };
    /* before showing, an exact check: no listed element's box may reach into the band the bar occupies */
    var bbClear = function () {
      var H = window.innerHeight, top = H - (bb.offsetHeight || 64) - 1, W = window.innerWidth, els = document.querySelectorAll(BLOCK);
      for (var i = 0; i < els.length; i++) { var el = els[i]; if (bb.contains(el)) continue;
        var q = el.getBoundingClientRect(); if (q.width < 1 || q.height < 1 || q.bottom <= top || q.top >= H || q.right <= 0 || q.left >= W) continue;
        if (getComputedStyle(el).visibility === 'hidden') continue; return false; }
      return true;
    };
    var bbCheck = function () { bbRaf = 0; clearTimeout(bbShowT); if (bbBlocked()) bbOff(true); else bbShowT = setTimeout(function () { if (!bbBlocked() && bbClear()) bbOff(false); else bbOff(true); }, 220); };
    var bbQ = function () { if (!bbRaf) bbRaf = requestAnimationFrame(bbCheck); };
    window.addEventListener('scroll', bbQ, { passive: true }); window.addEventListener('resize', bbQ);
    document.addEventListener('click', function () { setTimeout(bbQ, 350); }, true);
    bbOff(true); setTimeout(bbQ, 60); window.addEventListener('load', bbQ);
  }

  /* ------------------------------------------------------------------ tabs (equipment, installation) */
  $$('[role=tablist]').forEach(function (tl) {
    var tabs = $$('[role=tab]', tl);
    function sel(t, focus) {
      tabs.forEach(function (x) { var on = x === t, pn = document.getElementById(x.getAttribute('aria-controls')); x.setAttribute('aria-selected', String(on)); x.tabIndex = on ? 0 : -1;
        if (/\b(sea-p|ip|lv)\b/.test(pn.className)) pn.classList.toggle('on', on); else pn.hidden = !on; });   // one frame: panels share a cell, so the height never shifts
      if (focus) t.focus();
    }
    tl.__sel = sel;
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { sel(t); });
      t.addEventListener('keydown', function (e) {
        var v = tl.getAttribute('aria-orientation') === 'vertical', nx = v ? 'ArrowDown' : 'ArrowRight', pv = v ? 'ArrowUp' : 'ArrowLeft';
        var j = e.key === nx ? i + 1 : e.key === pv ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : null;
        if (j === null) return; e.preventDefault(); sel(tabs[(j + tabs.length) % tabs.length], true);
      });
    });
  });

  /* ------------------------------------------------------------------ radio groups made of buttons */
  function radios(group, onPick) {
    var bs = $$('button[role=radio]', group);
    bs.forEach(function (b, i) {
      b.tabIndex = b.getAttribute('aria-checked') === 'true' ? 0 : -1;
      b.addEventListener('click', function () { pick(b); });
      b.addEventListener('keydown', function (e) {
        var j = (e.key === 'ArrowRight' || e.key === 'ArrowDown') ? i + 1 : (e.key === 'ArrowLeft' || e.key === 'ArrowUp') ? i - 1 : null;
        if (j === null) return; e.preventDefault(); var n = bs[(j + bs.length) % bs.length]; pick(n); n.focus();
      });
    });
    function pick(b) { bs.forEach(function (x) { var on = x === b; x.setAttribute('aria-checked', String(on)); x.tabIndex = on ? 0 : -1; }); onPick(b); }
    return pick;
  }

  /* 03 diagram: user-triggered only */
  var dg = $('#dg'), cap = $('#dg-cap');
  if (dg && 'IntersectionObserver' in window) new IntersectionObserver(function (es) { es.forEach(function (x) { var was = dg.classList.contains('live'); dg.classList.toggle('live', x.isIntersecting);
      if (x.isIntersecting && !was && dgAuto) { clearTimeout(dgAuto); step(); } }); }, { threshold: .2 }).observe(dg);   // arriving on the scene gives the current moment its full hold   // motion only while on screen
  var dgAuto = null, dgPT = null, rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* Dec 19 (Drayton): a Solar panels switch plus four situations (Normal day, Storm ahead, Outage, Evening) = eight
     consistent states; on a normal day with solar the battery fills, then extra solar goes to the grid. */
  var sit = 'day', sol = false, sw = $('.dg-ctl .sol-sw'), scBs = $$('.dg-ctl .sc [data-sit]');
  function dgKey() { var p = dg.getAttribute('data-phase'); return dg.getAttribute('data-grid') + '|' + dg.getAttribute('data-solar') + (p ? '|' + p : ''); }
  function dgShow() {
    var k = dgKey(), st = CFG.dg[k];
    dgCap(st);
    $$('.dg-s .v').forEach(function (v) { v.hidden = v.getAttribute('data-k').split(' ').indexOf(k) < 0; });
    $('#dg-q').hidden = !sol || sit === 'evening';
  }
  function dgApply() {
    var wasOn = dg.getAttribute('data-grid') === 'on';
    dg.setAttribute('data-grid', sit === 'outage' ? 'off' : 'on'); dg.setAttribute('data-solar', sol ? 'on' : 'off');
    clearTimeout(dgPT);
    if (sit === 'storm' || sit === 'evening' || sit === 'event') dg.setAttribute('data-phase', sit); else dg.removeAttribute('data-phase');
    if (sit === 'day' && sol && !rm) dgPT = setTimeout(function () { dg.setAttribute('data-phase', 'full'); dgShow(); }, 3200);   // the battery fills, then extra solar goes to the grid
    dgShow();
    dg.classList.remove('run', 'flick'); dg.getBoundingClientRect();
    if (!rm) { dg.classList.add('run'); if (sit === 'outage' && wasOn) dg.classList.add('flick'); }
  }
  /* Dec 19 (Drayton): no jumps — the caption and the scene box keep the height of their tallest state, so changing
     situation never moves the page below */
  function dgReserve() {
    if (!dg || !CFG.dg) return; var box = $('.dg-box'), q = $('#dg-q'), vs = $$('.dg-s .v'), html = cap.innerHTML, qh = q.hidden,
      vh = vs.map(function (v) { return v.hidden; }), mc = 0, mb = 0;
    cap.style.minHeight = ''; box.style.minHeight = ''; cap.style.height = '';
    Object.keys(CFG.dg).forEach(function (k) { var st = CFG.dg[k];
      cap.innerHTML = '<strong>' + esc(st[0]) + '.</strong> ' + esc(st[1]);
      vs.forEach(function (v) { v.hidden = v.getAttribute('data-k').split(' ').indexOf(k) < 0; });
      q.hidden = k.split('|')[1] !== 'on' || /evening/.test(k);
      mc = Math.max(mc, cap.offsetHeight); mb = Math.max(mb, box.offsetHeight); });
    cap.innerHTML = html; q.hidden = qh; vs.forEach(function (v, i) { v.hidden = vh[i]; });
    cap.style.minHeight = mc + 'px'; box.style.minHeight = mb + 'px';
  }
  if (dg) { dgReserve(); var dgRw = innerWidth; addEventListener('resize', function () { if (innerWidth !== dgRw) { dgRw = innerWidth; dgReserve(); } });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(dgReserve); }
  var scPick = scBs.length ? radios($('.dg-ctl .sc'), function (b) { sit = b.dataset.sit; dgApply(); }) : null;
  function solSet(on) { sol = on; sw.setAttribute('aria-checked', String(on)); }
  if (sw) sw.addEventListener('click', function (ev) { if (ev.isTrusted) tourSet(false); solSet(!sol); dgApply(); });
  function dgCap(st) {
      var h0 = cap.offsetHeight;
      cap.innerHTML = '<strong>' + esc(st[0]) + '.</strong> ' + esc(st[1]);
      if (!rm) {   // the caption takes its own height, eased
        cap.style.height = ''; var h1 = cap.offsetHeight;
        if (h1 !== h0) { cap.style.height = h0 + 'px'; cap.getBoundingClientRect(); cap.style.height = h1 + 'px';
          clearTimeout(cap.__t); cap.__t = setTimeout(function () { cap.style.height = ''; }, 320); }
      }
      dg.querySelector('desc').textContent = st[0] + '. ' + st[1];   // description and live caption from the same state record
  }
  /* guided tour: while on screen the scene walks through six moments; any choice by the visitor, or Pause, stops it.
     Never under reduced motion; the live caption is quiet during the tour. */
  var tour = [['day', 0], ['storm', 0], ['outage', 0], ['outage', 1], ['day', 1], ['event', 1], ['evening', 1]], ti = 0, play = $('.dg-play');
  function dgGo(t) { solSet(!!t[1]); var b = $('.dg-ctl .sc [data-sit=' + t[0] + ']'); if (b.getAttribute('aria-checked') === 'true') { sit = t[0]; dgApply(); } else scPick(b); }
  function tourSet(on) { if (!play) return; play.setAttribute('aria-pressed', String(on)); $('.dg-pl', play).textContent = on ? 'Pause tour' : 'Play tour';
    cap.setAttribute('aria-live', on ? 'off' : 'polite'); clearTimeout(dgAuto); dgAuto = null; if (on) step(); }
  function step() { dgAuto = setTimeout(function () { if (dg.classList.contains('live') && !document.hidden) { ti = (ti + 1) % tour.length; dgGo(tour[ti]); } step(); },
      tour[ti][0] === 'evening' ? 11000 : tour[ti][0] === 'day' && tour[ti][1] ? 8000 : 4600); }   // evening holds until night has fallen   // the sunny day holds longer: charging, then battery full and export
  if (dg && play && scPick && !rm) {
    play.hidden = false; tourSet(true);
    play.addEventListener('click', function () { var on = play.getAttribute('aria-pressed') !== 'true'; if (!on) clearTimeout(dgPT); tourSet(on); });   // Pause freezes the scene too (Dot, Dec 19)
    scBs.forEach(function (b) { b.addEventListener('click', function (ev) { if (ev.isTrusted) tourSet(false); });
      b.addEventListener('keydown', function () { tourSet(false); }); });
  }

  /* 05 seasons: four cards; the current America/New_York season is marked "This season" */
  function nySeason(d) {
    var m = +new Intl.DateTimeFormat('en-US', {timeZone: 'America/New_York', month: 'numeric'}).format(d || new Date());
    return m === 12 || m <= 2 ? 'winter' : m <= 5 ? 'spring' : m <= 8 ? 'summer' : 'fall';
  }
  window.__uwSeason = nySeason;   // exposed for boundary tests
  (function () {   // V2.1: the frame opens on the current Massachusetts season; the crossfade runs on user change only
    var k = nySeason(), t = $('#st-' + k), tl = t && t.parentNode; if (!tl) return;
    var pn = $('#sea-' + k); pn.classList.add('now');
    tl.__sel(t); requestAnimationFrame(function () { requestAnimationFrame(function () { $('.sea-f').classList.add('ready'); }); });
  })();
  /* Dot's season adapter (vendor/seasons/seasons.js, verbatim): loads only the active picture */
  /* Run after cp9's New York season initialization. Keep the existing tab handler. */
  (function attachSeasonArt() {
    const frame = document.querySelector('#seasons .sea-f');
    if (!frame) return;
    const hydrate = () => {
      const template = frame.querySelector('.sea-p.on template');
      if (template) template.replaceWith(template.content.cloneNode(true));
    };
    hydrate();
    const observer = new MutationObserver(hydrate);
    frame.querySelectorAll('.sea-p').forEach(panel =>
      observer.observe(panel, {attributes:true,attributeFilter:['class']}));
  })();

  /* 04 brand cards: the brand's models open in place under the brands, one card per model (one brand at a time) */
  function brandLabel(bt, open) { var n = $('#' + bt.getAttribute('aria-controls')).querySelectorAll('.eq').length;
    bt.querySelector('span').textContent = open ? (n === 1 ? 'Hide the model' : 'Hide models') : (n === 1 ? 'See the model' : 'See all ' + n + ' models'); }
  function brandOpen(bt, open, scroll) {
    $$('.br-x').forEach(function (o) {
      var on = open && o === bt, m = document.getElementById(o.getAttribute('aria-controls'));
      o.setAttribute('aria-expanded', String(on)); m.hidden = !on; o.closest('.br').classList.toggle('sel', on); brandLabel(o, on);
      if (!open && o === bt && scroll) { var cr = o.closest('.br').getBoundingClientRect(); if (cr.top < 64) o.closest('.br').scrollIntoView({behavior: RM ? 'auto' : 'smooth', block: 'start'}); }
      if (on && scroll) { var card = o.closest('.br'), r = card.getBoundingClientRect(); if (r.bottom > innerHeight || r.top < 0 || r.left < 0 || r.right > innerWidth) card.scrollIntoView({behavior: RM ? 'auto' : 'smooth', block: 'nearest', inline: 'nearest'}); }
    });
    var bw = $('#rail-brands'); if (bw && bw.dataset.on) railState(bw);
  }
  $$('.br-x').forEach(function (bt) { bt.addEventListener('click', function () { brandOpen(bt, bt.getAttribute('aria-expanded') !== 'true', true); }); });

  /* random order where asked (communities): once per session, stable on navigation, back and resize; nothing moves by itself.
     sessionStorage holds only the order of public town slugs (no personal data). */
  $$('[data-shuffle]').forEach(function (ul) {
    var li = [].slice.call(ul.children), key = 'uw.cc', ord = null, slug = function (n) { var a = n.querySelector('a'); return a ? a.getAttribute('href').replace(/^.*\//, '').replace('.html', '') : ''; };
    try { ord = JSON.parse(sessionStorage.getItem(key) || 'null'); } catch (e) { ord = null; }
    if (!ord || !ord.length) {
      ord = li.map(slug);
      for (var i = ord.length - 1; i > 0; i--) { var k = Math.floor(Math.random() * (i + 1)), x = ord[i]; ord[i] = ord[k]; ord[k] = x; }
      try { if (ord.length >= 15) sessionStorage.setItem(key, JSON.stringify(ord)); } catch (e) {}
    }
    li.sort(function (a, b) { var x = ord.indexOf(slug(a)), y = ord.indexOf(slug(b)); return (x < 0 ? 99 : x) - (y < 0 ? 99 : y); });
    li.forEach(function (n) { ul.appendChild(n); });
    ul.scrollLeft = 0; requestAnimationFrame(function () { ul.scrollLeft = 0; });   // the browser re-snaps to the card that was first; start at the new first card
  });

  /* carousels (phone/tablet): native swipe with snap; the edges dissolve only where more cards wait;
     a slim bar shows the position; arrows only where a mouse needs them. Desktop shows the grid. */
  function railInit(ul) {
    if (!ul || ul.dataset.on) { if (ul) railState(ul); return; }
    ul.dataset.on = '1';
    var w = ul.parentNode, bar = $('.rail-p i', w), raf = 0;
    if (ul.dataset.start && ul.scrollWidth > ul.clientWidth) { var c = ul.children[+ul.dataset.start]; if (c) ul.scrollLeft = c.offsetLeft - ul.firstElementChild.offsetLeft; }
    ul.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(function () { raf = 0; railState(ul); }); }, {passive: true});
    $$('.rail-b', w).forEach(function (bt) {
      bt.addEventListener('click', function () {
        var c = ul.children[0], step = c ? c.getBoundingClientRect().width + parseFloat(getComputedStyle(ul).columnGap || 12) : ul.clientWidth * 0.8;
        ul.scrollBy({left: step * (+bt.dataset.dir), behavior: RM ? 'auto' : 'smooth'});
      });
    });
    railState(ul);
  }
  function railState(ul) {
    var w = ul.parentNode, max = ul.scrollWidth - ul.clientWidth, x = ul.scrollLeft, on = max > 2;
    w.classList.toggle('scrolls', on);
    ul.classList.toggle('at-start', !on || x < 4); ul.classList.toggle('at-end', !on || x > max - 4);
    var b = $$('.rail-b', w); if (b.length) { b[0].disabled = !on || x < 4; b[1].disabled = !on || x > max - 4; }
    var bar = $('.rail-p i', w);
    if (bar && on) { var f = ul.clientWidth / ul.scrollWidth; bar.style.width = (f * 100) + '%'; bar.style.transform = 'translateX(' + ((x / max) * (1 / f - 1) * 100) + '%)'; }
    var cnt = $('.rail-c', w), kids = ul.children, n = kids.length;
    if (cnt && on && n) { var st = kids[1] ? kids[1].offsetLeft - kids[0].offsetLeft : 1, i = Math.min(n, Math.round(x / st) + 1); if (cnt.__i !== i) { cnt.__i = i; cnt.textContent = i + ' of ' + n; } }
    /* brands on phone (one card per screen): moving to another brand closes the open one, so nothing is left expanded off screen */
    if (ul.id === 'rail-brands') { clearTimeout(ul.__t); ul.__t = setTimeout(function () {
      var o = $('#rail-brands .br.sel'); if (!o) return; var r = o.getBoundingClientRect();
      if (r.right < 1 || r.left > innerWidth - 1 || (r.left < 0 && -r.left > r.width / 2) || (r.right > innerWidth && r.right - innerWidth > r.width / 2)) brandOpen($('.br-x', o), false);
    }, 160); }
  }
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  $$('.rail').forEach(function (ul) { if (!ul.closest('[hidden]')) railInit(ul); });
  var rz = 0; window.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(function () { $$('.rail[data-on]').forEach(railState); }, 120); });

  /* cities: "See all cities" shows the same links without swiping */
  var ccAll = $('.cc-all');
  if (ccAll) ccAll.addEventListener('click', function () {
    var o = ccAll.getAttribute('aria-expanded') !== 'true', w = $('#rail-cities').parentNode;
    ccAll.setAttribute('aria-expanded', String(o)); w.classList.toggle('all', o);
    ccAll.querySelector('span').textContent = o ? 'Show fewer' : 'See all cities';
    ccAll.querySelector('use').setAttribute('href', o ? '#i-minus' : '#i-plus');
    railState($('#rail-cities'));
  });

  /* 04 compare up to three */
  var cmpBox = $('#cmpbox'), cmpT = $('#cmpt'), cmpNote = $('#cmp-note');
  function compare() {
    // images come from the page itself (the model thumbnail, else the brand photo; the brand's logo), so they show
    // wherever the page is opened, including the single-file preview
    var on = $$('[data-cmp]:checked').map(function (c) {
      var eq = c.closest('.eq'), br = c.closest('.br'), x = JSON.parse(eq.querySelector('.eq-j').textContent);
      var th = eq.querySelector('.eq-th') || br.querySelector('.br-p'), lg = br.querySelector('.br-lg img');
      x.pic = th ? th.currentSrc || th.src : ''; x.logo = lg ? lg.currentSrc || lg.src : ''; x.slug = br.querySelector('.br-lg').getAttribute('data-brand');
      return x;
    });
    var n = on.length, slots = n < 3 ? 1 : 0;
    cmpBox.hidden = !n;
    $$('[data-cmp]').forEach(function (c) { c.disabled = !c.checked && n >= 3; });
    cmpNote.textContent = n >= 3 ? 'Three systems, the most at once. Remove one to add another.' : n === 1 ? 'Choose another system to compare.' : n + ' of 3 selected.';
    var STATS = [['kwh', 'Stored energy', 'b-energy', /([\d.]+)\s*kWh/, ' kWh'], ['kw', 'Continuous power', 'b-power', /([\d.]+)\s*kW(?!h)/, ' kW'], ['warranty', 'Warranty', 'b-warranty', /(\d+)\s*years?/, ' years']];
    function dep(x, st) { return st[0] === 'kw' && /battery only/i.test(x.cat || ''); }
    function stat(x, st) {
      var raw = String(x[st[0]]), m = raw.match(st[3]);
      if (!m) return {v: 0, big: '', note: raw};
      if (dep(x, st)) return {v: parseFloat(m[1]), big: m[1] + st[4], note: 'Depends on the paired inverter', dep: true};
      var note = raw.replace(m[0], '').replace(/\(about\s*\)/, '').replace(/[()]/g, '').replace(/^[\s,·]+|[\s,·]+$/g, '');
      return {v: parseFloat(m[1]), big: m[1] + st[4], note: note};
    }
    var best = STATS.map(function (st) {
      var vs = on.map(function (x) { var t = stat(x, st); return t.dep ? 0 : t.v; }), max = Math.max.apply(null, vs.concat([0]));
      var lead = vs.filter(function (v) { return v === max; }).length;
      return {max: max, top: n > 1 && max > 0 && lead < vs.filter(function (v) { return v > 0; }).length ? max : null};
    });
    cmpT.style.setProperty('--n', n + slots);
    var LBL = {kwh: 'Most stored energy', kw: 'Most continuous power', warranty: 'Longest warranty'};
    var leads = on.map(function (x) { return STATS.filter(function (st, i) { var t = stat(x, st); return best[i].top !== null && !t.dep && t.v === best[i].top; }).length; });
    var most = Math.max.apply(null, leads.concat([0])), solo = most > 0 && leads.filter(function (l) { return l === most; }).length === 1;
    var crown = '<svg class="crn" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 17.5h16M5 15l-1.5-8 5 3.6L12 5l3.5 5.6 5-3.6-1.5 8H5Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/></svg>';
    var hl = n > 1 ? STATS.map(function (st, i) {
      if (best[i].top === null) return '';
      var who = on.filter(function (x) { var t = stat(x, st); return !t.dep && t.v === best[i].top; }).map(function (x) { return esc(x.brand + ' ' + x.model); });
      return '<li><span class="hl-i">' + ico(st[2]) + '</span><span><em>' + LBL[st[0]] + '</em><strong>' + who.join(' &amp; ') + '</strong></span></li>';
    }).join('') : '';
    var cards = on.map(function (x, k) {
      var champ = false;   // Dec 19 (Drayton + Dot): no overall winner; crowns stay row by row
      var pips = n > 1 ? '<div class="gc-sc" aria-label="Leads in ' + leads[k] + ' of 3"><span class="pips" aria-hidden="true">' + [0, 1, 2].map(function (j) { return '<i' + (j < leads[k] ? ' class="on"' : '') + '></i>'; }).join('') + '</span><span>Leads ' + leads[k] + ' of 3</span></div>' : '<div class="gc-sc" aria-hidden="true"></div>';
      var rows = STATS.map(function (st, i) {
        var t = stat(x, st), top = best[i].top !== null && !t.dep && t.v === best[i].top, w = t.v && best[i].max && !t.dep ? Math.min(100, Math.round(t.v / best[i].max * 100)) : 0;
        return '<div class="gs' + (top ? ' top' : '') + '"><span class="gs-k">' + ico(st[2]) + st[1] + '</span>' +
          '<div class="gs-r">' + (t.big ? '<strong class="gs-v">' + esc(t.big) + '</strong>' : '<span class="gs-v gs-na">\u2014</span>') + (top ? '<span class="gs-b" title="' + LBL[st[0]] + '">' + crown + '<span class="sr">' + LBL[st[0]] + '</span></span>' : '') + '</div>' +
          '<span class="gs-n">' + esc(t.note) + '</span>' +
          '<span class="gs-bar' + (w ? '' : ' na') + '" aria-hidden="true"><i style="--w:' + w + '%"></i></span></div>';
      }).join('');
      return '<article class="gc' + (champ ? ' champ' : '') + '" aria-label="' + esc(x.name) + '">' +
        (champ ? '<span class="gc-rb">' + crown + 'Most leads</span>' : '') +
        '<button type="button" class="cmp-rm" data-rm="' + esc(x.id) + '" aria-label="Remove ' + esc(x.name) + ' from the comparison">' + ico('close') + '</button>' +
        '<div class="gc-f"><img src="' + esc(x.pic) + '" alt="" width="1200" height="900"></div>' +
        '<span class="cmp-b" data-brand="' + esc(x.slug) + '"><img class="cmp-logo" src="' + esc(x.logo) + '" alt=""><span class="sr">' + esc(x.brand) + '</span></span>' +
        '<h4 class="gc-m">' + esc(x.model) + '</h4><span class="gc-t"><span>' + esc(x.cat.split(' \u00b7 ')[0]) + '</span></span>' + pips + rows +
        '<div class="gd"><span class="gd-k">' + ico('plus') + 'Also needs</span><span class="gd-v">' + esc(x.needs) + '</span></div>' +
        '<div class="gd"><span class="gd-k">' + ico('sun') + 'Works with solar</span><span class="gd-v">' + esc(x.solar) + '</span></div></article>';
    }).join('') + (slots ? '<a class="cmp-add" href="#rail-brands">' + ico('plus') + '<span>Add a system</span><em>Compare up to three</em></a>' : '');
    cmpT.innerHTML = (hl ? '<ul class="cmp-hl" aria-label="Who leads">' + hl + '</ul>' : '') + '<div class="gcs">' + cards + '</div>';
  }
  if (cmpBox) {   // block 04 exists on the homepage only
    document.addEventListener('change', function (e) { if (e.target.matches('[data-cmp]')) compare(); });
    $('#cmp-clear').addEventListener('click', function () { $$('[data-cmp]').forEach(function (c) { c.checked = false; }); compare(); var f = $('#rail-brands'); if (f) f.scrollIntoView({ block: 'nearest' }); });
    cmpT.addEventListener('click', function (e) {
      var rm = e.target.closest('[data-rm]');
      if (rm) { var c = $('[data-cmp="' + rm.getAttribute('data-rm') + '"]'); if (c) { c.checked = false; compare(); var nx = cmpT.querySelector('.cmp-rm') || $('#cmp-clear'); if (nx && cmpBox.hidden === false) nx.focus(); } return; }
      var add = e.target.closest('.cmp-add');
      if (add) { e.preventDefault(); var r = $('#rail-brands'); if (r) r.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    });
  }

  /* 10 commitments and 11 FAQ: one open at a time. Answers are readable without JavaScript; they fold once JS runs. */
  function oneOpen(btns, b, open) {
    btns.forEach(function (x) { var on = open && x === b; x.setAttribute('aria-expanded', String(on)); document.getElementById(x.getAttribute('aria-controls')).hidden = !on; var c = x.closest('.ac'); if (c) c.classList.toggle('open', on); });
  }
  var acB = $$('.ac-b');
  acB.forEach(function (b) { b.addEventListener('click', function () { oneOpen(acB, b, b.getAttribute('aria-expanded') !== 'true'); }); });
  /* 11 FAQ: desktop shows the list beside one answer panel (always one answer open),
     phone and tablet show a short accordion. Without JavaScript every answer is readable. */
  var qaB = $$('.qa button'), WIDE = matchMedia('(min-width: 900px)');
  qaB.forEach(function (b) { document.getElementById(b.getAttribute('aria-controls')).hidden = true;
    b.addEventListener('click', function () { oneOpen(qaB, b, b.getAttribute('aria-expanded') !== 'true'); }); });
  var fTabs = $$('.faq-tab');   // FAQ topics: one panel at a time (ARIA tabs, arrow keys move between topics)
  function faqTab(t, focus) { fTabs.forEach(function (b) { var on = b === t; b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1;
      var p = document.getElementById(b.getAttribute('aria-controls')); if (p) p.hidden = !on; });
    if (focus) t.focus(); }
  fTabs.forEach(function (b, k) { b.addEventListener('click', function () { faqTab(b); });
    b.addEventListener('keydown', function (ev) { var d = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0;
      if (ev.key === 'Home') d = -k; if (ev.key === 'End') d = fTabs.length - 1 - k;
      if (d) { ev.preventDefault(); faqTab(fTabs[(k + d + fTabs.length) % fTabs.length], true); } }); });
  function qaDeep() { var m = /^#q-(\d+)$/.exec(location.hash), q = m && document.getElementById('q-' + m[1]); if (q) { var p = q.closest('.faq-p'), t = p && document.getElementById(p.getAttribute('aria-labelledby')); if (t) faqTab(t); oneOpen(qaB, q.querySelector('button'), true); } }
  qaDeep(); window.addEventListener('hashchange', qaDeep);

  /* 09 server-controlled expiry (build-time date is only the fallback) */
  function expired(p) { return p.expires && new Date() >= new Date(p.expires + 'T23:59:59-05:00'); }
  function applyPrograms(srv) {
    /* Dot, Dec 19 (technical hold): a figure shows only once the server confirms its program is active. No answer, an
       empty answer or an unknown program keeps it suppressed ("Verification pending"). */
    $$('.pg').forEach(function (li) {
      var id = li.dataset.prog, s = srv && srv[id];
      var dead = s ? s.status !== 'active' : false, unv = !s;
      if (s && s.status === 'active' && li.dataset.expires && new Date() >= new Date(li.dataset.expires + 'T23:59:59-05:00')) dead = true;
      li.classList.toggle('expired', !!dead); li.classList.toggle('unv', unv); li.querySelector('.pg-pend').hidden = !(dead || unv);
    });
    $$('[data-prog-hl]').forEach(function (hl) {   /* the headline figure follows its program */
      var c = document.querySelector('.pg[data-prog="' + hl.dataset.progHl + '"]');
      hl.classList.toggle('expired', !!(c && c.classList.contains('expired'))); hl.classList.toggle('unv', !c || c.classList.contains('unv'));
    });
  }
  /* a figure with a last day: hidden once that day is over, and what stands in for it is shown */
  function datedNow() { var over = function (d) { return new Date() > new Date(d + 'T23:59:59-05:00'); };
    $$('[data-until]').forEach(function (n) { n.hidden = over(n.dataset.until); });
    $$('[data-after]').forEach(function (n) { n.hidden = !over(n.dataset.after); });
    var y = $('#yr'); if (y) y.textContent = Math.max(new Date().getFullYear(), +y.textContent || 0); }
  datedNow(); addEventListener('pageshow', datedNow); document.addEventListener('visibilitychange', datedNow);
  applyPrograms(null);
  function loadPrograms() { if (CFG.offline) return applyPrograms(null); API.call('/content/programs', null, {timeout: 6000}).then(function (r) { var m = null; (r && r.programs || []).forEach(function (p) { if (p && p.program_id) { m = m || {}; m[p.program_id] = p; } }); applyPrograms(m); }, function () { applyPrograms(null); }); }
  loadPrograms();

  /* Google reviews (Drayton, Dec 19): the section stays hidden until the server returns real Google reviews
     (backend: Places API, cached; contract GET /content/reviews). Text, names and scores are shown exactly as Google
     returns them, in Google's order, with Google's attribution. Nothing is typed by hand and nothing renders on error. */
  var rvS = $('#reviews');
  function stars(n) { var h = ''; for (var i = 1; i <= 5; i++) h += '<svg class="st' + (n >= i - .25 ? ' on' : (n >= i - .75 ? ' half' : '')) + '" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.6l2.6 5.3 5.8.8-4.2 4.1 1 5.8L10 14.9 4.8 17.6l1-5.8L1.6 7.7l5.8-.8z"/></svg>'; return h; }
  function safeUrl(u) { return /^https:\/\/(maps\.app\.goo\.gl|g\.page|www\.google\.com|maps\.google\.com|search\.google\.com|g\.co)\//.test(u || '') ? u : null; }
  function renderReviews(r) {
    var list = (r && r.reviews) || [], place = safeUrl(r && r.place_url), write = safeUrl(r && r.write_review_url);
    if (!rvS || !list.length || !(r.total > 0) || !(r.rating > 0) || !place) return;
    var cards = list.slice(0, 6).map(function (v) {
      var n = Math.max(0, Math.min(5, +v.rating || 0));
      return '<li class="rv-c"><div class="rv-s" role="img" aria-label="' + n + ' out of 5 stars">' + stars(n) + '</div>' +
        '<p class="rv-t">' + esc(v.text || '') + '</p>' +
        '<p class="rv-a"><strong>' + esc(v.author || '') + '</strong>' + (v.relative_time ? '<span>' + esc(v.relative_time) + '</span>' : '') + '</p></li>';
    }).join('');
    var rt = (Math.round(r.rating * 10) / 10).toFixed(1);
    $('.rv-sum', rvS).innerHTML = '<span class="rv-n">' + rt + '</span><span class="rv-ss" role="img" aria-label="' + rt + ' out of 5 stars">' + stars(+rt) + '</span>' +
      '<span class="rv-c2">' + r.total + (r.total === 1 ? ' review' : ' reviews') + ' on Google</span>';
    $('.rv-l', rvS).innerHTML = cards;
    $('.rv-acts', rvS).innerHTML = '<a class="btn ghost" href="' + esc(place) + '" rel="noopener" target="_blank">Read all reviews on Google<span class="sr"> (opens in a new tab)</span></a>' +
      (write ? '<a class="rv-w" href="' + esc(write) + '" rel="noopener" target="_blank">Leave a review<span class="sr"> (opens in a new tab)</span></a>' : '');
    if (CFG.mode === 'fixture') $('.sh', rvS).insertAdjacentHTML('afterbegin', '<span class="syn">SYNTHETIC REVIEWS · layout test</span>');
    rvS.hidden = false;
  }
  if (rvS) API.call('/content/reviews', null, {timeout: 6000}).then(renderReviews, function () {});

  /* virtual keyboard: keep the bottom bar from covering inputs */
  if (window.visualViewport) {
    var vv = window.visualViewport;
    vv.addEventListener('resize', function () { document.body.classList.toggle('kb', vv.height < window.innerHeight * 0.75 && /INPUT|SELECT|TEXTAREA/.test((document.activeElement || {}).tagName)); });
  }

  /* installable web app: register the service worker at the site root (secure contexts only) */
  if ('serviceWorker' in navigator && window.isSecureContext) {
    var mf = document.querySelector('link[rel=manifest]'), swUrl = new URL('sw.js', mf ? mf.href : location.href);   /* sw.js sits next to the root manifest */
    navigator.serviceWorker.register(swUrl.href, {scope: new URL('./', swUrl).pathname}).catch(function () {});
  }


  /* ------------------------------------------------------------------ boot */
  syncToggles();
  if (!history.state || !history.state.uwStep) history.replaceState({uwStep: S.step}, '', location.href);
  if (!CO && S.step === 1 && !S.property_ref) { bindStep1(); if (S.addrText) $('#addr').value = S.addrText; render(); } else render();
  window.__uw = {state: function () { return JSON.parse(JSON.stringify(S)); }, go: go};
})();

/* Live towns carousel (owner, Dec 19): search lights up matching towns as you type; the rows pause while searching. */
(function () {
  var sec = document.querySelector('.tw-sec'), q = document.getElementById('tw-q');
  if (!sec || !q) return;
  var idx = []; try { idx = JSON.parse(document.getElementById('tw-idx').textContent); } catch (x) {}
  var res = document.getElementById('tw-res'), live = document.getElementById('tw-live');
  var cards = [].slice.call(sec.querySelectorAll('.tw'));
  function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim(); }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function mark(name, v) {
    var i = norm(name).indexOf(v);
    return i < 0 ? esc(name) : esc(name.slice(0, i)) + '<b>' + esc(name.slice(i, i + v.length)) + '</b>' + esc(name.slice(i + v.length));
  }
  function run() {
    var v = norm(q.value);
    sec.classList.toggle('q', !!v);
    cards.forEach(function (a) { var hit = v && a.getAttribute('data-town').indexOf(v) === 0; a.classList.toggle('hit', !!hit); a.classList.toggle('dim', !!v && !hit); });
    if (!v) { res.hidden = true; res.innerHTML = ''; live.textContent = ''; return; }
    var m = idx.filter(function (t) { return norm(t[0]).indexOf(v) === 0; });
    if (m.length < 6) m = m.concat(idx.filter(function (t) { var n = norm(t[0]); return n.indexOf(v) > 0 && m.indexOf(t) < 0; }));
    m.sort(function (a, b) { return (b[1] ? 1 : 0) - (a[1] ? 1 : 0); });   // towns with their own page first
    var shown = m.slice(0, 6);
    res.innerHTML = shown.length ? shown.map(function (t) {
      return t[1] ? '<li><a href="cities/' + t[1] + '.html"><span>' + mark(t[0], v) + '</span><em>See incentives</em></a></li>'
                  : '<li><a href="#check" data-cta><span>' + mark(t[0], v) + '</span><em>Check your address</em></a></li>';
    }).join('') : '<li class="tw-none">Not a Massachusetts town we know. <a href="#check" data-cta>Check your address</a></li>';
    res.hidden = false;
    if (m.length > 6) res.insertAdjacentHTML('beforeend', '<li class="tw-none">' + (m.length - 6) + ' more. Keep typing to narrow the list.</li>');
    live.textContent = m.length ? m.length + (m.length === 1 ? ' town matches' : ' towns match') + (m.length > 6 ? ', showing 6' : '') : 'No town matches';
  }
  q.addEventListener('input', run);
  q.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape') { q.value = ''; run(); }
    if (ev.key === 'Enter') { var a = res.querySelector('a'); if (a) { ev.preventDefault(); a.click(); } }
  });
  res.addEventListener('click', function (ev) { if (ev.target.closest('a[href="#check"]')) { q.value = ''; run(); } });
})();
