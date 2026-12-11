"use strict";

const draftPrefix = "fieldnotes:draft:";
const pendingKey = "fieldnotes:pending-save";

function storage(type, key, value) {
  try {
    const store = window[type];
    if (value === undefined) return store.getItem(key);
    if (value === null) store.removeItem(key);
    else store.setItem(key, value);
    return true;
  } catch {
    return value === undefined ? null : false;
  }
}

const pending = storage("sessionStorage", pendingKey);
if (pending) {
  if (document.querySelector('[data-saved="yes"]')) {
    const [key, content] = JSON.parse(pending);
    if (storage("localStorage", key) === content) storage("localStorage", key, null);
    const address = new URL(location.href);
    address.searchParams.delete("notice");
    history.replaceState(history.state, "", address);
  }
  storage("sessionStorage", pendingKey, null);
}

for (const form of document.querySelectorAll("form[data-draft]")) {
  const editor = form.elements.content;
  const status = form.querySelector(".draft-status");
  const key = draftPrefix + form.dataset.draft;
  const initial = editor.value;
  const cached = storage("localStorage", key);
  if (cached !== null && cached !== initial) {
    editor.value = cached;
    status.textContent = "Draft restored.";
  }

  const saveDraft = () => {
    const changed = editor.value !== initial;
    const stored = storage("localStorage", key, changed ? editor.value : null);
    status.textContent = stored ? (changed ? "Draft saved on this device." : "") : "Draft storage is unavailable.";
  };
  editor.addEventListener("input", saveDraft);
  editor.addEventListener("keydown", event => {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      form.requestSubmit();
    }
  });
  form.addEventListener("submit", event => {
    if (!editor.value.trim()) {
      event.preventDefault();
      editor.setCustomValidity("Enter a note before saving.");
      editor.reportValidity();
      return;
    }
    saveDraft();
    storage("sessionStorage", pendingKey, JSON.stringify([key, editor.value]));
  });
  editor.addEventListener("input", () => editor.setCustomValidity(""));
}

const search = document.getElementById("global-search");
window.addEventListener("keydown", event => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    search?.focus();
    search?.select();
  }
});

for (const link of document.querySelectorAll("[data-global-capture]")) {
  link.addEventListener("click", event => {
    const quickNote = document.getElementById("quick-note");
    if (quickNote && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
      event.preventDefault();
      quickNote.focus();
    }
  });
}

for (const form of document.querySelectorAll("[data-associations]")) {
  const project = form.querySelector("[data-project-select]");
  const investigation = form.querySelector("[data-investigation-select]");
  const note = form.querySelector("[data-association-note]");
  const reflectAssociation = () => {
    const option = investigation.selectedOptions[0];
    if (option?.value) {
      project.value = option.dataset.project || "";
      project.disabled = true;
      note.textContent = project.value ? "Project inherited from the investigation." : "This investigation has no project.";
    } else {
      project.disabled = false;
      note.textContent = "Entries inherit the project of their investigation.";
    }
  };
  investigation.addEventListener("change", () => {
    if (!investigation.value) project.value = "";
    reflectAssociation();
  });
  reflectAssociation();
}

for (const form of document.querySelectorAll("[data-review-form]")) {
  const sections = form.querySelectorAll("[data-review-kind]");
  const filter = form.querySelector("[data-evidence-filter]");
  function showReviewFields() {
    for (const section of sections) {
      section.hidden = form.elements.kind.value !== section.dataset.reviewKind;
    }
  }
  form.elements.kind.addEventListener("change", showReviewFields);
  showReviewFields();
  if (filter) {
    filter.hidden = false;
    filter.querySelector("input").addEventListener("input", event => {
      const query = event.target.value.trim().toLocaleLowerCase();
      for (const row of form.querySelectorAll("[data-evidence]")) {
        row.hidden = !row.textContent.toLocaleLowerCase().includes(query);
      }
    });
  }
}

for (const target of document.querySelectorAll("[data-calendar]")) {
  fetch(target.dataset.calendar).then(response => {
    if (!response.ok) throw Error("Calendar unavailable");
    return response.text();
  }).then(fragment => {
    target.innerHTML = fragment;
  }).catch(() => {
    target.textContent = "Calendar commitments are unavailable. Check Calendar settings.";
  });
}

const pageRuler = document.querySelector("[data-page-ruler]");
const scroller = document.scrollingElement;

if (pageRuler && scroller) {
  let rulerFrame = 0;
  const scrollLimit = () => scroller.scrollHeight - scroller.clientHeight;

  const updateRuler = () => {
    rulerFrame = 0;
    const limit = scrollLimit();
    const position = limit > 0 ? Math.min(100, Math.max(0, scroller.scrollTop / limit * 100)) : 0;
    pageRuler.disabled = limit <= 0;
    pageRuler.value = position;
    pageRuler.setAttribute("aria-valuetext", `${Math.round(position)} percent`);
  };

  const scheduleRulerUpdate = () => {
    if (!rulerFrame) rulerFrame = requestAnimationFrame(updateRuler);
  };

  pageRuler.addEventListener("input", () => {
    scroller.scrollTop = scrollLimit() * pageRuler.valueAsNumber / 100;
    scheduleRulerUpdate();
  });
  window.addEventListener("scroll", scheduleRulerUpdate, { passive: true });
  window.addEventListener("resize", scheduleRulerUpdate);
  new ResizeObserver(scheduleRulerUpdate).observe(document.body);
  document.documentElement.classList.add("has-page-ruler");
  updateRuler();
}
