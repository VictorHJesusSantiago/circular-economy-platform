"use strict";

const state = { csrf: "", user: null, data: null };
const DEMO_PASSWORDS = new Map([
  ["demo.admin", "CircularDemo!2026"],
  ["demo.manager", "ManagerDemo!2026"],
  ["demo.reviewer", "ReviewerDemo!2026"],
  ["demo.analyst", "AnalystDemo!2026"],
  ["demo.viewer", "ViewerDemo!2026"],
]);

const byId = (id) => document.getElementById(id);
const one = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];

function make(tag, className, text) {
  const item = document.createElement(tag);
  if (className) item.className = className;
  if (text !== undefined && text !== null) item.textContent = String(text);
  return item;
}

function notify(message, isError = false) {
  const region = byId("toast-region");
  const toast = make("div", `toast${isError ? " error" : ""}`, message);
  region.append(toast);
  window.setTimeout(() => toast.remove(), 5200);
}

async function request(path, options = {}) {
  const method = (options.method || "GET").toUpperCase();
  const headers = new Headers(options.headers || {});
  headers.set("Accept", "application/json");
  if (options.body !== undefined) headers.set("Content-Type", "application/json");
  if (method !== "GET" && method !== "HEAD" && state.csrf) headers.set("X-CSRF-Token", state.csrf);
  const response = await fetch(path, {
    ...options,
    method,
    headers,
    credentials: "same-origin",
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
  });
  const type = response.headers.get("Content-Type") || "";
  const payload = type.includes("application/json") ? await response.json() : await response.text();
  if (!response.ok) {
    const message = payload && typeof payload === "object" ? payload.error : payload;
    throw new Error(message || `Request failed (${response.status})`);
  }
  return payload;
}

function formPayload(form) {
  const result = {};
  const fields = new FormData(form);
  for (const key of new Set(fields.keys())) {
    const values = fields.getAll(key).map((value) => String(value).trim());
    const control = form.elements.namedItem(key);
    result[key] = control instanceof HTMLSelectElement && control.multiple ? values : values[0];
  }
  return result;
}

