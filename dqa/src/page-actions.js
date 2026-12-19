/**
 * Plain browser helpers. Kept out of the TypeScript loader so Playwright can
 * run them in the page without injected runtime helpers.
 * These functions set values only when the caller has already chosen an option
 * that exists in the DOM.
 */

function readSelectOptions(selectId) {
  const select = document.getElementById(selectId);
  if (!(select instanceof HTMLSelectElement)) {
    return { ok: false, reason: "not-a-select", options: [], selectedValue: "", selectedLabel: "" };
  }
  const selected = select.selectedOptions[0] ?? null;
  return {
    ok: true,
    reason: null,
    options: [...select.options].map((option) => ({
      value: option.value,
      label: (option.textContent || "").replace(/\s+/g, " ").trim(),
    })),
    selectedValue: select.value,
    selectedLabel: selected ? (selected.textContent || "").replace(/\s+/g, " ").trim() : "",
  };
}

function applySelectValue(request) {
  const select = document.getElementById(request.selectId);
  if (!(select instanceof HTMLSelectElement)) {
    return { ok: false, reason: "not-a-select" };
  }
  const match = [...select.options].find((option) => option.value === request.value);
  if (!match) {
    return { ok: false, reason: "missing-option" };
  }
  select.value = request.value;
  const jq = window.jQuery;
  if (typeof jq === "function") {
    jq(select).val(request.value).trigger("change");
  } else {
    select.dispatchEvent(new Event("input", { bubbles: true }));
    select.dispatchEvent(new Event("change", { bubbles: true }));
  }
  const selected = select.selectedOptions[0] ?? null;
  return {
    ok: select.value === request.value,
    reason: select.value === request.value ? null : "value-not-applied",
    selectedValue: select.value,
    selectedLabel: selected ? (selected.textContent || "").replace(/\s+/g, " ").trim() : "",
  };
}

function readOutcome() {
  const alertNode = document.querySelector(".alert, .error, .err, #error, #msg");
  const alertText = alertNode ? (alertNode.textContent || "").replace(/\s+/g, " ").trim() : "";
  const modal = document.querySelector(".swal-overlay--show-modal .swal-modal, .sweet-alert");
  const modalOpen = modal instanceof HTMLElement && window.getComputedStyle(modal).display !== "none";
  const modalText = modalOpen ? (modal.innerText || "").replace(/\s+/g, " ").trim() : "";
  return {
    title: document.title || "",
    alertText: (modalText || alertText).slice(0, 800),
    pageText: (document.body?.innerText || "").replace(/\s+/g, " ").trim().slice(0, 4000),
  };
}

function ensureReviewDate() {
  const input = document.getElementById("review_date");
  if (!(input instanceof HTMLInputElement)) {
    return { ok: false, value: "", set: false };
  }
  if (input.value.trim()) {
    return { ok: true, value: input.value.trim(), set: false };
  }
  const today = new Date();
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const day = String(today.getDate()).padStart(2, "0");
  const value = `${day}-${months[today.getMonth()]}-${today.getFullYear()}`;
  input.value = value;
  const jq = window.jQuery;
  if (typeof jq === "function") {
    jq(input).trigger("change");
  }
  return { ok: input.value.trim() === value, value: input.value.trim(), set: true };
}
