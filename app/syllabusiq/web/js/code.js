// The coding tutor. It explains and reviews code. It never runs it, and says so.
import { h, p, button, toast, choices, chosen, Problem } from "./dom.js";
import { chat } from "./chat.js";

const LANGUAGE = { python: "Python", cpp: "C++", sql: "SQL" };
const TOPICS = { python: ["Variables and types", "If and loops", "Functions", "Lists and dictionaries", "Classes", "Exceptions", "NumPy arrays", "Recursion"], cpp: ["Variables and types", "Control flow", "Functions and references", "Pointers", "Vectors and the STL", "Classes", "Memory and RAII", "Templates"],
  sql: ["SELECT and WHERE", "JOIN", "GROUP BY", "Subqueries", "Window functions", "Indexes", "Transactions", "Schema design"] };
const keep = (k, v) => { try { if (v !== undefined) localStorage.setItem(`siq-code-${k}`, v); return localStorage.getItem(`siq-code-${k}`) ?? ""; } catch { return ""; } };

export async function code(ui) {
  ui.where.screen = "code";
  let language = keep("language") in LANGUAGE ? keep("language") : "python";
  const editor = h("textarea", { class: "editor", spellcheck: "false", autocapitalize: "off", autocomplete: "off", wrap: "off", maxlength: 20000, "aria-label": "Your code", value: keep(language), oninput: () => keep(language, editor.value) });
  editor.addEventListener("keydown", (e) => {                             // Tab indents. Escape, then Tab, leaves the box
    if (e.key === "Tab" && !e.shiftKey && !editor.leaving) { e.preventDefault(); editor.setRangeText("    ", editor.selectionStart, editor.selectionEnd, "end"); keep(language, editor.value); }
    editor.leaving = e.key === "Escape";
  });
  const tutor = chat({ kind: "code", placeholder: "Ask about the code, paste an error message, or name a topic…", context: () => ({ language, code: editor.value }),
    empty: [h("p", {}, h("strong", {}, "Paste code and choose what you need, or pick a topic to learn.")), p("The AI reads code but does not run it. Run it yourself to be sure.")] });
  const need = (f) => () => { if (!editor.value.trim()) throw new Problem("Type or paste some code first."); return f(); };
  const go = (ask, shown) => button(shown, need(() => tutor.ask({ ask, shown })));
  const topics = h("div", { class: "row" });
  const draw = () => topics.replaceChildren(...TOPICS[language].map((t) => h("span", { class: "topic" }, button(t, () => tutor.ask({ ask: "learn", question: t, code: "" }), "plain small"))));
  const exercise = h("input", { type: "text", maxlength: 200, placeholder: "Topic for an exercise, such as loops", "aria-label": "Topic for an exercise" });
  draw();
  ui.onLeave(() => tutor.stop());
  ui.show(h("div", { class: "row between" }, h("h1", {}, "Code"), choices("language", LANGUAGE, { value: language, label: "Language", onchange: (v) => { keep(language, editor.value); language = v; keep("language", v); editor.value = keep(v); tutor.fresh(); draw(); } })),
    h("div", { class: "code-page" }, h("div", { class: "stack" }, editor,
      h("div", { class: "row" }, go("explain", "Explain it"), go("hint", "Give me a hint"), go("bug", "Find the problem"), go("review", "Review it"), button("Explain an error", () => { tutor.setQuestion("The error says: "); toast("Paste the error message, then press Ask."); })),
      h("h2", {}, "Learn a topic"), topics, h("form", { class: "row", onsubmit: (e) => { e.preventDefault(); if (exercise.value.trim()) tutor.ask({ ask: "exercise", question: exercise.value, code: "" }); } }, exercise, h("button", { class: "plain" }, "Set me an exercise"))),
      h("aside", { class: "tutor" }, h("div", { class: "row between panel-head" }, h("h2", {}, "Tutor"), h("span", { class: "row" }, button("Earlier", () => tutor.history(), "link small"), button("New", () => tutor.fresh(), "link small"))), tutor.root)));
}
