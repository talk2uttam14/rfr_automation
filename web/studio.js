import { api, byId, error, watch } from "./api.js";
import { renderChecklist } from "./checklist.js";

const form = byId("release-form");
const pages = [...document.querySelectorAll("[data-page]")];
const steps = [...document.querySelectorAll(".step")];
const conditions = () => Object.fromEntries([...byId("conditions").querySelectorAll("input")].map((e) => [e.name, e.checked]));
const field = (name) => form.elements.namedItem(name);
const value = (name) => field(name).value.trim();
const groups = [...document.querySelectorAll(".repeat")];
const result = byId("build-result");
const busy = byId("build-status");
const rows = new Map();
let active = 0, building = false, required = new Set(), attachments = [], sourceKey = "", policyRequest = 0;
let currentVersion = "", suggestedVersion = "";

function bumpVersion(current, releaseType) {
  const match = String(current || "").trim().match(/^(.*?)(\d+(?:\.\d+)+)$/);
  if (!match) return current || "";
  const numbers = match[2].split(".").map(Number);
  if (releaseType === "patch" || releaseType === "rcc") numbers[numbers.length - 1] += 1;
  else if (releaseType === "minor" && numbers.length >= 2) {
    numbers[numbers.length - 2] += 1;
    numbers[numbers.length - 1] = 0;
  } else if (releaseType === "major" && numbers.length >= 3) {
    numbers[numbers.length - 3] += 1;
    numbers[numbers.length - 2] = 0;
    numbers[numbers.length - 1] = 0;
  } else numbers[numbers.length - 1] += 1;
  return match[1] + numbers.join(".");
}

function todayLocal() {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
}

function applySuggestedVersion(force = false) {
  if (!currentVersion) return;
  suggestedVersion = bumpVersion(currentVersion, value("release_type"));
  if (force || !value("version_no") || value("version_no") === suggestedVersion || field("version_no").dataset.suggested === "1") {
    field("version_no").value = suggestedVersion;
    field("version_no").dataset.suggested = "1";
  }
  const hint = byId("version-hint");
  if (hint) hint.textContent = `Current ${currentVersion} → suggested ${suggestedVersion} for this ${value("release_type")} release.`;
}
const defaultSource = (id) => {
  const record = rows.get(id);
  return (record && record.doc.local.length) || required.has(id) ? "local" : "skip";
};

const node = (tag, text, classes) => {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (classes) element.className = classes;
  return element;
};

function show(page, focus = true) {
  active = page;
  pages.forEach((section, index) => section.hidden = index !== page);
  steps.forEach((step, index) => index === page ? step.setAttribute("aria-current", "step") : step.removeAttribute("aria-current"));
  if (focus) {
    const heading = pages[page].querySelector("h2");
    heading.tabIndex = -1;
    heading.focus();
  }
}

function visit(page) {
  error();
  if (page > active) {
    for (let index = 0; index < page; index++) {
      const invalid = pages[index].querySelector("input:invalid, select:invalid, textarea:invalid");
      if (invalid) {
        show(index);
        invalid.reportValidity();
        return;
      }
    }
  }
  if (page === 2) refreshChecklist().catch((problem) => error(problem.message));
  if (page === 3) byId("review-identity").textContent = `${value("rfr_no")} · ${value("version_no")} · ${value("release_type")} release`;
  show(page);
}

document.querySelectorAll("[data-next], [data-step]").forEach((button) => {
  button.addEventListener("click", () => { if (!building) visit(Number(button.dataset.next ?? button.dataset.step)); });
});

for (const group of groups) {
  group.querySelector("[data-add]").addEventListener("click", () => {
    const row = node("div", "", "row");
    for (const spec of group.dataset.fields.split(",")) {
      const [key, title] = spec.split(":");
      const label = node("label", title);
      const control = node(key === "description" ? "textarea" : "input");
      control.dataset.key = key;
      control.required = !["submodule", "description"].includes(key);
      if (key === "description") control.rows = 1;
      label.append(control);
      row.append(label);
    }
    const remove = node("button", "×");
    remove.type = "button";
    remove.setAttribute("aria-label", "Remove this row");
    remove.addEventListener("click", () => row.remove());
    row.append(remove);
    group.querySelector(".rows").append(row);
    row.querySelector("input").focus();
  });
}

function entries(group) {
  return [...document.querySelectorAll(`[data-group="${group}"] .row`)].map((row) =>
    Object.fromEntries([...row.querySelectorAll("[data-key]")].map((e) => [e.dataset.key, e.value.trim()])));
}

function updateOptions(record, chooseMatch = false) {
  const {doc, select} = record;
  const old = select.value;
  const options = [new Option(doc.local.length ? "Use local reference" : "Use local if available", "local"),
                   new Option("Do not include", "skip")];
  for (const item of attachments) {
    if (item.size > 80 * 1024 * 1024 || !doc.accept.some((ext) => item.name.toLowerCase().endsWith(ext))) continue;
    options.push(new Option(`Jira · ${item.name}`, item.id));
  }
  select.replaceChildren(...options);
  const matching = attachments.filter((item) => item.matches.includes(doc.id) && options.some((option) => option.value === item.id));
  if (chooseMatch && matching.length === 1 && (required.has(doc.id) || matching[0].matches.length === 1)) select.value = matching[0].id;
  else if (options.some((option) => option.value === old)) select.value = old;
  else select.value = defaultSource(doc.id);
}

