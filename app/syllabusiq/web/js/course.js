// A course from a website: its map, and one lesson beside the tutor. The website stays the original, and exercises run there.
import { h, get, post, p, button, link, act, toast, enc, day, stopwatch, Problem } from "./dom.js";
import { chat } from "./chat.js";

const TAGS = new Set(["p", "h3", "h4", "ul", "ol", "li", "pre", "code", "strong", "em", "table", "thead", "tbody", "tr", "th", "td", "a", "br", "sub", "sup"]);
// Lesson text arrives as nested lists, never as HTML, so nothing in it can run.
export function lessonText(nodes) {
  return nodes.map((n) => {
    if (typeof n === "string") return n;
    if (!Array.isArray(n) || !TAGS.has(n[0])) return null;
    if (n[0] === "a") return n[1]?.href ? out(lessonText(n.slice(2)), n[1].href) : lessonText(n.slice(2));
    if (n[0] === "table") return h("div", { class: "scroll-x" }, h("table", {}, lessonText(n.slice(1))));
    return h(n[0], {}, lessonText(n.slice(1)));
  });
}
export const out = (text, href, cls) => h("a", { href, target: "_blank", rel: "noreferrer noopener", class: cls }, text);
const STATE = { done: "Studied", started: "Started", studied: "Studied", new: "Not started" };
const tag = (s) => s && h("span", { class: `mark ${s === "studied" ? "done" : s}` }, STATE[s]);

export async function getCourse(source) {
  const r = await post(`/api/courses/${source}`);
  toast(r.new || r.changed ? `${r.new} new and ${r.changed} changed ${r.new + r.changed === 1 ? "lesson" : "lessons"}. Your ticks and notes are kept.` : "Already up to date.");
  return r;
}

export async function course(ui, file) {
  const c = await get(`/api/course/${file}`);
  const row = (x) => h("li", { class: "row between" }, h("span", {}, link(x.title, `#/course/${file}/${x.id}`), x.changed && h("span", { class: "small due" }, "  changed since you studied it")), h("span", { class: "row small soft" }, x.minutes && `${x.minutes} min`, tag(x.status)));
  const plan = h("div", { class: "stack", "aria-live": "polite" });
  const target = h("select", { "aria-label": "Topic" }, c.topics.map((t) => h("option", { value: t.id }, t.title)));
  const show = act(async () => {
    const r = await get(`/api/course/${file}/path/${target.value}`);
    plan.replaceChildren(h("ol", { class: "list" }, r.path.map((t) => h("li", {}, h("div", { class: "row between" }, h("span", {}, t.lessons[0] ? link(t.title, `#/course/${file}/${t.lessons[0]}`) : t.title, t.target && h("strong", {}, "  your goal")), h("span", { class: "row small soft" }, t.hours ? `${t.hours} h` : "", tag(t.state))), !t.lessons.length && p("No lesson of its own in the course. Its summary: " + t.summary, "small soft")))));
  });
  const next = c.last && c.last.status !== "done" ? c.last : c.stages.flatMap((s) => s.lessons).find((x) => x.status !== "done");
  ui.show(p(link("Library", "#/library"), "soft"), h("div", { class: "row between" }, h("h1", {}, c.title), next && link(c.last?.id === next.id ? "Continue" : "Start the next lesson", `#/course/${file}/${next.id}`, "button main")),
    p([`${c.lessons_done} of ${c.lessons} lessons studied. `, out("Open the original website", c.home), `. Version ${c.version}, read ${day(c.fetched_at)}. `, button("Check for updates", async () => { await getCourse(c.source); await ui.again(); }, "link")], "soft"),
    h("section", { class: "card stages" }, c.stages.map((s) => h("details", { open: s.lessons.some((x) => x.id === next?.id) }, h("summary", {}, h("strong", {}, s.title), h("span", { class: "soft small" }, `  ${s.lessons.filter((x) => x.status === "done").length} of ${s.lessons.length}${s.when ? ` · ${s.when}` : ""}`)), h("ul", { class: "list" }, s.lessons.map(row))))),
    h("section", { class: "card stack" }, h("h2", {}, "What do I need before…"), p("Choose a topic to see what to learn first, in order. Topics you have studied are left out.", "soft small"), h("form", { class: "row", onsubmit: (e) => { e.preventDefault(); show(e); } }, target, h("button", { class: "plain" }, "Show the way")), plan),
    h("details", {}, h("summary", {}, "Subject, sections and removing it"), p(link("Open the details in the Library", `#/library/${c.book_id}`))));
}

