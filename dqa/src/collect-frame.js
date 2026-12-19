/**
 * Read-only DOM walk. It must never assign to control values or submit a form.
 * Current text, selected options, and checked states are intentionally unread.
 * This file stays plain JavaScript so Playwright can run it inside the page
 * without the TypeScript loader rewriting it.
 */
function collectFrameInventory() {
  const textLimit = 1000;
  const optionLimit = 2000;

  function clean(value) {
    return (value ?? "").replace(/\s+/g, " ").trim();
  }

  function clip(value) {
    return value.length > textLimit ? value.slice(0, textLimit) : value;
  }

  function textOf(node) {
    if (!node) {
      return "";
    }
    return clip(clean(node.textContent));
  }

  function visible(element) {
    if (!(element instanceof HTMLElement)) {
      return false;
    }
    const style = window.getComputedStyle(element);
    if (style.display === "none" || style.visibility === "hidden") {
      return false;
    }
    const rect = element.getBoundingClientRect();
    return rect.width > 0 || rect.height > 0;
  }

  function nullable(value) {
    return value ? value : null;
  }

  function associatedLabel(element) {
    if (
      element instanceof HTMLInputElement ||
      element instanceof HTMLSelectElement ||
      element instanceof HTMLTextAreaElement
    ) {
      const fromLabels = [];
      const labels = element.labels;
      if (labels) {
        for (let index = 0; index < labels.length; index += 1) {
          const labelText = textOf(labels.item(index));
          if (labelText) {
            fromLabels.push(labelText);
          }
        }
      }
      if (fromLabels.length > 0) {
        return { text: fromLabels.join(" | "), source: "element.labels" };
      }
    }
    const aria = clip(clean(element.getAttribute("aria-label")));
    if (aria) {
      return { text: aria, source: "aria-label" };
    }
    const labelledBy = element.getAttribute("aria-labelledby");
    if (labelledBy) {
      const parts = labelledBy
        .split(/\s+/)
        .map((id) => textOf(document.getElementById(id)))
        .filter((part) => part.length > 0);
      if (parts.length > 0) {
        return { text: parts.join(" "), source: "aria-labelledby" };
      }
    }
    return null;
  }

  function precedingColumnLabel(element) {
    const row = element.closest(".row");
    if (!row) {
      return null;
    }
    const column = [...row.children].find((child) => child.contains(element));
    if (!column) {
      return null;
    }
    let previous = column.previousElementSibling;
    while (previous) {
      if (previous.tagName === "LABEL") {
        const text = textOf(previous);
        if (text && !/^\d+\.?$/.test(text)) {
          return text;
        }
      }
      previous = previous.previousElementSibling;
    }
    return null;
  }

  function contextLabel(element) {
    const columnLabel = precedingColumnLabel(element);
    if (columnLabel) {
      return columnLabel;
    }
    const cell = element.closest("td, th, dd");
    const previous = cell?.previousElementSibling;
    if (previous) {
      const previousText = textOf(previous);
      if (previousText) {
        return previousText;
      }
    }
    const group = element.closest("fieldset");
    const legend = group?.querySelector(":scope > legend");
    if (legend) {
      const legendText = textOf(legend);
      if (legendText) {
        return legendText;
      }
    }
    const wrapper = element.closest(".form-group, .field, .form-row, .row");
    const wrapperLabel = wrapper?.querySelector("label");
    if (wrapperLabel && !wrapperLabel.contains(element)) {
      const wrapperText = textOf(wrapperLabel);
      if (wrapperText) {
        return wrapperText;
      }
    }
    return null;
  }

  function requiredSignals(element, label) {
    const signals = [];
    if (
      (element instanceof HTMLInputElement ||
        element instanceof HTMLSelectElement ||
        element instanceof HTMLTextAreaElement) &&
      element.required
    ) {
      signals.push("required-attribute");
    }
    if (element.getAttribute("aria-required") === "true") {
      signals.push("aria-required");
    }
    if (element.classList?.contains("required")) {
      signals.push("class-required");
    }
    if (label && /\*\s*$/.test(label)) {
      signals.push("label-asterisk");
    }
    return signals;
  }

  function referencedTokens(handler) {
    const ids = [...handler.matchAll(/getElementById\(\s*['"]([^'"]+)['"]\s*\)/g)].map((match) => match[1] ?? "");
    const names = [...handler.matchAll(/(?:elements|name)\s*\[\s*['"]([^'"]+)['"]\s*\]/g)].map(
      (match) => match[1] ?? "",
    );
    return {
      ids: ids.filter((id) => id.length > 0).slice(0, 10),
      names: names.filter((name) => name.length > 0).slice(0, 10),
      truncated: handler.length > 160,
    };
  }

  function dependencySignals(element) {
    const signals = [];
    for (const event of ["onchange", "onclick", "oninput"]) {
      const handler = element.getAttribute(event);
      if (!handler) {
        continue;
      }
      const tokens = referencedTokens(handler);
      signals.push({
        event,
        referencedIds: tokens.ids,
        referencedNames: tokens.names,
        attributeName: null,
        handlerWasTruncated: tokens.truncated,
      });
    }
    if (!(element instanceof HTMLElement)) {
      return signals;
    }
    for (const key of Object.keys(element.dataset)) {
      if (!/depend|parent|child|cascade|source|target|filter/i.test(key)) {
        continue;
      }
      const value = clean(element.dataset[key]).slice(0, 120);
      const asId = document.getElementById(value) ? [value] : [];
      signals.push({
        event: "data-attribute",
        referencedIds: asId,
        referencedNames: asId.length === 0 && value ? [value] : [],
        attributeName: `data-${key.replace(/[A-Z]/g, (letter) => `-${letter.toLowerCase()}`)}`,
        handlerWasTruncated: false,
      });
    }
    return signals;
  }

  function selectOptions(select) {
    const all = [...select.options].map((option) => ({
      value: clip(clean(option.getAttribute("value") ?? option.value)),
      label: clip(clean(option.textContent)),
      optionId: nullable(option.id),
    }));
    return { options: all.slice(0, optionLimit), total: all.length };
  }

  function controlFrom(element, domOrder) {
    const labelInfo = associatedLabel(element);
    const columnLabel = precedingColumnLabel(element);
    const context = contextLabel(element);
    const placeholder =
      element instanceof HTMLInputElement || element instanceof HTMLTextAreaElement
        ? clip(clean(element.placeholder))
        : "";
    const label = labelInfo?.text ?? columnLabel ?? (placeholder || null);
    const labelSource =
      labelInfo?.source ?? (columnLabel && label === columnLabel ? "row-label" : placeholder ? "placeholder" : null);
    let resolvedContext = context && context !== label ? context : null;
    if (placeholder && placeholder !== label) {
      resolvedContext = resolvedContext ? `${resolvedContext} | ${placeholder}` : placeholder;
    }
    const base = {
      tag: element.tagName.toLowerCase(),
      inputType: null,
      id: nullable(element.id),
      name: nullable(clean(element.getAttribute("name"))),
      label,
      labelSource,
      contextLabel: resolvedContext,
      requiredSignals: requiredSignals(element, label ?? context),
      disabled: "disabled" in element ? Boolean(element.disabled) : false,
      readOnly: element instanceof HTMLInputElement || element instanceof HTMLTextAreaElement ? element.readOnly : false,
      multiple: false,
      choiceAttribute: null,
      options: [],
      optionsTotal: 0,
      domOrder,
      dependencySignals: dependencySignals(element),
      buttonText: null,
    };

    if (element instanceof HTMLTextAreaElement) {
      base.inputType = "textarea";
      return base;
    }
    if (element instanceof HTMLSelectElement) {
      const collected = selectOptions(element);
      base.inputType = "select";
      base.multiple = element.multiple;
      base.options = collected.options;
      base.optionsTotal = collected.total;
      return base;
    }
    if (element instanceof HTMLInputElement) {
      base.inputType = (element.type || "text").toLowerCase();
      if (element.type === "radio" || element.type === "checkbox") {
        const attribute = element.getAttribute("value");
        base.choiceAttribute = attribute === null ? null : clip(clean(attribute));
      }
      if (element.type === "button" || element.type === "submit" || element.type === "reset" || element.type === "image") {
        base.buttonText = clip(
          clean(element.getAttribute("value") || element.getAttribute("aria-label") || element.getAttribute("alt")),
        );
      }
      return base;
    }
    if (element instanceof HTMLButtonElement) {
      base.inputType = (element.type || "submit").toLowerCase();
      base.buttonText = textOf(element);
      return base;
    }
    return null;
  }

  function formShell(form) {
    let actionPath = null;
    if (form?.getAttribute("action")) {
      try {
        actionPath = new URL(form.action, location.href).pathname;
      } catch {
        actionPath = null;
      }
    }
    return {
      outsideForm: form === null,
      id: form ? nullable(form.id) : null,
      name: form ? nullable(clean(form.getAttribute("name"))) : null,
      method: form ? (form.method || "get").toLowerCase() : null,
      actionPath,
      controls: [],
      hiddenInputCount: 0,
      hiddenFromViewCount: 0,
    };
  }

  function scriptChangeTargets() {
    const scripts = [...document.scripts].map((script) => script.textContent || "").join("\n");
    const targetsBySource = new Map();
    const changes = [...scripts.matchAll(/\$\(\s*['"]#([\w-]+)['"]\s*\)\s*\.change\s*\(/g)];
    for (let index = 0; index < changes.length; index += 1) {
      const sourceId = changes[index][1];
      const start = changes[index].index ?? 0;
      const nextStart = index + 1 < changes.length ? (changes[index + 1].index ?? start + 2000) : start + 2000;
      const windowText = scripts.slice(start, Math.min(nextStart, start + 2000));
      const targets = [...windowText.matchAll(/\$\(\s*['"]#([\w-]+)['"]\s*\)\s*\.html\s*\(/g)]
        .map((match) => match[1])
        .filter((id) => id && id !== sourceId && id !== "loader");
      if (targets.length === 0) {
        continue;
      }
      const existing = targetsBySource.get(sourceId) ?? [];
      targetsBySource.set(sourceId, [...new Set([...existing, ...targets])]);
    }
    return targetsBySource;
  }

  const forms = new Map();
  const changeTargets = scriptChangeTargets();
  const elements = [...document.querySelectorAll("input, textarea, select, button")];
  elements.forEach((element, index) => {
    const form = element.closest("form");
    const bucket = forms.get(form) ?? formShell(form);
    forms.set(form, bucket);
    if (element instanceof HTMLInputElement && element.type === "hidden") {
      bucket.hiddenInputCount += 1;
      return;
    }
    if (!visible(element)) {
      bucket.hiddenFromViewCount += 1;
      return;
    }
    const control = controlFrom(element, index);
    if (control) {
      const targets = element.id ? changeTargets.get(element.id) : null;
      if (targets && targets.length > 0) {
        control.dependencySignals.push({
          event: "script-change",
          referencedIds: targets,
          referencedNames: [],
          attributeName: null,
          handlerWasTruncated: false,
        });
      }
      bucket.controls.push(control);
    }
  });

  return [...forms.values()];
}
