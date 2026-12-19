import { h, get, post, del, p, button, link, act, toast, enc, Problem, skillPicker, pickedSkills } from "./dom.js";
import { subjectsPanel } from "./concepts.js";
import { getCourse } from "./course.js";

function upload(file, subject, progress) {
  return new Promise((ok, bad) => {
    const x = new XMLHttpRequest();
    x.open("POST", `/api/import?subject=${subject}`);
    x.setRequestHeader("X-SyllabusIQ", "1");
    x.setRequestHeader("X-File-Name", encodeURIComponent(file.name));
    x.setRequestHeader("Content-Type", "application/pdf");
    x.upload.onprogress = (e) => progress(e.loaded < e.total ? `Copying, ${Math.round(100 * e.loaded / e.total)}%` : "Reading the contents page…");
    x.onload = () => { let d = {}; try { d = JSON.parse(x.responseText); } catch { /* handled below */ } x.status === 200 ? ok(d) : bad(new Problem(d.error || "The book was not added.")); };
    x.onerror = () => bad(new Problem("The book was not added. Check that it is a PDF under 500 MB, and that SyllabusIQ is still running."));
    x.send(file);
  });
}

export async function library(ui) {
  const d = await get("/api/library");
  const pick = h("input", { type: "file", accept: "application/pdf,.pdf", id: "pdf" }), say = h("p", { role: "status", class: "soft" });
  const subject = h("select", {}, d.subjects.map((s) => h("option", { value: s.id }, s.name)));
  const form = h("form", { class: "stack", onsubmit: act(async () => {
    if (!pick.files.length) throw new Problem("Choose a PDF first.");
    if (!subject.value) throw new Problem("Add a subject first.");
    try {
      const r = await upload(pick.files[0], subject.value, (t) => { say.textContent = t; });
      if (r.already) toast("That book is already in your library.");
      if (r.no_reader) toast("Added. Its contents page could not be read, so type its sections yourself.");
      location.hash = r.file_id ? `#/read/${r.file_id}` : `#/library/${r.book_id}`;
    } finally { say.textContent = ""; }
  }) }, h("h2", {}, "Add a PDF"), h("label", { class: "field" }, h("span", {}, "File"), pick), h("label", { class: "field" }, h("span", {}, "Subject"), subject),
    p("A copy is kept in SyllabusIQ's own folder on this laptop. Your original is not touched.", "small soft"), h("div", { class: "row" }, h("button", { class: "main" }, "Add this book"), say));
  const shelf = (s) => d.books.filter((b) => b.shelves.some((x) => x.subject_id === s.id));
  const loose = d.books.filter((b) => !b.shelves.length);
  const row = (b, role) => h("li", { class: "row between" }, h("span", {}, link(b.title, b.files[0] ? `#/${b.course ? "course" : "read"}/${b.files[0].id}` : `#/library/${b.id}`), b.edition && `, ${b.edition}`, h("span", { class: "soft small" }, `  ${role ?? ""}`)),
    h("span", { class: "soft small num" }, b.files.map((f) => `${f.pages ?? "?"} ${b.course ? "lessons" : "pages"}${f.text_layer === "scan" ? ", scan" : ""}`).join(", "), b.files[0]?.read ? ` · ${b.files[0].read} read` : "", ` · ${b.concepts} ${b.concepts === 1 ? "concept" : "concepts"} · `, link("Sections and details", `#/library/${b.id}`)));
  ui.show(h("h1", {}, "Library"), h("section", { class: "card" }, form), (d.courses ?? []).filter((c) => !c.file_id).map((c) => h("section", { class: "card stack" }, h("div", { class: "row between" }, h("h2", {}, c.title), button("Add this course", async () => { const r = await getCourse(c.source); location.hash = `#/course/${r.file_id}`; }, "main")), p(c.about, "soft"), p(["This reads the lessons once from ", h("a", { href: c.home, target: "_blank", rel: "noreferrer noopener" }, "your website"), ", so that you can read and search them offline and ask about them. Nothing about you is sent. Exercises still run on the website."], "small soft"))),
    d.subjects.filter((s) => shelf(s).length).map((s) => h("section", { class: "card stack" }, h("h2", {}, s.name), h("ul", { class: "list" }, shelf(s).map((b) => row(b, b.shelves.find((x) => x.subject_id === s.id).role))))),
    loose.length > 0 && h("section", { class: "card stack" }, h("h2", {}, "No subject"), h("ul", { class: "list" }, loose.map((b) => row(b)))),
    !d.books.length && p("No books yet. Studying from a paper book, slides or a course? Add its topics by name on the Concepts page.", "soft"), subjectsPanel(ui, d.subjects, !d.subjects.length));
}

