"""One-off patch (QA #12): phone carousels get dots + prev/next buttons."""
import pathlib
SRC = pathlib.Path(__file__).resolve().parent.parent / "src"

p = SRC / "index.src.html"; t = p.read_text()
if 'data-carousel="Backup options"' not in t:
    t = t.replace('<div class="stay" id="stayCards"></div>', '<div class="stay" id="stayCards" data-carousel="Backup options"></div>')
    t = t.replace('<div class="seasons">', '<div class="seasons" data-carousel="Seasons">', 1)
    t = t.replace('/* Seasons S08 */', '''/* Phone carousels (QA #12): dots + arrows, shown only while the row scrolls sideways */
.car-ctl{display:flex;align-items:center;justify-content:center;gap:14px;margin-top:6px}
.car-ctl[hidden]{display:none}
.car-btn{width:40px;height:40px;border-radius:50%;border:1px solid var(--line);background:#fff;color:var(--navy);display:grid;place-items:center;cursor:pointer;font-size:1.3rem;line-height:1}
.car-btn:disabled{opacity:.35;cursor:default}
.car-btn:focus-visible,.car-dot:focus-visible{outline:2px solid var(--green);outline-offset:2px}
.car-dots{display:flex;gap:2px}
.car-dot{width:24px;height:24px;border:0;background:none;padding:0;display:grid;place-items:center;cursor:pointer}
.car-dot::before{content:"";width:8px;height:8px;border-radius:50%;background:#C5D3DB;transition:width .2s,background .2s}
.car-dot[aria-current=true]::before{width:22px;border-radius:4px;background:var(--green)}
/* Seasons S08 */''', 1)
    p.write_text(t)

JS = '''
  /* ---------- Phone carousels (QA #12): dots + prev/next, synced with swipe ---------- */
  function carousel(row) {
    var items = [].slice.call(row.children); if (items.length < 2) return;
    var ctl = document.createElement("div"); ctl.className = "car-ctl";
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
'''
p = SRC / "app.js"; t = p.read_text().rstrip()
if "function carousel(row)" not in t:
    assert t.endswith("})();")
    t = t[:-5] + JS + "})();\n"
    p.write_text(t)
print("ok")
