import { api, byId, error } from "./api.js";
import { renderChecklist } from "./checklist.js";

const typeSelect = byId("release-type");
const download = byId("download");
const status = byId("download-status");
let project = "";
let releaseType = "";
let issues = [];

function showDownloaded(names, folder) {
  const files = byId("downloaded-files");
  const path = byId("reference-folder");
  files.hidden = !names.length;
  path.hidden = !folder;
  path.textContent = folder ? `Saved locally in ${folder}. Open a file to review it, or replace it in that folder before generating.` : "";
  files.replaceChildren(...names.map((name) => {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = `/api/reference/${encodeURIComponent(name)}`;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = name;
    item.append(link);
    return item;
  }));
}

function renderIssues(lastApproved) {
  const banner = byId("release-banner");
  const box = byId("issue-list");
  const approved = issues.find((issue) => issue.key === lastApproved);
  banner.hidden = false;
  banner.textContent = approved
    ? `Last approved · ${approved.key} · ${approved.summary}`
    : "No RFR with Release Acceptance Status DQA Go was found for this project.";
  box.hidden = !issues.length;
  box.replaceChildren(...issues.slice(0, 8).map((issue) => {
    const row = document.createElement("div");
    row.className = "issue-row";
    const key = document.createElement("a");
    key.href = issue.url;
    key.target = "_blank";
    key.rel = "noopener noreferrer";
    key.textContent = issue.key;
    const meta = document.createElement("span");
    meta.textContent = [issue.releaseType, issue.releaseAcceptance || issue.status, issue.summary].filter(Boolean).join(" · ");
    row.append(key, meta);
    return row;
  }));
}

async function showChecklist(data) {
  if (data && data.required_documents) {
    renderChecklist(byId("document-checklist"), data);
    return;
  }
  if (!releaseType) {
    renderChecklist(byId("document-checklist"), null);
    return;
  }
  renderChecklist(byId("document-checklist"), await api("/api/checklist", { release_type: releaseType, conditions: {} }));
}

typeSelect.addEventListener("change", () => {
  releaseType = typeSelect.value;
  download.disabled = !project || !releaseType;
  showChecklist().catch((problem) => error(problem.message));
});

download.addEventListener("click", async () => {
  if (!project || !releaseType) return;
  error();
  download.disabled = true;
  status.classList.add("busy");
  status.textContent = "Downloading documents from Jira…";
  try {
    const data = await api("/api/download", { project, release_type: releaseType });
    status.classList.remove("busy");
    const carried = (data.carried || []).map((item) => `${item.name} from ${item.source}`).join(", ");
    status.textContent = `${data.count} file${data.count === 1 ? "" : "s"} downloaded from ${data.sources.join(", ")}.${data.warning ? " " + data.warning : ""}${carried ? " Carried forward: " + carried + "." : ""}`;
    showDownloaded(data.files, data.folder);
    await showChecklist(data.checklist);
    byId("continue").hidden = false;
  } catch (problem) {
    status.classList.remove("busy");
    status.textContent = "";
    error(problem.message);
  } finally {
    download.disabled = !project || !releaseType;
  }
});

byId("logout").addEventListener("click", async () => {
  await api("/api/logout", {});
  location.href = "/";
});

async function init() {
  const session = await api("/api/session");
  if (!session.authenticated) {
    location.href = "/";
    return;
  }
  if (!session.project) {
    location.href = "/dashboard";
    return;
  }
  project = session.project;
  byId("who").textContent = session.display_name || session.email;
  byId("project-name").textContent = project;
  if (session.release_type) {
    releaseType = session.release_type;
    typeSelect.value = releaseType;
  }
  status.classList.add("busy");
  status.textContent = `Loading RFRs for ${project}…`;
  const data = await api("/api/releases", { project });
  issues = data.issues || [];
  status.classList.remove("busy");
  status.textContent = `${issues.length} recent RFR${issues.length === 1 ? "" : "s"} loaded.`;
  renderIssues(data.last_approved || "");
  if (session.downloaded) {
    byId("continue").hidden = false;
    const reference = await api("/api/reference");
    const carried = (reference.carried || []).map((item) => `${item.name} from ${item.source}`).join(", ");
    if (carried) status.textContent = `${status.textContent} Carried forward: ${carried}.`;
    showDownloaded((reference.files || []).map((file) => file.name), reference.folder || session.reference_folder);
    if (reference.checklist) renderChecklist(byId("document-checklist"), reference.checklist);
  } else if (releaseType) {
    await showChecklist();
  }
  download.disabled = !project || !releaseType;
}

init().catch((problem) => {
  status.classList.remove("busy");
  error(problem.message);
});
