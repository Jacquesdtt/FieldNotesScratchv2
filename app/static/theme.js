"use strict";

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

// Apply the preference before CSS loads. Drafts use the same storage fallback.
const themeKey = "fieldnotes:theme";
function applyTheme(theme = storage("localStorage", themeKey)) {
  const light = theme === "light";
  document.documentElement.dataset.theme = light ? "light" : "dark";
  const toggle = document.querySelector("[data-theme-toggle]");
  if (!toggle) return;
  const next = light ? "Dark" : "Light";
  toggle.querySelector("[data-theme-label]").textContent = next;
  toggle.title = `Switch to ${next.toLowerCase()} mode`;
  toggle.setAttribute("aria-label", toggle.title);
  toggle.hidden = false;
}

applyTheme();
document.addEventListener("DOMContentLoaded", () => {
  applyTheme();
  document.querySelector("[data-theme-toggle]").addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
    applyTheme(next);
    storage("localStorage", themeKey, next);
  });
});
window.addEventListener("storage", event => {
  if (event.key === themeKey || event.key === null) applyTheme();
});
window.addEventListener("pageshow", event => {
  if (event.persisted) applyTheme();
});
