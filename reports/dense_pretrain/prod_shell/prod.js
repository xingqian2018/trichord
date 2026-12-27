// reports_xx/prod_shell/prod.js：生产训练进度页的脚本（12-04 起是固定文件，直接改这里，按 F5 就生效；公开版用的 prod_public.js 由
// gen_prod_progress.py 从这里去掉整行注释后自动生成，别手改那个）。页面外壳（prod_progress*.html）先取 prod_data/<页>.html 这份数据片段
// 放进 <main>，运行片段里的脚本，再加载这个文件。片段 = 后台收集好的数据（gen_prod_progress.py --loop 每轮重写）
var TXT = {};
try { TXT = JSON.parse(document.getElementById('txt').textContent); } catch (e) {}
var tabs = document.querySelectorAll('.tab');
function show(id) {
  tabs.forEach(function (b) { var on = b.dataset.t === id; b.classList.toggle('on', on); document.getElementById(b.dataset.t).hidden = !on; });
}
tabs.forEach(function (b) { b.onclick = function () { show(b.dataset.t); location.hash = b.dataset.t.slice(2); }; });
if (document.getElementById('p-' + location.hash.slice(1))) show('p-' + location.hash.slice(1));
// 子 tab（训练 / 测试）；选的是哪个记在浏览器里，页面自动刷新后不会跳回去
var subsel = {};
try { subsel = JSON.parse(sessionStorage.getItem('sub')) || {}; } catch (e) {}
function showsub(b) {
  b.parentNode.querySelectorAll('.sub').forEach(function (x) { x.classList.toggle('on', x === b); document.getElementById(x.dataset.s).hidden = x !== b; });
}
document.querySelectorAll('.sub').forEach(function (b) {
  var run = b.parentNode.parentNode.id;
  b.onclick = function () { showsub(b); subsel[run] = b.dataset.s; try { sessionStorage.setItem('sub', JSON.stringify(subsel)); } catch (e) {} };
  if (subsel[run] === b.dataset.s) showsub(b);
});
// ---- val_loss 测试：窗口（8K / 32K）、视图（val_loss / bpb）、图的指标（默认 overall_tsqw）、实验列表的勾选，都记在浏览器里
// 默认 32K、val_loss、overall_tsqw（用户 11-23："32K 是 default 选项"）。记选择的键名从 iso 换成 iso32：之前存下的 8K 选择作废，打开就是 32K
// 每个有测试的 run 一份图的数据（DS[run]）；按钮和勾选两个 run 共用：在 461B 选了 8K，切到 59B 也是 8K
var DS = {}, D = null, sel = {w: '32k', v: 'loss', m: '00_overall_tsqw', tc: 'l5k', rm: 'max', hm: 'vio', sec: 'train', cmp: {}}, on = {};      // tc = 训练曲线看哪个视图：all / l1k（Latest 1000）/ l5k（Latest 5000，默认）
document.querySelectorAll('.isodata').forEach(function (x) { try { DS[x.dataset.run] = JSON.parse(x.textContent); D = D || DS[x.dataset.run]; } catch (e) {} });
// 页面每 5 分钟自己重新加载一次（下面的定时器；12-03 前是 2 分钟）。只有这种自动刷新才恢复刚才选的窗口 / 视图 / 指标；手动打开或刷新一律回到默认
// （用户 11-23 两次说"32K 是默认选项"：点过一次 8K 之后，刷新还是 8K，看起来像默认不是 32K）
var AUTO = false;
try { AUTO = sessionStorage.getItem('auto') === '1'; sessionStorage.removeItem('auto'); } catch (e) {}
// 12-04 用户："整页跳回顶部，并且回到default tab页面"：每 5 分钟只问一下服务器数据片段（window.__DATA）的 Last-Modified（HEAD），没变就不重新加载；
// 变了才重新加载，加载前记下滚动位置和每个按钮组选中的是哪个（按页面里的顺序），加载完点回去、滚回原处
var VIEWBTN = '.tab,.sub,.sw,.zw,.rmb,.hob,.hzb,.hmb,.dsw', LM0 = null;
function lastMod(cb) {
  try {
    fetch(window.__DATA, {method: 'HEAD', cache: 'no-store'})
      .then(function (r) { cb(r.ok ? r.headers.get('Last-Modified') : null); }, function () { cb(null); });
  } catch (e) { cb(null); }
}
LM0 = window.__LM || null;
if (!LM0) lastMod(function (v) { LM0 = v; });
function autoReload() {
  // 放大窗口开着的时候不刷新，关掉以后再刷；"downstream 测试样本"子 tab 开着的时候也不刷新（正在读回答，刷新会跳回页面顶上；它的内容也不随刷新变）
  if (document.querySelector('.zoom') || (window.__smpOpen && window.__smpOpen())) { setTimeout(autoReload, 15000); return; }
  lastMod(function (v) {
    if (!v || !LM0 || v === LM0) { if (!LM0) LM0 = v; setTimeout(autoReload, 300000); return; }
    var on = [], all = document.querySelectorAll(VIEWBTN);
    for (var i = 0; i < all.length; i++) if (all[i].classList.contains('on')) on.push(i);
    try { sessionStorage.setItem('auto', '1'); sessionStorage.setItem('view', JSON.stringify({n: all.length, on: on, y: window.scrollY})); } catch (e) {}
    location.reload();
  });
}
setTimeout(autoReload, 300000);          // 12-03 用户："把报告的刷新频率降低点点"：2 分钟 -> 5 分钟（12-04 起只在文件变了时才真的重新加载）
setTimeout(function () {         // 这个文件跑完以后（片段已经在页面里）：点回原来的选择、滚回原处
  var v = null;
  try { v = AUTO ? JSON.parse(sessionStorage.getItem('view')) : null; sessionStorage.removeItem('view'); } catch (e) {}
  if (!v) return;
  var all = document.querySelectorAll(VIEWBTN);
  if (all.length === v.n) v.on.forEach(function (i) { var b = all[i]; if (b && !b.classList.contains('on') && !b.disabled && b.offsetParent !== undefined) b.click(); });
  function back() { window.scrollTo(0, v.y || 0); }
  setTimeout(back, 0); setTimeout(back, 400); setTimeout(back, 1200);
}, 0);
// 点击放大（训练曲线）：把点到的那一格（标题 + 图）复制到一个盖在页面上的大窗口里；点窗口外面、右上角的 ×，或按 Esc 关掉
function closeZoom() {
  var z = document.querySelector('.zoom'); if (z) z.parentNode.removeChild(z);
  document.querySelectorAll('.htip').forEach(function (t) { t.hidden = true; });      // 悬停的小窗口跟着关
}
document.addEventListener('click', function (ev) {
  if (!ev.target.closest) return;
  // router 那一格里的指标按钮：页面上和放大窗口里都是这一处管（先于下面的放大逻辑，点按钮不开窗口、不关窗口）
  // vio / 过欠载页签里的选项（一张图，选画哪个）：所有卡片一起跟
  var obt = ev.target.closest('.hob');
  if (obt) { sel.ho = sel.ho || {}; sel.ho[hoKey(obt)] = obt.dataset.o; applyHo(); try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {} return; }
  // 僵尸神经元页签里的子页签（死神经元 / 弱神经元，用户 12-14）：所有卡片一起跟
  var zbt = ev.target.closest('.hzb');
  if (zbt) { sel.hz = sel.hz || {}; sel.hz[zbt.closest('.hm').dataset.h] = zbt.dataset.z; applyHz(); try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {} return; }
  var rb = ev.target.closest('.rmb');
  if (rb) { sel.rm = rb.dataset.m; applyRm(); try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {} return; }
  // Router health 热力图的页签按钮：同样页面上和放大窗口里都管；灰的（还没有数据的）不管
  var hb = ev.target.closest('.hmb');
  if (hb) { if (!hb.disabled) { sel.hm = hb.dataset.h; applyHm(); try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {} } return; }
  if (ev.target.closest('select')) return;      // bias 分布的下拉框：点它不开 / 不关放大窗口
  var z = ev.target.closest('.zoom');
  if (z) { if (ev.target === z || ev.target.closest('.zoomx')) closeZoom(); return; }
  var cell = ev.target.closest('.zoomable');
  if (!cell) return;
  // 同一张图在每个视图（All / Latest 1000 / Latest 5000）里各有一格（几个 .tcgrid 里同一个位置）：放大窗口里可以切换，打开时是页面上正在看的那个
  var grid = cell.parentNode, idx = Array.prototype.indexOf.call(grid.children, cell), views = {}, names = [], n = 0;
  if (grid.classList.contains('tcgrid')) {
    Array.prototype.forEach.call(grid.parentNode.querySelectorAll('.tcgrid'), function (g) {
      if (g.children[idx]) { views[g.dataset.x] = g.children[idx]; names.push([g.dataset.x, g.dataset.n || g.dataset.x]); n++; }
    });
  }
  var box = document.createElement('div');
  box.className = 'zoom' + (cell.closest('.cmpon') ? ' cmpon' : '');      // 这个 run 勾了 Compare with：放大窗口里也是带对比线的那一份
  box.innerHTML = '<div class="zoombox"><button class="zoomx" aria-label="close">×</button>'
    + (n > 1 ? '<div class="tog">' + names.map(function (v) { return '<button class="zw" data-x="' + v[0] + '">' + escH(v[1]) + '</button>'; }).join('') + '</div>' : '')
    + '<div class="zoombody"></div></div>';
  document.body.appendChild(box);
  function showView(v) {
    box.querySelector('.zoombody').innerHTML = (views[v] || cell).innerHTML;
    Array.prototype.forEach.call(box.querySelectorAll('.zw'), function (b) { b.classList.toggle('on', b.dataset.x === v); });
  }
  Array.prototype.forEach.call(box.querySelectorAll('.zw'), function (b) { b.onclick = function () { showView(b.dataset.x); }; });
  showView(grid.dataset.x || 'all');
});
document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') closeZoom(); });
try { var old = AUTO ? (JSON.parse(sessionStorage.getItem('iso32')) || {}) : {}; for (var k in old) sel[k] = old[k]; } catch (e) {}
if (!sel.cmp || typeof sel.cmp !== 'object') sel.cmp = {};
// "Compare with …" 勾选框（"现在的数字"那张表的第 4 列，默认不勾）：这个 run 的训练曲线换成带绿色对比线的那一份。每个 run 各记各的
function applyCmp() {
  document.querySelectorAll('.cmpcb').forEach(function (c) {
    var onc = !!sel.cmp[c.dataset.run], sec = document.getElementById('p-' + c.dataset.run);
    c.checked = onc;
    if (sec) sec.classList.toggle('cmpon', onc);
  });
}
document.querySelectorAll('.cmpcb').forEach(function (c) {
  c.onchange = function () { sel.cmp[c.dataset.run] = c.checked; applyCmp(); try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {} };
});
var rms = []; document.querySelectorAll('.rmb').forEach(function (b) { rms.push(b.dataset.m); });
if (rms.length && rms.indexOf(sel.rm) < 0) sel.rm = 'max';       // 记住的 router 指标已经没有了（比如 11-27 那半小时的各层热力图按钮）：回到默认
var hms = []; document.querySelectorAll('.hmb').forEach(function (b) { if (!b.disabled && hms.indexOf(b.dataset.h) < 0) hms.push(b.dataset.h); });
if (hms.length && hms.indexOf(sel.hm) < 0) sel.hm = hms.indexOf('vio') >= 0 ? 'vio' : hms[0];      // 记住的页签已经没有了：回到默认
// 放大窗口里的悬停（用户 11-29："放大图hover能否给个hover pin pointer然后window告诉数值"，随后"但是小图的hover就不用了"）。
// 只在放大窗口里；页面上的小图没有悬停（热力图小图原来的悬停小窗口也去掉了）：
// 曲线图 = 鼠标所在的那一步钉一条虚竖线，每条线 / 每组点上离它最近的那个点画一个圈，旁边小窗口写 step 和每条的数
//   （数在页面最后的 hvdata 里，图上 data-hs 写着用哪几份，见 Python 的 hv_ref）；一条线在这一步附近没有点（比如另一个 run 还没跑到）就不写它；
// 热力图（用户 11-29："如果hover记得选中的位置给个box，然后hover数字，层数，和iteration"）= 鼠标那一格描一个框、拉两条虚线到两根坐标轴，
//   小窗口写层号、iteration、这张图的数（数在 svg 的 data-v 里：uint16 = 值 × 10^dec + 32768，65535 = 没有读数，见 heat_svg）
(function () {
  var HV = null, cache = {}, tip = null, last = null, NS = 'http://www.w3.org/2000/svg';
  function data(id) {
    if (!(id in cache)) {
      if (!HV) { try { HV = JSON.parse(document.getElementById('hvdata').textContent); } catch (e) { HV = {}; } }
      var s = HV[id];
      if (!s) { cache[id] = null; return null; }
      var b = atob(s.slice(4)), u = new Uint8Array(b.length);
      for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
      var n = new DataView(u.buffer).getUint32(0, true);
      cache[id] = {x: new Uint32Array(u.buffer, 4, n), v: new Float32Array(u.buffer, 4 + 4 * n, n)};
    }
    return cache[id];
  }
  function near(a, s) {
    var lo = 0, hi = a.length - 1;
    while (hi - lo > 1) { var m = (lo + hi) >> 1; if (a[m] < s) lo = m; else hi = m; }
    return Math.abs(a[lo] - s) <= Math.abs(a[hi] - s) ? lo : hi;
  }
  function el(name, at) { var e = document.createElementNS(NS, name); for (var k in at) e.setAttribute(k, at[k]); return e; }
  function unpin() { if (last) { var g = last.querySelector('.hpin'); if (g) g.parentNode.removeChild(g); last = null; } }
  function hide() { unpin(); if (tip) tip.hidden = true; }
  function show(e, html) {
    if (!tip) { tip = document.createElement('div'); tip.className = 'htip hv'; document.body.appendChild(tip); }
    tip.innerHTML = html; tip.hidden = false;
    var w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = (e.clientX + 16 + w > window.innerWidth ? e.clientX - 16 - w : e.clientX + 16) + 'px';
    tip.style.top = Math.max(4, Math.min(e.clientY + 16, window.innerHeight - h - 4)) + 'px';
  }
  function pin(svg, kids) {
    unpin(); last = svg;
    var g = el('g', {'class': 'hpin'});
    kids.forEach(function (k) { g.appendChild(k); });
    svg.appendChild(g);
  }
  document.addEventListener('mousemove', function (e) {
    var svg = e.target && e.target.closest ? e.target.closest('.zoombox svg[data-hs], .zoombox svg.heat') : null;
    if (!svg) { hide(); return; }
    var r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal, p = svg.dataset.plot.split(',').map(Number);
    var x = (e.clientX - r.left) * vb.width / r.width, y = (e.clientY - r.top) * vb.height / r.height;
    if (x < p[0] || x > p[0] + p[2] || y < p[1] || y > p[1] + p[3]) { hide(); return; }
    if (svg.classList.contains('heat')) {
      var L = svg.dataset.layers.split(','), nc = Number(svg.dataset.ncol), cw = p[2] / nc, ch = p[3] / L.length;
      var j = Math.min(nc - 1, Math.floor((x - p[0]) / cw)), i = Math.min(L.length - 1, Math.floor((y - p[1]) / ch));   // i = 从上往下第几行
      var li = L.length - 1 - i, cx = p[0] + (j + 0.5) * cw, cy = p[1] + (i + 0.5) * ch;                               // 最深的层在最上面
      if (!svg._hv) {
        var hb = atob(svg.dataset.v), ha = new Uint16Array(hb.length / 2);
        for (var q = 0; q < ha.length; q++) ha[q] = hb.charCodeAt(2 * q) | (hb.charCodeAt(2 * q + 1) << 8);
        svg._hv = ha;
      }
      var hv = svg._hv[li * nc + j], st = Number(svg.dataset.x0) + (j + 1) * Number(svg.dataset.stride);
      pin(svg, [el('line', {x1: p[0], x2: p[0] + j * cw, y1: cy, y2: cy}), el('line', {x1: cx, x2: cx, y1: p[1] + (i + 1) * ch, y2: p[1] + p[3]}),
                el('rect', {x: p[0] + j * cw, y: p[1] + i * ch, width: cw, height: ch})]);
      show(e, '<div class="hr">' + escH(svg.dataset.lw) + '<b>' + L[li] + '</b></div><div class="hr">iteration<b>' + st.toLocaleString('en-US') + '</b></div>'
        + '<div class="hr">' + escH(svg.dataset.nm) + '<b>' + (hv === 65535 ? '-' : ((hv - 32768) / Number(svg.dataset.sc)).toFixed(Number(svg.dataset.dec)).replace('-', '−')) + '</b></div>');
      return;
    }
    var hs = svg._hs || (svg._hs = JSON.parse(svg.dataset.hs)), xr = svg.dataset.xr.split(',').map(Number), yr = svg.dataset.yr.split(',').map(Number);
    var dec = Number(svg.dataset.dec), s = xr[0] + (x - p[0]) / p[2] * (xr[1] - xr[0]);
    function X(v) { return p[0] + (v - xr[0]) / (xr[1] - xr[0]) * p[2]; }
    function Y(v) { return Math.min(Math.max(p[1] + (yr[1] - v) / (yr[1] - yr[0]) * p[3], p[1]), p[1] + p[3]); }
    var rows = [], kids = [], s0 = null;
    hs.forEach(function (h) {
      var d = data(h[0]);
      if (!d || !d.x.length) return;
      var n = d.x.length, gap = n > 1 ? (d.x[n - 1] - d.x[0]) / (n - 1) : xr[1] - xr[0], tol = Math.max(gap, 0.05 * (xr[1] - xr[0]));   // 横轴右端比最新一步多留了一截（All 是 3 %）：停在那一截里也写最后一个点
      if (s < d.x[0] - tol || s > d.x[n - 1] + tol) return;      // 这一步附近这条线没有点
      var k = near(d.x, s);
      if (s0 === null) s0 = d.x[k];
      rows.push([h, d.x[k], d.v[k]]);
      kids.push(el('circle', {cx: X(d.x[k]).toFixed(1), cy: Y(d.v[k]).toFixed(1), r: 4, fill: 'var(--' + h[2] + ')'}));
    });
    if (!rows.length) { hide(); return; }
    kids.unshift(el('line', {x1: X(s0).toFixed(1), x2: X(s0).toFixed(1), y1: p[1], y2: p[1] + p[3]}));
    pin(svg, kids);
    show(e, '<div class="hh">step ' + s0.toLocaleString('en-US') + '</div>' + rows.map(function (q) {
      return '<div class="hr"><i style="background:var(--' + q[0][2] + ')"></i>' + escH(q[0][1])
        + (q[1] !== s0 ? ' <span>step ' + q[1].toLocaleString('en-US') + '</span>' : '')
        + '<b>' + q[2].toFixed(dec).replace('-', '−') + '</b></div>';
    }).join(''));
  });
})();
// router 那一格：只显示选中的指标（图、标题上的数、说明各一份，class rm + data-m）；两个 run、三个视图、放大窗口一起跟
function applyRm() {
  document.querySelectorAll('.rm').forEach(function (e) { e.hidden = e.dataset.m !== sel.rm; });
  document.querySelectorAll('.rmb').forEach(function (b) { b.classList.toggle('on', b.dataset.m === sel.rm); });
}
// Router health 热力图：只显示选中的页签（每个页签一个 .hm，按钮 .hmb）；两个 run、三个视图、放大窗口一起跟。
// 一张卡片里没有选中的那个页签（那个 run 还没有这项数据）：显示它的第一个页签
// 选项的记忆按"页签"或"页签:子页签"分开（子页签 = .hzs，各有自己的一排选项）
function hoKey(el) { var z = el.closest('.hzs'); return el.closest('.hm').dataset.h + (z ? ':' + z.dataset.z : ''); }
function applyHo() {
  var ho = sel.ho || {};
  document.querySelectorAll('.hm').forEach(function (m) {
    var groups = m.querySelectorAll('.hzs');
    (groups.length ? Array.prototype.slice.call(groups) : [m]).forEach(function (g) {
      var opts = g.querySelectorAll('.hopt');
      if (!opts.length) return;
      var key = m.dataset.h + (g === m ? '' : ':' + g.dataset.z);
      var want = ho[key], ok = Array.prototype.some.call(opts, function (o) { return o.dataset.o === want; }), cur = ok ? want : opts[0].dataset.o;
      Array.prototype.forEach.call(opts, function (o) { o.hidden = o.dataset.o !== cur; });
      Array.prototype.forEach.call(g.querySelectorAll('.hob'), function (b) { b.classList.toggle('on', b.dataset.o === cur); });
    });
  });
}
function applyHz() {
  var hz = sel.hz || {};
  document.querySelectorAll('.hm').forEach(function (m) {
    var groups = m.querySelectorAll('.hzs');
    if (!groups.length) return;
    var want = hz[m.dataset.h], ok = Array.prototype.some.call(groups, function (g) { return g.dataset.z === want; }), cur = ok ? want : groups[0].dataset.z;
    Array.prototype.forEach.call(groups, function (g) { g.hidden = g.dataset.z !== cur; });
    Array.prototype.forEach.call(m.querySelectorAll('.hzb'), function (b) { b.classList.toggle('on', b.dataset.z === cur); });
  });
}
function applyHm() {
  var cards = [];
  document.querySelectorAll('.hm').forEach(function (e) { if (cards.indexOf(e.parentNode) < 0) cards.push(e.parentNode); });
  cards.forEach(function (c) {
    var kids = Array.prototype.filter.call(c.children, function (e) { return e.classList.contains('hm'); });
    var cur = kids.some(function (e) { return e.dataset.h === sel.hm; }) ? sel.hm : kids[0].dataset.h;
    kids.forEach(function (e) { e.hidden = e.dataset.h !== cur; });
    Array.prototype.forEach.call(c.querySelectorAll('.hmb'), function (b) { b.classList.toggle('on', b.dataset.h === cur); });
  });
}
var tcs = []; document.querySelectorAll('.tcgrid').forEach(function (g) { tcs.push(g.dataset.x); });
if (sel.sec !== 'rh' || !document.querySelector('.rhcard')) sel.sec = 'train';      // 公开版没有路由健康
if (tcs.length && tcs.indexOf(sel.tc) < 0) sel.tc = 'l5k';       // 记住的视图已经没有了（原来的 latest）：回到默认
if (D && !(sel.m in D.metrics)) sel.m = '00_overall_tsqw';      // 记住的指标已经不在按钮里（比如去掉的 val_v2 分项）：回到默认
if (D) D.refs.forEach(function (r) { on[r.id] = r.on; });
try { var oldon = JSON.parse(sessionStorage.getItem('refs2')) || {}; for (var k2 in oldon) if (k2 in on) on[k2] = oldon[k2]; } catch (e) {}
// baseline 虚线旁边写模型名字（用户 11-24："当 ---- 横线 被选中显示的时候，请再附近legend一下这个baseline模型的名字"）：只在 val_loss 主图里写。
// 小图里写过一个小时，用户让删了（11-24 19:0x："你还是把legend在小图里面给删除了"），小图不要再加名字。函数本体在
// prod_downstream_charts.REF_LABELS_JS，生成页面时换进来（page_js）；那个模块读不了时是下面这个空函数，图照画、只是没有名字
var refLabels = function (lines, box, fs, avoid, esc) {
    var placed = (avoid || []).slice(), out = [], th = fs + 1;
    lines.forEach(function (l) { placed.push({x0: box.x0, x1: box.x1, y0: l.y - 1.5, y1: l.y + 1.5}); });
    function tw(s) { var n = 0, i; for (i = 0; i < s.length; i++) n += s.charCodeAt(i) > 0x2e7f ? fs : fs * 0.6; return n; }
    function free(b, hard) { return placed.every(function (p) { return (hard && p.soft) || b.x1 <= p.x0 || b.x0 >= p.x1 || b.y1 <= p.y0 || b.y0 >= p.y1; }); }
    lines.slice().sort(function (a, b) { return a.y - b.y; }).forEach(function (l) {
      var name = String(l.name), cut = name, maxw = box.x1 - box.x0 - 8;
      while (cut.length > 3 && tw(cut === name ? cut : cut + '…') > maxw) cut = cut.slice(0, -1);
      if (cut !== name) name = cut + '…';
      var wd = tw(name), right = l.side === 'r', n = Math.max(0, Math.floor((maxw - wd) / 24)), xs = [], best = null, hard, off, i, up, b;
      for (i = 0; i <= n; i++) xs.push(right ? box.x1 - 4 - wd - 24 * i : box.x0 + 4 + 24 * i);
      xs.push(right ? box.x0 + 4 : box.x1 - 4 - wd);
      function at(x, up, off) {
        return up ? {x0: x - 1, x1: x + wd + 1, y0: l.y - 3 - th - off, y1: l.y - 2 - off, up: 1} : {x0: x - 1, x1: x + wd + 1, y0: l.y + 2 + off, y1: l.y + 3 + th + off, up: 0};
      }
      for (off = 0; off <= 2 * th + 4 && !best; off += 2) {
        for (hard = 0; hard <= 1 && !best; hard++) {
          for (i = 0; i < xs.length && !best; i++) {
            for (up = 1; up >= 0 && !best; up--) {
              b = at(xs[i], up, off);
              if (b.y0 >= box.y0 - 6 && b.y1 <= box.y1 - 1 && free(b, hard)) best = b;
            }
          }
        }
      }
      if (!best) return;
      placed.push(best);
      out.push('<text class="reflab" x="' + (best.x0 + 1).toFixed(1) + '" y="' + (best.up ? best.y1 - 2 : best.y0 - 1 + fs).toFixed(1) + '" style="fill:var(' + l.col + ');font-size:' + fs
               + 'px;font-weight:600;paint-order:stroke;stroke:var(--surface);stroke-width:3px;stroke-linejoin:round">' + esc(name) + '</text>');
    });
    return out.join('');
  };
