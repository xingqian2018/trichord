// -----------------------------------------------------------------------------
// Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
// Layout and visual components follow monitors/prod_training.
// -----------------------------------------------------------------------------
"use strict";

const core = window.LLMTrainingCore;
/** @param {string} id @returns {HTMLElement} */
const el = (id) => document.getElementById(id);
/** @param {unknown} value @returns {string} */
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
/** @param {number | null} value @param {number} digits @returns {string} */
const fmt = (value, digits = 0) => core.finite(value) ? value.toLocaleString(undefined, {maximumFractionDigits: digits}) : "—";
/** @param {number | null} value @returns {string} */
function compact(value) {
  if (!core.finite(value)) return "—";
  for (const [unit, suffix] of [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "K"]]) {
    if (Math.abs(value) >= unit) return `${fmt(value / unit, 2)}${suffix}`;
  }
  return fmt(value);
}
/** @param {number | null} timestamp @returns {string} */
function age(timestamp) {
  if (!core.finite(timestamp)) return "unknown";
  const seconds = Math.max(0, Date.now() / 1000 - timestamp);
  return seconds < 60 ? "just now" : seconds < 3600 ? `${Math.floor(seconds / 60)}m ago` : `${fmt(seconds / 3600, 1)}h ago`;
}
/** @param {string} label @param {string} value @param {string} detail @param {string} className @returns {string} */
function tile(label, value, detail = "", className = "metric-tile") {
  return `<div class="${className}"><span class="metric-label">${esc(label)}</span><span class="metric-value">${esc(value)}</span><span class="metric-subvalue" title="${esc(detail)}">${esc(detail)}</span></div>`;
}
/** @param {Record<string, any> | null} window @returns {string} */
function windowDetail(window) {
  return window ? `${compact(window.tokens)} tokens · ${fmt(window.duration / 60)}m observed` : "Insufficient logged history";
}

// Series colours come from the palette rather than being written out here, so
// that turning the seasonal theme off recolours these charts along with the rest
// of the page. They are resolved to real values because most of them end up in
// SVG presentation attributes, where var() does not resolve, and read lazily so
// the lookup cannot run before the stylesheet has applied. The dashboard reloads
// the frame when the theme changes, so a cached value is never stale.
const SERIES_VARIABLES = ["--green", "--violet", "--cyan", "--amber"];
let seriesColorCache = null;

/** @returns {string[]} */
function colors() {
  if (!seriesColorCache) {
    const root = getComputedStyle(document.documentElement);
    seriesColorCache = SERIES_VARIABLES.map((name) => root.getPropertyValue(name).trim());
  }
  return seriesColorCache;
}
let snapshot = null;
let lastError = "";
let loading = false;

