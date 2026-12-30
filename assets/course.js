"use strict";
const get = id => document.getElementById(id);
const chapters = [...document.querySelectorAll("main > article[data-week]")];
const ids = chapters.map(chapter => chapter.id);
const status = message => { get("status").textContent = message; };
const key = "aws-learn.progress.v1";
const empty = () => ({version: 1, last: "", theme: "light", entries: {}});
const fields = ["done", "lab", "notes"];
const levels = ["not-run", "simulated", "live-noted"];
const shape = (value, keys) => value && typeof value === "object" && !Array.isArray(value)
  && Object.keys(value).length === keys.length && keys.every(k => Object.hasOwn(value, k));

function parse(text) {
  const value = JSON.parse(text);
  if (!shape(value, ["version", "last", "theme", "entries"]) || value.version !== 1
    || (value.last !== "" && !ids.includes(value.last)) || !["light", "dark"].includes(value.theme)
    || !value.entries || typeof value.entries !== "object" || Array.isArray(value.entries)
    || !Object.entries(value.entries).every(([id, entry]) =>
      ids.includes(id) && shape(entry, fields) && typeof entry.done === "boolean"
      && levels.includes(entry.lab) && typeof entry.notes === "string" && entry.notes.length <= 8000)) {
    throw new Error("Unexpected tracker format");
  }
  return value;
}

let state = empty();
let writable = true;
try {
  const saved = localStorage.getItem(key);
  if (saved !== null) state = parse(saved);
} catch {
  writable = false;
  status("Cannot read the local tracker. Your current session works; export a backup before closing.");
}

function persist() {
  if (writable) {
    try { localStorage.setItem(key, JSON.stringify(state)); return true; }
    catch { writable = false; }
  }
  status("Session only: browser storage is unavailable or unreadable. Export a backup before closing.");
  return false;
}

for (const chapter of chapters) {
  get("module").add(new Option(chapter.id + " · " + chapter.dataset.title, chapter.id));
}

function applyTheme() {
  document.documentElement.dataset.theme = state.theme;
  get("theme").setAttribute("aria-pressed", String(state.theme === "dark"));
}

const modeKey = "aws-learn.route";
const intensive = chapters.filter(chapter => chapter.dataset.week !== "+")
  .sort((a, b) => Number(a.dataset.week) - Number(b.dataset.week)).map(chapter => chapter.id);
let mode = "full";
try { if (localStorage.getItem(modeKey) === "intensive") mode = "intensive"; }
catch { /* Session-only route selection still works. */ }
const route = () => mode === "intensive" ? intensive : ids;

function updateResume() {
  const todo = route().find(chapter => !state.entries[chapter]?.done);
  const id = route().includes(state.last) ? state.last : (todo || route()[0]);
  get("resume").href = "#" + id;
  get("resume").textContent = "Resume " + id;
  const task = get("next-task");
  const lab = todo && get(todo.toLowerCase() + "-lab");
  const link = document.createElement("a");
  link.href = "#" + (lab ? lab.id : "integrated");
  link.textContent = lab ? todo + " · " + lab.textContent : "Integrated assessment";
  task.replaceChildren("Next task: ", link);
}

function loadModule() {
  const entry = state.entries[get("module").value];
  get("done").checked = entry?.done ?? false;
  get("lab-status").value = entry?.lab ?? "not-run";
  get("notes").value = entry?.notes ?? "";
}

function visit() {
  const target = get(location.hash.slice(1));
  if (target?.id === "contents") get("menu").open = true;
  const chapter = target?.closest("article[data-week]");
  if (chapter && route().includes(chapter.id) && chapter.id !== state.last) {
    state.last = chapter.id;
    persist();
  }
  for (const link of get("menu").querySelectorAll("a")) {
    if (link.hash === "#" + chapter?.id) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
  updateResume();
}

get("theme").onclick = () => {
  state.theme = state.theme === "dark" ? "light" : "dark";
  applyTheme();
  persist();
};
get("week").onchange = () => {
  const week = get("week").value;
  for (const row of get("menu").querySelectorAll("li[data-week]")) {
    row.hidden = week !== "all" && week !== row.dataset.week;
  }
};
function applyMode() {
  get("mode").value = mode;
  get("full-contents").hidden = mode === "intensive";
  get("intensive-contents").hidden = mode === "full";
  get("week").onchange();
  for (const chapter of chapters) {
    const index = route().indexOf(chapter.id);
    const prev = index < 0 ? route().filter(id => id < chapter.id).at(-1) : route()[index - 1];
    const next = index < 0 ? route().find(id => id > chapter.id) : route()[index + 1];
    chapter.querySelector("[data-prev]").href = "#" + (prev || "home");
    chapter.querySelector("[data-next]").href = "#" + (next || "integrated");
  }
  updateResume();
}

get("mode").onchange = () => {
  mode = get("mode").value;
  get("week").value = "all";
  try { localStorage.setItem(modeKey, mode); }
  catch { status("Study route could not be saved for reload."); }
  applyMode();
};
get("module").onchange = loadModule;
for (const link of document.querySelectorAll("[data-track]")) {
  link.addEventListener("click", () => { get("module").value = link.dataset.track; loadModule(); });
}
function saveEvidence() {
  state.entries[get("module").value] = {
    done: get("done").checked, lab: get("lab-status").value, notes: get("notes").value
  };
  if (persist()) status("Evidence saved on this browser.");
  updateResume();
}
get("progress").onsubmit = event => {
  event.preventDefault();
  saveEvidence();
};
for (const id of ["done", "lab-status", "notes"]) get(id).addEventListener("change", saveEvidence);
get("export").onclick = () => {
  const url = URL.createObjectURL(new Blob([JSON.stringify(state, null, 2)], {type: "application/json"}));
  const link = document.createElement("a");
  link.href = url;
  link.download = "aws-learn-progress.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};
get("import").onchange = async event => {
  const file = event.target.files[0];
  event.target.value = "";
  if (!file) return;
  try {
    if (file.size > 1024 * 1024) throw new Error("Backup exceeds 1 MiB");
    const incoming = parse(await file.text());
    if (!confirm("Replace the current tracker with this backup?")) return;
    state = incoming;
    writable = true;
    applyTheme();
    loadModule();
    updateResume();
    if (persist()) status("Tracker imported.");
  } catch {
    status("Backup rejected. Existing evidence was not changed.");
  }
};

if (matchMedia("(max-width: 760px)").matches) get("menu").open = false;
for (const id of ["theme", "filter-label", "mode-label", "progress"]) get(id).hidden = false;
applyTheme();
applyMode();
visit();
get("module").value = state.last || ids[0];
loadModule();
addEventListener("hashchange", visit);