function dateToday() {
  const current = new Date();
  return new Date(current.getTime() - current.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}

function setSelect(selector, records, label, preserveEmpty = true) {
  for (const select of all(selector)) {
    const emptyOption = preserveEmpty ? select.querySelector('option[value=""]') : null;
    select.replaceChildren();
    if (emptyOption) select.append(emptyOption.cloneNode(true));
    for (const record of records) {
      const option = make("option", "", label(record));
      option.value = String(record.id);
      select.append(option);
    }
  }
}

function updateSelectors() {
  if (!state.data) return;
  setSelect(".organization-options", state.data.organizations, (item) => item.name, false);
  setSelect(".facility-options", state.data.facilities, (item) => `${item.name} · ${item.region}`);
  setSelect(".product-options", state.data.products, (item) => `${item.name} · ${item.sku}`);
  setSelect(".material-options", state.data.materials, (item) => `${item.name} · ${item.base_unit}`, false);
  setSelect(".supplier-options", state.data.suppliers, (item) => item.name);
  setSelect(".factor-options", state.data.factors, (item) => `${item.factor_key} · ${item.version} · ${item.value} ${item.unit}/${item.denominator_unit}`);
  setSelect(".evidence-options", state.data.evidence, (item) => `${item.title} · ${item.status}`);
}

function showWorkspace(user) {
  state.user = user;
  byId("login-screen").hidden = true;
  byId("workspace").hidden = false;
  byId("user-badge").textContent = `${user.name} · ${user.role}`;
  byId("login-error").hidden = true;
}

function showLogin() {
  state.user = null;
  state.data = null;
  byId("workspace").hidden = true;
  byId("login-screen").hidden = false;
}

function statusPill(status) {
  const safe = ["pending", "approved", "rejected", "valid", "expired", "simulated"].includes(status) ? status : "info";
  const labels = { pending: "Pendente", approved: "Aprovada", rejected: "Rejeitada", valid: "Válida", expired: "Expirada", simulated: "Simulado" };
  return make("span", `status-pill ${safe}`, labels[safe] || status);
}

function qualityTag(quality) {
  const labels = { measured: "Medido", estimated: "Estimado", simulated: "Simulado" };
  const tag = make("span", `quality-label ${quality}`, labels[quality] || quality);
  tag.title = quality === "measured" ? "Exige evidência aprovada de forma independente" : "Não é uma medição verificada";
  return tag;
}

function renderDashboard() {
  const data = state.data;
  if (!data) return;
  byId("count-products").textContent = data.counts.products;
  byId("count-evidence").textContent = data.counts.pending_evidence;
  byId("count-scenarios").textContent = data.counts.incomplete_scenarios;
  byId("count-factors").textContent = data.factors.length;
  byId("organization-label").textContent = data.organizations.map((item) => item.name).join(" · ");
  const history = byId("history-list");
  history.replaceChildren();
  if (!data.history.length) history.append(make("div", "empty-state", "Nenhuma alteração registrada ainda."));
  for (const entry of data.history) {
    const row = make("div", "history-item");
    row.append(make("strong", "", entry.action.replaceAll(".", " · ")));
    const meta = make("span", "history-meta", `${entry.actor_name || "Sistema"} · ${entry.created_at}`);
    row.append(meta);
    history.append(row);
  }
}

function renderProducts() {
  const host = byId("product-list");
  host.replaceChildren();
  if (!state.data.products.length) {
    host.append(make("div", "empty-state", "Nenhum produto cadastrado. Crie um produto para iniciar o fluxo demonstrável."));
    return;
  }
  for (const product of state.data.products) {
    const card = make("article", "product-card");
    card.append(make("h3", "", product.name));
    card.append(make("p", "", `SKU ${product.sku} · Limite ${product.lifecycle_boundary}`));
    card.append(make("p", "", product.description || "Sem descrição"));
    const actions = make("div", "card-actions");
    const choose = make("button", "button quiet", "Usar para cenário");
    choose.type = "button";
    choose.dataset.chooseProduct = String(product.id);
    const report = make("button", "button quiet", "Relatório");
    report.type = "button";
    report.dataset.productReport = String(product.id);
    actions.append(choose, report);
    card.append(actions);
    host.append(card);
  }
}

function renderIndicators() {
  const body = byId("indicator-rows");
  body.replaceChildren();
  if (!state.data.indicators.length) {
    const row = document.createElement("tr");
    const cell = make("td", "", "Ainda não há indicadores.");
    cell.colSpan = 6;
    row.append(cell);
    body.append(row);
    return;
  }
  for (const indicator of state.data.indicators) {
    const row = document.createElement("tr");
    row.append(make("td", "", indicator.metric));
    row.append(make("td", "", indicator.category));
    row.append(make("td", "", `${indicator.value} ${indicator.unit}`));
    row.append(make("td", "", `${indicator.period_start} — ${indicator.period_end}`));
    const quality = document.createElement("td");
    quality.append(qualityTag(indicator.quality));
    row.append(quality);
    const factor = document.createElement("td");
    factor.textContent = indicator.factor_id ? `v${indicator.factor_version}` : indicator.factor_version;
    row.append(factor);
    body.append(row);
  }
}

function renderEvidence() {
  const host = byId("evidence-list");
  host.replaceChildren();
  if (!state.data.evidence.length) {
    host.append(make("div", "empty-state", "Nenhuma evidência registrada."));
    return;
  }
  for (const evidence of state.data.evidence) {
    const card = make("article", "evidence-card");
    const header = make("div", "evidence-head");
    const title = make("div");
    title.append(make("h3", "", evidence.title));
    title.append(make("p", "", `${evidence.evidence_type} · ${evidence.reference}`));
    header.append(title, statusPill(evidence.status));
    card.append(header);
    card.append(make("p", "", evidence.notes || "Sem notas."));
    if (evidence.review_note) card.append(make("p", "", `Revisão: ${evidence.review_note}`));
    if (evidence.status === "pending" && ["admin", "manager", "reviewer"].includes(state.user.role) && evidence.submitted_by !== state.user.id) {
      const actions = make("div", "review-actions");
      for (const decision of ["approved", "rejected"]) {
        const button = make("button", `button ${decision === "approved" ? "secondary" : "quiet"}`, decision === "approved" ? "Aprovar evidência" : "Rejeitar");
        button.type = "button";
        button.dataset.reviewEvidence = String(evidence.id);
        button.dataset.decision = decision;
        actions.append(button);
      }
      card.append(actions);
    }
    host.append(card);
  }
}

function renderFactors() {
  const host = byId("factor-list");
  host.replaceChildren();
  for (const factor of state.data.factors) {
    const card = make("article", "factor-card");
    const head = make("div", "factor-head");
    const identity = make("div");
    identity.append(make("h3", "", factor.activity));
    identity.append(make("p", "", `${factor.factor_key} · versão ${factor.version} · ${factor.geography} · publicado em ${factor.published_on}`));
    head.append(identity, make("span", "factor-number", `${factor.value} ${factor.unit}/${factor.denominator_unit}`));
    card.append(head);
    card.append(make("p", "", factor.method));
    card.append(make("p", "", `Incerteza: ${factor.uncertainty_note}`));
    const link = make("a", "", "Abrir publicação oficial ↗");
    link.href = factor.source_url;
    link.target = "_blank";
    link.rel = "noreferrer";
    card.append(link);
    host.append(card);
  }
}

function renderScenarios() {
  const host = byId("scenario-report-list");
  host.replaceChildren();
  for (const id of ["comparison-baseline", "comparison-alternative"]) {
    const select = byId(id);
    const previous = select.value;
    select.replaceChildren();
    for (const scenario of state.data.scenarios) {
      const option = document.createElement("option");
      option.value = String(scenario.id);
      option.textContent = `${scenario.name} · produto ${scenario.product_id}`;
      select.append(option);
    }
    if ([...select.options].some((option) => option.value === previous)) select.value = previous;
  }
  if (!state.data.scenarios.length) {
    host.append(make("div", "empty-state", "Nenhum cenário calculado."));
    return;
  }
  for (const scenario of state.data.scenarios) {
    const card = make("article", "scenario-card");
    const head = make("div", "scenario-head");
    head.append(make("h3", "", scenario.name), statusPill(scenario.status));
    card.append(head);
    card.append(make("p", "", `${Number(scenario.total_kg_co2e).toFixed(4)} kgCO₂e · qualidade simulada · completude ${Math.round(scenario.data_completeness * 100)}%`));
    card.append(make("p", "", scenario.uncertainty_note));
    const actions = make("div", "review-actions");
    for (const format of ["json", "csv"]) {
      const button = make("button", "button quiet", `Exportar ${format.toUpperCase()}`);
      button.type = "button";
      button.dataset.scenarioReport = String(scenario.id);
      button.dataset.format = format;
      actions.append(button);
    }
    card.append(actions);
    host.append(card);
  }
}

function renderTargets() {
  const facilityRows = byId("facility-rows");
  facilityRows.replaceChildren();
  for (const facility of state.data.facilities) {
    const organization = state.data.organizations.find((item) => item.id === facility.organization_id);
    const row = document.createElement("tr");
    row.append(make("td", "", facility.name));
    row.append(make("td", "", facility.region));
    row.append(make("td", "", organization ? organization.name : "Organização não encontrada"));
    facilityRows.append(row);
  }
  if (!state.data.facilities.length) {
    const row = document.createElement("tr");
    const cell = make("td", "", "Nenhuma instalação cadastrada.");
    cell.colSpan = 3;
    row.append(cell);
    facilityRows.append(row);
  }
  const goals = byId("goal-list");
  goals.replaceChildren();
  if (!state.data.goals.length) goals.append(make("div", "empty-state", "Nenhuma meta cadastrada."));
  for (const goal of state.data.goals) {
    const row = make("div", "simple-item");
    row.append(make("strong", "", goal.metric));
    row.append(make("span", "history-meta", `${goal.baseline_value} → ${goal.target_value} ${goal.unit} · ${goal.target_date}`));
    goals.append(row);
  }
  const certs = byId("certification-list");
  certs.replaceChildren();
  if (!state.data.certifications.length) certs.append(make("div", "empty-state", "Nenhuma certificação cadastrada."));
  for (const cert of state.data.certifications) {
    const row = make("div", "simple-item");
    row.append(make("strong", "", cert.name));
    row.append(statusPill(cert.status));
    certs.append(row);
  }
}

function renderAll() {
  if (!state.data) return;
  updateSelectors();
  renderDashboard();
  renderProducts();
  renderIndicators();
  renderScenarioIndicatorOptions();
  renderEvidence();
  renderFactors();
  renderScenarios();
  renderTargets();
}

function renderScenarioIndicatorOptions() {
  const select = byId("scenario-indicator-ids");
  if (!select || !state.data) return;
  const productId = Number(byId("scenario-form").elements.product_id.value);
  const selectedBefore = new Set([...select.selectedOptions].map((option) => option.value));
  const records = state.data.indicators.filter((item) => item.product_id === productId && ["energy", "emissions"].includes(item.category));
  select.replaceChildren();
  for (const indicator of records) {
    const label = `${indicator.metric} · ${indicator.value} ${indicator.unit} · ${indicator.period_start}–${indicator.period_end} · ${indicator.quality}`;
    const option = make("option", "", label);
    option.value = String(indicator.id);
    option.selected = selectedBefore.has(option.value) || (records.length === 1);
    select.append(option);
  }
  if (!records.length) {
    const option = make("option", "", "Registre uma atividade de energia com fator primeiro");
    option.disabled = true;
    select.append(option);
  }
}

async function refresh() {
  state.data = await request("/api/bootstrap");
  showWorkspace(state.data.user);
  renderAll();
}

function activateView(name) {
  for (const view of all(".page-view")) view.classList.toggle("active", view.id === `view-${name}`);
  for (const button of all(".nav-link")) button.classList.toggle("active", button.dataset.view === name);
  window.scrollTo({ top: 0, behavior: "smooth" });
}

async function downloadReport(url, suggestedName) {
  const response = await fetch(url, { credentials: "same-origin", headers: { "X-CSRF-Token": state.csrf } });
  if (!response.ok) {
    let message = "Não foi possível exportar o relatório.";
    try { message = (await response.json()).error || message; } catch { /* keep the safe fallback */ }
    throw new Error(message);
  }
  const blob = await response.blob();
  const objectUrl = URL.createObjectURL(blob);
  const link = make("a");
  link.href = objectUrl;
  link.download = suggestedName;
  document.body.append(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1500);
}

async function submitForm(form, route, successMessage, afterSave = null) {
  const button = form.querySelector('button[type="submit"]');
  const original = button.textContent;
  button.disabled = true;
  button.textContent = "Salvando…";
  try {
    const result = await request(route, { method: "POST", body: formPayload(form) });
    form.reset();
    await refresh();
    if (afterSave) afterSave(result);
    notify(successMessage);
    return result;
  } catch (error) {
    notify(error.message, true);
    return null;
  } finally {
    button.disabled = false;
    button.textContent = original;
  }
}

function attachFormHandlers() {
  byId("product-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitForm(event.currentTarget, "/api/products", "Produto cadastrado.", (product) => {
      byId("material-link-form").elements.product_id.value = product.id;
      byId("scenario-form").elements.product_id.value = product.id;
    });
  });
  byId("supplier-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitForm(event.currentTarget, "/api/suppliers", "Fornecedor cadastrado.");
  });
  byId("material-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitForm(event.currentTarget, "/api/materials", "Material cadastrado.");
  });
  byId("material-link-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const values = formPayload(event.currentTarget);
    const result = await submitForm(event.currentTarget, `/api/products/${values.product_id}/materials`, "Material associado. Origem segue declarada até revisão.");
    if (result) activateView("products");
  });
  byId("indicator-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const values = formPayload(form);
    if (!values.factor_id) values.factor_version = values.factor_version || "unknown";
    await submitForm(form, "/api/indicators", "Indicador registrado com qualidade e proveniência.");
  });
  byId("evidence-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitForm(event.currentTarget, "/api/evidence", "Evidência enviada para revisão independente.");
  });
  byId("scenario-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const values = formPayload(form);
    const result = await submitForm(form, `/api/products/${values.product_id}/scenarios`, "Cenário calculado; veja as lacunas e a proveniência.");
    if (result) showScenarioResult(result);
  });
  byId("goal-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitForm(event.currentTarget, "/api/goals", "Meta registrada.");
  });
  byId("certification-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitForm(event.currentTarget, "/api/certifications", "Certificação registrada com status pendente.");
  });
  byId("organization-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitForm(event.currentTarget, "/api/organizations", "Organização cadastrada.", (organization) => {
      for (const selector of ["#facility-form select[name='organization_id']", "#product-form select[name='organization_id']",
        "#indicator-form select[name='organization_id']", "#goal-form select[name='organization_id']"]) {
        const field = one(selector);
        if (field) field.value = String(organization.id);
      }
    });
  });
  byId("facility-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    await submitForm(event.currentTarget, "/api/facilities", "Instalação cadastrada.", (facility) => {
      byId("indicator-form").elements.facility_id.value = String(facility.id);
    });
  });
  byId("scenario-form").elements.product_id.addEventListener("change", renderScenarioIndicatorOptions);
  one("#indicator-form .factor-options").addEventListener("change", (event) => {
    const factor = state.data.factors.find((item) => String(item.id) === event.target.value);
    byId("indicator-form").elements.factor_version.value = factor ? factor.version : "not-applicable";
    if (factor) {
      byId("indicator-form").elements.unit.value = factor.denominator_unit;
      byId("indicator-form").elements.category.value = factor.category;
    }
  });
}

