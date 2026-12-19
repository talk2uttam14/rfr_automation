import type { FieldInventory, FormInventory, InventoryField } from "./types.js";

export function renderMarkdown(inventory: FieldInventory): string {
  const lines: string[] = [
    "# Review form inventory",
    "",
    "Phase 1 inspection only. No values were entered and the form was not submitted.",
    "",
    `| Item | Detail |`,
    `| --- | --- |`,
    `| Status | ${escapeCell(inventory.status)} |`,
    `| Inspected at | ${escapeCell(inventory.inspectedAt)} |`,
    `| Target | ${escapeCell(inventory.targetUrl)} |`,
    `| Final URL path | ${escapeCell(inventory.finalUrl)} |`,
    `| Page title | ${escapeCell(inventory.pageTitle || "—")} |`,
    "",
    "## Notes",
    "",
    ...inventory.notes.map((note) => `- ${note}`),
    "",
    "## Summary",
    "",
    `| Kind | Count |`,
    `| --- | ---: |`,
    `| Forms | ${inventory.summary.formCount} |`,
    `| Text inputs | ${inventory.summary.textInputs} |`,
    `| Textareas | ${inventory.summary.textareas} |`,
    `| Dropdowns | ${inventory.summary.selects} |`,
    `| Radio groups | ${inventory.summary.radioGroups} |`,
    `| Checkboxes | ${inventory.summary.checkboxes} |`,
    `| Other data fields | ${inventory.summary.otherFields} |`,
    `| Required fields detected | ${inventory.summary.requiredFields} |`,
    `| Fields needing manual mapping | ${inventory.summary.fieldsNeedingManualMapping} |`,
    `| Dependency signals | ${inventory.summary.dependencyRelationships} |`,
    `| Hidden inputs omitted | ${inventory.summary.hiddenInputsOmitted} |`,
    "",
  ];

  if (inventory.failures.length > 0) {
    lines.push("## Inspection failures", "");
    for (const failure of inventory.failures) {
      lines.push(`- ${failure}`);
    }
    lines.push("");
  }

  if (inventory.forms.length === 0) {
    lines.push("No form controls were inventoried.", "");
    return `${lines.join("\n")}\n`;
  }

  inventory.forms.forEach((form, index) => {
    lines.push(`## Form ${index + 1}`, "");
    lines.push(`- Frame: ${form.framePath}`);
    lines.push(`- Form id: ${form.id ?? "—"}`);
    lines.push(`- Form name: ${form.name ?? "—"}`);
    lines.push(`- Method: ${form.method ?? "—"}`);
    lines.push(`- Action path: ${form.actionPath ?? "—"}`);
    lines.push(`- Outside a form element: ${form.outsideForm ? "yes" : "no"}`);
    lines.push(`- Hidden inputs omitted: ${form.hiddenInputCount}`);
    lines.push(`- Controls not visible: ${form.hiddenFromViewCount}`);
    lines.push("");
    lines.push(
      "| Order | Kind | Type | Label | Label source | Name | Id | Required | Disabled | Stable selectors |",
    );
    lines.push("| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |");
    for (const field of form.fields) {
      lines.push(
        `| ${field.domOrder} | ${escapeCell(field.kind)} | ${escapeCell(field.inputType ?? "—")} | ${escapeCell(field.label ?? "—")} | ${escapeCell(field.labelSource ?? "—")} | ${escapeCell(field.name ?? "—")} | ${escapeCell(field.id ?? "—")} | ${field.required ? field.requiredSignals.join(", ") : "—"} | ${field.disabled ? "yes" : "no"} | ${escapeCell(field.stableSelectors.join(" ") || "—")} |`,
      );
    }
    lines.push("");
    appendOptions(lines, form);
    appendActions(lines, form);
  });

  lines.push("## Dependent controls", "");
  if (inventory.dependencyRelationships.length === 0) {
    lines.push("No dependent-dropdown relationship was detected from inline handlers or data attributes.", "");
  } else {
    for (const relationship of inventory.dependencyRelationships) {
      const targets = relationship.targetKeys.length > 0 ? relationship.targetKeys.join(", ") : "no matched target";
      lines.push(
        `- ${relationship.sourceKey} (${relationship.sourceLabel ?? "unlabeled"}) via ${relationship.event}: ${targets}.`,
      );
      if (relationship.note) {
        lines.push(`  - ${relationship.note}`);
      }
    }
    lines.push("");
  }

  lines.push("## Fields that need manual mapping", "");
  if (inventory.manualMapping.length === 0) {
    lines.push("Every inventoried field has a label and a stable id or name.", "");
  } else {
    for (const item of inventory.manualMapping) {
      lines.push(
        `- Form ${item.formIndex + 1}, ${item.kind}, label "${item.label ?? "—"}", name "${item.name ?? "—"}", id "${item.id ?? "—"}"`,
      );
      for (const reason of item.reasons) {
        lines.push(`  - ${reason}`);
      }
    }
    lines.push("");
  }

  return `${lines.join("\n")}\n`;
}

function appendOptions(lines: string[], form: FormInventory): void {
  const withOptions = form.fields.filter((field) => field.options.length > 0 || field.kind === "select");
  if (withOptions.length === 0) {
    return;
  }
  lines.push("### Dropdown, radio, and checkbox options", "");
  for (const field of withOptions) {
    lines.push(`#### ${fieldHeading(field)}`, "");
    if (field.optionsTruncated) {
      lines.push(`Showing ${field.options.length} of ${field.optionsTotal} options.`, "");
    }
    if (field.options.length === 0) {
      lines.push("No options were present in the DOM.", "");
      continue;
    }
    lines.push("| Value | Label | Option id |");
    lines.push("| --- | --- | --- |");
    for (const option of field.options) {
      lines.push(
        `| ${escapeCell(option.value || "—")} | ${escapeCell(option.label || "—")} | ${escapeCell(option.optionId ?? "—")} |`,
      );
    }
    lines.push("");
  }
}

function appendActions(lines: string[], form: FormInventory): void {
  if (form.actionControls.length === 0) {
    return;
  }
  lines.push("### Buttons left unclicked", "");
  lines.push("| Tag | Type | Text | Name | Id |");
  lines.push("| --- | --- | --- | --- | --- |");
  for (const control of form.actionControls) {
    lines.push(
      `| ${escapeCell(control.tag)} | ${escapeCell(control.type)} | ${escapeCell(control.text || "—")} | ${escapeCell(control.name ?? "—")} | ${escapeCell(control.id ?? "—")} |`,
    );
  }
  lines.push("");
}

function fieldHeading(field: InventoryField): string {
  const identity = field.label ?? field.name ?? field.id ?? `field ${field.domOrder}`;
  return `${field.kind}: ${identity}`;
}

function escapeCell(value: string): string {
  return value.replace(/\|/g, "\\|").replace(/\r?\n/g, " ");
}
