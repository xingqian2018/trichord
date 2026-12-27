/* The page's own script: language switch, formulas, and the figures.
   A figure is a spec (inline JSON): panels with a linear x- and y-domain that hold
   primitive marks in data coordinates. render() below draws a spec as SVG; it mirrors,
   mark by mark, the build's renderer that produced the static figures already in the page.
   If anything here fails, the static figures stay. */
(function () {
  "use strict";

  var SPECS = {};
  var META = {};
  try {
    var all = JSON.parse(document.getElementById("page-data").textContent);
    SPECS = all.specs || {};
    META = all.meta || {};
  } catch (e0) {
    SPECS = {};
    META = {};
  }

  var ANCH = { s: "start", m: "middle", e: "end" };

  function lang() {
    return document.documentElement.getAttribute("data-lang") === "zh" ? "zh" : "en";
  }

  function tx(s) {
    if (s !== null && typeof s === "object") {
      return s[lang()];
    }
    return s;
  }

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function num(v) {
    return String(Math.round(v * 100) / 100);
  }

  function sx(P, v) {
    return P.x0 + (v - P.xd[0]) / (P.xd[1] - P.xd[0]) * P.pw;
  }

  function sy(P, v) {
    return P.y0 + P.ph - (v - P.yd[0]) / (P.yd[1] - P.yd[0]) * P.ph;
  }

  function style(it) {
    var a = "";
    if (it.w !== undefined) {
      a += ' stroke-width="' + num(it.w) + '"';
    }
    if (it.d !== undefined) {
      a += ' stroke-dasharray="' + esc(it.d) + '"';
    }
    if (it.o !== undefined) {
      a += ' opacity="' + num(it.o) + '"';
    }
    if (it.ar) {
      a += ' marker-end="url(#ar-' + esc(it.c) + ')"';
    }
    return a;
  }

  function mark(P, it) {
    var k = it.k;
    var i, pts, s, x, y, cls, a, xa, xb, ya, yb, up, dn, r, out;
    if (k === "line") {
      pts = [];
      for (i = 0; i < it.p.length; i++) {
        pts.push(num(sx(P, it.p[i][0])) + "," + num(sy(P, it.p[i][1])));
      }
      return '<polyline class="ln s-' + esc(it.c) + '" points="' + pts.join(" ") + '"' + style(it) + "/>";
    }
    if (k === "dots") {
      cls = (it.h ? "dot h s-" : "dot f-") + esc(it.c);
      r = it.r - (it.h ? 1 : 0);
      out = "";
      for (i = 0; i < it.p.length; i++) {
        out += '<circle class="' + cls + '" cx="' + num(sx(P, it.p[i][0])) + '" cy="' + num(sy(P, it.p[i][1])) + '" r="' + num(r) + '"/>';
      }
      return out;
    }
    if (k === "rect") {
      xa = sx(P, it.x);
      xb = sx(P, it.x2);
      ya = sy(P, it.y);
      yb = sy(P, it.y2);
      a = "";
      if (it.rx !== undefined) {
        a += ' rx="' + num(it.rx) + '"';
      }
      if (it.o !== undefined) {
        a += ' opacity="' + num(it.o) + '"';
      }
      return '<rect class="' + esc(it.c) + '" x="' + num(Math.min(xa, xb)) + '" y="' + num(Math.min(ya, yb)) +
        '" width="' + num(Math.abs(xb - xa)) + '" height="' + num(Math.abs(yb - ya)) + '"' + a + "/>";
    }
    if (k === "hl") {
      y = num(sy(P, it.y));
      return '<line class="' + esc(it.c) + '" x1="' + num(P.x0) + '" y1="' + y + '" x2="' + num(P.x0 + P.pw) + '" y2="' + y + '"/>';
    }
    if (k === "vl") {
      x = num(sx(P, it.x));
      return '<line class="' + esc(it.c) + '" x1="' + x + '" y1="' + num(P.y0) + '" x2="' + x + '" y2="' + num(P.y0 + P.ph) + '"/>';
    }
    if (k === "seg") {
      return '<line class="sg s-' + esc(it.c) + '" x1="' + num(sx(P, it.x1)) + '" y1="' + num(sy(P, it.y1)) +
        '" x2="' + num(sx(P, it.x2)) + '" y2="' + num(sy(P, it.y2)) + '"' + style(it) + "/>";
    }
    if (k === "text") {
      x = num(sx(P, it.x) + (it.dx || 0));
      y = num(sy(P, it.y) + (it.dy || 0));
      cls = "t" + (it.c ? " " + it.c : "");
      a = ANCH[it.a || "s"];
      s = it.s;
      if (s !== null && typeof s === "object") {
        return '<text class="' + esc(cls) + ' en" x="' + x + '" y="' + y + '" text-anchor="' + a + '">' + esc(s.en) + "</text>" +
          '<text class="' + esc(cls) + ' zh" x="' + x + '" y="' + y + '" text-anchor="' + a + '">' + esc(s.zh) + "</text>";
      }
      return '<text class="' + esc(cls) + '" x="' + x + '" y="' + y + '" text-anchor="' + a + '">' + esc(s) + "</text>";
    }
    if (k === "area") {
      up = [];
      dn = [];
      for (i = 0; i < it.p.length; i++) {
        up.push(num(sx(P, it.p[i][0])) + "," + num(sy(P, it.p[i][2])));
      }
      for (i = it.p.length - 1; i >= 0; i--) {
        dn.push(num(sx(P, it.p[i][0])) + "," + num(sy(P, it.p[i][1])));
      }
      return '<polygon class="ar f-' + esc(it.c) + '" points="' + up.concat(dn).join(" ") + '" opacity="' + num(it.o) + '"/>';
    }
    if (k === "circ") {
      return '<circle class="' + esc(it.c) + '" cx="' + num(sx(P, it.x)) + '" cy="' + num(sy(P, it.y)) + '" r="' + num(it.r) + '"/>';
    }
    return "";
  }

  function render(spec) {
    var out = ['<svg class="chart" viewBox="0 0 ' + num(spec.w) + " " + num(spec.h) + '" role="img" aria-label="' + esc(spec.al || "") + '">'];
    var i, j, P;
    for (i = 0; i < spec.panels.length; i++) {
      P = spec.panels[i];
      for (j = 0; j < P.items.length; j++) {
        out.push(mark(P, P.items[j]));
      }
    }
    out.push('<g class="hv"></g></svg>');
    return out.join("");
  }

  /* ---- hover read-out ------------------------------------------------ */

  function nearest(spec, ux, uy) {
    var best = null;
    var bestD = 1e9;
    var i, j, H, P, row, d, px, py;
    for (i = 0; i < spec.hover.length; i++) {
      H = spec.hover[i];
      P = spec.panels[H.p];
      if (H.m === "x") {
        if (ux < P.x0 - 10 || ux > P.x0 + P.pw + 10 || uy < P.y0 - 10 || uy > P.y0 + P.ph + 10) {
          continue;
        }
        for (j = 0; j < H.rows.length; j++) {
          row = H.rows[j];
          d = Math.abs(sx(P, row.x) - ux);
          if (d < bestD) {
            bestD = d;
            best = { H: H, P: P, row: row };
          }
        }
      } else if (H.m === "y") {
        if (ux < P.x0 - (H.lp || 0) || ux > P.x0 + P.pw + (H.rp || 0) || uy < P.y0 || uy > P.y0 + P.ph) {
          continue;
        }
        for (j = 0; j < H.rows.length; j++) {
          row = H.rows[j];
          d = Math.abs(sy(P, row.y) - uy);
          if (d < bestD) {
            bestD = d;
            best = { H: H, P: P, row: row };
          }
        }
      } else {
        for (j = 0; j < H.rows.length; j++) {
          row = H.rows[j];
          px = sx(P, row.x) - ux;
          py = sy(P, row.y) - uy;
          d = Math.sqrt(px * px + py * py);
          if (d < 34 && d < bestD) {
            bestD = d;
            best = { H: H, P: P, row: row };
          }
        }
      }
    }
    return best;
  }

  function overlay(b) {
    var P = b.P;
    var row = b.row;
    var s = "";
    var i, x, y;
    if (b.H.m === "x") {
      x = num(sx(P, row.x));
      s += '<line class="guide" x1="' + x + '" y1="' + num(P.y0) + '" x2="' + x + '" y2="' + num(P.y0 + P.ph) + '"/>';
      if (row.pts) {
        for (i = 0; i < row.pts.length; i++) {
          s += '<circle class="hp s-' + esc(row.pts[i][1]) + '" cx="' + x + '" cy="' + num(sy(P, row.pts[i][0])) + '" r="4"/>';
        }
      }
    } else if (b.H.m === "y") {
      y = sy(P, row.y);
      s += '<rect class="rowhl" x="' + num(P.x0 - (b.H.lp || 0)) + '" y="' + num(y - 11) + '" width="' + num(P.pw + (b.H.lp || 0) + (b.H.rp || 0)) + '" height="22"/>';
    } else {
      s += '<circle class="hp s-ink" cx="' + num(sx(P, row.x)) + '" cy="' + num(sy(P, row.y)) + '" r="9" fill-opacity="0"/>';
    }
    return s;
  }

  function fillTip(tip, row) {
    var i, r, k, l, v, h;
    while (tip.firstChild) {
      tip.removeChild(tip.firstChild);
    }
    h = document.createElement("div");
    h.className = "tt";
    h.textContent = tx(row.t);
    tip.appendChild(h);
    for (i = 0; i < row.v.length; i++) {
      r = document.createElement("div");
      r.className = "tr";
      k = document.createElement("span");
      k.className = "tk b-" + row.v[i][0];
      l = document.createElement("span");
      l.className = "tl";
      l.textContent = tx(row.v[i][1]);
      v = document.createElement("span");
      v.className = "tv";
      v.textContent = tx(row.v[i][2]);
      r.appendChild(k);
      r.appendChild(l);
      r.appendChild(v);
      tip.appendChild(r);
    }
  }

  function attach(host, spec) {
    var svg = host.querySelector("svg");
    if (!svg || !spec.hover || !spec.hover.length) {
      return;
    }
    var hv = svg.querySelector(".hv");
    var tip = host.querySelector(".tip");
    if (!tip) {
      tip = document.createElement("div");
      tip.className = "tip";
      host.appendChild(tip);
    }
    function hide() {
      tip.style.display = "none";
      if (hv) {
        hv.innerHTML = "";
      }
    }
    function move(ev) {
      var r = svg.getBoundingClientRect();
      if (!r.width || !r.height) {
        return;
      }
      var ux = (ev.clientX - r.left) * spec.w / r.width;
      var uy = (ev.clientY - r.top) * spec.h / r.height;
      var b = nearest(spec, ux, uy);
      if (!b) {
        hide();
        return;
      }
      if (hv) {
        hv.innerHTML = overlay(b);
      }
      fillTip(tip, b.row);
      tip.style.display = "block";
      var hr = host.getBoundingClientRect();
      var tw = tip.offsetWidth;
      var th = tip.offsetHeight;
      var left = ev.clientX - hr.left + 16;
      var top = ev.clientY - hr.top + 16;
      if (left + tw > hr.width - 4) {
        left = ev.clientX - hr.left - tw - 16;
      }
      if (left < 4) {
        left = 4;
      }
      if (top + th > hr.height - 4) {
        top = ev.clientY - hr.top - th - 16;
      }
      if (top < 4) {
        top = 4;
      }
      tip.style.left = left + "px";
      tip.style.top = top + "px";
    }
    svg.addEventListener("pointermove", move);
    svg.addEventListener("pointerdown", move);
    svg.addEventListener("pointerleave", hide);
  }

  function draw(host, name) {
    var spec = SPECS[name];
    var sc = host ? host.querySelector(".figscroll") : null;
    if (!spec || !sc) {
      return;
    }
    try {
      var html = render(spec);
      sc.innerHTML = html;
      host.setAttribute("data-spec", name);
      var old = host.querySelector(".tip");
      if (old) {
        old.style.display = "none";
      }
      attach(host, spec);
    } catch (e1) {
      /* the figure that is already there stays */
    }
  }

  /* ---- controls ------------------------------------------------------- */

  function bindSeg(g) {
    var host = document.getElementById(g.getAttribute("data-fig"));
    var bs = g.querySelectorAll("button");
    function pick(b) {
      var j, on;
      for (j = 0; j < bs.length; j++) {
        on = bs[j] === b;
        bs[j].className = on ? "on" : "";
        bs[j].setAttribute("aria-pressed", on ? "true" : "false");
      }
      draw(host, b.getAttribute("data-spec"));
    }
    function bind(b) {
      b.addEventListener("click", function () {
        pick(b);
      });
    }
    var k;
    for (k = 0; k < bs.length; k++) {
      bind(bs[k]);
    }
  }

  function bindSlider(s) {
    var host = document.getElementById(s.getAttribute("data-fig"));
    var names = s.getAttribute("data-specs").split(",");
    var out = document.getElementById(s.getAttribute("data-out"));
    function upd() {
      var i = parseInt(s.value, 10) || 0;
      if (i < 0) {
        i = 0;
      }
      if (i > names.length - 1) {
        i = names.length - 1;
      }
      draw(host, names[i]);
      var lab = META.labels ? META.labels[names[i]] : null;
      if (out && lab) {
        var en = out.querySelector(".en");
        var zh = out.querySelector(".zh");
        if (en) {
          en.textContent = lab.en;
        }
        if (zh) {
          zh.textContent = lab.zh;
        }
      }
    }
    s.addEventListener("input", upd);
    s.addEventListener("change", upd);
  }

  function setLang(l) {
    var root = document.documentElement;
    root.setAttribute("data-lang", l);
    root.setAttribute("lang", l === "zh" ? "zh-Hans" : "en");
    var bs = document.querySelectorAll(".langsw button");
    var i, on;
    for (i = 0; i < bs.length; i++) {
      on = bs[i].getAttribute("data-lang") === l;
      bs[i].className = on ? "on" : "";
      bs[i].setAttribute("aria-pressed", on ? "true" : "false");
    }
    if (META.title && META.title[l]) {
      document.title = META.title[l];
    }
    try {
      window.localStorage.setItem("loop-page-lang", l);
    } catch (e2) {
      /* no storage: the choice lasts for this view */
    }
  }

  function bindLang() {
    var bs = document.querySelectorAll(".langsw button");
    function bind(b) {
      b.addEventListener("click", function () {
        setLang(b.getAttribute("data-lang"));
      });
    }
    var i;
    for (i = 0; i < bs.length; i++) {
      bind(bs[i]);
    }
    setLang(lang());
  }

  function math() {
    if (typeof window.renderMathInElement !== "function") {
      return;
    }
    try {
      window.renderMathInElement(document.body, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "\\(", right: "\\)", display: false }
        ],
        throwOnError: false,
        strict: false,
        trust: function (ctx) {
          return ctx.command === "\\htmlClass";
        },
        ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code", "option", "svg"]
      });
    } catch (e3) {
      /* the TeX source stays readable */
    }
  }

  function start() {
    var i;
    try {
      bindLang();
    } catch (e4) {
      /* the page stays in its default language */
    }
    math();
    var figs = document.querySelectorAll(".figbox[data-spec]");
    for (i = 0; i < figs.length; i++) {
      draw(figs[i], figs[i].getAttribute("data-spec"));
    }
    var segs = document.querySelectorAll(".ctl .seg[data-fig]");
    for (i = 0; i < segs.length; i++) {
      bindSeg(segs[i]);
    }
    var sl = document.querySelectorAll("input.stepper");
    for (i = 0; i < sl.length; i++) {
      bindSlider(sl[i]);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