function showScenarioResult(scenario) {
  const host = byId("scenario-result");
  host.replaceChildren();
  host.classList.add("has-result");
  host.append(make("div", "eyebrow", `CENÁRIO ${scenario.status.toUpperCase()} · SEMPRE SIMULADO`));
  host.append(make("div", "result-total", `${Number(scenario.total_kg_co2e).toFixed(4)} kgCO₂e`));
  host.append(make("p", "", `${scenario.items.length} atividade(s) calculada(s). Completude por etapa: ${Math.round(scenario.data_completeness * 100)}%.`));
  host.append(make("p", "", scenario.uncertainty_note));
  for (const item of scenario.items) {
    const trace = item.provenance;
    const line = make("p", "", `${trace.metric}: ${trace.activity_value} ${trace.activity_unit} × ${trace.factor_value} ${trace.factor_unit}/${trace.factor_denominator_unit} = ${Number(item.result_kg_co2e).toFixed(4)} kgCO₂e · ${trace.factor_key} v${trace.factor_version}`);
    host.append(line);
    const source = make("a", "text-link", "Ver fator usado");
    source.href = trace.factor_source_url;
    source.target = "_blank";
    source.rel = "noreferrer";
    host.append(source);
  }
  const missingHeading = make("strong", "", "Dados ausentes que não foram tratados como zero");
  host.append(missingHeading);
  if (!scenario.missing_data.length) host.append(make("p", "", "Nenhuma lacuna registrada para as etapas configuradas."));
  for (const gap of scenario.missing_data) host.append(make("p", "", `• ${gap.item}: ${gap.reason}`));
  const exportButton = make("button", "button quiet", "Exportar cenário JSON");
  exportButton.type = "button";
  exportButton.dataset.scenarioReport = String(scenario.id);
  exportButton.dataset.format = "json";
  host.append(exportButton);
}

