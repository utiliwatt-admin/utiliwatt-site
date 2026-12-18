"""Micro-detail sweep 17/12 -- shared form layer for every page (chrome.py):
- phone mask (781) 375-1507 as you type, numeric keypad, accepts a leading 1
- inline validation: message under the field, shown on blur (only after the visitor typed) or on submit,
  cleared live as soon as the value becomes valid; aria-invalid + aria-describedby for screen readers
- double-submit protection: window.UWF.busy(button) disables it with a 'Sending…' label
- correct names / types / autocomplete / keyboards on every field (source edits below)
"""
import pathlib, re
SRC = pathlib.Path(__file__).resolve().parent.parent / "src"

CSS = '''
/* Inline field messages (micro-detail sweep 17/12) */
.ferr{margin:6px 0 0;font-size:.86rem;line-height:1.4;color:#B42318;font-weight:600;display:flex;gap:6px;align-items:flex-start}
.ferr::before{content:"!";flex:0 0 16px;height:16px;border-radius:50%;background:#B42318;color:#fff;font-size:.7rem;font-weight:800;display:grid;place-items:center;margin-top:1px}
.tone-navy .ferr,.final .ferr{color:#FFB4A9}.tone-navy .ferr::before,.final .ferr::before{background:#FFB4A9;color:#09283E}
input[aria-invalid=true]{border-color:#B42318!important;box-shadow:0 0 0 1px #B42318 inset}
button[aria-busy=true]{opacity:.75;cursor:progress}
'''

JS = r'''
/* ---- shared form layer (micro-detail sweep 17/12) ---- */
var UWF=window.UWF={};
UWF.digits=function(v){var x=String(v||'').replace(/\D/g,'');if(x.length===11&&x[0]==='1')x=x.slice(1);return x};
UWF.fmtPhone=function(v){var x=UWF.digits(v).slice(0,10);if(x.length<4)return x;if(x.length<7)return '('+x.slice(0,3)+') '+x.slice(3);return '('+x.slice(0,3)+') '+x.slice(3,6)+'-'+x.slice(6)};
UWF.rule=function(f){
  var v=(f.value||'').trim(),r=f.getAttribute('data-rule')||(f.type==='tel'?'phone':f.type==='email'?'email':'');
  if(!v)return f.required?(f.getAttribute('data-msg-empty')||'Please fill this in.'):'';
  if(r==='phone'&&UWF.digits(v).length!==10)return 'Please enter a 10-digit US mobile number, like (781) 375-1507.';
  if(r==='email'&&!/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(v))return 'That email looks incomplete. Please check it, or leave it blank.';
  if(r==='zip'&&!/^\d{5}$/.test(v))return 'Please enter a 5-digit ZIP code.';
  if(r==='zip'&&!/^0[12]/.test(v))return 'That ZIP is outside Massachusetts. We currently serve Massachusetts homes.';
  if(r==='address'&&!/\d+[a-z]?\s+\S{2,}/i.test(v))return 'Please enter your street address with the house number, like 12 Main St.';
  if(r==='name'&&v.length<2)return 'Please enter your first name.';
  return '';
};
UWF.show=function(f,msg){
  var id=(f.id||f.name)+'-err',el=d.getElementById(id),host=f.closest('.clr')||f;
  if(msg){if(!el){el=d.createElement('p');el.className='ferr';el.id=id;el.setAttribute('role','alert');host.parentNode.insertBefore(el,host.nextSibling)}
    el.textContent=msg;f.setAttribute('aria-invalid','true');var db=(f.getAttribute('aria-describedby')||'').split(' ').filter(Boolean);if(db.indexOf(id)<0){db.push(id);f.setAttribute('aria-describedby',db.join(' '))}}
  else{if(el)el.remove();f.removeAttribute('aria-invalid')}
  return !msg;
};
UWF.check=function(f){return UWF.show(f,UWF.rule(f))};
UWF.checkAll=function(list){var first=null;list.forEach(function(f){if(f&&!UWF.check(f)&&!first)first=f});if(first)first.focus();return !first};
UWF.busy=function(btn,on,label){if(!btn)return;if(on){if(btn.getAttribute('aria-busy')==='true')return false;btn._lbl=btn.innerHTML;btn.setAttribute('aria-busy','true');btn.disabled=true;if(label)btn.textContent=label}
  else{btn.removeAttribute('aria-busy');btn.disabled=false;if(btn._lbl)btn.innerHTML=btn._lbl}return true};
d.querySelectorAll('input[type=tel]').forEach(function(f){f.setAttribute('inputmode','tel');f.addEventListener('input',function(){var s=f.selectionStart===f.value.length;var n=UWF.fmtPhone(f.value);if(n!==f.value){f.value=n;if(s)f.setSelectionRange(n.length,n.length)}})});
d.querySelectorAll('input[data-rule],input[type=tel],input[type=email],input[required]').forEach(function(f){
  f.addEventListener('input',function(){f._typed=true;if(f.getAttribute('aria-invalid')==='true')UWF.check(f)});
  f.addEventListener('blur',function(){if(f._typed&&f.value.trim())UWF.check(f)});
});
'''

p = SRC / "chrome.py"; t = p.read_text()
if ".ferr{" not in t:
    i = t.index('/* Footer */'); t = t[:i] + CSS.strip() + "\n\n" + t[i:]
    end = t.rindex('})();"""'); t = t[:end] + JS.strip() + "\n" + t[end:]
    p.write_text(t)

