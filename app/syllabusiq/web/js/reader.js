// The reading screen: the book in the middle, contents on the left, the tutor on the right.
import { h, get, post, del, button, p, act, toast, enc, Problem, stopwatch } from "./dom.js";
import { chat } from "./chat.js";

const wide = () => window.innerWidth >= 1250;
const remember = (k, v) => { try { v === undefined ? null : localStorage.setItem(`siq-${k}`, v); return localStorage.getItem(`siq-${k}`); } catch { return null; } };
let lib = null;
async function pdf() {
  if (!lib) {
    const core = await import("/vendor/pdfjs/pdf.min.mjs");
    globalThis.pdfjsLib = core;                                            // the viewer looks for it there
    core.GlobalWorkerOptions.workerSrc = "/vendor/pdfjs/pdf.worker.min.mjs";
    const view = await import("/vendor/pdfjs/pdf_viewer.mjs");
    if (!document.getElementById("pdf-css")) await new Promise((r) => document.head.append(h("link", { id: "pdf-css", rel: "stylesheet", href: "/vendor/pdfjs/pdf_viewer.css", onload: r, onerror: r })));
    lib = { core, view };
  }
  return lib;
}

export async function reader(ui, file, wanted) {
  const [b, { core, view }] = await Promise.all([get(`/api/read/${file}`), pdf()]);
  if (!ui.current()) return;
  if (b.course) return location.replace(`#/course/${file}${wanted ? `/${wanted}` : ""}`);
  ui.where.screen = "reader";
  let page = Number(wanted) || b.page, opened = false, marks = new Map(b.bookmarks.map((x) => [x.page, x]));
  const label = (n) => b.labels?.[n - 1] ?? null;

  // ---- the page area
  const viewer = h("div", { class: "pdfViewer" }), container = h("div", { class: "pdf-scroll", tabindex: 0, "aria-label": "Book pages" }, viewer);
  const bus = new view.EventBus(), links = new view.PDFLinkService({ eventBus: bus });
  links.externalLinkEnabled = false;                                       // nothing in a book may open a website
  const pages = new view.PDFViewer({ container, viewer, eventBus: bus, linkService: links, annotationMode: core.AnnotationMode.ENABLE, annotationEditorMode: core.AnnotationEditorType.DISABLE,
    textLayerMode: 1, maxCanvasPixels: 6e6, enableAutoLinking: false, removePageBorders: true });
  links.setViewer(pages);

  const box = h("input", { type: "text", class: "page-box", "aria-label": "Page", autocomplete: "off" }), of = h("span", { class: "soft small num" });
  const star = h("button", { type: "button", class: "tool", onclick: act(async () => { const r = await post(`/api/read/${file}/bookmark`, { page }); r.added ? marks.set(page, {}) : marks.delete(page); drawPage(); await refresh(); }) });
  let chosenSection = null;                                                 // several sections can share a page, so the one you clicked wins
  const section = () => (chosenSection && chosenSection.first_page <= page && chosenSection.last_page >= page ? chosenSection : b.sections.filter((s) => s.first_page <= page && s.last_page >= page).at(-1));
  const trouble = h("p", { class: "page-note small", hidden: true });
  const drawPage = () => {
    box.value = label(page) ?? page;
    of.textContent = `${label(page) && label(page) !== String(page) ? `PDF ${page} ` : ""}of ${pages.pagesCount || b.pages || "?"}`;
    star.textContent = marks.has(page) ? "★" : "☆";
    star.title = marks.has(page) ? "Remove the bookmark" : "Bookmark this page";
    star.setAttribute("aria-label", star.title);
    star.setAttribute("aria-pressed", marks.has(page));
    trouble.hidden = !b.bad_pages.includes(page);
    trouble.textContent = "The text of this page could not be read properly, so it can't be searched or quoted. Use “Ask about a picture” for anything here.";
    const now = section();
    for (const a of side.querySelectorAll("[data-section]")) a.toggleAttribute("aria-current", Number(a.dataset.section) === now?.id);
  };
  const goTo = (n) => { n = Math.max(1, Math.min(n, pages.pagesCount || b.pages || 1)); if (opened) pages.currentPageNumber = n; };
  box.addEventListener("change", () => { const t = box.value.trim(), by = b.labels?.lastIndexOf(t) ?? -1; const n = by >= 0 ? by + 1 : Number(t); Number.isInteger(n) && n > 0 ? goTo(n) : drawPage(); });
  box.addEventListener("focus", () => box.select());

  // ---- reading position and time. This is memory, never evidence.
  let watch = stopwatch(), saving;
  const save = (n = page) => { const seconds = Math.min(watch.seconds(), 1800); watch.stop(); watch = stopwatch(); return post(`/api/read/${file}/moved`, { page: n, zoom: String(pages.currentScaleValue ?? "page-width").slice(0, 20), seconds }).catch(() => {}); };
  bus.on("pagechanging", (e) => { if (!opened || e.pageNumber === page) return; const before = page; page = e.pageNumber; drawPage(); clearTimeout(saving); if (watch.seconds() >= 5) save(before); saving = setTimeout(() => save(), 1200); hideBar(); });
  const beat = setInterval(() => { if (!document.hidden) save(); }, 60000);
  const hidden = () => { if (document.hidden) save(); };
  document.addEventListener("visibilitychange", hidden);

  // ---- asking
  const tutor = chat({ kind: "book", placeholder: "Ask about this page…", go: (s) => { if (s.file_id !== file) { location.hash = `#/read/${s.file_id}/${s.page}`; return; } goTo(s.page); light(s.page, s.text); }, onSaved: () => refresh(),
    context: () => ({ file_id: file, page }),
    empty: [h("p", {}, h("strong", {}, "Select anything in the book, then choose what you need.")), h("p", {}, "Or ask a question below. Answers come from this book's pages, with their page numbers, and everything stays on this laptop.")] });
  const chatTools = h("div", { class: "row between panel-head" }, h("h2", {}, "Tutor"), h("span", { class: "row" }, button("Test my understanding", () => askTutor({ ask: "check", shown: "Check whether I understood this page" }), "link small"), button("Earlier", () => tutor.history(file), "link small"), button("New", () => tutor.fresh(), "link small")));
  const askTutor = (x) => { showPanel("chat", true); return tutor.ask(x); };

  // ---- selecting text
  const bar = h("div", { class: "select-bar", hidden: true, role: "toolbar", "aria-label": "What to do with the selected text" });
  let picked = null;
  const hideBar = () => { bar.hidden = true; };
  const SHOWN = { explain: "Explain this", steps: "Go through it step by step", symbols: "What do the symbols mean?", example: "Give me an example", before: "What do I need to know first?" };
  const about = async (ask) => {
    const s = picked; hideBar(); getSelection()?.removeAllRanges();
    const body = { ask, shown: SHOWN[ask], selection: s.text, page: s.page };
    if (s.maths) body.picture = await crop(s.page, s.rect).catch(() => undefined);   // formulas rarely survive as text, so show them too
    tutor.fresh();
    await askTutor(body);
  };
  const noteForm = (s) => { const t = h("textarea", { rows: 3, "aria-label": "Your note" }); bar.replaceChildren(h("form", { class: "stack", onsubmit: act(async () => { if (!t.value.trim()) throw new Problem("Write something first."); await post("/api/notes", { kind: "note", text: t.value, file_id: file, page: s.page, quote: s.text.slice(0, 2000) }); hideBar(); toast("Note saved."); await refresh(); }) }, t, h("div", { class: "row" }, h("button", { class: "main" }, "Save note"), button("Cancel", hideBar)))); t.focus(); };
  const readSelection = () => {
    const sel = getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount || !container.contains(sel.anchorNode) || !container.contains(sel.focusNode)) return null;
    const text = sel.toString().replace(/\s+\n/g, "\n").trim();
    const el = (sel.getRangeAt(0).startContainer.parentElement ?? container).closest(".page");
    if (text.length < 2 || !el) return null;
    const rect = sel.getRangeAt(0).getBoundingClientRect(), frame = el.getBoundingClientRect();
    return { text, page: Number(el.dataset.pageNumber), maths: /[^\x00-\x7F\u2010-\u2026\u00C0-\u024F\uFB00-\uFB06]|[=<>^]/.test(text), rect: { x: rect.left - frame.left - 12, y: rect.top - frame.top - 10, w: rect.width + 24, h: Math.min(rect.height, frame.bottom - rect.top) + 20 }, at: rect };
  };
  const offer = () => setTimeout(() => {
    if (snipping || (!bar.hidden && bar.querySelector("textarea"))) return;
    picked = readSelection();
    if (!picked) return hideBar();
    const b1 = (text, f) => h("button", { type: "button", onmousedown: (e) => e.preventDefault(), onclick: act(f) }, text);
    bar.replaceChildren(b1("Explain", () => about("explain")), b1("Step by step", () => about("steps")), b1("Symbols", () => about("symbols")), b1("Example", () => about("example")), b1("Needed first", () => about("before")), b1("Note", () => noteForm(picked)),
      b1("Hard", async () => { await post("/api/hard", { text: picked.text.slice(0, 200), file_id: file, page: picked.page }); hideBar(); toast("Kept on your list of hard parts."); await refresh(); }));
    bar.hidden = false;
    const area = middle.getBoundingClientRect(), w = bar.offsetWidth, top = picked.at.top - area.top - bar.offsetHeight - 8;
    bar.style.left = `${Math.max(8, Math.min(picked.at.left - area.left, area.width - w - 8))}px`;
    bar.style.top = `${top > 4 ? top : Math.min(picked.at.bottom - area.top + 8, area.height - bar.offsetHeight - 8)}px`;
  }, 10);
  container.addEventListener("mouseup", offer);
  container.addEventListener("keyup", (e) => { if (e.shiftKey || e.key === "Shift") offer(); });
  container.addEventListener("mousedown", hideBar);
  container.addEventListener("scroll", () => { if (!bar.querySelector("textarea")) hideBar(); }, { passive: true });

  // ---- a picture of part of a page, for equations, diagrams and scans
  let snipping = false;
  async function crop(n, r) {
    const pv = pages.getPageView(n - 1), doc = await pages.pdfDocument.getPage(n), shown = pv.viewport.width;
    const scale0 = pv.viewport.scale, base = Math.min(2.2, Math.sqrt(480000 / Math.max(1, r.w * r.h)), 1100 / Math.max(r.w, r.h));
    const scale = scale0 * Math.max(0.5, base), k = scale / scale0;
    const x = Math.max(0, r.x), y = Math.max(0, r.y), w = Math.min(r.w, shown - x), hgt = Math.min(r.h, pv.viewport.height - y);
    const canvas = h("canvas", { width: Math.max(32, Math.round(w * k)), height: Math.max(32, Math.round(hgt * k)) });
    await doc.render({ canvas, viewport: doc.getViewport({ scale, rotation: pv.viewport.rotation, offsetX: -x * k, offsetY: -y * k }), background: "white" }).promise;
    return canvas.toDataURL("image/png").split(",")[1];
  }
  const snip = h("button", { type: "button", class: "tool wide", onclick: () => setSnip(!snipping) }, "Ask about a picture");
  const setSnip = (on) => { snipping = on; container.classList.toggle("snipping", on); snip.setAttribute("aria-pressed", on); if (on) { hideBar(); toast("Draw a box around an equation, a figure or a paragraph."); } };
  container.addEventListener("pointerdown", (e) => {
    if (!snipping || e.button) return;
    const el = e.target.closest?.(".page");
    if (!el) return;
    e.preventDefault();
    const frame = el.getBoundingClientRect(), x0 = e.clientX - frame.left, y0 = e.clientY - frame.top, shape = h("div", { class: "snip-box" });
    el.append(shape);
    let r = null;
    const move = (m) => { const x1 = Math.max(0, Math.min(m.clientX - frame.left, frame.width)), y1 = Math.max(0, Math.min(m.clientY - frame.top, frame.height)); r = { x: Math.min(x0, x1), y: Math.min(y0, y1), w: Math.abs(x1 - x0), h: Math.abs(y1 - y0) }; Object.assign(shape.style, { left: `${r.x}px`, top: `${r.y}px`, width: `${r.w}px`, height: `${r.h}px` }); };
    const up = act(async () => {
      removeEventListener("pointermove", move); removeEventListener("pointerup", up); shape.remove(); setSnip(false);
      if (!r || r.w < 12 || r.h < 12) return;
      const n = Number(el.dataset.pageNumber), picture = await crop(n, r);
      tutor.fresh();
      await askTutor({ ask: "picture", shown: "Explain this part of the page", page: n, picture });
    });
    addEventListener("pointermove", move); addEventListener("pointerup", up);
  });

  // ---- left: contents, search, notes
  const side = h("aside", { class: "side", "aria-label": "Contents, search and notes" }), contents = h("div", {}), finder = h("div", { hidden: true }), notes = h("div", { hidden: true });
  const tabs = { contents: ["Contents", contents], search: ["Search", finder], notes: ["Notes", notes] };
  const tabBar = h("div", { class: "tabs", role: "tablist" }, Object.entries(tabs).map(([k, [t]]) => h("button", { type: "button", role: "tab", "data-tab": k, onclick: () => showTab(k) }, t)));
  const showTab = (k) => { for (const [n, [, el]] of Object.entries(tabs)) el.hidden = n !== k; for (const t of tabBar.children) t.setAttribute("aria-selected", t.dataset.tab === k); if (k === "search") query.focus(); };
  side.append(tabBar, contents, finder, notes);
  contents.append(b.sections.length ? h("ul", { class: "toc" }, b.sections.map((s) => h("li", {}, h("button", { type: "button", class: `l${Math.min(4, s.level)}`, "data-section": s.id, onclick: () => { chosenSection = s; goTo(s.first_page); drawPage(); if (!wide()) showPanel("side", false); } }, h("span", {}, s.title), h("span", { class: "soft num" }, label(s.first_page) ?? s.first_page))))) : p("This book has no contents list.", "soft"));
  const query = h("input", { type: "text", placeholder: "Find in this book", "aria-label": "Find in this book", spellcheck: "false", maxlength: 300 }), hits = h("div", { class: "stack", "aria-live": "polite" });
  finder.append(h("form", { class: "row", onsubmit: act(async () => {
    const r = await get(`/api/find?file=${file}&q=${enc(query.value)}`);
    hits.replaceChildren(...(r.results.length ? r.results.map((x) => h("button", { type: "button", class: "hit", onclick: () => { goTo(x.page); light(x.page, query.value, true); } }, h("strong", {}, x.place ? `p. ${x.place}` : `PDF ${x.page}`), h("span", {}, x.text))) : [p(r.status?.status === "ready" ? "Nothing found. Try another word." : r.status?.message || "Nothing found.", "soft")]));
  }) }, query, h("button", { class: "plain" }, "Find")), hits);
  function drawNotes() {
    const at = (n) => button(n ? (label(n) ? `p. ${label(n)}` : `PDF ${n}`) : "No page", () => goTo(n), "link");
    const t = h("textarea", { rows: 3, "aria-label": "New note", placeholder: "A note on this page" });
    notes.replaceChildren(h("form", { class: "tight", onsubmit: act(async () => { if (!t.value.trim()) return; await post("/api/notes", { kind: "note", text: t.value, file_id: file, page }); await refresh(); }) }, t, h("div", {}, h("button", { class: "plain" }, "Add note"))),
      ...(b.hard.length ? [h("h3", {}, "Still hard"), h("ul", { class: "list" }, b.hard.map((x) => h("li", { class: "note" }, at(x.page), p(x.text), button("Clear to me now", async () => { await post(`/api/hard/${x.id}/clear`); await refresh(); }, "link small"))))] : []),
      ...(b.bookmarks.length ? [h("h3", {}, "Bookmarks"), h("ul", { class: "list" }, b.bookmarks.map((x) => h("li", {}, at(x.page), x.label && ` ${x.label}`)))] : []),
      h("h3", {}, "Notes"), b.notes.length ? h("ul", { class: "list" }, b.notes.map((x) => h("li", { class: "note" }, at(x.page), x.kind === "explanation" && h("span", { class: "small soft" }, "  from the AI"), x.quote && h("blockquote", {}, x.quote.slice(0, 200)), x.text.length > 280 ? h("details", {}, h("summary", {}, x.text.slice(0, 120) + "…"), h("p", { class: "keep" }, x.text)) : h("p", { class: "keep" }, x.text),
        button("Remove", async () => { await del(`/api/notes/${x.id}`); await refresh(); }, "link small")))) : p("None yet. Select text and choose Note.", "soft"));
  }
  async function refresh() {
    const n = await get(`/api/read/${file}`).catch(() => null);
    if (!n || !ui.current()) return;
    Object.assign(b, { notes: n.notes, hard: n.hard, bookmarks: n.bookmarks, text: n.text, bad_pages: n.bad_pages });
    marks = new Map(b.bookmarks.map((x) => [x.page, x]));
    if (!notes.contains(document.activeElement) || !notes.querySelector("textarea")?.value) drawNotes();
    drawPage(); drawText();
  }

  // Shows where a source or a search result is, without changing the book.
  let wantedLight = null;
  function light(n, text, words = false) { wantedLight = { page: n, text, words }; paintLight(); }
  function paintLight() {
    if (!wantedLight) return;
    const layer = viewer.querySelector(`.page[data-page-number="${wantedLight.page}"] .textLayer`);
    if (!layer?.childElementCount) return;
    const spans = [...layer.querySelectorAll("span")].filter((s) => s.firstChild?.nodeType === 3), clean = (t) => t.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim(), target = clean(wantedLight.text);
    const list = wantedLight.words ? target.split(" ").filter((w) => w.length > 2) : null;
    const sheet = layer.closest(".page"), frame = sheet.getBoundingClientRect();
    for (const x of viewer.querySelectorAll(".lit")) x.remove();
    const hit = spans.filter((s) => { const t = clean(s.textContent); return list ? list.some((w) => t.includes(w)) : t.length > 12 && target.includes(t); });
    for (const s of hit) {                                                  // in percent, so that it stays in place when you zoom
      const r = s.getBoundingClientRect(), pc = (a, all) => `${100 * a / all}%`, mark = h("div", { class: "lit" });
      Object.assign(mark.style, { left: pc(r.left - frame.left, frame.width), top: pc(r.top - frame.top, frame.height), width: pc(r.width, frame.width), height: pc(r.height, frame.height) });
      sheet.append(mark);
    }
    hit[0]?.scrollIntoView({ block: "center" });
    wantedLight = null;
  }
  bus.on("textlayerrendered", () => setTimeout(paintLight, 30));

  // ---- text extraction progress
  const textNote = h("p", { class: "small soft text-note", role: "status" });
  let poll;
  const drawText = () => { textNote.textContent = b.text.message; textNote.hidden = !b.text.message; clearTimeout(poll); if (["waiting", "working"].includes(b.text.status)) poll = setTimeout(refresh, 1500); };

  // ---- putting it together
  const layout = h("div", { class: "reader" });
  const toggles = {};
  const showPanel = (k, on) => { layout.classList.toggle(`with-${k}`, on); toggles[k]?.setAttribute("aria-pressed", on); remember(k, on ? "1" : "0"); if (on && !wide()) { const other = k === "side" ? "chat" : "side"; layout.classList.remove(`with-${other}`); toggles[other]?.setAttribute("aria-pressed", false); } };
  const toggle = (k, text) => (toggles[k] = h("button", { type: "button", class: "tool wide", onclick: () => showPanel(k, !layout.classList.contains(`with-${k}`)) }, text));
  const tool = (text, name, f) => h("button", { type: "button", class: "tool", title: name, "aria-label": name, onclick: f }, text);
  const zoom = (f) => () => { if (opened) { f(); save(); } };
  const test = button("Study this section", async () => {
    const s = section();
    if (!s) throw new Problem("This page belongs to no section. Add one on the book's page in the Library.");
    const full = await get(`/api/books/${b.book_id}`), subject = full.shelves[0]?.subject_id ?? full.subjects[0]?.id;
    if (!subject) throw new Problem("Give this book a subject first, in the Library.");
    const r = await post("/api/concepts/from-sections", { sections: [s.id], subject_id: subject, skills: ["explain", "compute", "reason"] });
    location.hash = `#/study/${enc([...r.made, ...r.linked][0])}`;
  }, "tool wide");
  const toolbar = h("div", { class: "reader-bar" }, toggle("side", "Contents"), h("a", { class: "book-name", href: `#/library/${b.book_id}`, title: b.title }, b.title),
    h("span", { class: "row tools" }, tool("‹", "Previous page", () => goTo(page - 1)), box, of, tool("›", "Next page", () => goTo(page + 1)), tool("−", "Smaller", zoom(() => pages.decreaseScale())), tool("+", "Larger", zoom(() => pages.increaseScale())), tool("↔", "Fit the width", zoom(() => { pages.currentScaleValue = "page-width"; })), star),
    h("span", { class: "row tools" }, snip, test, toggle("chat", "Tutor")));
  const middle = h("div", { class: "middle" }, container, bar, trouble);
  layout.append(toolbar, side, middle, h("aside", { class: "tutor" }, chatTools, tutor.root, textNote));
  ui.show(h("h1", { class: "hidden" }, b.title), layout);
  showTab("contents"); drawNotes(); drawText(); drawPage();
  showPanel("chat", remember("chat") !== "0");
  showPanel("side", wide() && remember("side") === "1");

  const task = core.getDocument({ url: `/files/${file}.pdf`, disableAutoFetch: true, disableStream: true, rangeChunkSize: 262144, wasmUrl: "/vendor/pdfjs/wasm/", standardFontDataUrl: "/vendor/pdfjs/standard_fonts/", isEvalSupported: false, enableXfa: false });
  const resize = new ResizeObserver(() => { if (opened && ["page-width", "page-fit", "auto"].includes(String(pages.currentScaleValue))) { const n = page; pages.currentScaleValue = pages.currentScaleValue; pages.currentPageNumber = n; } });
  const keys = (e) => { if (e.key === "Escape") { setSnip(false); hideBar(); } else if ((e.ctrlKey || e.metaKey) && e.key === "f") { e.preventDefault(); showPanel("side", true); showTab("search"); } };
  addEventListener("keydown", keys);
  ui.onLeave(() => { save(); tutor.stop(); clearInterval(beat); clearTimeout(poll); clearTimeout(saving); resize.disconnect(); removeEventListener("keydown", keys); document.removeEventListener("visibilitychange", hidden); pages.setDocument(null); task.destroy(); });
  bus.on("pagesinit", () => {
    opened = true;
    pages.currentScaleValue = b.zoom || "page-width";
    pages.currentPageNumber = Math.min(page, pages.pagesCount);
    page = pages.currentPageNumber;
    drawPage();
    resize.observe(container);
  });
  try {
    const doc = await task.promise;
    if (!ui.current()) return;
    pages.setDocument(doc);
    links.setDocument(doc, null);
  } catch (e) {
    if (!ui.current()) return;
    console.warn("The PDF did not open:", e?.name);
    viewer.replaceChildren(h("div", { class: "card" }, h("h2", {}, "This book did not open"), p("Its file may be missing or damaged. Add the same PDF again in the Library: your notes, links and place in it are kept.")));
  }
}