function attachClickHandlers() {
  document.addEventListener("click", async (event) => {
    const nav = event.target.closest("[data-view]");
    if (nav) activateView(nav.dataset.view);
    const go = event.target.closest("[data-go]");
    if (go) activateView(go.dataset.go);
    const open = event.target.closest("[data-open-form]");
    if (open) byId(open.dataset.openForm.replace("-form", "-form-panel")).classList.toggle("open");
    if (event.target.closest(".refresh-button")) {
      try { await refresh(); notify("Dados atualizados."); } catch (error) { notify(error.message, true); }
    }
    const chooseProduct = event.target.closest("[data-choose-product]");
    if (chooseProduct) {
      byId("scenario-form").elements.product_id.value = chooseProduct.dataset.chooseProduct;
      activateView("products");
      byId("scenario-form").scrollIntoView({ behavior: "smooth", block: "center" });
    }
    const productReport = event.target.closest("[data-product-report]");
    if (productReport) {
      try { await downloadReport(`/api/reports/product-${productReport.dataset.productReport}?format=json`, `product-${productReport.dataset.productReport}.json`); }
      catch (error) { notify(error.message, true); }
    }
    const review = event.target.closest("[data-review-evidence]");
    if (review) {
      const note = window.prompt("Nota de revisão (obrigatória):", "");
      if (note === null || !note.trim()) return;
      try {
        await request(`/api/evidence/${review.dataset.reviewEvidence}/review`, {
          method: "POST", body: { decision: review.dataset.decision, review_note: note.trim() },
        });
        await refresh();
        notify("Decisão de evidência registrada.");
      } catch (error) { notify(error.message, true); }
    }
    const scenarioReport = event.target.closest("[data-scenario-report]");
    if (scenarioReport) {
      const id = scenarioReport.dataset.scenarioReport;
      const format = scenarioReport.dataset.format || "json";
      try { await downloadReport(`/api/reports/scenario-${id}?format=${format}`, `scenario-${id}.${format}`); }
      catch (error) { notify(error.message, true); }
    }
    if (event.target.closest("#compare-scenarios")) {
      const baseline = byId("comparison-baseline").value;
      const alternative = byId("comparison-alternative").value;
      if (!baseline || !alternative) { notify("Selecione dois cenários.", true); return; }
      const host = byId("comparison-result");
      host.replaceChildren();
      try {
        const result = await request(`/api/scenario-comparison?baseline=${encodeURIComponent(baseline)}&alternative=${encodeURIComponent(alternative)}`);
        host.append(make("p", "", `Referência: ${result.baseline_total.toFixed(4)} kgCO₂e; alternativa: ${result.alternative_total.toFixed(4)} kgCO₂e; diferença: ${result.delta.toFixed(4)} kgCO₂e (simulada).`));
        host.append(make("p", "", result.interpretation));
        for (const [label, gaps] of [["Referência", result.baseline_missing_data], ["Alternativa", result.alternative_missing_data]]) {
          host.append(make("strong", "", `${label}: dados ausentes`));
          for (const gap of gaps) host.append(make("p", "", `${gap.item}: ${gap.reason}`));
        }
      } catch (error) { notify(error.message, true); }
    }
    if (event.target.closest("#export-product-json") || event.target.closest("#export-product-csv")) {
      const button = event.target.closest("button");
      const productId = one(".report-product-options").value;
      if (!productId) { notify("Cadastre ou selecione um produto primeiro.", true); return; }
      const format = button.id.endsWith("csv") ? "csv" : "json";
      try { await downloadReport(`/api/reports/product-${productId}?format=${format}`, `product-${productId}.${format}`); }
      catch (error) { notify(error.message, true); }
    }
  });
}

