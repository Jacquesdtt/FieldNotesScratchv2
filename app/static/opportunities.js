import { calculateROI } from "./roi.js";

const root = document.querySelector("[data-tool]");
const tool = root.dataset.tool;
const status = document.getElementById("tool-status");
const draftKey = "fieldnotes:opportunities:v1:" + tool;
const save = document.getElementById("save-tool");
const copy = document.getElementById("copy-tool");

function storeDraft(data) {
  const stored = storage("localStorage", draftKey, JSON.stringify(data));
  status.textContent = stored ? "Draft saved in this browser." : "Draft storage is unavailable. Copy or save before leaving.";
}

function worksheet(draft) {
  const sheet = document.getElementById("worksheet");
  const fields = [...sheet.querySelectorAll("textarea, input")];
  const title = fields[0];
  const numbers = fields.filter(field => field.type === "number");
  const results = sheet.querySelectorAll("[data-result]");
  const error = document.getElementById("roi-error");
  const currency = new Intl.NumberFormat("en-GB", {
    style: "currency", currency: "GBP", minimumFractionDigits: 0, maximumFractionDigits: 2,
  });

  function recalculate() {
    if (!numbers.length) return;
    const roi = calculateROI(Object.fromEntries(numbers.map(f => [f.name, f.valueAsNumber])));
    error.textContent = roi ? "" : "Use non-negative numbers and at least one whole user. Check missing or very large values.";
    const display = roi && {
      gross: roi.gross.toFixed(1) + " hrs",
      net: roi.net.toFixed(1) + " hrs",
      value: currency.format(roi.value || 0),
      payback: roi.payback === null ? "No payback" : roi.payback.toFixed(1) + " months",
    };
    for (const result of results) {
      const key = result.dataset.result;
      result.textContent = display ? display[key] : "—";
      result.classList.toggle("positive", key === "value" && roi?.value > 0);
      result.classList.toggle("negative", key === "value" && roi?.value < 0);
    }
  }

  for (const field of fields) {
    if (typeof draft?.[field.name] === "string") field.value = draft[field.name];
  }
  recalculate();
  sheet.addEventListener("input", () => {
    recalculate();
    storeDraft(Object.fromEntries(fields.map(field => [field.name, field.value])));
  });

  return {
    reset() {
      for (const field of fields) field.value = field.defaultValue;
      recalculate();
      title.focus();
    },
    summary() {
      if (error?.textContent) {
        numbers.find(field => !field.validity.valid)?.reportValidity();
        status.textContent = error.textContent;
        return;
      }
      const answers = fields.slice(1).filter(field => field.value.trim());
      if (!answers.length) {
        status.textContent = "Answer at least one question first.";
        fields[1].focus();
        return;
      }
      const lines = answers.map(field => {
        const label = field.labels[0].querySelector("span").textContent.trim();
        return label + (field.type === "number" ? " · " : "\n") + field.value.trim();
      });
      for (const result of results) {
        lines.push(result.previousElementSibling.textContent + " · " + result.textContent);
      }
      if (numbers.length) lines.push(document.getElementById("assumptions").textContent);
      if (title.value.trim()) lines.unshift(title.value.trim());
      return lines.join(numbers.length ? "\n" : "\n\n");
    },
  };
}

function matrix(draft) {
  const editor = document.getElementById("matrix-editor");
  const { idea, value, effort } = editor.elements;
  const submit = editor.querySelector('[type="submit"]');
  const cancel = document.getElementById("cancel-edit");
  const cells = [...document.querySelectorAll(".matrix section")];
  const items = Array.isArray(draft?.items) ? draft.items.filter(item =>
    typeof item?.idea === "string" && ["High", "Low"].includes(item.value) &&
    ["High", "Low"].includes(item.effort)
  ) : [];
  let editing = null;

  function startEdit(index) {
    if (idea.value.trim() && !confirm("Discard the current edit?")) return;
    editing = index;
    idea.value = items[index].idea;
    value.value = items[index].value;
    effort.value = items[index].effort;
    submit.textContent = "Update idea";
    cancel.hidden = false;
    idea.focus();
  }

  function finishEdit() {
    editing = null;
    editor.reset();
    submit.textContent = "Add idea";
    cancel.hidden = true;
    idea.focus();
  }

  function refresh() {
    for (const cell of cells) cell.querySelector("ul").replaceChildren();
    items.forEach((item, index) => {
      const cell = cells.find(c => c.dataset.value === item.value && c.dataset.effort === item.effort);
      const row = document.createElement("li");
      const edit = document.createElement("button");
      edit.textContent = item.idea;
      edit.setAttribute("aria-label", "Edit " + item.idea);
      edit.onclick = () => startEdit(index);
      edit.type = "button";
      const remove = document.createElement("button");
      remove.textContent = "×";
      remove.type = "button";
      remove.setAttribute("aria-label", "Remove " + item.idea);
      remove.onclick = () => {
        if (!confirm("Remove this idea from the matrix?")) return;
        items.splice(index, 1);
        if (editing === index) finishEdit();
        else if (editing > index) editing--;
        refresh();
        storeDraft({ items });
        idea.focus();
      };
      row.append(edit, remove);
      cell.querySelector("ul").append(row);
    });
  }

  cancel.onclick = finishEdit;
  editor.addEventListener("submit", event => {
    event.preventDefault();
    if (!idea.value.trim()) {
      status.textContent = "Name the opportunity first.";
      idea.focus();
      return;
    }
    items[editing ?? items.length] = { idea: idea.value.trim(), value: value.value, effort: effort.value };
    finishEdit();
    refresh();
    storeDraft({ items });
  });
  refresh();
  return {
    reset() {
      items.length = 0;
      finishEdit();
      refresh();
    },
    summary() {
      if (!items.length || idea.value.trim() || editing !== null) {
        status.textContent = "Add or update your idea before saving or copying.";
        idea.focus();
        return;
      }
      return cells.filter(cell => cell.querySelector("li")).map(cell => {
        const labels = [...cell.querySelectorAll("li button:first-child")].map(b => "• " + b.textContent);
        return [cell.querySelector("h2").textContent, ...labels].join("\n");
      }).join("\n\n");
    },
  };
}

const initialise = tool === "matrix" ? matrix : worksheet;
let draft;
try {
  draft = JSON.parse(storage("localStorage", draftKey));
  if (draft) status.textContent = "Draft restored from this browser.";
} catch {
  status.textContent = "Could not read the previous draft.";
}
const current = initialise(draft);
document.getElementById("tool-actions").hidden = false;
document.getElementById("clear-tool").onclick = () => {
  if (!confirm("Reset this tool? Saved Logbook entries will be kept.")) return;
  save.reset();
  current.reset();
  status.textContent = storage("localStorage", draftKey, null) ? "Reset complete." : "Could not clear browser storage.";
};

function note() {
  const body = current.summary();
  if (body) return root.querySelector("h1").textContent + "\n\n" + body;
}

save.addEventListener("submit", event => {
  const content = note();
  if (!content || content.replaceAll("\n", "\r\n").length > 16000) {
    event.preventDefault();
    if (content) status.textContent = "Shorten the entry to 16,000 characters or copy the full text.";
    return;
  }
  save.elements.content.value = content;
});

copy.onclick = async () => {
  const content = note();
  if (!content) return;
  try {
    await navigator.clipboard.writeText(content);
    status.textContent = "Copied to clipboard.";
  } catch {
    status.textContent = "Clipboard unavailable. Select and copy the text below.";
    const fallback = document.createElement("textarea");
    fallback.readOnly = true;
    fallback.value = content;
    status.append(fallback);
    fallback.select();
  }
};