/** @param {Record<string, any>[]} points @param {string} field @param {string} title @param {string} color @returns {string} */
function spark(points, field, title, color) {
  const data = points.filter((p) => core.finite(p[field]));
  const latest = data.at(-1)?.[field];
  const head = `<div class="spark-head"><span class="spark-title">${esc(title)}</span><strong class="spark-latest">${field === "loss" ? fmt(latest, 4) : compact(latest)}</strong></div>`;
  if (!data.length) return `<div class="spark-card">${head}<div class="spark-empty">No logged measurements</div></div>`;
  const minX = data[0].step, maxX = data.at(-1).step;
  const minY = Math.min(...data.map((p) => p[field])), maxY = Math.max(...data.map((p) => p[field]));
  const coords = data.map((p) => [5 + (p.step - minX) / (maxX - minX || 1) * 350, 69 - (p[field] - minY) / (maxY - minY || 1) * 60]);
  const line = coords.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(2)},${y.toFixed(2)}`).join(" ");
  const end = coords.at(-1);
  return `<div class="spark-card">${head}<svg class="sparkline" viewBox="0 0 360 74" role="img" aria-label="${esc(title)} by iteration"><path class="spark-area" d="${line} L${end[0]},74 L${coords[0][0]},74 Z" fill="${color}"/><path class="spark-line" d="${line}" stroke="${color}"/><circle class="spark-endpoint" cx="${end[0]}" cy="${end[1]}" r="3" fill="${color}"/></svg></div>`;
}

/** @param {Record<string, any>} run @param {number} now @param {boolean} stale @returns {string} */
function card(run, now, stale) {
  const p = core.progress(run, now), m = run.latest, state = core.status(run, now, stale);
  const failures = run.attempts.filter((a) => core.failedStates.has(a.state)).length;
  const nonfinite = m.nonfinite || [];
  const historyAlert = run.nonfinite_history || run.history.some((point) => point.nonfinite?.length);
  const alert = nonfinite.length || historyAlert ? `<div class="numerical-alert ${nonfinite.length ? "numerical-alert-error" : "numerical-alert-warning"}"><span class="numerical-alert-icon">!</span><div class="numerical-alert-copy"><strong>${nonfinite.length ? "Non-finite training metrics" : "Earlier non-finite metrics detected"}</strong><span>${esc(nonfinite.length ? nonfinite.join(", ") : "Latest metrics recovered; inspect W&B history before continuing.")}</span></div></div>` : "";
  const link = /^https:\/\/wandb\.ai\//.test(run.wandb_url || "") ? `<a class="run-link" href="${esc(run.wandb_url)}" target="_blank" rel="noopener noreferrer">Open in W&amp;B ↗</a>` : `<span class="meta-badge">W&amp;B ${esc(run.wandb_mode || "unavailable")}</span>`;
  const eta = !stale && p.eta ? new Date(p.eta * 1000).toLocaleString() : "No projection";
  const progressLabel = core.finite(m.target_tokens) ? `${compact(m.target_tokens)} tokens` : `${fmt(m.target)} iterations`;
  const chain = [...run.attempts].reverse().map((a, index) => `<div class="chain-node ${index === 0 ? "current" : ""}"><div class="chain-node-header"><span class="chain-node-name">Slurm ${esc(a.job_id)} · ${esc(a.state)}</span><span class="chain-node-stats"><strong class="chain-node-count">${fmt(a.latest?.step)} iters</strong><strong class="chain-node-tokens">${compact(a.latest?.tokens)} tokens</strong></span></div></div>`).join('<span class="chain-arrow" aria-hidden="true">↓</span>');
  const samplesKnown = core.finite(m.tokens);
  return `<article class="run-card" data-run-id="${esc(run.id)}">
    <header class="run-header"><div class="run-title-block"><div class="run-status-row"><span class="status-badge ${state.className}">${esc(state.label)}</span><span class="node-badge">${fmt(run.nodes)} nodes · ${fmt(run.gpus)} GPUs</span><span class="meta-badge">Metrics ${age(m.timestamp)}</span></div>
    <h2 class="run-name">${esc(run.name)}</h2><div class="run-meta"><span>Owner <code>${esc(run.owner || "unknown")}</code></span><span>Slurm <code>${esc(run.job_id)}</code></span><span><code>${esc(run.phase || (run.run === "Awaiting W&B metrics" ? "Awaiting metrics" : "Training"))}</code></span>${run.reason ? `<span>${esc(run.reason)}</span>` : ""}</div></div>${link}</header>
    ${alert}<div class="run-body"><section class="progress-panel"><div><span class="section-kicker">${samplesKnown ? "Cumulative tokens consumed" : "Global iteration"}</span><div class="token-total">${samplesKnown ? compact(m.tokens) : compact(m.step)}<span class="unit">${samplesKnown ? "tokens" : "steps"}</span></div>
    <div class="target-row"><span>Target ${progressLabel}</span><strong>${p.percent === null ? "—" : `${fmt(p.percent, 2)}%`}</strong></div>
    <div class="progress-track" role="progressbar" aria-label="Training progress" aria-valuemin="0" aria-valuemax="100" ${p.percent === null ? "" : `aria-valuenow="${p.percent.toFixed(2)}"`}><span class="progress-fill" style="width:${p.percent || 0}%"></span></div>
    <div class="eta-block"><span class="section-kicker">Projected target arrival</span><strong class="eta-date">${esc(eta)}</strong><span class="eta-detail">${compact(p.rate === null || stale ? null : p.rate * 86400)}/day · ${esc(p.rateSource)}</span></div></div>
    <div class="resume-chain"><span class="section-kicker">Training attempts · ${run.attempts.length}</span><div class="chain-track">${chain}</div><span class="eta-detail">Run checkpoint: ${fmt(run.checkpoint_step)} · latest first</span></div></section>
    <section class="metrics-panel"><div class="primary-metrics">${tile("Iterations · global", fmt(m.step), `Configured target: ${fmt(m.target)}`)}${tile("Last hour", `${fmt(p.hour?.iterations)} iters`, windowDetail(p.hour), "metric-tile metric-positive")}${tile("Last 24 hours", `${fmt(p.day?.iterations)} iters`, windowDetail(p.day), "metric-tile metric-positive")}${tile("Tokens per day", `${compact(p.rate === null || stale ? null : p.rate * 86400)}/day`, `${compact(p.remaining)} tokens remain`)}</div>
    <div class="telemetry-row">${tile("TFLOP/s / GPU", fmt(m.tflops, 1), "Measured throughput", "telemetry-chip")}${tile("Iteration time", core.finite(m.iteration_ms) ? `${fmt(m.iteration_ms / 1000, 2)}s` : "—", `Measured ${age(m.throughput_timestamp)}`, "telemetry-chip")}${tile("Learning rate", core.finite(m.lr) ? m.lr.toExponential(2) : "—", "", "telemetry-chip")}${tile("Failed attempts", fmt(failures), `${run.attempts.length} submissions`, `telemetry-chip ${failures ? "telemetry-failure" : "telemetry-healthy"}`)}${tile("Train loss", fmt(m.loss, 4), `Grad norm ${fmt(m.grad_norm, 4)}`, "telemetry-chip")}${tile("Validation loss", fmt(run.validation.loss, 4), `Step ${fmt(run.validation.step)}`, "telemetry-chip")}</div>
    <div class="trend-section"><div class="trend-header"><span class="section-kicker">Recent signal</span><span class="trend-note">Skipped ${fmt(m.skipped)} · NaN iterations ${fmt(m.nan_iterations)}</span></div><div class="trend-grid">${spark(run.history, "tokens_per_second", "Tokens / second", colors()[0])}${spark(run.history, "tflops", "TFLOP/s / GPU", colors()[2])}${spark(run.history, "loss", "Training loss", colors()[1])}</div></div></section></div></article>`;
}

/** @param {Record<string, any>[]} runs @param {boolean} validation @returns {void} */
function comparison(runs, validation) {
  const target = el(validation ? "validation-comparison" : "loss-comparison");
  const series = runs.map((run) => ({name: run.name, points: (validation ? run.validation_history : run.history).filter((p) => core.finite(p.loss))})).filter((s) => s.points.length).slice(0, 4);
  target.hidden = series.length === 0;
  if (!series.length) return;
  const useTokens = !validation && series.every((s) => s.points.every((p) => core.finite(p.tokens)));
  const xField = useTokens ? "tokens" : "step";
  const maxX = Math.max(1, ...series.flatMap((s) => s.points.map((p) => p[xField])));
  const values = series.flatMap((s) => s.points.map((p) => p.loss));
  const minY = Math.max(0, Math.min(...values) - .05), maxY = Math.max(...values) + .05;
  /** @param {number} value @returns {number} */
  const x = (value) => 58 + value / maxX * 540;
  /** @param {number} value @returns {number} */
  const y = (value) => 25 + (maxY - value) / (maxY - minY) * 350;
  const grid = Array.from({length: 5}, (_, i) => {
    const ratio = i / 4, xt = x(ratio * maxX), yt = y(minY + ratio * (maxY - minY));
    return `<line class="loss-grid-line" x1="58" x2="598" y1="${yt}" y2="${yt}"/><text class="loss-axis-tick" x="48" y="${yt + 4}" text-anchor="end">${fmt(minY + ratio * (maxY - minY), 2)}</text><text class="loss-axis-tick" x="${xt}" y="408" text-anchor="middle">${compact(ratio * maxX)}</text>`;
  }).join("");
  const paths = series.map((s, index) => {
    const color = colors()[index];
    const path = s.points.map((p, i) => `${i ? "L" : "M"}${x(p[xField])},${y(p.loss)}`).join(" ");
    const dots = s.points.map((p) => `<circle class="loss-raw-point" cx="${x(p[xField])}" cy="${y(p.loss)}" r="3" fill="${color}"><title>${esc(s.name)} · step ${p.step} · loss ${p.loss}</title></circle>`).join("");
    return `<g class="loss-series"><path class="loss-line-glow" d="${path}" stroke="${color}"/><path class="loss-line" d="${path}" stroke="${color}"/>${dots}</g>`;
  }).join("");
  target.innerHTML = `<div class="loss-comparison-header"><div><span class="section-kicker">Cross-run comparison · first ${series.length} visible runs</span><h2>${validation ? "Validation" : "Training"} loss over ${useTokens ? "cumulative tokens" : "iterations"}</h2><p>Latest measurement per step · hover points for values</p></div><div class="loss-legend">${series.map((s, i) => `<div class="loss-legend-item"><span class="loss-legend-swatch" style="--series-color:${colors()[i]}"></span><span class="loss-legend-name" title="${esc(s.name)}">${esc(s.name)}</span><strong>${fmt(s.points.at(-1).loss, 3)}</strong></div>`).join("")}</div></div><div class="loss-chart-shell"><svg class="loss-comparison-chart" viewBox="0 0 620 440" role="img" aria-label="${validation ? "Validation" : "Training"} loss comparison">${grid}${paths}<text class="loss-axis-label" x="330" y="436" text-anchor="middle">${useTokens ? "CUMULATIVE TOKENS" : "GLOBAL ITERATION"}</text></svg></div>`;
}

/** @returns {void} */
function render() {
  if (!snapshot) return;
  const now = Date.now() / 1000;
  const generated = Date.parse(snapshot.generated_at) / 1000;
  const stale = now - generated > 600 || generated > now + 60;
  const running = core.runningJobs(snapshot.attempts);
  const groups = core.groupRuns(snapshot.attempts);
  const view = el("view").value, query = el("search").value.toLowerCase();
  const visible = groups.filter((r) => (view === "all" || (view === "active" ? core.activeStates.has(r.state) : core.failedStates.has(r.state))) && `${r.name} ${r.run} ${r.owner} ${r.attempts.map((a) => a.job_id).join(" ")}`.toLowerCase().includes(query));
  el("live-run-count").textContent = fmt(running.length);
  el("live-node-count").textContent = running.every((a) => core.finite(a.nodes)) ? fmt(running.reduce((n, a) => n + a.nodes, 0)) : "—";
  el("gpu-detail").textContent = `${running.every((a) => core.finite(a.gpus)) ? fmt(running.reduce((n, a) => n + a.gpus, 0)) : "—"} GPUs allocated`;
  el("tracked-run-count").textContent = fmt(groups.length);
  el("cluster-name").textContent = snapshot.cluster;
  el("freshness-label").textContent = stale ? "STALE" : age(generated);
  el("refresh-detail").textContent = `Snapshot ${new Date(generated * 1000).toLocaleString()} · every minute`;
  const notices = [lastError, ...(snapshot.warnings || []), stale ? "This snapshot is stale; displayed allocations may have changed." : "", visible.length ? "" : "No matching runs. Select All runs to inspect completed and failed training."].filter(Boolean);
  el("notice").hidden = !notices.length;
  el("notice").className = `notice ${lastError ? "error" : "empty"}`;
  el("notice").innerHTML = `<div><strong>${lastError ? "Refresh unavailable" : stale ? "Stale training snapshot" : "Training status"}</strong><p>${notices.map(esc).join(" ")}</p></div>`;
  el("filter-count").textContent = `${visible.length} of ${groups.length} runs · ${snapshot.attempts.length} attempts`;
  el("run-grid").innerHTML = visible.map((r) => card(r, now, stale)).join("");
  comparison(visible, false);
  comparison(visible, true);
}

/** @returns {Promise<void>} */
async function refresh() {
  if (loading) return;
  loading = true;
  el("refresh-button").disabled = true;
  el("refresh-button").classList.add("loading");
  try {
    const response = await fetch("llm_training.json", {cache: "no-store"});
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (!Array.isArray(data.attempts) || !Number.isFinite(Date.parse(data.generated_at))) throw new Error("Invalid snapshot");
    snapshot = data;
    lastError = "";
    render();
  } catch (error) {
    lastError = `Training snapshot unavailable (${error.message}). ${snapshot ? "Showing the last loaded snapshot." : "Waiting for the training collector to publish data."}`;
    if (snapshot) render();
    else {
      el("freshness-label").textContent = "Unavailable";
      el("notice").className = "notice error";
      el("notice").innerHTML = `<div><strong>Training data unavailable</strong><p>${esc(lastError)}</p></div>`;
    }
  } finally { loading = false; el("refresh-button").disabled = false; el("refresh-button").classList.remove("loading"); }
}

el("view").addEventListener("change", render);
el("search").addEventListener("input", render);
el("refresh-button").addEventListener("click", refresh);
setInterval(refresh, 60_000);
setInterval(render, 30_000);
refresh();
