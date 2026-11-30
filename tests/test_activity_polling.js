async function runActivityPollingTests(appSource) {
  class Element {
    constructor() {
      this.children = [];
      this.value = "";
      this.events = {};
      this.classList = { add() {}, remove() {} };
    }

    appendChild(child) { this.children.push(child); }
    set innerHTML(value) { this.html = value; this.children = []; }
    set length(value) { this.children.length = value; }
    setAttribute() {}
    addEventListener(name, callback) { this.events[name] = callback; }
  }

  function assert(condition, message) {
    if (!condition) throw new Error(message);
  }

  async function flush() {
    for (let i = 0; i < 10; i++) await Promise.resolve();
  }

  const elements = Object.fromEntries(
    ["activities-list", "activity", "signup-form", "message", "email"]
      .map((id) => [id, new Element()])
  );
  elements.activity.appendChild(new Element());
  const timers = [];
  let onReady;
  const activities = {
    Chess: {
      description: "Chess",
      schedule: "Friday",
      max_participants: 4,
      participants: [],
    },
  };

  globalThis.document = {
    getElementById: (id) => elements[id],
    createElement: () => new Element(),
    addEventListener: (event, callback) => { onReady = callback; },
  };
  globalThis.setTimeout = (callback, delay) => { timers.push({ callback, delay }); };
  globalThis.fetch = async (url, options) => {
    assert(url === "/activities" && options.cache === "no-store", "fresh activities requested");
    const snapshot = JSON.parse(JSON.stringify(activities));
    return { ok: true, json: async () => snapshot };
  };

  new Function(appSource)();
  onReady();
  await flush();
  const initialCard = elements["activities-list"].children[0];
  assert(timers[0].delay === 5000, "poll scheduled after five seconds");
  elements.activity.value = "Chess";

  timers.shift().callback();
  await flush();
  assert(elements["activities-list"].children[0] === initialCard, "unchanged cards retained");

  activities.Chess.participants.push("student@example.com");
  timers.shift().callback();
  await flush();
  const updatedCard = elements["activities-list"].children[0];
  const participants = updatedCard.children[0];
  assert(participants.children[0].textContent === "Participants (1)", "count updated");
  assert(
    participants.children[1].children[0].children[0].textContent === "student@example.com",
    "participant from another page displayed"
  );
  assert(updatedCard.html.includes("3 spots left"), "availability updated");
  assert(elements.activity.value === "Chess", "selected activity retained");
  assert(elements.activity.children.length === 2, "options are not duplicated");
}

if (typeof require !== "undefined" && require.main === module) {
  const fs = require("node:fs");
  const path = require("node:path");
  runActivityPollingTests(fs.readFileSync(path.join(__dirname, "../src/static/app.js"), "utf8"))
    .then(() => console.log("Activity polling tests passed"))
    .catch((error) => { console.error(error); process.exitCode = 1; });
}
