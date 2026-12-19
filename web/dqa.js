import { api, byId, error, watch } from "./api.js";

const run = document.querySelector('meta[name="run-id"]').content;
const url = `/api/runs/${run}`;
const form = byId("dqa-form");
const status = byId("dqa-status");
const post = byId("post");
const approve = byId("approve");
let current;

function dqaProblem(state) {
  if (state.dqa_error) return state.dqa_error;
  if (state.dqa_status === "failed" && state.dqa_message) {
    return { code: "legacy", title: "DQA review not captured", message: state.dqa_message, steps: [] };
  }
  return null;
}

function renderDqaAlert(state) {
  const alert = byId("dqa-alert");
  const problem = dqaProblem(state);
  const failed = state.dqa_status === "failed" && problem;
  alert.hidden = !failed;
  if (!failed) return;
  byId("dqa-alert-title").textContent = problem.title;
  byId("dqa-alert-body").textContent = problem.message;
  const steps = byId("dqa-alert-steps");
  const items = problem.steps || [];
  steps.replaceChildren(...items.map((text) => {
    const li = document.createElement("li");
    li.textContent = text;
    return li;
  }));
  steps.hidden = !items.length;
}

function render(state) {
  current = state;
  const target = byId("target");
  target.textContent = state.target;
  target.href = `https://comviva.atlassian.net/browse/${encodeURIComponent(state.target)}`;
  const opening = state.dqa_status === "reviewing";
  const captured = state.dqa_status === "captured";
  const failed = state.dqa_status === "failed";
  const manualEntry = failed && state.dqa_error?.manual_entry !== false && state.dqa_error?.code !== "captured_elsewhere";
  form.hidden = captured || opening;
  byId("start").disabled = opening || captured;
  status.classList.toggle("busy", opening || state.jira_status === "posting");
  renderDqaAlert(state);
  status.textContent = failed && manualEntry ? "" : (failed ? "" : (state.dqa_message || ""));
  byId("dqa-manual").hidden = !manualEntry;
  byId("approval").hidden = !captured;
  if (captured && state.dqa_id && !byId("dqa-id-input").value) {
    byId("dqa-id-input").value = state.dqa_id;
  }
  if (captured) {
    byId("captured").textContent = `DQA Review ID: ${state.dqa_id}`;
    byId("proposed").textContent = `Jira comment on ${state.target}: “DQA Review ID: ${state.dqa_id}”`;
  }
  approve.disabled = state.jira_status !== "idle";
  post.disabled = approve.disabled || !approve.checked;
  if (state.jira_status === "posted") {
    status.textContent = `ID ${state.dqa_id} posted to ${state.target}.`;
    const link = document.createElement("a");
    link.href = `${target.href}?focusedCommentId=${encodeURIComponent(state.jira_comment)}`;
    link.textContent = " View Jira comment ↗";
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    status.append(link);
  } else if (captured && state.jira_status === "check_issue") {
    status.textContent = "Jira did not confirm the write. Open the issue and check for the comment before trying again.";
  }
}

async function refresh() {
  try {
    render(await api(url));
  } catch (problem) {
    error(problem.message);
    byId("start").disabled = false;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  error();
  byId("start").disabled = true;
  try {
    await api(`${url}/dqa`, Object.fromEntries(new FormData(form)));
    await watch(url, render, (state) => state.dqa_status === "reviewing" || state.jira_status === "posting");
  } catch (problem) {
    byId("start").disabled = false;
    error(problem.message);
  }
});

byId("save-dqa-id").addEventListener("click", async () => {
  const input = byId("dqa-id-input");
  if (!input.reportValidity()) return;
  error();
  const button = byId("save-dqa-id");
  button.disabled = true;
  try {
    await api(`${url}/dqa/capture`, { dqa_id: input.value.trim() });
    await refresh();
  } catch (problem) {
    error(problem.message);
  } finally {
    button.disabled = false;
  }
});

approve.addEventListener("change", () => { post.disabled = !approve.checked || current?.jira_status !== "idle"; });
post.addEventListener("click", async () => {
  if (!approve.checked || !current?.dqa_id) return;
  post.disabled = true;
  approve.disabled = true;
  error();
  try {
    await api(`${url}/jira`, {approved: true, target: current.target, dqa_id: current.dqa_id});
  } catch (problem) { error(problem.message); }
  try { render(await api(url)); } catch (problem) { error(problem.message); }
});

document.querySelector('aside a[href="/studio"]').href = `/studio?run=${run}`;
watch(url, (state) => {
  if (!current) {
    for (const [name, value] of Object.entries(state.dqa_defaults)) {
      const input = form.elements.namedItem(name);
      if (input) input.value = value;
    }
  }
  render(state);
}, (state) => state.dqa_status === "reviewing" || state.jira_status === "posting");