export async function book(ui, id) {
  const b = await get(`/api/books/${id}`);
  const f = b.files[0], rows = f?.sections ?? [];
  const subject = h("select", {}, b.subjects.map((s) => h("option", { value: s.id, selected: b.shelves.some((x) => x.subject_id === s.id) }, s.name)));
  const count = h("strong", {}, "Tick the sections you are studying");
  const ticked = () => [...list.querySelectorAll("input:checked")].map((x) => Number(x.value));
  const list = h("ul", { class: "sections", onchange: () => { const n = ticked().length; count.textContent = n ? `${n} ${n === 1 ? "section" : "sections"} ticked` : "Tick the sections you are studying"; } }, rows.map((s) =>
    h("li", {}, h("input", { type: "checkbox", value: s.id, id: `s${s.id}`, "aria-label": s.title }), h("div", { class: `l${Math.min(4, s.level)}` }, h("label", { for: `s${s.id}` }, s.title), s.concepts.map((c) => h("span", { class: "small" }, "  → ", link(c.title, `#/concepts/${enc(c.id)}`)))),
      h("a", { href: `#/read/${f.id}/${s.first_page}`, class: "small num" }, s.place.replace(/ \(.*/, "")))));
  const skills = skillPicker(["explain", "compute", "reason"]);
  const make = act(async () => {
    const sections = ticked(), k = pickedSkills(skills);
    if (!sections.length) throw new Problem("Tick at least one section.");
    if (!k.length) throw new Problem("Choose at least one skill.");
    const r = await post("/api/concepts/from-sections", { sections, subject_id: Number(subject.value), skills: k });
    toast(`${r.made.length} new ${r.made.length === 1 ? "concept" : "concepts"}.${r.linked.length ? ` ${r.linked.length} already existed, and now ${r.linked.length === 1 ? "has" : "have"} another place to read.` : ""}`);
    location.hash = r.made.length + r.linked.length === 1 ? `#/concepts/${enc([...r.made, ...r.linked][0])}` : "#/concepts";
  });
  const section = h("form", { class: "stack", onsubmit: act(async () => { const v = (q) => section.querySelector(q).value; await post(`/api/files/${f.id}/sections`, { title: v("#stitle"), first_page: Number(v("#sfirst")), last_page: Number(v("#slast") || v("#sfirst")) }); await ui.again(); }) },
    h("label", { class: "field" }, h("span", {}, "Section"), h("input", { type: "text", id: "stitle", required: true, maxlength: 300 })), h("div", { class: "row" }, h("label", { class: "field" }, h("span", {}, "First PDF page"), h("input", { type: "number", id: "sfirst", min: 1, max: f?.pages, required: true })), h("label", { class: "field" }, h("span", {}, "Last PDF page"), h("input", { type: "number", id: "slast", min: 1, max: f?.pages }))), h("div", {}, h("button", { class: "plain" }, "Add section")));
  const title = h("input", { type: "text", value: b.title, maxlength: 300 }), edition = h("input", { type: "text", value: b.edition, maxlength: 100 }), offset = h("input", { type: "number", min: 1, value: f?.label_offset ?? "" });
  const kind = h("select", {}, Object.entries({ book: "Book", notes: "Notes", paper: "Paper", other: "Other" }).map(([k, t]) => h("option", { value: k, selected: k === b.kind }, t)));
  const role = (s) => h("label", { class: "row" }, h("span", {}, s.name), h("select", { "data-subject": s.id, class: "auto" }, [["", "Not here"], ["primary", "Primary"], ["supplementary", "Supplementary"]].map(([k, t]) => h("option", { value: k, selected: (b.shelves.find((x) => x.subject_id === s.id)?.role ?? "") === k }, t))));
  const roles = h("fieldset", {}, h("legend", {}, "Subjects"), h("div", { class: "tight" }, b.subjects.map(role)));
  const sure = h("div", { class: "row" }, button("Remove this book", async () => { const n = rows.reduce((t, s) => t + s.concepts.length, 0); sure.replaceChildren(h("span", {}, `${n ? `Its ${n === 1 ? "link" : `${n} links`} will go too. ` : ""}Your answers and progress stay.`), button("Remove it", async () => { await del(`/api/books/${id}`); location.hash = "#/library"; }), button("Keep it", () => ui.again())); }, "link"));
  ui.show(p(link("Library", "#/library"), "soft"), h("div", { class: "row between" }, h("h1", {}, b.title), f && h("a", { href: `#/read/${f.id}`, class: "button main" }, "Read")),
    f?.text_layer === "scan" && p("This is a scan. It opens and links normally.", "soft"),
    rows.length ? list : p("This file has no contents list. Add the sections you need below.", "soft"),
    rows.length > 0 && h("section", { class: "dock stack" }, h("div", { class: "row between" }, count, h("button", { type: "button", class: "main", onclick: make }, "Make concepts")), h("details", {}, h("summary", {}, "Subject and skills"), h("div", { class: "stack" }, h("label", { class: "field" }, h("span", {}, "Subject"), subject), skills))),
    f && h("details", { open: !rows.length }, h("summary", {}, "Add a section by hand"), h("div", { class: "card" }, section)),
    h("details", {}, h("summary", {}, "Book details"), h("div", { class: "card stack" }, h("label", { class: "field" }, h("span", {}, "Title"), title), h("label", { class: "field" }, h("span", {}, "Edition"), edition), h("label", { class: "field" }, h("span", {}, "Kind"), kind), roles,
      h("label", { class: "field" }, h("span", {}, f?.has_labels ? "Printed page 1 is PDF page (only if the numbers shown are wrong)" : "Printed page 1 is PDF page"), offset),
      h("div", {}, button("Save details", async () => { await post(`/api/books/${id}`, { title: title.value, edition: edition.value, kind: kind.value, label_offset: offset.value ? Number(offset.value) : null, shelves: [...roles.querySelectorAll("select")].filter((x) => x.value).map((x) => ({ subject_id: Number(x.dataset.subject), role: x.value })) }); toast("Saved."); await ui.again(); }, "main")), sure)));
}