async function login(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const values = formPayload(form);
  const button = form.querySelector('button[type="submit"]');
  button.disabled = true;
  try {
    const result = await request("/api/login", { method: "POST", body: values });
    state.csrf = result.csrf_token;
    showWorkspace(result.user);
    await refresh();
    form.reset();
  } catch (error) {
    byId("login-error").textContent = error.message;
    byId("login-error").hidden = false;
  } finally {
    button.disabled = false;
  }
}

async function logout() {
  try {
    await request("/api/logout", { method: "POST", body: {} });
  } catch { /* local session may already have expired */ }
  state.csrf = "";
  showLogin();
}

function seedFormDefaults() {
  const today = dateToday();
  const sixDaysAgo = new Date(`${today}T00:00:00Z`);
  sixDaysAgo.setUTCDate(sixDaysAgo.getUTCDate() - 6);
  const start = sixDaysAgo.toISOString().slice(0, 10);
  byId("indicator-form").elements.period_start.value = start;
  byId("indicator-form").elements.period_end.value = today;
  byId("goal-form").elements.target_date.min = today;
}

async function boot() {
  byId("login-form").addEventListener("submit", login);
  byId("logout-button").addEventListener("click", logout);
  byId("export-product-json").type = "button";
  byId("export-product-csv").type = "button";
  attachFormHandlers();
  attachClickHandlers();
  seedFormDefaults();
  for (const button of all("[data-demo-login]")) {
    button.addEventListener("click", () => {
      const loginName = button.dataset.demoLogin;
      byId("login-name").value = loginName;
      byId("login-password").value = DEMO_PASSWORDS.get(loginName) || "";
      byId("login-password").focus();
    });
  }
  try {
    const session = await request("/api/session");
    state.csrf = session.csrf_token || "";
    if (session.user) {
      showWorkspace(session.user);
      await refresh();
    } else {
      showLogin();
    }
  } catch {
    showLogin();
  }
}

document.addEventListener("DOMContentLoaded", boot);