export async function lesson(ui, file, id) {
  const x = await get(`/api/course/${file}/lesson/${enc(id)}`);
  if (!ui.current()) return;
  ui.where.screen = "lesson";
  if (x.id !== id) history.replaceState(null, "", `#/course/${file}/${x.id}`);
  const base = `/api/course/${file}/mark`, at = (i) => `#/course/${file}/${i}`;
  const text = h("article", { class: "lesson" }, lessonText(x.body));

  // ---- the tutor. What it explains is what you selected, or else the part of the lesson that is on screen.
  const tutor = chat({ kind: "book", placeholder: "Ask about this lesson…", context: () => ({ file_id: file, page: x.page }), go: (s) => { location.hash = s.file_id === file ? at(s.page) : `#/read/${s.file_id}/${s.page}`; },
    onSaved: () => redrawNotes(), empty: [h("p", {}, h("strong", {}, "Select anything in the lesson, then choose what you need.")), p("With nothing selected, it explains the part you are looking at.")] });
  let picked = null;
  const inside = () => { const s = getSelection(); return s && !s.isCollapsed && text.contains(s.anchorNode) && text.contains(s.focusNode) ? s.toString().trim() : ""; };
  const say = h("p", { class: "small soft", role: "status" });
  const noticed = () => { const s = inside(); if (s.length > 2) { picked = s; say.textContent = `Selected: “${s.length > 70 ? s.slice(0, 66) + "…" : s}”`; } else if (document.activeElement === document.body || text.contains(getSelection()?.anchorNode)) { picked = null; say.textContent = ""; } };
  document.addEventListener("selectionchange", noticed);
  const part = () => {
    const heads = [...text.children], top = heads.findLastIndex((e) => /^H[34]$/.test(e.tagName) && e.getBoundingClientRect().top < innerHeight * 0.45);
    const from = Math.max(0, top), to = heads.findIndex((e, i) => i > from && /^H[34]$/.test(e.tagName));
    return heads.slice(from, to < 0 ? undefined : to).map((e) => e.innerText ?? e.textContent).join("\n").slice(0, 2300);
  };
  const ask = (a, shown, mode) => button(shown, () => { const s = picked || part(); tutor.fresh(); return tutor.ask({ ask: a, shown, selection: s, ...(mode ? { mode } : {}) }); }, "plain small");
  const tools = h("div", { class: "tight" }, h("div", { class: "row" }, ask("explain", "The idea, simply", "beginner"), ask("symbols", "The mathematics"), ask("steps", "Walk through it"), ask("example", "An example"), ask("check", "Test me")), say);
  for (const pre of text.querySelectorAll("pre")) pre.after(h("div", { class: "row under-code" }, button("Walk me through this code", () => { tutor.fresh(); return tutor.ask({ ask: "steps", shown: "Walk me through this code", selection: pre.textContent }); }, "link small")));

  // ---- exercises: attempt here, with hints about your own code. They run and are checked on the website.
  const exercise = (e) => {
    const name = h("summary", {}, e.title ?? "A problem on the website", h("span", { class: "row small soft" }, e.difficulty, tag(e.status)));
    if (!e.title) return h("li", { class: "row between" }, h("span", {}, out("A problem from Open-Deep-ML", e.url), h("span", { class: "soft small" }, `  ${e.id}`)), button(e.status === "done" ? "Solved" : "I solved it", async () => { await post(base, { kind: "exercise", item: e.id, status: e.status === "done" ? "open" : "done" }); await ui.again(); }, "link small"));
    const key = `siq-ex-${e.id}`, keep = (v) => { try { if (v !== undefined) localStorage.setItem(key, v); return localStorage.getItem(key); } catch { return null; } };
    const box = h("textarea", { class: "editor", rows: 8, spellcheck: "false", autocapitalize: "off", wrap: "off", maxlength: 6000, "aria-label": `Your code for ${e.title}`, value: keep() ?? e.starter });
    box.addEventListener("input", () => { keep(box.value); if (!e.status) { e.status = "started"; post(base, { kind: "exercise", item: e.id, status: "started" }).catch(() => {}); } });
    box.addEventListener("keydown", (k) => { if (k.key === "Tab" && !k.shiftKey && !box.leaving) { k.preventDefault(); box.setRangeText("    ", box.selectionStart, box.selectionEnd, "end"); keep(box.value); } box.leaving = k.key === "Escape"; });
    let helper = null;
    const room = h("div", { class: "tutor inline" });
    const help = (a, shown) => button(shown, () => { if (box.value.trim() === e.starter.trim() && a !== "explain") throw new Problem("Try something first, even if it is wrong. Then ask."); if (!helper) { helper = chat({ kind: "code", placeholder: "Ask about your code, or paste an error…", context: () => ({ language: e.language, code: box.value, course: file, exercise: e.id }), empty: [] }); room.append(helper.root); } return helper.ask({ ask: a, shown }); });
    return h("li", {}, h("details", {}, name, h("div", { class: "stack" }, h("div", { class: "lesson small-text" }, lessonText(e.body)), box,
      h("div", { class: "row" }, help("hint", "Give me a hint"), help("bug", "Find my mistake"), help("review", "Review it"), h("button", { type: "button", class: "main", onclick: act(async () => { await navigator.clipboard.writeText(box.value).catch(() => {}); open(e.url, "_blank", "noopener,noreferrer"); toast("Your code is copied. Paste it there to run the tests."); }) }, "Copy and run it on the website")),
      button(e.status === "done" ? "Not solved after all" : "I solved it, the tests pass", async () => { await post(base, { kind: "exercise", item: e.id, status: e.status === "done" ? "open" : "done" }); await ui.again(); }, "link"), room)));
  };

  // ---- notes
  const notes = h("div", { class: "stack" });
  const redrawNotes = async () => { const n = await get(`/api/notes?file=${file}`).catch(() => null); if (!n) return; const mine = n.notes.filter((y) => y.page === x.page);
    const t = h("textarea", { rows: 3, placeholder: "In your own words…", "aria-label": "New note", value: notes.querySelector("textarea")?.value ?? "" });
    notes.replaceChildren(h("form", { class: "tight", onsubmit: act(async () => { if (!t.value.trim()) return; await post("/api/notes", { kind: "note", text: t.value, file_id: file, page: x.page, quote: picked ?? "" }); t.value = ""; await redrawNotes(); }) }, t, h("div", {}, h("button", { class: "plain" }, "Save note"))),
      mine.length > 0 && h("ul", { class: "list" }, mine.map((y) => h("li", { class: "note" }, y.quote && h("blockquote", {}, y.quote.slice(0, 200)), h("p", { class: "keep" }, y.text)))) || ""); };

  // ---- around the lesson
  const places = (list) => h("ul", { class: "list" }, list.map((b) => h("li", {}, link(`${b.book}${b.section ? `: ${b.section}` : ""}`, `#/read/${b.file_id}/${b.page}`), h("span", { class: "soft small" }, `  ${b.place ? `p. ${b.place}` : `PDF ${b.page}`}`))));
  const concept = async () => { const full = await get(`/api/course/${file}`), b = await get(`/api/books/${full.book_id}`); const r = await post("/api/concepts/from-sections", { sections: [x.section_id], subject_id: b.shelves[0]?.subject_id ?? b.subjects[0]?.id, skills: ["explain", "compute", "use"] }); location.hash = `#/study/${enc([...r.made, ...r.linked][0])}`; };
  const done = async (status) => { await post(base, { kind: "lesson", item: x.id, status, place: 0 }); if (status === "done" && x.next) location.hash = at(x.next); else await ui.again(); };
  const box = (title, ...c) => h("section", { class: "stack around" }, h("h2", {}, title), c);
  ui.show(h("div", { class: "lesson-page" }, h("div", { class: "stack" },
    h("div", { class: "row between" }, p([link(x.course, `#/course/${file}`), ` · ${x.stage}`], "soft"), out("Open on the website", x.url, "button")),
    h("h1", {}, x.title), x.first.some((t) => t.state !== "studied") && p(["Builds on: ", x.first.filter((t) => t.state !== "studied").map((t, i) => [i ? ", " : "", t.lesson ? link(t.title, at(t.lesson)) : t.title])], "soft"),
    text,
    x.exercises.length > 0 && box("Exercises", h("ul", { class: "list" }, x.exercises.map(exercise))),
    box("Your notes", notes),
    x.elsewhere.length > 0 && box("In your own books", p("Found by matching words, so check that they fit.", "small soft"), places(x.elsewhere)),
    x.papers.length > 0 && box("Original papers", h("ul", { class: "list" }, x.papers.map((y) => h("li", {}, out(y.title, y.url), h("span", { class: "soft small" }, `  ${y.who}`))))),
    x.reading.length > 0 && h("details", {}, h("summary", {}, "Read alongside"), h("ul", { class: "list" }, x.reading.map((y) => h("li", {}, y.url ? out(y.title, y.url) : y.title)))),
    h("div", { class: "row between" }, x.previous ? link("Previous", at(x.previous), "button") : h("span", {}), h("span", { class: "row" }, x.concepts[0] ? link(`Practise: ${x.concepts[0].title}`, `#/study/${enc(x.concepts[0].id)}`, "button") : button("Remember this with retests", concept), x.status === "done" ? button("Read it again", () => done("open"), "link") : button(x.next ? "Studied. Next lesson" : "Studied", () => done("done"), "main"))),
    p(`From ${x.course}, your own website. The text here is a copy for reading offline.`, "small soft")),
    h("aside", { class: "tutor" }, h("div", { class: "row between panel-head" }, h("h2", {}, "Tutor"), h("span", { class: "row" }, button("Earlier", () => tutor.history(file), "link small"), button("New", () => tutor.fresh(), "link small"))), h("div", { class: "lesson-tools" }, tools), tutor.root)));
  await redrawNotes();

  // ---- where you are, kept as a share of the lesson. This is memory, never evidence.
  const share = () => { const r = text.getBoundingClientRect(); return Math.round(1000 * Math.min(1, Math.max(0, -r.top / Math.max(1, r.height)))); };
  let watch = stopwatch(), timer = null, ready = false;
  const save = () => { const seconds = Math.min(1800, watch.seconds()); watch.stop(); watch = stopwatch(); post(`/api/read/${file}/moved`, { page: x.page, zoom: "page-width", seconds }).catch(() => {}); if (ready) post(base, { kind: "lesson", item: x.id, place: share() }).catch(() => {}); };
  const moved = () => { clearTimeout(timer); timer = setTimeout(save, 900); };
  const leaving = () => { if (document.hidden) save(); };
  setTimeout(() => { if (!ui.current()) return; if (x.place > 0.02) { const r = text.getBoundingClientRect(); scrollTo(0, scrollY + r.top + r.height * x.place); } ready = true; save(); addEventListener("scroll", moved, { passive: true }); }, 60);
  document.addEventListener("visibilitychange", leaving);
  ui.onLeave(() => { clearTimeout(timer); save(); ready = false; watch.stop(); tutor.stop(); removeEventListener("scroll", moved); document.removeEventListener("visibilitychange", leaving); document.removeEventListener("selectionchange", noticed); });
}
