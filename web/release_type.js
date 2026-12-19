import { api, byId, error } from "./api.js";

const typeSelect = byId("release-type");
const download = byId("download");
const status = byId("download-status");
let project = "";
let releaseType = "";
let issues = [];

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

typeSelect.addEventListener("change", () => {
  releaseType = typeSelect.value;
  download.disabled = !project || !releaseType;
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
    status.textContent = `${data.count} file${data.count === 1 ? "" : "s"} downloaded from ${data.sources.join(", ")}.${data.warning ? " " + data.warning : ""}`;
    const files = byId("downloaded-files");
    files.hidden = false;
    files.replaceChildren(...data.files.map((name) => {
      const item = document.createElement("li");
      item.textContent = name;
      return item;
    }));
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
    const files = byId("downloaded-files");
    files.hidden = false;
    files.replaceChildren(...(session.files || []).map((name) => {
      const item = document.createElement("li");
      item.textContent = name;
      return item;
    }));
  }
  download.disabled = !project || !releaseType;
}

init().catch((problem) => {
  status.classList.remove("busy");
  error(problem.message);
});
