import { h, add, post, act, toast, button, choices, chosen, Problem } from "./dom.js";
import { today } from "./today.js";
import { study } from "./study.js";
import { concepts, concept, attempt } from "./concepts.js";
import { library, book } from "./library.js";
import { progress, settings } from "./progress.js";

// The reader brings PDF.js with it, so it is fetched only when a book is opened.
const reader = async (...a) => (await import("./reader.js")).reader(...a);
const course = async (...a) => (await import("./course.js")).course(...a);
const lesson = async (...a) => (await import("./course.js")).lesson(...a);
const research = async (...a) => (await import("./research.js")).research(...a);
const project = async (...a) => (await import("./research.js")).project(...a);
const code = async (...a) => (await import("./code.js")).code(...a);

const main = document.getElementById("main");
// What is on screen, so that a note can say where it was written.
export const where = { screen: "today", concept: null, key: null };
let visit = 0, leave = null;

const ROUTES = [
  [/^\/$/, today, "today"], [/^\/study\/([^/]+)$/, study, "study"], [/^\/concepts$/, concepts, "concepts"], [/^\/concepts\/([^/]+)$/, concept, "concepts"],
  [/^\/answers\/(\d+)$/, attempt, "concepts"], [/^\/library$/, library, "library"], [/^\/library\/(\d+)$/, book, "library"],
  [/^\/read\/([0-9a-f]{64})(?:\/(\d+))?$/, reader, "read"], [/^\/course\/([0-9a-f]{64})$/, course, "course"], [/^\/course\/([0-9a-f]{64})\/([\w-]{1,60})$/, lesson, "lesson"],
  [/^\/research$/, research, "research"], [/^\/research\/(\d+)(?:\/(\w+))?$/, project, "research"], [/^\/code$/, code, "code"], [/^\/progress$/, progress, "progress"], [/^\/settings$/, settings, "settings"],
];

export function show(...children) {
  main.replaceChildren();
  add(main, children);
}
export async function render(keepPlace = false) {
  const path = location.hash.slice(1) || "/", mine = ++visit;
  leave?.(); leave = null;
  const [pattern, screen, nav] = ROUTES.find(([r]) => r.test(path)) ?? [/^/, () => show(h("h1", {}, "That page does not exist"), h("a", { href: "#/" }, "Go to Today")), ""];
  const parts = (path.match(pattern) ?? []).slice(1).map((s) => s === undefined ? s : decodeURIComponent(s));
  Object.assign(where, { screen: nav || "unknown", concept: null, key: null });
  for (const a of document.querySelectorAll("[data-nav]")) a.dataset.nav === ({ study: "today", read: "library", course: "library", lesson: "library" }[nav] ?? nav) ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
  const here = window.scrollY;
  try {
    main.className = { study: "narrow", read: "full", lesson: "wide" }[nav] ?? "";
    await screen({ show: (...c) => { if (mine === visit) show(...c); }, again: () => render(true), current: () => mine === visit, where, onLeave: (f) => { leave = f; } }, ...parts);
  } catch (e) {
    if (mine !== visit) return;
    if (!(e instanceof Problem)) console.error(e);
    show(h("h1", {}, "This did not open"), h("p", {}, e instanceof Problem ? e.message : "Something went wrong on this screen."), h("p", {}, button("Try again", () => render())));
  }
  if (mine !== visit) return;
  document.title = (main.querySelector("h1")?.textContent ?? "Study").slice(0, 60) + " · SyllabusIQ";
  if (keepPlace) window.scrollTo(0, here); else { window.scrollTo(0, 0); main.focus({ preventScroll: true }); }
}
window.addEventListener("hashchange", () => render());
const bar = document.querySelector(".bar");
new ResizeObserver(() => document.documentElement.style.setProperty("--bar", `${bar.offsetHeight}px`)).observe(bar);

// A note can be left from anywhere, without leaving what you are doing.
const note = document.getElementById("note");
const KINDS = { confusing: "Confusing", wrong: "Something is wrong", too_hard: "Too hard", too_easy: "Too easy", slow: "Takes too long", bug: "App problem", idea: "Idea", good: "This helped" };
document.getElementById("note-button").addEventListener("click", () => {
  const at = { ...where };
  const form = h("form", { class: "stack", onsubmit: act(async () => {
    const kind = chosen(form, "kind");
    if (!kind) throw new Problem("Choose what kind of note this is.");
    await post("/api/feedback", { kind, text: form.querySelector("textarea").value, screen: at.screen, concept_id: at.concept, key: at.key });
    note.close();
    toast(kind === "wrong" && at.key ? "Saved. This question will not count until you settle it." : "Saved. Carry on.");
  }) },
    h("h2", { id: "note-title" }, "Leave a note"),
    choices("kind", KINDS, { label: "Kind of note" }),
    h("label", { class: "field" }, h("span", {}, "What happened? (optional)"), h("textarea", { maxlength: 4000, spellcheck: "false" })),
    h("div", { class: "row" }, h("button", { class: "main" }, "Save note"), button("Cancel", () => note.close())));
  note.replaceChildren(form);
  note.showModal();
});
render();