async function refreshChecklist() {
  const generation = ++policyRequest;
  const data = await api("/api/checklist", {release_type: value("release_type"), conditions: conditions()});
  if (generation !== policyRequest) return;
  required = new Set(data.required);
  renderChecklist(byId("document-checklist"), data);
  const found = new Set((data.found || []).map((row) => row.id));
  for (const record of rows.values()) {
    const {doc, badge, select} = record;
    const isRequired = required.has(doc.id);
    const present = found.has(doc.id) || Boolean(doc.local.length);
    badge.textContent = `${isRequired ? "Required" : "Optional"} · ${present ? "Found" : "Missing"}`;
    badge.classList.toggle("required", isRequired && !present);
    if (!record.changed && !/^\d+$/.test(select.value)) select.value = defaultSource(doc.id);
  }
}

function clearAttachments() {
  if (!sourceKey && !attachments.length) return;
  sourceKey = "";
  attachments = [];
  byId("jira-status").textContent = "The source changed. Load attachments again, or use local files.";
  rows.forEach((record) => updateOptions(record));
}

field("source_issue").addEventListener("input", clearAttachments);
byId("conditions").addEventListener("change", () => refreshChecklist().catch((problem) => error(problem.message)));
field("release_type").addEventListener("change", () => applySuggestedVersion(true));
field("version_no").addEventListener("input", () => { field("version_no").dataset.suggested = value("version_no") === suggestedVersion ? "1" : "0"; });
byId("load-jira").addEventListener("click", async () => {
  const button = byId("load-jira");
  const requested = value("source_issue");
  button.disabled = true;
  error();
  try {
    const data = await api("/api/attachments", {issue: requested});
    if (value("source_issue") !== requested) return;
    attachments = data.attachments;
    sourceKey = data.issue;
    byId("jira-status").textContent = `${attachments.length} attachment${attachments.length === 1 ? "" : "s"} on ${sourceKey}. Review the suggested assignments below.`;
    rows.forEach((record) => updateOptions(record, !record.changed));
  } catch (problem) {
    byId("jira-status").textContent = "Jira lookup failed. You can still use uploads or local references.";
    error(problem.message);
  } finally { button.disabled = false; }
});

async function init() {
  const session = await api("/api/session");
  if (!session.authenticated) {
    location.href = "/";
    return;
  }
  if (byId("who")) byId("who").textContent = session.display_name || session.email;
  if (session.project && !value("project_name")) field("project_name").value = session.project;
  if (session.release_type) field("release_type").value = session.release_type;
  if (session.source_issue && !value("source_issue")) field("source_issue").value = session.source_issue;
  if (!value("release_date")) field("release_date").value = todayLocal();
  try {
    const identity = await api("/api/identity");
    currentVersion = identity.previous_version || "";
    if (currentVersion) field("previous_version").value = currentVersion;
    if (identity.customer_name && !value("customer_name")) field("customer_name").value = identity.customer_name;
    if (identity.customer_location && !value("customer_location")) field("customer_location").value = identity.customer_location;
    applySuggestedVersion(true);
  } catch (problem) {
    error(problem.message);
  }
  const {documents, jira} = await api("/api/options");
  const reference = await api("/api/reference");
  showDownloaded(reference);
  if (!jira) byId("jira-status").textContent = "Sign in with Jira to look up attachments. Uploads and local references are available.";
  else if (reference.downloaded) byId("jira-status").textContent = `Using ${reference.files.length} downloaded file${reference.files.length === 1 ? "" : "s"} from ${reference.source_issue || reference.project || "the local reference folder"}.`;
  await refreshChecklist();
  for (const doc of documents) {
    const element = node("article", "", "document");
    const info = node("div");
    const present = Boolean(doc.local.length);
    const badge = node("small", `${required.has(doc.id) ? "Required" : "Optional"} · ${present ? "Found" : "Missing"}`, required.has(doc.id) && !present ? "required" : "");
    info.append(node("h3", doc.label), badge);
    if (doc.local.length) info.append(node("small", `Reference: ${doc.local.join(", ")}`));
    const source = node("label", "Source");
    const select = node("select");
    select.setAttribute("aria-label", `${doc.label} source`);
    const record = {doc, badge, select, changed: false};
    rows.set(doc.id, record);
    select.addEventListener("change", () => { record.changed = true; });
    updateOptions(record);
    source.append(select);
    const upload = node("label", "Upload override");
    const input = node("input");
    input.type = "file";
    input.accept = doc.accept.join(",");
    input.name = doc.id;
    input.setAttribute("aria-label", `Upload ${doc.label}`);
    upload.append(input);
    element.append(info, source, upload);
    byId("document-list").append(element);
  }
  const run = new URLSearchParams(location.search).get("run");
  if (/^[a-f0-9]{32}$/.test(run || "")) {
    show(3, false);
    building = true;
    byId("build").disabled = true;
    watchRun(run);
  }
}

