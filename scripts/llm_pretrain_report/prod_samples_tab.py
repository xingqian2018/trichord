#!/usr/bin/env python3
"""reports_xx/prod_samples_tab.py - the "downstream 测试样本" sub-tab of prod_progress.html (gen_prod_progress.py).

User 2026-11-24 19:5x: "另外downstream测试样本，准备一个新的tab。这个tab很简单，几个dropdown，让我们选择哪个benchmark哪个题，然后回答是什么。最上面
是两个 dropdown，一个是我们的模型列表，一个是baseline模型列表，两列的形式，展示我们和baseline回答的区别".

    samples_tab(key, short, lang) -> HTML of the sub-tab of one run (key = "461b" / "59b"), or "" when there is nothing to show

Layout: a row of two dropdowns (our model = the run's checkpoints, newest first | the baseline model), a row of three that pick the
benchmark (the set's name | its subset | the test method; user 11-25: "Benchmark 你要拆分成3个，set名字，子集，和测试方法" - one dropdown
with 52 entries like "MMLU-Pro · biology" until then), the question dropdown, the question with its reference answer, then two
columns: our answer | the baseline's answer, each with its score. Nothing else. A dropdown with a single choice is greyed out
(a set without subsets shows "-" there).

The data is not in the page: gen_prod_samples.py writes it to reports_xx/prod_samples/ (index.json, q/<task>.json,
m/<model>/<task>.json; the first 100 questions of every task) and the page fetches the two or three small files of the current
choice from the report server (same folder as the page). Only what the dropdowns need is embedded: the models of this run, the
baselines, the tasks, and which model has which task. The choice is kept in sessionStorage ("smp", per run). While this sub-tab is
on screen the page's 2-minute reload is put off (window.__smpOpen, asked by the page's main script): a reload under somebody who is
reading an answer would throw them back to the top.
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "prod_samples"                                  # folder next to the page, on disk and in the URL
DEFAULT_BASE = "QWEN3_30B_A3B_BASE"

T = {"zh": {"ours": "我们的模型", "base": "Baseline 模型", "task": "Benchmark", "sub": "子集", "meth": "测试方法", "doc": "题目", "q": "题目", "target": "参考答案",
            "pre": "题目前面的 few-shot 示例（每道题都一样，{n} 字符）", "ex": "这道题前面的 few-shot 示例（{n} 字符）", "loading": "读取中…", "err": "样本文件读不到（{e}）。",
            "none": "这个模型没有这个 benchmark 的样本。", "nodoc": "这个模型没有这道题的回答。", "first": "每个 benchmark 只收前 {n} 题",
            "of": "第 {i} / {n} 题", "ans": "回答", "ansk": "回答 {k}", "more": "这道题一共 {n} 个回答，这里是前 {k} 个。",
            "ext": "提取出的答案：", "empty": "（空回答）", "diff": "这个模型当时的 prompt 和左边不是同一个版本，题目是同一道。",
            "fin": {"stop": "正常结束", "length": "写到长度上限"}, "tok": "{n} tokens", "noscore": "没有对错分", "pts": "{a} / {b} 分",
            "frac": "{n} 个回答里对的比例"},
     "en": {"ours": "Our model", "base": "Baseline model", "task": "Benchmark", "sub": "Subset", "meth": "Test method", "doc": "Question", "q": "Question", "target": "Reference answer",
            "pre": "Few-shot examples before the question (the same for every question, {n} characters)",
            "ex": "Few-shot examples before this question ({n} characters)", "loading": "Loading…",
            "err": "Cannot read the sample files ({e}).", "none": "This model has no samples for this benchmark.",
            "nodoc": "This model has no answer to this question.", "first": "only the first {n} questions of each benchmark are kept",
            "of": "question {i} of {n}", "ans": "Answer", "ansk": "Answer {k}", "more": "{n} answers to this question in all; the first {k} are shown.",
            "ext": "Extracted answer: ", "empty": "(empty answer)", "diff": "This model saw another version of the prompt; the question is the same one.",
            "fin": {"stop": "ended normally", "length": "hit the length cap"}, "tok": "{n} tokens", "noscore": "no right / wrong score",
            "pts": "{a} / {b} points", "frac": "share of the {n} answers that are right"}}


def load_index():
    """prod_samples/index.json, or None when gen_prod_samples.py has not written it yet."""
    try:
        return json.load(open(os.path.join(HERE, ROOT, "index.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None


def samples_tab(key, short, lang):
    idx = load_index()
    if not idx:
        return ""
    tasks = idx.get("tasks") or []
    pos = {t["s"]: i for i, t in enumerate(tasks)}
    ours = [m for m in idx.get("models") or [] if m.get("kind") == "ours" and m.get("run") == key]
    base = [m for m in idx.get("models") or [] if m.get("kind") == "base"]
    if not ours or not tasks:
        return ""

    def name(m):
        n = m.get("n")
        return n if isinstance(n, str) else (n or {}).get(lang) or m["k"]
    data = {"run": key, "short": short, "n": idx.get("n", 100), "root": ROOT + "/", "tx": T[lang], "defb": DEFAULT_BASE,
            # b / u / e = the set's name, the subset, the test method (gen_prod_samples.task_labels); an index written before
            # 11-25 has none: the whole label is then the set's name and the other two dropdowns stay empty
            "tasks": [{"s": t["s"], "t": t["t"][lang], "c": t["cn"][lang], "p": t.get("p"), "b": t.get("b") or t["t"][lang],
                       "u": (t.get("u") or {}).get(lang, ""), "e": (t.get("e") or {}).get(lang, "")} for t in tasks],
            "ours": [{"k": m["k"], "n": name(m), "s": sorted(pos[s] for s in m["s"] if s in pos)} for m in ours],
            "base": [{"k": m["k"], "n": name(m), "s": sorted(pos[s] for s in m["s"] if s in pos)} for m in base]}
    tx = T[lang]
    return (f"<style>{CSS}</style>"
            f'<div class="smp" data-run="{key}">'
            f'<div class="smp-row"><label>{tx["ours"]}<select class="smp-m"></select></label><label>{tx["base"]}<select class="smp-b"></select></label></div>'
            f'<div class="smp-row smp-row3"><label>{tx["task"]}<select class="smp-s"></select></label><label>{tx["sub"]}<select class="smp-u"></select></label>'
            f'<label>{tx["meth"]}<select class="smp-e"></select></label></div>'
            f'<div class="smp-row smp-row1"><label>{tx["doc"]}<select class="smp-d"></select></label></div>'
            '<div class="card smp-q"></div>'
            '<div class="smp-cols"><div class="card smp-a"></div><div class="card smp-a"></div></div>'
            f'<script type="application/json" class="smpdata">{json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script></div>'
            f"<script>{JS}</script>")


CSS = """
.smp-row { display:grid; grid-template-columns:minmax(0, 1fr) minmax(0, 1fr); gap:10px 16px; margin:10px 0 0; }
.smp-row3 { grid-template-columns:repeat(3, minmax(0, 1fr)); } .smp-row1 { grid-template-columns:minmax(0, 1fr); }
.smp select:disabled { color:var(--fg2); opacity:.75; }
.smp label { display:flex; flex-direction:column; gap:3px; font-size:12px; color:var(--fg2); min-width:0; }
.smp select { font:inherit; font-size:13.5px; padding:6px 8px; border:1px solid var(--border); border-radius:7px; background:var(--surface); color:var(--fg);
              width:100%; min-width:0; }