# ---- field attributes: names, types, keyboards, autocomplete, rules, messages ----
p = SRC / "index.src.html"; t = p.read_text()
rep = {
 '<input class="field" id="finAddr" placeholder="Street address, city" autocomplete="street-address">':
 '<input class="field" id="finAddr" name="address" type="text" placeholder="Street address, city" autocomplete="street-address" autocapitalize="words" spellcheck="false" enterkeyhint="go" data-rule="address">',
 '<input class="field" id="incAddr" name="address" placeholder="Street address, city" autocomplete="street-address">':
 '<input class="field" id="incAddr" name="address" type="text" placeholder="Street address, city" autocomplete="street-address" autocapitalize="words" spellcheck="false" enterkeyhint="go" data-rule="address">',
 '<input class="field" id="fname" name="first_name" autocomplete="given-name" required>':
 '<input class="field" id="fname" name="first_name" type="text" autocomplete="given-name" autocapitalize="words" spellcheck="false" enterkeyhint="next" required data-rule="name" data-msg-empty="Please enter your first name.">',
 '<input class="field" id="mob" name="mobile" type="tel" inputmode="tel" autocomplete="tel" required>':
 '<input class="field" id="mob" name="mobile" type="tel" inputmode="tel" autocomplete="tel-national" enterkeyhint="next" maxlength="16" required data-rule="phone" data-msg-empty="Please enter your mobile number.">',
 '<input class="field" id="em" name="email" type="email" autocomplete="email">':
 '<input class="field" id="em" name="email" type="email" inputmode="email" autocomplete="email" autocapitalize="off" spellcheck="false" enterkeyhint="done" data-rule="email">',
 '<input class="field" id="sfName" autocomplete="name">':
 '<input class="field" id="sfName" name="name" type="text" autocomplete="name" autocapitalize="words" spellcheck="false" enterkeyhint="next">',
 '<input class="field" id="sfMob" type="tel" inputmode="tel" autocomplete="tel">':
 '<input class="field" id="sfMob" name="mobile" type="tel" inputmode="tel" autocomplete="tel-national" enterkeyhint="next" maxlength="16" required data-rule="phone" data-msg-empty="Please enter your mobile number.">',
 '<input class="field" id="sfZip" inputmode="numeric" autocomplete="postal-code" maxlength="5">':
 '<input class="field" id="sfZip" name="zip" type="text" inputmode="numeric" pattern="[0-9]*" autocomplete="postal-code" maxlength="5" enterkeyhint="send" data-rule="zip">',
 '<input type="text" id="addr" name="address" placeholder="Street address, city" autocomplete="street-address" enterkeyhint="go" required>':
 '<input type="text" id="addr" name="address" placeholder="Street address, city" autocomplete="street-address" autocapitalize="words" spellcheck="false" enterkeyhint="go" required data-rule="address" data-msg-empty="Please enter your home address.">',
}
for a, b in rep.items():
    if a in t: t = t.replace(a, b)
    else: assert b in t, a
p.write_text(t)

p = SRC / "build_pages.py"; t = p.read_text()
a = '<input type="text" id="addr" name="address" placeholder="Street address" autocomplete="street-address" enterkeyhint="go">'
if a in t:
    t = t.replace(a, '<input type="text" id="addr" name="address" placeholder="Street address" autocomplete="street-address" autocapitalize="words" spellcheck="false" enterkeyhint="go" required data-rule="address" data-msg-empty="Please enter your street address.">')
    p.write_text(t)

# ---- app.js: use the shared layer; double-submit protection ----
p = SRC / "app.js"; t = p.read_text()
t = t.replace('''    if (v.length < (state.zipMode ? 5 : 4)) { addr.setAttribute("aria-invalid", "true"); addr.focus(); return; }
    addr.removeAttribute("aria-invalid");''', '''    addr.setAttribute("data-rule", state.zipMode ? "zip" : "address");
    if (!window.UWF.check(addr)) { addr.focus(); return; }''')
t = t.replace('''    var ok = true;
    [$("#fname"), $("#mob")].forEach(function (f) {
      var bad = f.id === "mob" ? f.value.replace(/\\D/g, "").length < 10 : !f.value.trim();
      f.setAttribute("aria-invalid", bad ? "true" : "false"); if (bad && ok) { f.focus(); ok = false; }
    });
    if (ok) { buildDone(sendLead("full")); show(7); }''', '''    if (!window.UWF.checkAll([$("#fname"), $("#mob"), $("#em")])) return;
    var btn = this.querySelector('button[type=submit]');
    if (!window.UWF.busy(btn, true, "Sending…")) return;      /* double-submit protection */
    buildDone(sendLead("full")); show(7);
    setTimeout(function () { window.UWF.busy(btn, false); }, 1500);''')
t = t.replace('''    if (mb.replace(/\\D/g, "").length < 10) { $("#sfMob").setAttribute("aria-invalid", "true"); $("#sfMob").focus(); return; }
    $("#sfMob").setAttribute("aria-invalid", "false");''', '''    if (!window.UWF.checkAll([$("#sfMob"), $("#sfZip")])) return;
    var sbtn = this.querySelector('button[type=submit]');
    if (!window.UWF.busy(sbtn, true, "Sending…")) return;      /* double-submit protection */
    setTimeout(function () { window.UWF.busy(sbtn, false); }, 1500);''')
t = t.replace('''  $("#mob").addEventListener("blur", function () { if (this.value.replace(/\\D/g, "").length >= 10) sendLead("partial"); });''',
              '''  $("#mob").addEventListener("blur", function () { if (window.UWF.digits(this.value).length === 10) sendLead("partial"); });''')
p.write_text(t)
for k in ['window.UWF.check(addr)', 'UWF.checkAll([$("#fname")', 'UWF.checkAll([$("#sfMob")', 'UWF.digits(this.value)']:
    assert k in t, k
print("ok")
