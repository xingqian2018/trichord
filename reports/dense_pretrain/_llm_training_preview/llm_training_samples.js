// -----------------------------------------------------------------------------
// Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
// -----------------------------------------------------------------------------
"use strict";

const LLMTextSamples = (() => {
  /** @param {unknown} payload @returns {Record<string, string>[]} */
  function validatePrompts(payload) {
    if (!Array.isArray(payload) || payload.length !== 20) throw new Error("Expected 20 fixed sample inputs");
    const ids = new Set();
    for (const p of payload) {
      if (!p || ["id", "title", "category", "text"].some((k) => typeof p[k] !== "string" || !p[k]) || ids.has(p.id)) throw new Error("Invalid or duplicate sample input");
      ids.add(p.id);
    }
    return payload;
  }

  /** @param {unknown} payload @param {Record<string, string>[]} prompts @returns {Record<string, any>[]} */
  function validateSuites(payload, prompts) {
    if (!payload || payload.schema_version !== 1 || !Array.isArray(payload.suites)) throw new Error("Invalid text sample snapshot");
    const expected = new Map(prompts.map((p) => [p.id, p.text]));
    for (const s of payload.suites) {
      if (!s || typeof s.run !== "string" || typeof s.model !== "string" || typeof s.cluster !== "string" || !Number.isInteger(s.step) || s.step < 1 || !s.parameters || !Array.isArray(s.items) || s.items.length !== 20 || !Number.isFinite(Date.parse(s.generated_at))) throw new Error("Incomplete checkpoint sample suite");
      if (["temperature", "top_p", "max_tokens", "seed"].some((k) => !Number.isFinite(s.parameters[k]))) throw new Error("Missing decoding parameters");
      const ids = new Set();
      for (const item of s.items) {
        if (!item || !expected.has(item.id) || expected.get(item.id) !== item.text || typeof item.output !== "string" || ids.has(item.id)) throw new Error("Checkpoint outputs do not match the fixed inputs");
        ids.add(item.id);
      }
    }
    return payload.suites;
  }
  return {validatePrompts, validateSuites};
})();
if (typeof module !== "undefined") module.exports = LLMTextSamples;

if (typeof document !== "undefined") {
  /** @param {string} id @returns {HTMLElement} */
  const sampleEl = (id) => document.getElementById(id);
  let prompts = [], suites = [], position = 0, modelKey = "", lastError = "", fetching = false;
  /** @param {Record<string, any>} suite @returns {string} */
  const key = (suite) => `${suite.cluster}/${suite.run}`;

  /** @returns {void} */
  function renderSample() {
    if (!prompts.length) return;
    const prompt = prompts[position], suite = suites.find((s) => key(s) === modelKey);
    const item = suite?.items.find((i) => i.id === prompt.id);
    sampleEl("sample-prompt").value = prompt.id;
    sampleEl("sample-count").textContent = `${position + 1} / ${prompts.length}`;
    sampleEl("sample-input").textContent = prompt.text;
    // Render arbitrary model output as text, including HTML, Markdown, and code.
    sampleEl("sample-output").textContent = item ? (item.output || "(Empty completion)") : "Waiting for a completed checkpoint sample suite.";
    sampleEl("sample-status").textContent = lastError || (suite ? `${prompt.category} · checkpoint ${suite.step.toLocaleString()} · 20/20 completed` : "Inputs ready. No production checkpoint outputs have been published yet.");
    sampleEl("sample-metadata").textContent = suite ? `Raw text completion · temperature ${suite.parameters.temperature} · top-p ${suite.parameters.top_p} · max tokens ${suite.parameters.max_tokens} · seed ${suite.parameters.seed} · ${item?.finish_reason || "finish reason unavailable"} · generated ${new Date(suite.generated_at).toLocaleString()}` : "Fixed raw-text inputs; no chat template. Model outputs will appear only after generation completes.";
  }

  /** @param {number} delta @returns {void} */
  function nextSample(delta) {
    if (!prompts.length) return;
    position = (position + delta + prompts.length) % prompts.length;
    renderSample();
  }

  /** @returns {Promise<void>} */
  async function refreshSamples() {
    if (fetching) return;
    fetching = true;
    try {
      if (!prompts.length) {
        const response = await fetch("llm_training_prompts.json", {cache: "no-store"});
        if (!response.ok) throw new Error(`Input suite HTTP ${response.status}`);
        prompts = LLMTextSamples.validatePrompts(await response.json());
        sampleEl("sample-prompt").replaceChildren(...prompts.map((p, i) => new Option(`${i + 1}. ${p.title} · ${p.category}`, p.id)));
        sampleEl("sample-prompt").disabled = false;
      }
      const response = await fetch("llm_training_samples.json", {cache: "no-store"});
      if (response.status === 404 && !suites.length) {
        lastError = "";
      } else {
        if (!response.ok) throw new Error(`Sample outputs HTTP ${response.status}`);
        suites = LLMTextSamples.validateSuites(await response.json(), prompts);
        if (!suites.some((s) => key(s) === modelKey)) modelKey = suites[0] ? key(suites[0]) : "";
        sampleEl("sample-model").replaceChildren(...suites.map((s) => new Option(`${s.run.split("/").at(-1)} · step ${s.step.toLocaleString()}`, key(s))));
        sampleEl("sample-model").value = modelKey;
        sampleEl("sample-model").disabled = !suites.length;
        lastError = "";
      }
      if (!suites.length) sampleEl("sample-model").replaceChildren(new Option("Awaiting production checkpoint", ""));
    } catch (error) {
      lastError = `${error.message}. ${suites.length ? "Keeping the last completed outputs." : "No generated outputs available."}`;
      if (!prompts.length) sampleEl("sample-status").textContent = lastError;
    } finally { fetching = false; renderSample(); }
  }

  sampleEl("sample-next").addEventListener("click", () => nextSample(1));
  sampleEl("sample-prev").addEventListener("click", () => nextSample(-1));
  sampleEl("sample-prompt").addEventListener("change", () => {
    position = prompts.findIndex((p) => p.id === sampleEl("sample-prompt").value);
    sampleEl("sample-auto").checked = false;
    renderSample();
  });
  sampleEl("sample-model").addEventListener("change", () => { modelKey = sampleEl("sample-model").value; renderSample(); });
  sampleEl("refresh-button").addEventListener("click", refreshSamples);
  setInterval(() => {
    const panel = sampleEl("text-sample-reel");
    if (sampleEl("sample-auto").checked && !document.hidden && !panel.matches(":hover") && !panel.contains(document.activeElement)) nextSample(1);
  }, 20_000);
  setInterval(refreshSamples, 60_000);
  refreshSamples();
}