function showDownloaded(reference) {
  const pack = byId("downloaded-pack");
  if (!pack) return;
  pack.hidden = !reference.downloaded;
  if (!reference.downloaded) return;
  const carried = (reference.carried || []).map((item) => `${item.name} from ${item.source}`).join(", ");
  byId("reference-folder").textContent = `Local folder: ${reference.folder}${carried ? `. Carried forward: ${carried}.` : ""}`;
  byId("downloaded-files").replaceChildren(...reference.files.map((file) => {
    const item = node("li");
    const link = node("a", file.name);
    link.href = file.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    item.append(link, node("span", ` · ${Math.max(1, Math.round(file.size / 1024))} KB`));
    return item;
  }));
}

function watchRun(run) {
  const working = (state) => ["queued", "building"].includes(state.status);
  watch(`/api/runs/${run}`, (state) => {
    busy.textContent = [state.message, ...(state.warnings || [])].join("\n");
    busy.classList.toggle("busy", working(state));
    if (working(state)) return;
    building = false;
    byId("build").disabled = false;
    if (!["ready", "draft"].includes(state.status)) return;
    if (!byId("review-identity").textContent) byId("review-identity").textContent = state.target;
    result.hidden = false;
    byId("download").href = `/api/runs/${run}/download`;
    byId("download").textContent = state.status === "draft" ? "Download draft ZIP ↓" : "Download release ZIP ↓";
    byId("review-dqa").href = `/dqa/${run}`;
    const built = {
      required_documents: (state.documents || []).filter((doc) => doc.required).map((doc) => ({
        id: doc.label, label: doc.label, required: true, files: doc.files || [],
        status: doc.source === "Missing" ? "missing" : "found",
      })),
      found: (state.documents || []).filter((doc) => doc.source !== "Missing").map((doc) => ({
        id: doc.label, label: doc.label, files: doc.files || [], status: "found",
      })),
      missing: (state.documents || []).filter((doc) => doc.required && doc.source === "Missing").map((doc) => ({
        id: doc.label, label: doc.label, files: [], status: "missing",
      })),
      extra: [],
    };
    built.required_count = built.required_documents.length;
    built.found_count = built.required_documents.filter((doc) => doc.status === "found").length;
    built.missing_count = built.missing.length;
    renderChecklist(byId("build-checklist"), built);
    byId("manifest").replaceChildren(...state.documents.map((doc) =>
      node("li", `${doc.label} — ${doc.source}${doc.files.length ? `: ${doc.files.join(", ")}` : ""}`, doc.source === "Missing" ? "required" : "")));
    byId("files").replaceChildren(...state.files.map((file) => node("li", file)));
  }, working);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (building || !rows.size) return;
  for (let index = 0; index < 3; index++) {
    const invalid = pages[index].querySelector("input:invalid, select:invalid, textarea:invalid");
    if (invalid) { show(index); invalid.reportValidity(); return; }
  }
  error();
  building = true;
  byId("build").disabled = true;
  result.hidden = true;
  busy.classList.add("busy");
  busy.textContent = "Uploading selected files…";
  try {
    const metadata = ["rfr_no", "version_no", "previous_version", "release_type", "release_date", "project_name", "released_by", "approved_by",
      "customer_name", "customer_location", "purpose_of_delivery"];
    const release = Object.fromEntries(metadata.map((name) => [name, value(name)]));
    release.release_date = release.release_date.split("-").reverse().join("-");
    release.jira_tickets = entries("jira");
    release.release_builds = value("release_builds").split("\n").map((line) => line.trim()).filter(Boolean);
    release.changes_in_this_release = {new_features: {features: entries("new_features"), apis: entries("new_apis")},
      modified_features: {features: entries("modified_features"), apis: entries("modified_apis")}};
    release.mobile_applications = entries("apps");
    release.approve_sql_version_replacement = field("sql_approval").checked;
    release.filename_overrides = value("overrides") ? JSON.parse(value("overrides")) : {};
    const body = new FormData();
    body.append("release", JSON.stringify(release));
    body.append("conditions", JSON.stringify(conditions()));
    body.append("source_issue", sourceKey);
    body.append("sources", JSON.stringify(Object.fromEntries([...rows].map(([key, record]) => [key, record.select.value]))));
    for (const key of rows.keys()) {
      if (field(key).files[0]) body.append(key, field(key).files[0]);
    }
    const {id} = await api("/api/build", body);
    history.replaceState(null, "", `/studio?run=${id}`);
    watchRun(id);
  } catch (problem) {
    building = false;
    byId("build").disabled = false;
    busy.textContent = "";
    busy.classList.remove("busy");
    error(problem.message);
  }
});
init().catch((problem) => error(problem.message));
