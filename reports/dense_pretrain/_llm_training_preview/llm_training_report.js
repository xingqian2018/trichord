// -----------------------------------------------------------------------------
// Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
// -----------------------------------------------------------------------------
"use strict";

// The production report is generated on the training cluster and served from
// there. This tab reads it from that server each time it is opened; nothing is
// copied to this site, so there is no snapshot here that could fall behind.
const LLMTrainingReport = (() => {
  // The same report directory is served from both hosts. Addresses are listed
  // next to the names because a viewer's resolver may not know the short names.
  const HOSTS = [
    "http://oci-jhb-slurm-2-vscode-02:8765",
    "http://oci-jhb-slurm-2-vscode-01:8765",
    "http://10.109.36.29:8765",
    "http://10.109.48.197:8765",
  ];
  const PAGES = {en: "prod_progress_en.html", zh: "prod_progress.html"};
  const PROBE_TIMEOUT_MS = 6000;

  /** @param {string} language @returns {string} */
  function page(language) {
    return Object.hasOwn(PAGES, language) ? PAGES[language] : PAGES.en;
  }

  /** @param {string} language @returns {string[]} */
  function candidates(language) {
    return HOSTS.map((host) => `${host}/${page(language)}`);
  }

  /**
   * Resolve to whichever URL answers first. Every host serves the same file,
   * so the fastest answer is as good as any other.
   * @param {string[]} urls
   * @param {(url: string) => Promise<unknown>} probe rejects when the URL cannot be reached
   * @returns {Promise<string>}
   */
  function firstReachable(urls, probe) {
    if (!urls.length) return Promise.reject(new Error("No report server is configured"));
    return Promise.any(urls.map((url) => probe(url).then(() => url)))
      .catch(() => { throw new Error("No report server answered"); });
  }

  /**
   * The servers send no CORS headers, so the response is opaque and only tells
   * us that the host answered. That is all the tab needs before framing it.
   * @param {string} url
   * @returns {Promise<unknown>}
   */
  function probe(url) {
    return fetch(url, {method: "HEAD", mode: "no-cors", cache: "no-store", signal: AbortSignal.timeout(PROBE_TIMEOUT_MS)});
  }

  return {HOSTS, PAGES, candidates, firstReachable, page, probe};
})();
if (typeof module !== "undefined") module.exports = LLMTrainingReport;

if (typeof document !== "undefined") {
  const reportEl = (id) => document.getElementById(id);
  const LANGUAGE_KEY = "llm_training_report_language";
  let language = "en";
  try { language = localStorage.getItem(LANGUAGE_KEY) === "zh" ? "zh" : "en"; } catch (_) { /* storage is optional */ }
  let requested = 0;
  let opened = false;

  /** @param {string} text @param {boolean} failed */
  function reportStatus(text, failed = false) {
    reportEl("report-status").textContent = text;
    reportEl("report-status").classList.toggle("failed", failed);
  }

  /** @returns {Promise<void>} */
  async function loadReport() {
    const request = ++requested;
    const frame = reportEl("report-frame");
    for (const button of document.querySelectorAll(".report-language")) {
      button.setAttribute("aria-pressed", String(button.dataset.language === language));
    }
    reportStatus("Contacting the report server on the training cluster…");
    reportEl("report-unreachable").hidden = true;
    try {
      const url = await LLMTrainingReport.firstReachable(LLMTrainingReport.candidates(language), LLMTrainingReport.probe);
      if (request !== requested) return;
      // The query only defeats this browser's cache; the report server ignores it.
      frame.src = `${url}?t=${Date.now()}`;
      frame.hidden = false;
      reportEl("report-open").href = url;
      reportEl("report-open").hidden = false;
      reportStatus(`Live from ${new URL(url).host} · the report reloads itself every 2 minutes`);
    } catch (_) {
      if (request !== requested) return;
      frame.hidden = true;
      frame.removeAttribute("src");
      reportEl("report-open").hidden = true;
      reportEl("report-unreachable").hidden = false;
      reportEl("report-direct-links").innerHTML = LLMTrainingReport.candidates(language)
        .map((url) => `<li><a href="${url}" target="_blank" rel="noopener noreferrer">${url}</a></li>`).join("");
      reportStatus("Report server unreachable from this browser", true);
    }
  }

  /** @param {string} view */
  window.showLLMView = (view) => {
    const report = view === "report";
    reportEl("view-runs").hidden = report;
    reportEl("view-report").hidden = !report;
    for (const tab of document.querySelectorAll(".view-tabs .tab")) {
      const active = tab.dataset.view === (report ? "report" : "runs");
      tab.classList.toggle("active", active);
      tab.setAttribute("aria-selected", String(active));
    }
    if (report && !opened) {
      opened = true;
      loadReport();
    }
  };

  for (const button of document.querySelectorAll(".report-language")) {
    button.addEventListener("click", () => {
      language = button.dataset.language === "zh" ? "zh" : "en";
      try { localStorage.setItem(LANGUAGE_KEY, language); } catch (_) { /* storage is optional */ }
      loadReport();
    });
  }
  reportEl("report-retry").addEventListener("click", loadReport);
  reportEl("refresh-button").addEventListener("click", () => { if (!reportEl("view-report").hidden) loadReport(); });
}
