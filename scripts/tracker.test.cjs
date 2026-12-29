const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const test = require("node:test");
const {runInNewContext} = require("node:vm");

const script = readFileSync("assets/course.js", "utf8");
const key = "aws-learn.progress.v1";

function tracker({saved, blocked = false, approve = true} = {}) {
  const nodes = new Map();
  const node = id => {
    if (!nodes.has(id)) nodes.set(id, {
      id, value: "", textContent: "", dataset: {}, events: {},
      add() {}, click() {}, setAttribute() {}, removeAttribute() {},
      querySelectorAll: () => [], closest: () => node(id),
      addEventListener(event, callback) { this.events[event] = callback; },
      replaceChildren(...items) { this.textContent = items.map(item => item.textContent ?? item).join(""); }
    });
    return nodes.get(id);
  };
  node("AWS01").dataset.title = "Zones";
  node("AWS02").dataset.title = "IAM";
  node("aws01-lab").textContent = "Drop a zone";
  node("aws02-lab").textContent = "Expire a session";
  const location = {hash: "#AWS01"};
  const events = {};
  let exported;
  runInNewContext(script, {
    document: {
      getElementById: node,
      querySelectorAll: selector => selector.startsWith("main") ? [node("AWS01"), node("AWS02")] : [],
      documentElement: node("html"),
      createElement: () => ({click() {}})
    },
    localStorage: {
      getItem(k) { assert.equal(k, key); if (blocked) throw Error("blocked"); return saved ?? null; },
      setItem(k, value) { assert.equal(k, key); if (blocked) throw Error("blocked"); saved = value; }
    },
    Option: function () {},
    matchMedia: () => ({matches: false}),
    addEventListener: (name, callback) => { events[name] = callback; },
    location, confirm: () => approve, Blob, setTimeout: callback => callback(),
    URL: {createObjectURL(blob) { exported = blob; return "blob:test"; }, revokeObjectURL() {}}
  });
  return {
    node, snapshot: () => JSON.parse(saved),
    async import(text, size = text.length) {
      await node("import").onchange({target: {files: [{size, text: async () => text}]}});
    },
    export() { node("export").onclick(); return exported.text(); },
    visit(hash) { location.hash = hash; events.hashchange(); }
  };
}

test("save, resume and round-trip a simulation plus literal note", async () => {
  const first = tracker();
  first.node("done").checked = true;
  first.node("notes").value = "<script>not markup</script>";
  first.node("lab-status").value = "simulated";
  first.node("notes").events.change();
  assert.match(first.node("next-task").textContent, /AWS02.*Expire a session/);
  first.visit("#AWS02");
  assert.equal(first.node("resume").href, "#AWS02");
  const restored = tracker();
  await restored.import(await first.export());
  assert.deepEqual(restored.snapshot(), first.snapshot());
  assert.equal(restored.node("notes").value, "<script>not markup</script>");
  assert.equal(restored.node("lab-status").value, "simulated");
});

test("invalid or cancelled imports preserve existing evidence", async () => {
  const browser = tracker();
  const before = browser.snapshot();
  const invalid = [null, [], {version: 2}, {version: 1, last: "", theme: "light",
    entries: {AWS01: {done: true, lab: "automatic-live-pass", notes: ""}}}];
  for (const value of invalid) {
    await browser.import(JSON.stringify(value));
    assert.deepEqual(browser.snapshot(), before);
    assert.match(browser.node("status").textContent, /rejected/);
  }
  await browser.import(JSON.stringify(before), 1024 * 1024 + 1);
  assert.match(browser.node("status").textContent, /rejected/);
  const cancelled = tracker({approve: false});
  await cancelled.import(JSON.stringify({...before, theme: "dark"}));
  assert.equal(cancelled.snapshot().theme, "light");
});

test("storage failure still permits session evidence and export", async () => {
  const browser = tracker({blocked: true});
  browser.node("notes").value = "Keep this";
  browser.node("notes").events.change();
  assert.match(browser.node("status").textContent, /Session only/);
  assert.equal(JSON.parse(await browser.export()).entries.AWS01.notes, "Keep this");
});