.smp select:focus-visible { outline:2px solid var(--blue); outline-offset:1px; }
.smp-cols { display:grid; grid-template-columns:minmax(0, 1fr) minmax(0, 1fr); gap:0 16px; align-items:start; }
@media (max-width:800px) { .smp-row, .smp-row3, .smp-cols { grid-template-columns:minmax(0, 1fr); } }
.smp-h { display:flex; flex-wrap:wrap; align-items:center; gap:4px 10px; margin:0 0 6px; }
.smp pre { white-space:pre-wrap; overflow-wrap:anywhere; font:12.5px/1.55 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; margin:6px 0 0;
           max-height:70vh; overflow:auto; }
.smp details { margin:2px 0 6px; } .smp summary { cursor:pointer; color:var(--fg2); font-size:12.5px; }
.smp .smp-k { margin:10px 0 0; font-weight:600; } .smp .smp-note { margin:6px 0 0; color:var(--fg2); font-size:12.5px; }
"""

JS = r"""
(function () {
  var cache = {}, saved = {};
  try { saved = JSON.parse(sessionStorage.getItem('smp')) || {}; } catch (e) {}
  function get(url) {
    if (!cache[url]) {
      cache[url] = fetch(url).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
      cache[url].catch(function () { delete cache[url]; });
    }
    return cache[url];
  }
  function esc(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  // the page's main script asks this before its 2-minute reload: not while a samples tab is on screen
  window.__smpOpen = function () {
    return Array.prototype.some.call(document.querySelectorAll('.smp'), function (b) { return b.offsetParent !== null; });
  };
  document.querySelectorAll('.smp').forEach(function (box) {
    if (box.dataset.init) return;
    box.dataset.init = '1';
    var D;
    try { D = JSON.parse(box.querySelector('.smpdata').textContent); } catch (e) { return; }
    var tx = D.tx, st = saved[D.run] || {}, cur = null, seq = 0;
    var selM = box.querySelector('.smp-m'), selB = box.querySelector('.smp-b'), selD = box.querySelector('.smp-d');
    // the benchmark is picked in three steps: the set, its subset, the test method; ti = the task they stand for (index in D.tasks)
    var selS = box.querySelector('.smp-s'), selU = box.querySelector('.smp-u'), selE = box.querySelector('.smp-e'), ti = -1;
    var qbox = box.querySelector('.smp-q'), cols = box.querySelectorAll('.smp-a');
    function opts(list, val) {
      return list.map(function (m) { return '<option value="' + esc(m.k) + '"' + (m.k === val ? ' selected' : '') + '>' + esc(m.n) + '</option>'; }).join('');
    }
    selM.innerHTML = opts(D.ours, st.m);
    selB.innerHTML = opts(D.base, D.base.some(function (b) { return b.k === st.b; }) ? st.b : D.defb);
    function model() { return D.ours[Math.max(selM.selectedIndex, 0)]; }
    function basem() { return D.base[Math.max(selB.selectedIndex, 0)] || null; }
    function mine() { return model().s.map(function (i) { return D.tasks[i]; }); }      // the tasks our model has, in the page's order
    function uniq(list) { var o = []; list.forEach(function (x) { if (o.indexOf(x) < 0) o.push(x); }); return o; }
    function fill(sel, vals, want) {                 // a plain dropdown of labels; one choice (or none) = nothing to pick, greyed out
      sel.innerHTML = vals.map(function (v) { return '<option value="' + esc(v) + '"' + (v === want ? ' selected' : '') + '>' + esc(v || '-') + '</option>'; }).join('');
      if (vals.indexOf(want) < 0) sel.selectedIndex = vals.length ? 0 : -1;
      sel.disabled = vals.length < 2;
    }
    // want = {b, u, e}: the set / subset / method to keep where the model has them (the first one otherwise). The sets are grouped
    // by the page's categories; the subsets are those of the picked set, the methods those of the picked set and subset.
    function fillSets(want) {
      var o = [], grp = null, sets = [];
      mine().forEach(function (t) {
        if (sets.indexOf(t.b) >= 0) return;
        sets.push(t.b);
        if (t.c !== grp) { if (grp !== null) o.push('</optgroup>'); grp = t.c; o.push('<optgroup label="' + esc(grp) + '">'); }
        o.push('<option value="' + esc(t.b) + '"' + (t.b === want.b ? ' selected' : '') + '>' + esc(t.b) + '</option>');
      });
      if (grp !== null) o.push('</optgroup>');
      selS.innerHTML = o.join('');
      if (sets.indexOf(want.b) < 0) selS.selectedIndex = sets.length ? 0 : -1;
      fillSubs(want);
    }
    function fillSubs(want) {
      var b = selS.value;
      fill(selU, uniq(mine().filter(function (t) { return t.b === b; }).map(function (t) { return t.u; })), want.u);
      fillMeths(want);
    }
    function fillMeths(want) {
      var b = selS.value, u = selU.value;
      fill(selE, uniq(mine().filter(function (t) { return t.b === b && t.u === u; }).map(function (t) { return t.e; })), want.e);
      var e = selE.value;
      ti = -1;
      model().s.forEach(function (i) { var t = D.tasks[i]; if (ti < 0 && t.b === b && t.u === u && t.e === e) ti = i; });
    }
    function picked() { return {b: selS.value, u: selU.value, e: selE.value}; }
    function save() {
      var t = D.tasks[ti];
      st = {m: selM.value, b: selB.value, t: t ? t.s : null, d: selD.value || null};
      saved[D.run] = st;
      try { sessionStorage.setItem('smp', JSON.stringify(saved)); } catch (e) {}
    }
    // Which metric of an answer says right or wrong. NOT simply the first one: a GAOKAO answer's metrics are score_rate and
    // "answered" (a looping answer that ends at the length cap is "answered 1"), a task sampled 32 times lists pass@32 (one of 32
    // right) before pass@1 (the share that is right, the task's headline). User 11-24, looking at a tick on such answers: "我们理论上
    // 很多都是错的". Order: the page's headline metric of the task (D.tasks[i].p), then the usual names, then the first metric that
    // is neither a rate about the answer's form nor a pass@k with k > 1; null when nothing else is there.
    var RATES = {answered: 1, judged: 1, response_nonempty: 1, no_answer: 1, not_attempted: 1, incorrect: 1};
    var PREF = ['score_rate', 'judge_accuracy', 'exact_match', 'acc', 'acc_substring', 'correct', 'pass@1[32]', 'pass@1[1]', 'reference_match'];
    function primary(doc) {
      if (!doc || !doc.m) return null;
      var t = D.tasks[ti], want = (t && t.p ? [t.p] : []).concat(PREF), i, ks = Object.keys(doc.m);
      for (i = 0; i < want.length; i++) if (typeof doc.m[want[i]] === 'number' && !RATES[want[i]]) return want[i];
      for (i = 0; i < ks.length; i++) if (!RATES[ks[i]] && !/^pass@(?!1\[)/.test(ks[i])) return ks[i];
      return null;
    }
    function num(v) { return String(Number(v.toFixed(3))); }
    function score(doc) {                            // [css kind, the tag's text, the other metrics] of an answer, or null
      var ks = doc && doc.m ? Object.keys(doc.m) : [], k = primary(doc);
      if (!ks.length) return null;
      var rest = ks.filter(function (x) { return x !== k; }).map(function (x) { return x + ' ' + num(doc.m[x]); }).join(' · ');
      if (!k) return ['idle', tx.noscore, rest];
      var v = doc.m[k], pts = doc.pts && doc.pts[k], txt = (v >= 0.9995 ? '✓ ' : v <= 0.0005 ? '✗ ' : '') + k + ' ' + num(v);
      if (pts) txt += '（' + tx.pts.replace('{a}', num(pts[0])).replace('{b}', num(pts[1])) + '）';
      else if ((doc.n || 1) > 1 && v > 0.0005 && v < 0.9995) txt += '（' + tx.frac.replace('{n}', doc.n) + '）';
      return [v >= 0.9995 ? 'ok' : v <= 0.0005 ? 'bad' : 'wait', txt, rest];
    }
    function mark(doc) {                             // the short mark in the question dropdown
      var k = primary(doc);
      if (!doc) return '–';
      if (!k) return '·';
      var v = doc.m[k];
      return v >= 0.9995 ? '✓' : v <= 0.0005 ? '✗' : v.toFixed(2);
    }
    function fillDocs() {
      var want = st.d, found = false;
      selD.innerHTML = cur.q.docs.map(function (d, i) {
        var id = String(d.id), a = cur.a.docs[id], b = cur.b ? cur.b.docs[id] : null, text = String(d.q).replace(/\s+/g, ' ').trim();
        if (id === String(want)) found = true;
        return '<option value="' + esc(id) + '"' + (id === String(want) ? ' selected' : '') + '>#' + (i + 1) + '  ' + mark(a) + ' | ' + (cur.b ? mark(b) : '–')
               + '  ' + esc(text.length > 70 ? text.slice(0, 70) + '…' : text) + '</option>';
      }).join('');
      if (!found) selD.selectedIndex = 0;
    }
    function answer(el, name, doc, has, qdoc) {
      var o = ['<div class="smp-h"><b>' + esc(name) + '</b>'], s = score(doc);
      if (!has) { el.innerHTML = o[0] + '</div><p class="smp-note">' + esc(tx.none) + '</p>'; return; }
      if (!doc) { el.innerHTML = o[0] + '</div><p class="smp-note">' + esc(tx.nodoc) + '</p>'; return; }
      o.push(s ? '<span class="pill ' + s[0] + '">' + esc(s[1]) + '</span>' : '<span class="pill idle">' + esc(tx.noscore) + '</span>');
      var meta = [];
      if (s && s[2]) meta.push(s[2]);
      if (doc.fin) meta.push(tx.fin[doc.fin] || doc.fin);
      if (typeof doc.tok === 'number') meta.push(tx.tok.replace('{n}', doc.tok.toLocaleString('en-US')));
      if (meta.length) o.push('<span class="muted small">' + esc(meta.join(' · ')) + '</span>');
      o.push('</div>');
      var rs = doc.r || [];
      if (doc.h && qdoc.h && doc.h !== qdoc.h) o.push('<p class="smp-note">' + esc(tx.diff) + '</p>');
      if ((doc.n || rs.length) > rs.length) o.push('<p class="smp-note">' + esc(tx.more.replace('{n}', doc.n).replace('{k}', rs.length)) + '</p>');
      rs.forEach(function (r, k) {
        if (rs.length > 1) o.push('<div class="smp-k">' + esc(tx.ansk.replace('{k}', k + 1)) + '</div>');
        o.push('<pre>' + (r === '' ? esc(tx.empty) : esc(r)) + '</pre>');
        if (doc.f && doc.f[k] !== undefined && doc.f[k] !== null && String(doc.f[k]) !== String(r)) {
          var f = typeof doc.f[k] === 'string' ? doc.f[k] : JSON.stringify(doc.f[k]);
          o.push('<p class="smp-note">' + esc(tx.ext) + '<b>' + esc(f.length > 300 ? f.slice(0, 300) + '…' : f) + '</b></p>');
        }
      });
      if (!rs.length) o.push('<pre>' + esc(tx.empty) + '</pre>');
      el.innerHTML = o.join('');
    }
    function render() {
      if (!cur) return;
      var id = selD.value, i = 0, qdoc = null;
      cur.q.docs.forEach(function (d, k) { if (String(d.id) === id) { qdoc = d; i = k; } });
      if (!qdoc) { qdoc = cur.q.docs[0]; i = 0; }
      var t = D.tasks[ti], o = [];
      o.push('<div class="smp-h"><b>' + esc(tx.q) + '</b><span class="muted small">' + esc(t.t) + ' · ' + esc(tx.of.replace('{i}', i + 1).replace('{n}', cur.q.docs.length))
             + (cur.q.docs.length >= D.n ? ' · ' + esc(tx.first.replace('{n}', D.n)) : '') + '</span></div>');
      if (cur.q.pre) o.push('<details><summary>' + esc(tx.pre.replace('{n}', cur.q.pre.length.toLocaleString('en-US'))) + '</summary><pre>' + esc(cur.q.pre) + '</pre></details>');
      if (qdoc.x) o.push('<details><summary>' + esc(tx.ex.replace('{n}', qdoc.x.length.toLocaleString('en-US'))) + '</summary><pre>' + esc(qdoc.x) + '</pre></details>');
      o.push('<pre>' + esc(qdoc.q) + '</pre>');
      if (qdoc.t !== undefined && qdoc.t !== null && qdoc.t !== '') o.push('<div class="smp-k">' + esc(tx.target) + '</div><pre>' + esc(qdoc.t) + '</pre>');
      qbox.innerHTML = o.join('');
      var b = basem();
      answer(cols[0], model().n, cur.a.docs[String(qdoc.id)], true, qdoc);
      answer(cols[1], b ? b.n : tx.base, cur.b ? cur.b.docs[String(qdoc.id)] : null, !!cur.b, qdoc);
    }
    function load() {
      var m = model(), b = basem(), t = D.tasks[ti], my = ++seq;
      if (!m || !t) { qbox.innerHTML = ''; cols[0].innerHTML = cols[1].innerHTML = ''; return; }
      if (!cur) qbox.innerHTML = '<p>' + esc(tx.loading) + '</p>';
      var hasB = !!b && b.s.indexOf(ti) >= 0;
      Promise.all([get(D.root + 'q/' + t.s + '.json'), get(D.root + 'm/' + m.k + '/' + t.s + '.json'),
                   hasB ? get(D.root + 'm/' + b.k + '/' + t.s + '.json').catch(function () { return null; }) : Promise.resolve(null)])
        .then(function (r) { if (my !== seq) return; cur = {q: r[0], a: r[1], b: r[2]}; fillDocs(); render(); save(); })
        .catch(function (e) {
          if (my !== seq) return;
          cur = null; selD.innerHTML = ''; cols[0].innerHTML = cols[1].innerHTML = '';
          qbox.innerHTML = '<p>' + esc(tx.err.replace('{e}', e && e.message ? e.message : e)) + '</p>';
        });
    }
    // start: the task picked last time (kept by its file name), else the model's first one
    var t0 = D.tasks.filter(function (t) { return t.s === st.t; })[0];
    fillSets(t0 ? {b: t0.b, u: t0.u, e: t0.e} : {});
    selM.onchange = function () { fillSets(picked()); load(); };       // another checkpoint: the same benchmark where it has it
    selB.onchange = load;
    selS.onchange = function () { st.d = null; fillSubs(picked()); load(); };
    selU.onchange = function () { st.d = null; fillMeths(picked()); load(); };
    selE.onchange = function () { st.d = null; fillMeths(picked()); load(); };
    selD.onchange = function () { render(); save(); };
    box.__smp = {load: load, render: render, state: function () { return {cur: cur, st: st}; }};
    load();
  });
})();
"""
