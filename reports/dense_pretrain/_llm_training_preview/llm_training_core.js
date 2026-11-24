// -----------------------------------------------------------------------------
// Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
// -----------------------------------------------------------------------------
"use strict";

const LLMTrainingCore = (() => {
  const activeStates = new Set(["RUNNING", "PENDING", "CONFIGURING", "COMPLETING", "SUSPENDED", "REQUEUED"]);
  const failedStates = new Set(["FAILED", "CANCELLED", "TIMEOUT", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED"]);
  const metricFreshSeconds = 15 * 60;

  /** @param {unknown} value @returns {boolean} */
  const finite = (value) => typeof value === "number" && Number.isFinite(value);

  /** @param {Record<string, any>[]} attempts @returns {Record<string, any>[]} */
  function runningJobs(attempts) {
    return [...new Map(attempts.filter((a) => a.state === "RUNNING").map((a) => [`${a.cluster}/${a.job_id}/${a.submit_time}/${a.start_time}`, a])).values()];
  }

  /** @param {Record<string, any>[]} attempts @returns {Record<string, any>[]} */
  function groupRuns(attempts) {
    const groups = new Map();
    for (const attempt of attempts) {
      const key = ["Awaiting training logs", "Awaiting W&B metrics"].includes(attempt.run) ? attempt.id : `${attempt.run_namespace || ""}/${attempt.cluster}/${attempt.run}/${attempt.phase}`;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(attempt);
    }
    return [...groups.entries()].map(([id, chain]) => {
      chain.sort((a, b) => (a.created_at || a.updated_at || 0) - (b.created_at || b.updated_at || 0));
      const current = chain.filter((a) => activeStates.has(a.state)).at(-1) || chain.at(-1);
      const latest = current.latest?.step != null ? current.latest : [...chain].reverse().find((a) => a.latest?.step != null)?.latest || {};
      const validation = current.validation?.step != null ? current.validation : [...chain].reverse().find((a) => a.validation?.step != null && a.validation.step <= latest.step)?.validation || {};
      // A resume can replay steps. Retain the newest measurement at each step,
      // discard abandoned progress beyond the current step, and never sum attempts.
      const points = new Map();
      for (const attempt of chain) {
        for (const point of attempt.history || []) {
          if (latest.step != null && point.step <= latest.step) points.set(point.step, point);
        }
      }
      const history = [...points.values()].sort((a, b) => a.step - b.step);
      const validationPoints = new Map();
      for (const attempt of chain) {
        for (const point of attempt.validation_history || []) {
          if (latest.step != null && point.step <= Math.max(latest.step, validation.step || 0)) validationPoints.set(point.step, point);
        }
      }
      return {...current, id, latest, validation, history, nonfinite_history: chain.some((a) => a.nonfinite_history), validation_history: [...validationPoints.values()].sort((a, b) => a.step - b.step), attempts: chain};
    }).sort((a, b) => Number(activeStates.has(b.state)) - Number(activeStates.has(a.state)) || (b.updated_at || 0) - (a.updated_at || 0));
  }

  /** @param {Record<string, any>[]} history @param {number} now @param {number} seconds @returns {Record<string, any> | null} */
  function windowProgress(history, now, seconds) {
    const points = history.filter((p) => finite(p.timestamp) && p.timestamp >= now - seconds && p.timestamp <= now + 60)
      .sort((a, b) => a.timestamp - b.timestamp);
    if (points.length < 2) return null;
    const first = points[0], last = points.at(-1), duration = last.timestamp - first.timestamp;
    if (duration <= 0 || last.step < first.step) return null;
    const tokens = finite(last.tokens) && finite(first.tokens) && last.tokens >= first.tokens ? last.tokens - first.tokens : null;
    return {iterations: last.step - first.step, tokens, duration, rate: tokens === null ? null : tokens / duration};
  }

  /** @param {Record<string, any>} run @param {number} now @returns {Record<string, any>} */
  function progress(run, now) {
    const latest = run.latest;
    const hour = windowProgress(run.history, now, 3600), day = windowProgress(run.history, now, 86400);
    const fresh = finite(latest.timestamp) && now - latest.timestamp <= metricFreshSeconds && latest.timestamp <= now + 60;
    const throughputFresh = latest.throughput_timestamp == null ? fresh : finite(latest.throughput_timestamp) && now - latest.throughput_timestamp <= metricFreshSeconds && latest.throughput_timestamp <= now + 60;
    let rate = null, rateSource = "No recent throughput";
    if (run.state === "RUNNING" && fresh) {
      if (day?.duration >= 6 * 3600 && day.rate > 0) { rate = day.rate; rateSource = "observed wall-clock velocity"; }
      else if (hour?.duration >= 15 * 60 && hour.rate > 0) { rate = hour.rate; rateSource = "observed wall-clock velocity"; }
      else if (latest.tokens_per_second > 0 && throughputFresh) { rate = latest.tokens_per_second; rateSource = "latest step throughput · excludes downtime"; }
    }
    const remaining = finite(latest.target_tokens) && finite(latest.tokens) ? Math.max(0, latest.target_tokens - latest.tokens) : null;
    const tokenPercent = latest.target_tokens > 0 && finite(latest.tokens) ? latest.tokens / latest.target_tokens * 100 : null;
    const percent = tokenPercent !== null ? Math.min(100, Math.max(0, tokenPercent)) : latest.target > 0 && finite(latest.step) ? Math.min(100, Math.max(0, latest.step / latest.target * 100)) : null;
    return {hour, day, rate, rateSource, fresh, remaining, percent, eta: rate > 0 && remaining !== null ? now + remaining / rate : null};
  }

  /** @param {Record<string, any>} run @param {number} now @param {boolean} staleSnapshot @returns {{label:string, className:string}} */
  function status(run, now, staleSnapshot) {
    if (staleSnapshot) return {label: `${run.state} · STALE SNAPSHOT`, className: "status-stale"};
    if (run.state === "RUNNING") {
      return progress(run, now).fresh ? {label: "LIVE", className: "status-live"} : {label: "RUNNING · METRICS STALE", className: "status-stale"};
    }
    if (activeStates.has(run.state)) return {label: run.state, className: "status-active"};
    if (failedStates.has(run.state)) return {label: run.state, className: "status-failed"};
    if (run.state === "COMPLETED") return {label: "COMPLETED", className: "status-complete"};
    return {label: run.state, className: "status-interrupted"};
  }

  return {finite, activeStates, failedStates, runningJobs, groupRuns, windowProgress, progress, status};
})();

if (typeof module !== "undefined") module.exports = LLMTrainingCore;
if (typeof window !== "undefined") window.LLMTrainingCore = LLMTrainingCore;