function ptBoxes(list, r) { return list.map(function (q) { return {x0: q[0] - r, x1: q[0] + r, y0: q[1] - r, y1: q[1] + r, soft: 1}; }); }
function escH(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
// 另一个 run 的曲线（59B derisk）只画和当前进度相近的点 = 落在这张图横轴范围里的点。横轴本来就比当前 run 的最新一步多留一截
// （用户 11-23："我们不是有个range吗.... 就是图本身并不是exactly fit"），不为了曲线去放宽横轴。返回 {pts, xmax}
function nearCurve(cpts, last, xmax) {
  return {pts: cpts.filter(function (p) { return p[0] <= xmax; }), xmax: xmax};
}
// 一张图：pts = [[step, 值]]（这个 run 的各个 checkpoint），refs = [{name, col, v}]（画成水平虚线的 baseline），
// curves = [{name, col, pts}]（另一个 run 相近步数的 checkpoint，画成细线 + 小点）；纵轴的范围容纳这些点和线
// fc = [[值, 悬停文字, 淡不淡]] 或 null：外推的点，画成图最右边的空心圆（只有 overall_tsqw 的 val_loss 有，见 Python 里的 FORECAST）；纵轴也容纳它们。
// 第三项是 1 的（Phase 1 结束）线条淡一些，好和训练结束那个分开
// val_loss 图的悬停（页面上的图本身就有，不用放大）：鼠标所在的那一步钉一条虚竖线，每条线上离它最近的点画一个圈，
// 旁边小窗口写 step、每条线的数、勾上的 baseline 的数（chartSVG 把数登记在 ISOHV）
var ISOHV = [];
(function () {
  var tip = null, last = null, NS = 'http://www.w3.org/2000/svg';
  function el(name, at) { var e = document.createElementNS(NS, name); for (var k in at) e.setAttribute(k, at[k]); return e; }
  function hide() { if (last) { var g = last.querySelector('.hpin'); if (g) g.parentNode.removeChild(g); last = null; } if (tip) tip.hidden = true; }
  document.addEventListener('mousemove', function (e) {
    var svg = e.target && e.target.closest ? e.target.closest('svg.isosvg') : null;
    var H = svg ? ISOHV[Number(svg.dataset.hi)] : null;
    if (!H) { if (last || (tip && !tip.hidden)) hide(); return; }
    var r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal, p = H.p;
    var x = (e.clientX - r.left) * vb.width / r.width, y = (e.clientY - r.top) * vb.height / r.height;
    if (x < p[0] - 6 || x > p[0] + p[2] + 6 || y < p[1] || y > p[1] + p[3]) { hide(); return; }
    var s = (x - p[0]) / p[2] * H.xmax;
    function X(v) { return p[0] + v / H.xmax * p[2]; }
    function Y(v) { return p[1] + (H.b - v) / (H.b - H.a) * p[3]; }
    var rows = [], s0 = null;
    H.series.forEach(function (c) {
      var n = c.pts.length;
      if (!n) return;
      var k = 0;
      for (var j = 1; j < n; j++) if (Math.abs(c.pts[j][0] - s) < Math.abs(c.pts[k][0] - s)) k = j;
      var gap = n > 1 ? (c.pts[n - 1][0] - c.pts[0][0]) / (n - 1) : H.xmax, tol = Math.max(gap, 0.04 * H.xmax);
      if (Math.abs(c.pts[k][0] - s) > tol) return;
      if (s0 === null) s0 = c.pts[k][0];
      rows.push([c, c.pts[k][0], c.pts[k][1]]);
    });
    if (!rows.length) { hide(); return; }
    if (last) { var og = last.querySelector('.hpin'); if (og) og.parentNode.removeChild(og); }
    var g = el('g', {'class': 'hpin'});
    g.appendChild(el('line', {x1: X(s0).toFixed(1), x2: X(s0).toFixed(1), y1: p[1], y2: p[1] + p[3]}));
    rows.forEach(function (q) { g.appendChild(el('circle', {cx: X(q[1]).toFixed(1), cy: Y(q[2]).toFixed(1), r: 5, fill: 'var(' + q[0].col + ')'})); });
    svg.appendChild(g); last = svg;
    if (!tip) { tip = document.createElement('div'); tip.className = 'htip hv'; document.body.appendChild(tip); }
    tip.innerHTML = '<div class="hh">step ' + s0.toLocaleString('en-US') + '</div>' + rows.map(function (q) {
      return '<div class="hr"><i style="background:var(' + q[0].col + ')"></i>' + escH(q[0].name)
        + (q[1] !== s0 ? ' <span>step ' + q[1].toLocaleString('en-US') + '</span>' : '') + '<b>' + q[2].toFixed(H.dec) + '</b></div>';
    }).join('') + H.refs.map(function (rf) {
      return '<div class="hr"><i style="border-radius:0;height:2px;background:var(' + rf.col + ')"></i>' + escH(rf.name) + '<b>' + rf.v.toFixed(H.dec) + '</b></div>';
    }).join('');
    tip.hidden = false;
    var tw = tip.offsetWidth, th = tip.offsetHeight;
    tip.style.left = (e.clientX + 16 + tw > window.innerWidth ? e.clientX - 16 - tw : e.clientX + 16) + 'px';
    tip.style.top = Math.max(4, Math.min(e.clientY + 16, window.innerHeight - th - 4)) + 'px';
  });
})();
function chartSVG(pts, refs, ylab, total, phase1, curves, fc, nm) {
  var w = 872, h = 480, ml = 58, mr = 20, mt = 16, mb = 44, i, s, o = [];      // 12-04 用户："上面的图放大！"：高 320 -> 480
  var lastStep = Math.max.apply(null, pts.map(function (p) { return p[0]; }));
  var xmax = Math.max(10000, Math.ceil(lastStep * 1.06 / 5000) * 5000);
  curves = (curves || []).map(function (c) { var n = nearCurve(c.pts, lastStep, xmax); return {name: c.name, col: c.col, pts: n.pts, xmax: n.xmax}; });
  curves.forEach(function (c) { xmax = Math.max(xmax, c.xmax); });
  var tick = [1000, 2000, 5000, 10000, 20000, 50000, 100000].filter(function (t) { return xmax / t <= 10; })[0];
  var ys = pts.map(function (p) { return p[1]; }).concat(refs.map(function (r) { return r.v; }));
  curves.forEach(function (c) { c.pts.forEach(function (p) { ys.push(p[1]); }); });
  fc = fc || [];
  fc.forEach(function (f) { ys.push(f[0]); });
  var lo = Math.min.apply(null, ys), hi = Math.max.apply(null, ys), pad = (hi - lo) * 0.06 || 0.01;
  var raw = (hi - lo + 2 * pad) / 5, mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10 + 1e-12));
  var step = [1, 2, 2.5, 5, 10].map(function (m) { return m * mag; }).filter(function (x) { return x >= raw * (1 - 1e-9); })[0];
  var a = Math.floor((lo - pad) / step + 1e-9) * step, b = Math.ceil((hi + pad) / step - 1e-9) * step, dec = 0;
  while (dec < 6 && Math.abs(Number(step.toFixed(dec)) - step) > 1e-9) dec++;
  function X(x) { return ml + x / xmax * (w - ml - mr); }
  function Y(v) { return mt + (b - v) / (b - a) * (h - mt - mb); }
  // 悬停用的数（用户 12-01："val_loss curve hover要看到分数"）：登记进 ISOHV，svg 上写编号 data-hi
  ISOHV.push({p: [ml, mt, w - ml - mr, h - mt - mb], xmax: xmax, a: a, b: b, dec: 4,
              series: [{name: nm || 'run', col: '--fg', pts: pts}].concat(curves.map(function (c) { return {name: c.name, col: c.col, pts: c.pts}; })),
              refs: refs.map(function (r) { return {name: r.name, col: r.col, v: r.v}; })});
  o.push('<svg class="isosvg" data-hi="' + (ISOHV.length - 1) + '" viewBox="0 0 ' + w + ' ' + h + '" width="100%" role="img">');
  for (i = 0; i <= Math.round((b - a) / step); i++) {
    var yv = a + i * step, y = Y(yv).toFixed(1);
    o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + y + '" y2="' + y + '" stroke="var(--grid)" stroke-width="1"/>'
           + '<text x="' + (ml - 6) + '" y="' + (Y(yv) + 4).toFixed(1) + '" text-anchor="end">' + yv.toFixed(dec) + '</text>');
  }
  for (s = 0; s <= xmax; s += tick) {
    o.push('<text x="' + X(s).toFixed(1) + '" y="' + (h - mb + 16) + '" text-anchor="middle">' + (s / 1000) + 'k</text>');
    if (s) o.push('<text x="' + X(s).toFixed(1) + '" y="' + (h - mb + 29) + '" text-anchor="middle" style="fill:var(--muted)">' + (100 * s / total).toFixed(1) + ' %</text>');
  }
  var cy = ((h - mb + mt) / 2).toFixed(0);
  o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + (h - mb) + '" y2="' + (h - mb) + '" stroke="var(--axis)"/>'
         + '<text x="12" y="' + cy + '" transform="rotate(-90 12 ' + cy + ')" text-anchor="middle">' + escH(ylab) + '</text>');
  if (phase1 < xmax) {
    o.push('<line x1="' + X(phase1).toFixed(1) + '" x2="' + X(phase1).toFixed(1) + '" y1="' + mt + '" y2="' + (h - mb) + '" stroke="var(--muted)" stroke-dasharray="2 3"/>'
           + '<text x="' + (X(phase1) + 5).toFixed(1) + '" y="' + (mt + 10) + '" style="fill:var(--muted);font-size:10.5px">' + escH(TXT.p1) + '</text>');
  }
  refs.forEach(function (r) {
    o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(r.v).toFixed(1) + '" y2="' + Y(r.v).toFixed(1) + '" stroke="var(' + r.col + ')" stroke-width="1.6" stroke-dasharray="5 4"><title>'
           + escH(r.name) + TXT.colon + r.v.toFixed(4) + '</title></line>');
  });
  var slot = o.length; o.push('');              // baseline 的名字：画在曲线和点的下面（不遮点），内容在最后填
  curves.forEach(function (c) {
    if (c.pts.length > 1) {
      o.push('<path d="' + c.pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }).join(' ')
             + '" fill="none" stroke="var(' + c.col + ')" stroke-width="1.6" stroke-linejoin="round"/>');
    }
    c.pts.forEach(function (p) {
      o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="2" fill="var(' + c.col + ')" stroke="var(--surface)" stroke-width="0.8"><title>'
             + escH(c.name) + ' · step ' + p[0].toLocaleString('en-US') + TXT.colon + p[1].toFixed(4) + '</title></circle>');
    });
  });
  o.push('<path d="' + pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }).join(' ')
         + '" fill="none" stroke="var(--fg)" stroke-width="2" stroke-linejoin="round"/>');
  pts.forEach(function (p) {
    o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="2.2" fill="var(--fg)" stroke="var(--surface)" stroke-width="0.8"><title>step '
           + p[0].toLocaleString('en-US') + TXT.colon + p[1].toFixed(4) + '</title></circle>');
  });
  var last = pts[pts.length - 1];
  o.push('<text class="lbl" x="' + X(last[0]).toFixed(1) + '" y="' + (Y(last[1]) - 10).toFixed(1) + '" text-anchor="middle">' + last[1].toFixed(4) + '</text>');
  // 每条 baseline 虚线旁边写它的名字：靠离这个 run 的曲线远的那一端，避开画出来的点和最新值的标注
  var avoid = ptBoxes(pts.map(function (p) { return [X(p[0]), Y(p[1])]; }), 7);
  curves.forEach(function (c) { avoid = avoid.concat(ptBoxes(c.pts.map(function (p) { return [X(p[0]), Y(p[1])]; }), 6)); });
  avoid.push({x0: X(last[0]) - 30, x1: X(last[0]) + 30, y0: Y(last[1]) - 24, y1: Y(last[1]) - 6});
  fc.forEach(function (f) {                     // 外推的空心圆挂在图的最右边；baseline 的名字让开它
    avoid.push({x0: w - mr - 9, x1: w - mr + 9, y0: Y(f[0]) - 9, y1: Y(f[0]) + 9});
    o.push('<circle class="fc" cx="' + (w - mr) + '" cy="' + Y(f[0]).toFixed(1) + '" r="5" fill="var(--surface)" style="stroke:'
           + (f[2] ? 'color-mix(in oklab, var(--fg) 45%, var(--surface))' : 'var(--fg)') + '" stroke-width="2"><title>' + escH(f[1]) + '</title></circle>');
  });
  o[slot] = refLabels(refs.map(function (r) {
    var y = Y(r.v);
    return {name: r.name, col: r.col, y: y, side: Math.abs(Y(pts[0][1]) - y) >= Math.abs(Y(last[1]) - y) ? 'l' : 'r'};
  }), {x0: ml, x1: w - mr, y0: mt, y1: h - mb}, 11, avoid, escH);
  o.push('</svg>');
  return o.join('');
}
// 现在该画哪些 baseline：勾选了、这个窗口 / 视图 / 指标下有数、而且可比（自己 tokenizer 的模型只在 bpb 下画）
function shownRefs(D, m) {
  m = m || sel.m;
  return D.refs.filter(function (r) {
    var v = ((r.v[sel.w] || {})[sel.v] || {})[m];
    return on[r.id] && typeof v === 'number' && !(r.own && sel.v === 'loss');
  }).map(function (r) { return {name: r.name, col: '--r' + r.id, v: r.v[sel.w][sel.v][m]}; });
}
// 第二个勾选框（.ccb，默认不勾）勾上的 baseline（59B derisk）：这个窗口 / 视图 / 指标下它一路的全部 checkpoint（画的时候再挑相近的）。
// 用户 11-23："59B derisk还有一个 checkbox，就放在现在checkbox旁边，不做说明"、"defaultly off，是看当时derisk的测试曲线的"
var con = {};
try { var oldc = JSON.parse(sessionStorage.getItem('crefs')) || {}; for (var k3 in oldc) con[k3] = !!oldc[k3]; } catch (e) {}
function shownCurves(D, m) {
  m = m || sel.m;
  var out = D.refs.filter(function (r) { return con[r.id] && r.curve && ((((r.curve[sel.w] || {})[sel.v] || {})[m]) || []).length; })
    .map(function (r) { return {name: r.cname || r.name, col: '--r' + r.id, pts: r.curve[sel.w][sel.v][m]}; });
  // "<另一个 run> Live" 那一行勾上了：另一个 run 自己的 checkpoint（页面里它那一份数据），画的时候同样只留落在横轴范围里的
  var L = D.live && con.live ? DS[D.live.run] : null, lp = L ? ((((L.pts || {})[sel.w] || {})[sel.v] || {})[m] || []) : [];
  if (lp.length) out.push({name: D.live.name, col: '--live', pts: lp});
  return out;
}
// Live 那个勾选框 val_loss 测试和 downstream 测试各有一个，是同一个开关：这边勾了那边也勾（downstream 那边的脚本调这个函数）
window.__isoLive = function (v) {
  con.live = !!v;
  document.querySelectorAll('.ccb').forEach(function (x) { if (x.value === 'live') x.checked = con.live; });
  try { sessionStorage.setItem('crefs', JSON.stringify(con)); } catch (e) {}
  redraw();
};
function redraw() {
  ISOHV.length = 0;                              // 所有 val_loss 图都要重画：悬停的登记从头来
  document.querySelectorAll('.isochart').forEach(function (box) { var D = DS[box.dataset.run]; if (D) drawOne(box, D); });
  document.querySelectorAll('.isogrid').forEach(function (g) { var D = DS[g.dataset.run]; if (D) drawGrid(g, D); });
}
// 主图下面的小图：7 个集合各一张，3 张一排（照 downstream 测试的小图）；标题 = 集合名、最新值
function miniSVG(pts, refs, xmax, curves, fc, nm) {
  // 画布 400 x 190（3 张一排以前是 300 x 178）：一排从 4 张变 3 张后每张图宽了三分之一，画布不跟着加宽的话整张图连同坐标轴的字一起被放大
  // （用户 11-24："坐标轴数字都太大了"）。加宽以后字和线在屏幕上和 4 张一排时一样大
  // 最新值的数字永远写在最后一个点的右边，右边按数字的宽度留出位置（用户 11-25："2.1073 分的位置是不是放错了，我是说 val_loss哪个"：以前右边放
  // 不下时数字被挪到点的左上方；loss 曲线是从左上方下来的，数字正好压在前面几个点上，看着像别的点的数，14 张小图里 13 张是这样）
  var lab = pts[pts.length - 1][1].toFixed(4);
  var w = 400, h = 190, ml = 40, mr = Math.max(14, Math.ceil(lab.length * 6.9) + 12), mt = 10, mb = 22, o = [], i, x;
  var vals = pts.map(function (p) { return p[1]; }).concat(refs.map(function (r) { return r.v; }));
  curves = curves || [];
  curves.forEach(function (c) { c.pts.forEach(function (p) { vals.push(p[1]); }); });
  fc = fc || [];
  fc.forEach(function (f) { vals.push(f[0]); });
  var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals), pad = (hi - lo) * 0.12 || 0.005;
  var raw = (hi - lo + 2 * pad) / 3, mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10 + 1e-12));
  var st = [1, 2, 2.5, 5, 10].map(function (m) { return m * mag; }).filter(function (c) { return c >= raw * (1 - 1e-9); })[0];
  var y0 = Math.floor((lo - pad) / st + 1e-9) * st, y1 = Math.ceil((hi + pad) / st - 1e-9) * st, dec = 0;
  while (dec < 6 && Math.abs(Number(st.toFixed(dec)) - st) > 1e-9) dec++;
  function X(v) { return ml + v / xmax * (w - ml - mr); }
  function Y(v) { return mt + (y1 - v) / (y1 - y0) * (h - mt - mb); }
  // 悬停（12-03 用户："小图的点小点，hover也要有数字"）：和主图同一个悬停（ISOHV，见 chartSVG 上面）
  ISOHV.push({p: [ml, mt, w - ml - mr, h - mt - mb], xmax: xmax, a: y0, b: y1, dec: 4,
              series: [{name: nm || 'run', col: '--fg', pts: pts}].concat(curves.map(function (c) { return {name: c.name, col: c.col, pts: c.pts}; })),
              refs: refs.map(function (r) { return {name: r.name, col: r.col, v: r.v}; })});
  o.push('<svg class="isosvg" data-hi="' + (ISOHV.length - 1) + '" viewBox="0 0 ' + w + ' ' + h + '" width="100%" role="img">');
  for (i = 0; i <= Math.round((y1 - y0) / st); i++) {
    var yv = y0 + st * i;
    o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(yv).toFixed(1) + '" y2="' + Y(yv).toFixed(1) + '" stroke="var(--grid)" stroke-width="1"/>'
           + '<text x="' + (ml - 5) + '" y="' + (Y(yv) + 3.5).toFixed(1) + '" text-anchor="end" style="fill:var(--muted);font-size:10px">' + yv.toFixed(dec) + '</text>');
  }
  var tick = [1000, 2000, 5000, 10000, 20000, 50000, 100000].filter(function (c) { return xmax / c <= 5; })[0];
  for (x = 0; x <= xmax; x += tick) {
    o.push('<text x="' + X(x).toFixed(1) + '" y="' + (h - mb + 14) + '" text-anchor="middle" style="fill:var(--muted);font-size:10px">' + (x ? x / 1000 + 'k' : '0') + '</text>');
  }
  o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + (h - mb) + '" y2="' + (h - mb) + '" stroke="var(--axis)"/>');
  refs.forEach(function (r) {
    o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(r.v).toFixed(1) + '" y2="' + Y(r.v).toFixed(1) + '" stroke="var(' + r.col + ')" stroke-width="1.6" stroke-dasharray="5 4"><title>'
           + escH(r.name) + TXT.colon + r.v.toFixed(4) + '</title></line>');
  });
  curves.forEach(function (c) {
    if (c.pts.length > 1) {
      o.push('<path d="' + c.pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ')
             + '" fill="none" stroke="var(' + c.col + ')" stroke-width="1.6" stroke-linejoin="round"/>');
    }
    c.pts.forEach(function (p) {
      o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="1.6" fill="var(' + c.col + ')" stroke="var(--surface)" stroke-width="0.6"><title>'
             + escH(c.name) + ' · step ' + p[0].toLocaleString('en-US') + TXT.colon + p[1].toFixed(4) + '</title></circle>');
    });
  });
  if (pts.length > 1) {
    o.push('<path d="' + pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ')
           + '" fill="none" stroke="var(--muted)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>');
  }
  pts.forEach(function (p, j) {                 // 新的点更深，和 downstream 的小图一样
    var pc = pts.length > 1 ? 30 + 70 * j / (pts.length - 1) : 100;
    o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="2" style="fill:color-mix(in oklab, var(--fg) ' + pc.toFixed(0)
           + '%, var(--surface))" stroke="var(--surface)" stroke-width="1.2"><title>step ' + p[0].toLocaleString('en-US') + TXT.colon + p[1].toFixed(4) + '</title></circle>');
  });
  fc.forEach(function (f) {                     // 外推的空心圆挂在小图横轴的最右端，和主图一样（Phase 1 结束那个淡一点）
    o.push('<circle class="fc" cx="' + (w - mr) + '" cy="' + Y(f[0]).toFixed(1) + '" r="4" fill="var(--surface)" style="stroke:'
           + (f[2] ? 'color-mix(in oklab, var(--fg) 45%, var(--surface))' : 'var(--fg)') + '" stroke-width="1.8"><title>' + escH(f[1]) + '</title></circle>');
  });
  var lp = pts[pts.length - 1];
  o.push('<text x="' + (X(lp[0]) + 8).toFixed(1) + '" y="' + (Y(lp[1]) + 4).toFixed(1) + '" text-anchor="start"'
         + ' style="fill:var(--fg);font-size:11.5px;font-weight:600;paint-order:stroke;stroke:var(--surface);stroke-width:3px;stroke-linejoin:round">' + lab + '</text></svg>');
  return o.join('');
}
function drawGrid(g, D) {
  var all = [], xmax;
  D.grid.forEach(function (gm) { (((D.pts[sel.w] || {})[sel.v] || {})[gm[0]] || []).forEach(function (p) { all.push(p[0]); }); });
  var lastStep = Math.max.apply(null, all.length ? all : [0]);
  xmax = Math.max(10000, Math.ceil(lastStep * 1.06 / 5000) * 5000);
  var near = {};                                 // 每个集合：另一个 run 相近步数的点；7 张小图用同一个横轴
  D.grid.forEach(function (gm) {
    near[gm[0]] = shownCurves(D, gm[0]).map(function (c) { var n = nearCurve(c.pts, lastStep, xmax); return {name: c.name, col: c.col, pts: n.pts, xmax: n.xmax}; });
  });
  D.grid.forEach(function (gm) { near[gm[0]].forEach(function (c) { xmax = Math.max(xmax, c.xmax); }); });
  g.innerHTML = D.grid.map(function (gm) {
    var pts = ((D.pts[sel.w] || {})[sel.v] || {})[gm[0]] || [], head = '';
    if (pts.length) head = ' <b style="margin-left:4px">' + pts[pts.length - 1][1].toFixed(4) + '</b>';      // 标题只写最新值，不写和别的模型的差
    return '<div class="vcell"><div class="vt">' + escH(gm[1]) + head + '</div>' + (pts.length ? miniSVG(pts, shownRefs(D, gm[0]), xmax, near[gm[0]], fcOf(D, gm[0]), D.short) : '') + '</div>';
  }).join('');
}
// 外推点（12-02 起每张图都有：视图 loss / bpb × 指标 × 窗口，见 Python 的 forecast）：[[值, 悬停文字, 是不是 Phase 1 结束那个]] 或 null
function fcOf(D, m) { return D.fc && D.fc[sel.v] && D.fc[sel.v][m] ? (D.fc[sel.v][m][sel.w] || null) : null; }
function drawOne(box, D) {
  var pts = ((D.pts[sel.w] || {})[sel.v] || {})[sel.m] || [], title = '<div class="ct">' + escH(D.metrics[sel.m] || sel.m) + ' · ' + sel.w.toUpperCase() + '</div>';
  if (!pts.length) { box.innerHTML = title + '<p>' + escH(TXT.nodata) + '</p>'; return; }
  var refs = shownRefs(D), curves = shownCurves(D);
  box.innerHTML = title + '<div class="legend"><span><i style="background:var(--fg)"></i>' + escH(D.short) + '</span>' + curves.map(function (c) {
    return '<span><i style="background:var(' + c.col + ')"></i>' + escH(c.name) + '</span>';
  }).join('') + refs.map(function (r) {
    return '<span><i style="background:repeating-linear-gradient(90deg,var(' + r.col + ') 0 4px,transparent 4px 7px)"></i>' + escH(r.name) + ' ' + r.v.toFixed(4) + '</span>';
  }).join('') + '</div>' + chartSVG(pts, refs, sel.v === 'loss' ? 'val loss' : TXT.bpb, D.total, D.phase1, curves,
                                    fcOf(D, sel.m), D.short);
}
function pick() {
  document.querySelectorAll('.iso').forEach(function (t) { t.hidden = t.dataset.w !== sel.w || t.dataset.v !== sel.v; });
  document.querySelectorAll('.tcgrid').forEach(function (g) { g.hidden = g.dataset.x !== sel.tc; });
  applyRm();
  document.querySelectorAll('.tcwrap').forEach(function (w) { w.classList.toggle('rh', sel.sec === 'rh'); });
  applyHm();
  applyHz();
  applyHo();
  applyCmp();
  document.querySelectorAll('.sw').forEach(function (b) { b.classList.toggle('on', sel[b.dataset.k] === b.dataset.x); });
  document.querySelectorAll('.reflist').forEach(function (list) { list.classList.toggle('lossview', sel.v === 'loss'); });
  try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {}
  redraw();
}
document.querySelectorAll('.ccb').forEach(function (c) {
  c.checked = !!con[c.value];
  c.onchange = function () {
    con[c.value] = c.checked;
    document.querySelectorAll('.ccb').forEach(function (x) { if (x.value === c.value) x.checked = c.checked; });   // 另一个 run 的同一个框也跟着
    try { sessionStorage.setItem('crefs', JSON.stringify(con)); } catch (e) {}
    if (c.value === 'live' && window.__ds && window.__ds.setLive) window.__ds.setLive(c.checked);      // downstream 测试那边的 Live 一起开关
    redraw();
  };
});
document.querySelectorAll('.rcb').forEach(function (c) {
  c.checked = !!on[c.value];
  c.onchange = function () {
    on[c.value] = c.checked;
    document.querySelectorAll('.rcb').forEach(function (x) { if (x.value === c.value) x.checked = c.checked; });   // 另一个 run 的同一行也跟着勾
    try { sessionStorage.setItem('refs2', JSON.stringify(on)); } catch (e) {}
    redraw();
  };
});
document.querySelectorAll('.sw').forEach(function (b) { b.onclick = function () { sel[b.dataset.k] = b.dataset.x; pick(); }; });
// 数据表里更早的 checkpoint（下拉框）：显示选中的那一行，下拉框挪到它的第一格（原来那一行的第一格写回名字）；同一个 run 的 4 张表一起换
// （某张表没有这个 checkpoint 时那张表不动）
document.querySelectorAll('select.isopast').forEach(function (s) {
  s.onchange = function () {
    var v = s.value;
    s.closest('.card').querySelectorAll('.iso').forEach(function (t) {
      var x = t.querySelector('select.isopast'), to = t.querySelector('tr.isopast[data-st="' + v + '"]');
      if (!x || !to) return;
      var from = x.closest('tr'), c = x.parentNode;
      x.value = v;
      if (from === to) return;
      from.hidden = true; to.hidden = false;
      to.cells[0].textContent = ''; to.cells[0].appendChild(x);
      c.textContent = c.dataset.lab;
    });
  };
});
// val_loss 数据表的 baseline（下拉框，tr.isobase）：checkpoint 的每一格（td.iv）在数后面写出和它的差并上色：越低越好，低了绿、高了红，
// 相对差 10 % 时最深（颜色和 downstream 测试的表一样）。同一个 run 的 4 张表一起换（某张表没有这个 baseline 时那张表不动）；选择记在 sessionStorage
function isoPaint(t) {
  var br = null, bv = {};
  t.querySelectorAll('tr.isobase').forEach(function (r) { if (!r.hidden) br = r; });
  if (br) Array.prototype.forEach.call(br.cells, function (c, i) { if (c.dataset.v !== undefined) bv[i] = Number(c.dataset.v); });
  t.querySelectorAll('td.iv').forEach(function (c) {
    var v = Number(c.dataset.v), b = bv[c.cellIndex];
    if (b === undefined || !isFinite(b) || !isFinite(v) || b === 0) { c.textContent = v.toFixed(4); c.style.background = ''; return; }
    var d = Number((v - b).toFixed(4)), a = Math.min(Math.abs(v - b) / (0.10 * Math.abs(b)), 1);
    c.innerHTML = v.toFixed(4) + ' <span class="dd">(' + (d > 0 ? '+' : d < 0 ? '−' : '') + Math.abs(d).toFixed(4) + ')</span>';
    c.style.background = d === 0 ? '' : 'rgba(' + (d < 0 ? '12,163,12,' : '208,59,59,') + (0.08 + 0.52 * a).toFixed(3) + ')';
  });
}
function isoBase(card, code) {
  card.querySelectorAll('.iso').forEach(function (t) {
    var x = t.querySelector('select.isobase'), to = code ? t.querySelector('tr.isobase[data-b="' + code + '"]') : null;
    if (x && to) {
      var from = x.closest('tr'), c = x.parentNode;
      if (from !== to) { from.hidden = true; to.hidden = false; to.cells[0].textContent = ''; to.cells[0].appendChild(x); c.textContent = c.dataset.lab; }
      x.value = code;
    }
    isoPaint(t);
  });
}
(function () {
  var saved = null, cards = [];
  try { saved = sessionStorage.getItem('isobase'); } catch (e) {}
  document.querySelectorAll('.iso').forEach(function (t) { var c = t.closest('.card'); if (cards.indexOf(c) < 0) cards.push(c); });
  cards.forEach(function (c) { isoBase(c, saved); });
  document.querySelectorAll('select.isobase').forEach(function (s) {
    s.onchange = function () { var v = s.value; try { sessionStorage.setItem('isobase', v); } catch (e) {} isoBase(s.closest('.card'), v); };
  });
})();
// Router health 三维图（用户 12-01："不看热力图了，全部改成三维图，surface稍稍smooth下"，颜色"底白，峰值蓝(左) 绿(右)"；
// 随后"不用3D平面，用线，就是108000就是一条线"）。每张图一个 .h3（数据在 data-*，见 Python 的 heat_svg），canvas 2D 自己画：
// 每个 step 一条线，横轴 = 层（浅的在左），纵深 = step（最新的在前），高度和颜色 = 值 ÷ cap（超过的截平；线的颜色从浅灰到峰值色）；
// 画的时候每格和上下左右四格轻微平滑（自己占一半），悬停给原始值。页面上只画看得见的那几张；直接在页面上拖动旋转、悬停看层号 / iteration / 数（12-01 起没有放大窗口）
var H3 = (function () {
  // 颜色统一白 -> 蓝（用户 12-01："颜色gradient统一换成 白色 -> 蓝色"；之前右图 / 第二个选项是绿、线从浅灰起）
  var PK = {l: [[23, 87, 172], [23, 87, 172]], d: [[57, 135, 229], [57, 135, 229]]}, BS = {l: [255, 255, 255], d: [255, 255, 255]};
  var ZH = 0.55, YH = 0.6, tip = null, drag = null, moved = false, marked = null, rt = null;
  function dark() { return !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches); }
  function prep(el) {
    if (el._g) return el._g;
    var d = el.dataset, L = d.layers.split(','), nr = L.length, nc0 = Number(d.ncol), nc = Math.max(2, nc0), sc = Number(d.sc), cap = Number(d.cap);
    var b = atob(d.v), raw = new Float64Array(nr * nc), hn = new Float64Array(nr * nc), i, j, q;
    for (i = 0; i < nr; i++) for (j = 0; j < nc; j++) {
      q = i * nc0 + Math.min(j, nc0 - 1);
      var u = b.charCodeAt(2 * q) | (b.charCodeAt(2 * q + 1) << 8);
      raw[i * nc + j] = u === 65535 ? NaN : (u - 32768) / sc;
    }
    var lo = d.kind === 'pos' ? 0 : -1, hi = d.kind === 'neg' ? 0 : 1, nb = [[-1, 0], [1, 0], [0, -1], [0, 1]];
    for (i = 0; i < nr; i++) for (j = 0; j < nc; j++) {
      var v = raw[i * nc + j];
      if (v !== v) { hn[i * nc + j] = NaN; continue; }
      var s = 4 * v, w = 4;
      for (q = 0; q < 4; q++) {
        var a = i + nb[q][0], c = j + nb[q][1];
        if (a >= 0 && a < nr && c >= 0 && c < nc) { var x = raw[a * nc + c]; if (x === x) { s += x; w += 1; } }
      }
      hn[i * nc + j] = Math.max(lo, Math.min(hi, s / w / cap));
    }
    el._g = {L: L, nr: nr, nc: nc, nc0: nc0, raw: raw, hn: hn, lo: lo, hi: hi, az: -0.55, el: 0.62};
    return el._g;
  }
  function proj(g, X, Y, Z) {      // -> [屏幕 x, 屏幕上, 深度（大 = 远）]
    var ca = Math.cos(g.az), sa = Math.sin(g.az), ce = Math.cos(g.el), se = Math.sin(g.el), x1 = X * ca - Y * sa, y1 = X * sa + Y * ca;
    return [x1, Z * ce + y1 * se, y1 * ce - Z * se];
  }
  function css(el, k, dflt) { var v = getComputedStyle(el).getPropertyValue(k); return (v && v.trim()) || dflt; }
  function fmtv(v) { return String(Number(v.toFixed(3))).replace('-', '−'); }
  function render(el, g, ctx, W, H, dk) {
    var zl = g.lo * ZH, zh = g.hi * ZH, m = {l: 52, r: 60, t: 10, b: 26}, xs = [], ys = [];
    [-1, 1].forEach(function (X) { [-YH, YH].forEach(function (Y) { [zl, zh].forEach(function (Z) { var p = proj(g, X, Y, Z); xs.push(p[0]); ys.push(p[1]); }); }); });
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    var s = Math.min((W - m.l - m.r) / (x1 - x0), (H - m.t - m.b) / (y1 - y0));
    var ox = m.l + ((W - m.l - m.r) - s * (x1 - x0)) / 2 - s * x0, oy = m.t + ((H - m.t - m.b) - s * (y1 - y0)) / 2 + s * y1;
    function S(X, Y, Z) { var p = proj(g, X, Y, Z); return [ox + s * p[0], oy - s * p[1], p[2]]; }
    var nr = g.nr, nc = g.nc, n0 = g.nc0, P = new Float32Array(2 * nr * nc), i, j, k;
    function LX(i) { return nr > 1 ? 2 * i / (nr - 1) - 1 : 0; }
    function SY(j) { return n0 > 1 ? YH * (1 - 2 * j / (n0 - 1)) : 0; }      // 第 j 个 step：最老的在最后面（+YH），最新的在最前面（−YH）
    for (k = 0; k < P.length; k++) P[k] = NaN;
    for (i = 0; i < nr; i++) for (j = 0; j < n0; j++) {
      k = i * nc + j;
      if (g.hn[k] !== g.hn[k]) continue;
      var sp = S(LX(i), SY(j), g.hn[k] * ZH); P[2 * k] = sp[0]; P[2 * k + 1] = sp[1];
    }
    el._pts = P;
    var axc = css(el, '--axis', '#c3c2b7'), mut = css(el, '--muted', '#898781');
    ctx.clearRect(0, 0, W, H);
    ctx.lineWidth = 1; ctx.strokeStyle = axc; ctx.beginPath();
    [[-1, -YH], [1, -YH], [1, YH], [-1, YH], [-1, -YH]].forEach(function (c, t) { var p = S(c[0], c[1], zl); if (t) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); });
    ctx.stroke();
    var corners = [[-1, -YH], [1, -YH], [1, YH], [-1, YH]], far = corners.reduce(function (b, c) { return S(c[0], c[1], zl)[2] > S(b[0], b[1], zl)[2] ? c : b; });
    var zt = g.lo < 0 && g.hi > 0 ? [-1, 0, 1] : g.lo < 0 ? [-1, -0.5, 0] : [0, 0.5, 1], cap = Number(el.dataset.cap);
    var pa = S(far[0], far[1], zl), pb = S(far[0], far[1], zh);
    ctx.beginPath(); ctx.moveTo(pa[0], pa[1]); ctx.lineTo(pb[0], pb[1]); ctx.stroke();
    // 线：远的先画
    var order = [];
    for (j = 0; j < n0; j++) order.push([S(0, SY(j), 0)[2], j]);
    order.sort(function (u, v) { return v[0] - u[0]; });
    var pk = PK[dk ? 'd' : 'l'][Number(el.dataset.side) ? 1 : 0], bs = BS[dk ? 'd' : 'l'];
    ctx.lineWidth = n0 > 60 ? 1 : 1.4; ctx.lineCap = 'round';
    function lines(above) {       // above = 只画两端都在警戒平面以上（含）的线段
      order.forEach(function (o) {
        var jj = o[1];
        for (var ii = 0; ii < nr - 1; ii++) {
          var a = ii * nc + jj, b2 = a + nc;
          if (P[2 * a] !== P[2 * a] || P[2 * b2] !== P[2 * b2]) continue;
          if (above !== undefined && !(g.hn[a] >= above && g.hn[b2] >= above)) continue;
          var t = Math.min(1, (Math.abs(g.hn[a]) + Math.abs(g.hn[b2])) / 2);
          ctx.strokeStyle = 'rgb(' + [0, 1, 2].map(function (ch) { return Math.round(bs[ch] + (pk[ch] - bs[ch]) * t); }).join(',') + ')';
          ctx.beginPath(); ctx.moveTo(P[2 * a], P[2 * a + 1]); ctx.lineTo(P[2 * b2], P[2 * b2 + 1]); ctx.stroke();
        }
      });
    }
    lines();
    // 警戒平面（data-warn，比如 MaxVio = 4）：半透明红色平面盖在线上，平面以上的线段再画一遍（不被盖住）；边上写数
    if (el.dataset.warn) {
      var wv = Number(el.dataset.warn), wn = Math.max(g.lo, Math.min(g.hi, wv / Number(el.dataset.cap))), wz = wn * ZH;
      ctx.beginPath();
      [[-1, -YH], [1, -YH], [1, YH], [-1, YH]].forEach(function (c, t) { var p = S(c[0], c[1], wz); if (t) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); });
      ctx.closePath(); ctx.fillStyle = 'rgba(220,38,38,0.10)'; ctx.fill();
      ctx.save(); ctx.setLineDash([5, 4]); ctx.lineWidth = 1.2; ctx.strokeStyle = 'rgba(220,38,38,0.8)'; ctx.stroke(); ctx.restore();
      ctx.lineWidth = n0 > 60 ? 1 : 1.4;
      lines(wn);
      var wl = S(-1, -YH, wz), wr = S(1, -YH, wz), wp = wl[0] < wr[0] ? wl : wr;
      ctx.fillStyle = 'rgb(220,38,38)'; ctx.font = '11px system-ui, -apple-system, sans-serif'; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
      ctx.fillText(el.dataset.nm + ' = ' + fmtv(wv), wp[0] - 6, wp[1]);
    }
    // 刻度：层号在离得近的那条长边，step 在屏幕右边那条短边，读数在竖轴
    ctx.fillStyle = mut; ctx.font = '11px system-ui, -apple-system, sans-serif'; ctx.textBaseline = 'middle';
    var fy = S(0, -YH, zl)[2] < S(0, YH, zl)[2] ? -YH : YH, lstep = nr <= 50 ? 10 : 20;
    ctx.textAlign = 'center';
    g.L.forEach(function (l, ii) { if (Number(l) % lstep) return; var p = S(LX(ii), fy * 1.16, zl); ctx.fillText(l, p[0], p[1]); });
    var pl = S(1.1, fy * 1.16, zl); ctx.fillText(el.dataset.lw, pl[0], pl[1]);
    var x0s = Number(el.dataset.x0), str = Number(el.dataset.stride), first = x0s + str, last = x0s + n0 * str, lat = el.dataset.latest === '1';
    var tick = [50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000].filter(function (c) { return (last - first) / c <= 5; })[0] || 100000;
    var rx = S(1, 0, zl)[0] > S(-1, 0, zl)[0] ? 1 : -1;
    // step 刻度放在屏幕左边那条短边（右边那条留给每条线的 global 均值）
    ctx.textAlign = 'right';
    function stl(st) { return lat ? st.toLocaleString('en-US') : (st ? st / 1000 + 'k' : '0'); }
    if (n0 > 1) {
      for (var st = Math.ceil(first / tick) * tick; st <= last; st += tick) {
        var p = S(-rx * 1.05, YH * (1 - 2 * (st - first) / (last - first)), zl); ctx.fillText(stl(st), p[0], p[1]);
      }
    } else { var p1 = S(-rx * 1.05, 0, zl); ctx.fillText(stl(first), p1[0], p1[1]); }
    // 每条线旁边写这一步的 global 均值（用户 12-01："记得要放global均值，在每条线的旁边"）= 这一步各层原始读数的平均；
    // 写在线在屏幕右边那一端的外面；线太密时离上一个已写的不到 11 px 的就不写（从最新的一步往前写，新的优先）
    var dec = Number(el.dataset.dec), endI = rx > 0 ? nr - 1 : 0, kept = [];
    ctx.textAlign = 'left'; ctx.fillStyle = css(el, '--fg2', '#52514e'); ctx.font = '10.5px system-ui, -apple-system, sans-serif';
    for (j = n0 - 1; j >= 0; j--) {
      var sum = 0, cnt = 0;
      for (i = 0; i < nr; i++) { var rv = g.raw[i * nc + j]; if (rv === rv) { sum += rv; cnt++; } }
      if (!cnt) continue;
      var ii2 = endI;
      while (ii2 >= 0 && ii2 < nr && P[2 * (ii2 * nc + j)] !== P[2 * (ii2 * nc + j)]) ii2 += rx > 0 ? -1 : 1;
      if (ii2 < 0 || ii2 >= nr) continue;
      var lx = P[2 * (ii2 * nc + j)] + 6, ly = P[2 * (ii2 * nc + j) + 1];
      if (kept.some(function (y0) { return Math.abs(y0 - ly) < 11; })) continue;
      kept.push(ly);
      ctx.fillText((sum / cnt).toFixed(dec).replace('-', '−'), lx, ly);
    }
    ctx.fillStyle = mut; ctx.font = '11px system-ui, -apple-system, sans-serif';
    var right = pa[0] > W / 2;
    ctx.textAlign = right ? 'left' : 'right';
    zt.forEach(function (f) { var p = S(far[0], far[1], f * ZH); ctx.fillText(fmtv(f * cap), p[0] + (right ? 6 : -6), p[1]); });
  }
  function draw(el) {
    var g = prep(el), cv = el.querySelector('canvas'), W = el.clientWidth, H = el.clientHeight;
    if (!W || !H || !cv) return;
    var dpr = window.devicePixelRatio || 1, dk = dark(), key = [W, H, dpr, dk, g.az, g.el].join();
    if (el._key === key) return;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    var ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    render(el, g, ctx, W, H, dk);
    el._key = key;
    try { el._snap = ctx.getImageData(0, 0, cv.width, cv.height); } catch (e) { el._snap = null; }
  }
  function drawAll() { document.querySelectorAll('.h3').forEach(function (el) { if (el.offsetParent !== null) { try { draw(el); } catch (e) { if (window.console) console.error('H3', e); } } }); }
  function unmark() { if (marked && marked._snap) marked.querySelector('canvas').getContext('2d').putImageData(marked._snap, 0, 0); marked = null; }
  function hideTip() { unmark(); if (tip) tip.hidden = true; }
  document.addEventListener('click', function (e) { if (moved) { moved = false; e.stopPropagation(); e.preventDefault(); return; } setTimeout(drawAll, 0); }, true);
  document.addEventListener('mousedown', function (e) {
    var el = e.target.closest && e.target.closest('.h3');
    if (!el) return;
    var g = prep(el); drag = {el: el, x: e.clientX, y: e.clientY, az: g.az, e0: g.el}; moved = false; e.preventDefault();
  });
  document.addEventListener('mouseup', function () { if (drag) { drag.el.querySelector('canvas').style.cursor = ''; drag = null; } });
  document.addEventListener('mousemove', function (e) {
    if (drag) {
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 3) moved = true;
      var g = prep(drag.el); g.az = drag.az + dx * 0.01; g.el = Math.max(0.05, Math.min(1.5, drag.e0 + dy * 0.01));
      drag.el.querySelector('canvas').style.cursor = 'grabbing';
      hideTip(); draw(drag.el); return;
    }
    var el = e.target.closest && e.target.closest('.h3');
    if (!el || !el._pts) { if (marked || (tip && !tip.hidden)) hideTip(); return; }
    var r = el.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top, P = el._pts, best = -1, bd = 100;
    for (var k = 0; k < P.length / 2; k++) { var ddx = P[2 * k] - mx, ddy = P[2 * k + 1] - my, d2 = ddx * ddx + ddy * ddy; if (d2 < bd) { bd = d2; best = k; } }
    if (best < 0) { hideTip(); return; }
    var g2 = prep(el), i = Math.floor(best / g2.nc), j = Math.min(best % g2.nc, g2.nc0 - 1), v = g2.raw[best];
    var st2 = Number(el.dataset.x0) + (j + 1) * Number(el.dataset.stride), ctx = el.querySelector('canvas').getContext('2d');
    unmark();
    if (el._snap) {
      marked = el;
      ctx.beginPath(); ctx.arc(P[2 * best], P[2 * best + 1], 4, 0, 2 * Math.PI);
      ctx.fillStyle = css(el, '--fg', '#0b0b0b'); ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = css(el, '--surface', '#fcfcfb'); ctx.stroke();
    }
    if (!tip) { tip = document.createElement('div'); tip.className = 'htip hv'; document.body.appendChild(tip); }
    tip.innerHTML = '<div class="hr">' + escH(el.dataset.lw) + '<b>' + g2.L[i] + '</b></div><div class="hr">iteration<b>' + st2.toLocaleString('en-US') + '</b></div>'
      + '<div class="hr">' + escH(el.dataset.nm) + '<b>' + (v !== v ? '-' : el.dataset.den   // 12-14：有分母的（僵尸页签）写 N / 分母
          ? Math.round(v * Number(el.dataset.den)).toLocaleString('en-US') + ' / ' + Number(el.dataset.den).toLocaleString('en-US')
          : v.toFixed(Number(el.dataset.dec)).replace('-', '−')) + '</b></div>';
    tip.hidden = false;
    var tw = tip.offsetWidth, th = tip.offsetHeight;
    tip.style.left = (e.clientX + 16 + tw > window.innerWidth ? e.clientX - 16 - tw : e.clientX + 16) + 'px';
    tip.style.top = Math.max(4, Math.min(e.clientY + 16, window.innerHeight - th - 4)) + 'px';
  });
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(drawAll, 150); });
  if (window.matchMedia) { var mq = window.matchMedia('(prefers-color-scheme: dark)'); if (mq.addEventListener) mq.addEventListener('change', drawAll); }
  return {drawAll: drawAll};
})();
// 分布图（bias 分布、路由梯度减弱乘数）的悬停：框出鼠标所在那一层，小窗口写层号和 min / 四个分位 / mean（数在 svg 的 data-q，见 Python 的 dist_html）
(function () {
  var tip = null, last = null, NS = 'http://www.w3.org/2000/svg', LAB = ['min', '2.28%', '15.87%', 'mean', '84.13%', '97.72%', 'max'];
  function hide() { if (last) { var g0 = last.querySelector('.hpin'); if (g0) g0.parentNode.removeChild(g0); last = null; } if (tip) tip.hidden = true; }
  document.addEventListener('mousemove', function (e) {
    var svg = e.target && e.target.closest ? e.target.closest('svg.bdv') : null;
    if (!svg) { if (last || (tip && !tip.hidden)) hide(); return; }
    var Q = svg._q || (svg._q = JSON.parse(svg.dataset.q)), p = svg.dataset.plot.split(',').map(Number);
    var r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal;
    var x = (e.clientX - r.left) * vb.width / r.width, y = (e.clientY - r.top) * vb.height / r.height;
    if (!Q.length || x < p[0] || x > p[0] + p[2] || y < p[1] || y > p[1] + p[3]) { hide(); return; }
    var bw = p[2] / Q.length, i = Math.max(0, Math.min(Q.length - 1, Math.floor((x - p[0]) / bw))), q = Q[i], dec = Number(svg.dataset.dec);
    if (last) { var og = last.querySelector('.hpin'); if (og) og.parentNode.removeChild(og); }
    var g = document.createElementNS(NS, 'g'), rc = document.createElementNS(NS, 'rect');
    g.setAttribute('class', 'hpin');
    rc.setAttribute('x', (p[0] + i * bw).toFixed(1)); rc.setAttribute('y', p[1]); rc.setAttribute('width', bw.toFixed(1)); rc.setAttribute('height', p[3]);
    g.appendChild(rc); svg.appendChild(g); last = svg;
    if (!tip) { tip = document.createElement('div'); tip.className = 'htip hv'; document.body.appendChild(tip); }
    tip.innerHTML = '<div class="hh">' + escH(svg.dataset.lw) + ' ' + q[0] + ' · step ' + Number(svg.dataset.st).toLocaleString('en-US') + '</div>'
      + LAB.map(function (lab, k) { var v = q[k + 1]; if (v === undefined) return ''; return '<div class="hr">' + lab + '<b>' + (v === null ? '-' : v.toFixed(dec).replace('-', '−')) + '</b></div>'; }).join('');
    tip.hidden = false;
    var tw = tip.offsetWidth, th = tip.offsetHeight;
    tip.style.left = (e.clientX + 16 + tw > window.innerWidth ? e.clientX - 16 - tw : e.clientX + 16) + 'px';
    tip.style.top = Math.max(4, Math.min(e.clientY + 16, window.innerHeight - th - 4)) + 'px';
  });
})();
// bias 分布页签的下拉框：只显示选中的 checkpoint 那张图（各卡片 / 放大窗口各管各的）
document.addEventListener('change', function (e) {
  var s = e.target;
  if (!s.classList || !s.classList.contains('bdsel')) return;
  Array.prototype.forEach.call(s.closest('.hm').querySelectorAll('svg.bdv'), function (v) { v.hidden = v.dataset.st !== s.value; });
});
pick();
H3.drawAll();
