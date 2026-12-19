import { api, byId, error } from "./api.js";

const search = byId("project-search");
const list = byId("project-list");
const next = byId("continue");
const status = byId("download-status");
let projects = [];
let selected = "";

function renderProjects() {
  const query = search.value.trim().toLowerCase();
  const matches = projects.filter((name) => !query || name.toLowerCase().includes(query));
  list.replaceChildren(...matches.map((name) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "project-row" + (name === selected ? " selected" : "");
    button.textContent = name;
    button.setAttribute("role", "option");
    button.setAttribute("aria-selected", name === selected ? "true" : "false");
    button.addEventListener("click", () => chooseProject(name).catch((problem) => error(problem.message)));
    return button;
  }));
  if (!projects.length) {
    const empty = document.createElement("p");
    empty.className = "notice";
    empty.textContent = "No release projects were returned for this account.";
    list.append(empty);
  } else if (!matches.length) {
    const empty = document.createElement("p");
    empty.className = "notice";
    empty.textContent = "No projects match that search.";
    list.append(empty);
  }
  byId("project-count").textContent = projects.length
    ? `${matches.length} of ${projects.length} project${projects.length === 1 ? "" : "s"} shown.`
    : "Loading projects…";
  const chosen = byId("project-selected");
  chosen.hidden = !selected;
  chosen.textContent = selected ? `Selected project: ${selected}` : "";
  next.disabled = !selected;
}

async function chooseProject(name) {
  error();
  selected = name;
  search.value = name;
  renderProjects();
  if (!name) return;
  status.classList.add("busy");
  status.textContent = `Loading RFRs for ${name}…`;
  const data = await api("/api/releases", { project: name });
  status.classList.remove("busy");
  status.textContent = `${(data.issues || []).length} recent RFR${(data.issues || []).length === 1 ? "" : "s"} loaded.`;
}

search.addEventListener("input", () => {
  if (selected && search.value.trim() !== selected) selected = "";
  renderProjects();
});

next.addEventListener("click", async () => {
  if (!selected) return;
  error();
  next.disabled = true;
  try {
    await api("/api/releases", { project: selected });
    location.href = "/release-type";
  } catch (problem) {
    error(problem.message);
    next.disabled = false;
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
  byId("who").textContent = session.display_name || session.email;
  byId("account").textContent = session.email;
  if (session.downloaded) {
    const ready = byId("reference-ready");
    ready.hidden = false;
    ready.textContent = `${session.files.length} downloaded document${session.files.length === 1 ? "" : "s"} are saved in ${session.reference_folder}.`;
  }
  status.classList.add("busy");
  status.textContent = "Loading all projects from Jira…";
  const loading = document.createElement("p");
  loading.className = "notice";
  loading.textContent = "Loading all projects…";
  list.replaceChildren(loading);
  const data = await api("/api/projects");
  projects = data.projects || [];
  status.classList.remove("busy");
  status.textContent = `${projects.length} project${projects.length === 1 ? "" : "s"} available.`;
  if (session.project) {
    selected = session.project;
    search.value = session.project;
  }
  renderProjects();
}

init().catch((problem) => {
  status.classList.remove("busy");
  error(problem.message);
});
