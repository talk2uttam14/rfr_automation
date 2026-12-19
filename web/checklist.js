const node = (tag, text, classes) => {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (classes) element.className = classes;
  return element;
};

function itemNode(row, showStatus) {
  const item = node("li", "", row.status === "missing" ? "required" : "");
  item.append(node("strong", row.label));
  const detail = [];
  if (showStatus) detail.push(row.status === "found" ? "Found" : "Missing");
  if ((row.files || []).length) detail.push(row.files.join(", "));
  if (detail.length) item.append(node("span", detail.join(" · ")));
  return item;
}

function fillList(list, rows, emptyText, showStatus) {
  if (!rows.length) {
    list.replaceChildren(node("li", emptyText));
    return;
  }
  list.replaceChildren(...rows.map((row) => itemNode(row, showStatus)));
}

export function renderChecklist(target, data) {
  if (!target) return;
  if (!data || !data.required_documents) {
    target.hidden = true;
    target.replaceChildren();
    return;
  }
  const required = data.required_documents || [];
  const found = data.found || [];
  const missing = data.missing || [];
  const extra = data.extra || [];
  target.hidden = false;
  target.replaceChildren();

  const summary = node("p", `${data.found_count || 0} of ${data.required_count || required.length} required documents found. ${data.missing_count || missing.length} missing.`, "notice");
  target.append(summary);

  const grid = node("div", "", "doc-checklist-grid");
  const sections = [
    ["required-list", "Required", required, "No documents are required for this release type.", true],
    ["missing", "Missing", missing, "None. Every required document is present.", false],
    ["found", "Found", found, "No matching documents were found yet.", false],
  ];
  for (const [kind, title, rows, emptyText, showStatus] of sections) {
    const section = node("section", "", kind);
    section.append(node("h3", `${title} (${rows.length})`));
    const list = node("ul");
    fillList(list, rows, emptyText, showStatus);
    section.append(list);
    grid.append(section);
  }
  target.append(grid);

  if (extra.length) {
    const extraBox = node("section", "", "extra-list");
    extraBox.append(node("h3", `Extra files (${extra.length})`));
    const list = node("ul");
    list.replaceChildren(...extra.map((name) => node("li", name)));
    extraBox.append(list);
    target.append(extraBox);
  }
}
