"""Owner form detail 17/12: every text field gets a clear-all (x) button inside its right edge.
Shown only while the field has content; one tap empties the field and returns focus to it.
Applies to every page (chrome.py JS/CSS), every form, every text-like input."""
import pathlib
SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
p = SRC / "chrome.py"; t = p.read_text()

CSS = '''
/* Clear-all button inside text fields (owner 17/12) */
.clr{position:relative;display:block;min-width:0}
.clr>input{width:100%;padding-right:44px!important}
.clr-x{position:absolute;top:50%;right:6px;transform:translateY(-50%);width:32px;height:32px;border:0;border-radius:50%;background:transparent;color:var(--navy);display:grid;place-items:center;cursor:pointer;opacity:.55;transition:opacity .15s,background .15s}
.clr-x::before{content:"";width:20px;height:20px;border-radius:50%;background:#E3EBF0 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M6.5 6.5l7 7M13.5 6.5l-7 7' stroke='%2309283E' stroke-width='1.8' stroke-linecap='round'/%3E%3C/svg%3E") center/20px no-repeat}
.clr-x:hover,.clr-x:focus-visible{opacity:1}
.clr-x:hover::before{background-color:#D3E9DB}
.clr-x:focus-visible{outline:2px solid var(--green);outline-offset:1px}
.clr-x[hidden]{display:none}
.tone-navy .clr-x::before,.final .clr-x::before{background-color:#D9E4EA}
'''

JS = r'''
/* clear-all (x) inside every text field (owner 17/12) */
var CLR='input[type=text],input[type=tel],input[type=email],input[type=search],input:not([type])';
function clr(inp){if(inp.closest('.clr')||inp.classList.contains('hp')||inp.type==='hidden'||inp.closest('[aria-hidden=true]'))return;
var w=d.createElement('span');w.className='clr';var cs=getComputedStyle(inp);w.style.flex=cs.flex;w.style.gridColumn=cs.gridColumn;
inp.parentNode.insertBefore(w,inp);w.appendChild(inp);
var x=d.createElement('button');x.type='button';x.className='clr-x';x.hidden=!inp.value;x.setAttribute('aria-label','Clear '+((inp.labels&&inp.labels[0]&&inp.labels[0].textContent.trim())||'field'));w.appendChild(x);
var up=function(){x.hidden=!inp.value};inp.addEventListener('input',up);inp.addEventListener('change',up);
x.addEventListener('mousedown',function(e){e.preventDefault()});
x.addEventListener('click',function(){inp.value='';inp.dispatchEvent(new Event('input',{bubbles:true}));inp.removeAttribute('aria-invalid');x.hidden=true;inp.focus()});
inp._clrSync=up}
d.querySelectorAll(CLR).forEach(clr);
/* values set by script (prefill, autocomplete) */
var desc=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value');
Object.defineProperty(HTMLInputElement.prototype,'value',{configurable:true,get:function(){return desc.get.call(this)},set:function(v){desc.set.call(this,v);if(this._clrSync)this._clrSync()}});
'''

if ".clr-x{" not in t:
    i = t.index('/* Footer */')
    t = t[:i] + CSS.strip() + "\n\n" + t[i:]
    end = t.rindex('})();"""')
    t = t[:end] + JS.strip() + "\n" + t[end:]
    p.write_text(t)
print("ok")
