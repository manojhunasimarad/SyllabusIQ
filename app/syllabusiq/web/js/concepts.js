import { stream } from "./chat.js";
import { h, get, post, del, p, button, link, enc, act, toast, maths, solution, choices, chosen, evidence, glyph, stateTag, pageLink, day, SKILL, STATE, skillPicker, pickedSkills, Problem } from "./dom.js";

export async function concepts(ui) {
  const d = await get("/api/concepts");
  const list = h("div", { class: "stack" });
  const subjects = [...d.subjects, { id: null, name: "No subject" }];
  const draw = (text) => {
    const q = text.trim().toLowerCase();
    const hit = (c) => !q || [c.title, ...c.names].some((n) => n.toLowerCase().includes(q));
    const groups = subjects.map((s) => [s, d.concepts.filter((c) => c.subject_id === s.id && c.status === "active" && hit(c))]).filter(([s, cs]) => cs.length || (s.id && !q));
    const parked = d.concepts.filter((c) => c.status === "parked" && hit(c));
    list.replaceChildren(...groups.map(([s, cs]) => h("section", { class: "card stack" },
      h("div", { class: "row between" }, h("h2", {}, s.name), s.goal_date && h("span", { class: "soft small" }, `Date: ${day(s.goal_date)}`)),
      cs.length ? h("div", { class: "scroll" }, h("table", {}, h("tbody", {}, cs.map((c) => h("tr", {}, h("td", {}, link(c.title, `#/concepts/${enc(c.id)}`), c.links ? h("span", { class: "soft small" }, `  ${c.links} ${c.links === 1 ? "place" : "places"} to read`) : ""),
        h("td", {}, h("span", { class: "row" }, c.states.map((x) => h("span", { class: `state small ${x.state}`, title: `${SKILL[x.skill]}: ${STATE[x.state]}` }, glyph(x.state), SKILL[x.skill], h("span", { class: "skip" }, STATE[x.state])))))))))) : p("No concepts yet.", "soft"))),
      ...(parked.length ? [h("details", {}, h("summary", {}, `Put aside: ${parked.length}`), h("ul", { class: "plainlist" }, parked.map((c) => h("li", {}, link(c.title, `#/concepts/${enc(c.id)}`)))))] : []),
      ...(groups.length || parked.length ? [] : [p("No concept has that name. This searches names, not the text of your books.")]));
  };
  draw("");
  const add = h("form", { class: "stack", onsubmit: act(async () => {
    const skills = pickedSkills(add);
    if (!skills.length) throw new Problem("Choose at least one skill.");
    const r = await post("/api/concepts", { title: add.querySelector("#title").value, subject_id: Number(add.querySelector("select").value), skills });
    location.hash = `#/concepts/${enc(r.id)}`;
  }) }, h("label", { class: "field" }, h("span", {}, "Concept"), h("input", { type: "text", id: "title", maxlength: 200, required: true })),
    h("label", { class: "field" }, h("span", {}, "Subject"), h("select", {}, d.subjects.map((s) => h("option", { value: s.id }, s.name)))), skillPicker(["explain", "compute", "reason"]), h("div", {}, h("button", { class: "main" }, "Add concept")));
  ui.show(h("div", { class: "tight" }, h("h1", {}, "Concepts"), p("One dot is one answer without help. Two joined dots are two, at least a week apart.", "soft")),
    h("label", { class: "field" }, h("span", {}, "Find a concept"), h("input", { type: "text", spellcheck: "false", oninput: (e) => draw(e.target.value) })), list,
    h("div", { class: "row" }, link("Add from a book", "#/library", "button")), d.subjects.length > 0 && h("details", {}, h("summary", {}, "Add one by name"), h("div", { class: "card" }, add)),
    subjectsPanel(ui, d.subjects));
}

export function subjectsPanel(ui, subjects, open = false) {
  const row = (s) => { const f = h("form", { class: "row", onsubmit: act(async () => { await post(s ? `/api/subjects/${s.id}` : "/api/subjects", { name: f.querySelector("input[type=text]").value, goal_date: f.querySelector("input[type=date]").value || null }); await ui.again(); }) },
    h("input", { type: "text", "aria-label": "Subject name", value: s?.name ?? "", placeholder: s ? "" : "New subject, such as Optimisation", maxlength: 100, required: true, class: "grow" }),
    h("label", { class: "row small" }, "Exam or goal date", h("input", { type: "date", value: s?.goal_date ?? "" })), h("button", { class: "plain" }, s ? "Save" : "Add subject"),
    s && button("Remove", async () => { await del(`/api/subjects/${s.id}`); await ui.again(); }, "link")); return f; };
  return h("details", { open }, h("summary", {}, "Subjects and dates"), h("div", { class: "card stack" }, p("A date brings its retests forward and moves its concepts up the plan.", "soft small"), subjects.map(row), row(null)));
}

export async function concept(ui, id) {
  const [c, lib, all] = await Promise.all([get(`/api/concepts/${enc(id)}`), get("/api/library"), get("/api/concepts")]);
  ui.where.concept = id;
  const base = `/api/concepts/${enc(id)}`;
  const change = async (what, text) => { await post(base, what); if (text) toast(text); await ui.again(); };
  const files = lib.books.flatMap((b) => b.files.map((f) => ({ id: f.id, name: b.title })));
  const place = h("form", { class: "stack", onsubmit: act(async () => {
    const v = (s) => place.querySelector(s).value;
    await post(`${base}/links`, { file_id: v("select"), first_page: Number(v("#first")), last_page: Number(v("#last") || v("#first")), label: v("#label") });
    await ui.again();
  }) }, h("label", { class: "field" }, h("span", {}, "Book"), h("select", {}, files.map((f) => h("option", { value: f.id }, f.name)))),
    h("div", { class: "row" }, h("label", { class: "field" }, h("span", {}, "First PDF page"), h("input", { type: "number", id: "first", min: 1, required: true })), h("label", { class: "field" }, h("span", {}, "Last PDF page"), h("input", { type: "number", id: "last", min: 1 }))),
    h("label", { class: "field" }, h("span", {}, "What is there? (optional)"), h("input", { type: "text", id: "label", maxlength: 300 })), h("div", {}, h("button", { class: "plain" }, "Link this place")));

  ui.show(p([link("Concepts", "#/concepts"), ` · ${c.subject ?? "No subject"}`], "soft"),
    h("div", { class: "row between" }, h("h1", {}, c.title), h("div", { class: "row" }, button("Study this", async () => { await post(`/api/study/${enc(id)}/start`, { source: "list" }); location.hash = `#/study/${enc(id)}`; }, "main"),
      c.status === "parked" && button("Take it up again", () => change({ status: "active" })))),
    h("section", { class: "card stack" }, h("h2", {}, "What you have shown"), evidence(c.states),
      (c.needs.length > 0 || c.needs_text.length > 0) && p(["Needs: ", c.needs.map((n, i) => [i ? ", " : "", link(n.title, `#/concepts/${enc(n.id)}`)]), c.needs.length && c.needs_text.length ? ", " : "", c.needs_text.join(", ")]),
      c.leads_to.length > 0 && p(["Leads to: ", c.leads_to.map((n, i) => [i ? ", " : "", link(n.title, `#/concepts/${enc(n.id)}`)])])),
    h("section", { class: "card stack" }, h("h2", {}, "Where to read"),
      c.links.length ? c.links.map((l) => h("div", { class: "row between" }, h("span", {}, l.book, h("span", { class: "soft" }, `  ${l.label}`)), h("span", { class: "row" }, pageLink(l), button("Unlink", async () => { await del(`/api/links/${l.id}`); await ui.again(); }, "link")))) : p("None of your books is linked to this yet. You can still study it.", "soft"),
      c.suggested.map((x) => h("div", { class: "row" }, h("span", {}, `Suggested: ${x.label}, ${x.book}, ${x.place}`), button("Use this place", async () => { await post(`${base}/links`, { section_id: x.section_id }); await ui.again(); }))),
      files.length > 0 ? h("details", {}, h("summary", {}, "Link another place"), place) : p(link("Add a book first", "#/library"))),
    questions(ui, c, base),
    h("section", { class: "card stack" }, h("h2", {}, "Past answers"), c.attempts.length ? h("ul", { class: "list" }, c.attempts.map((a) => h("li", { class: "row between" }, h("span", {}, link(short(a.question), `#/answers/${a.id}`), h("span", { class: "soft small" }, `  ${SKILL[a.skill]}`)), h("span", { class: "small soft" }, `${OUTCOME(a)}, ${day(a.day)}`)))) : p("None yet.", "soft")),
    settingsFor(ui, c, all, change, base));
}
const short = (t) => t.length > 90 ? t.slice(0, 88).trimEnd() + "…" : t;
const OUTCOME = (a) => ({ pass: a.aided ? "Right, with help" : a.seen_before ? "Right, seen before" : "Shown", miss: a.gave_up ? "Did not know yet" : "Missed", review: "Waiting for review", ignored: "Not counted", open: "Not marked yet" })[a.outcome];

function questions(ui, c, base) {
  const q = c.questions, fresh = Object.entries(q.unused).map(([k, n]) => `${n} ${SKILL[k]}`).join(", ");
  const text = h("textarea", { spellcheck: "false", placeholder: '{"questions": [ … ]}' });
  const own = h("form", { class: "stack", onsubmit: act(async () => {
    const v = (s) => own.querySelector(s).value.trim(), skill = v("#qskill");
    const one = { skill, familiarity: v("#qfam"), question: v("#qtext"), model_answer: v("#qmodel") };
    if (skill === "compute" && v("#qanswer")) one.answer = v("#qanswer").split(/[,;\s]+/).filter(Boolean);
    else one.must_show = v("#qlines").split("\n").map((x) => x.trim()).filter(Boolean);
    await post(`${base}/questions`, { one }); toast("Question added."); await ui.again();
  }) }, h("label", { class: "field" }, h("span", {}, "Question"), h("textarea", { id: "qtext", required: true, maxlength: 4000 })),
    h("div", { class: "row" }, h("label", { class: "field" }, h("span", {}, "Skill"), h("select", { id: "qskill" }, Object.entries(SKILL).map(([k, n]) => h("option", { value: k }, n)))),
      h("label", { class: "field" }, h("span", {}, "How familiar is it?"), h("select", { id: "qfam" }, h("option", { value: "same" }, "Like the book"), h("option", { value: "changed" }, "Changed"), h("option", { value: "unfamiliar" }, "Unfamiliar")))),
    h("label", { class: "field" }, h("span", {}, "What must a right answer show? One line each"), h("textarea", { id: "qlines" })),
    h("label", { class: "field" }, h("span", {}, "Or, for Compute, the exact answer, such as 3/2, -1"), h("input", { type: "text", id: "qanswer" })),
    h("label", { class: "field" }, h("span", {}, "Model answer (optional)"), h("textarea", { id: "qmodel", maxlength: 8000 })), h("div", {}, h("button", { class: "plain" }, "Add question")));
  return h("section", { class: "card stack" }, h("h2", {}, "Questions"),
    p(q.total ? `${q.total} written for this concept, ${q.checked} checked by you.${fresh ? ` Still unused: ${fresh}.` : ""}${q.faulty ? ` ${q.faulty} withdrawn.` : ""}` : "None written for this concept yet. Until then you get general prompts, such as “explain it in your own words”, and compare with your source."),
    p("Adding questions here shows them to you early. If you can, paste a set without reading it.", "small soft"),
    c.links.length > 0 && draft(ui, c),
    h("details", {}, h("summary", {}, "Paste a set written by another AI tool"), h("div", { class: "stack" },
      p("Copy the request, paste it into the AI tool you use, then paste its whole reply here. The request holds this concept's name and key points, and nothing else from your library. Every question stays a draft until you have used it and judged it."),
      h("div", {}, button("Copy the request", async () => { const r = await get(`${base}/prompt`); await copy(r.text); })), h("label", { class: "field" }, h("span", {}, "The reply"), text),
      h("div", {}, button("Add these questions", async () => { const raw = text.value.trim().replace(/^```(?:json)?\s*/i, "").replace(/\s*```$/, ""); const r = await post(`${base}/questions`, { text: raw }); toast(`${r.added} draft ${r.added === 1 ? "question" : "questions"} added.`); await ui.again(); })))),
    h("details", {}, h("summary", {}, "Write one yourself"), own));
}
function draft(ui, c) {
  const say = h("span", { class: "soft small", role: "status" });
  return h("div", { class: "row" }, button("Write questions with my local AI", async () => {
    say.textContent = "Reading the pages…";
    try {
      let end = null;
      await stream("/api/draft-questions", { concept: c.id }, (e) => { if (e.t === "end") end = e; else if (e.seconds) say.textContent = `Writing, ${e.seconds} s…`; });
      toast(`${end.added} draft ${end.added === 1 ? "question" : "questions"} added. You will see them when you study.${end.refused ? ` ${end.refused} unusable ones were left out.` : ""}`);
      await ui.again();
    } finally { say.textContent = ""; }
  }), say);
}
export async function copy(text) {
  try { await navigator.clipboard.writeText(text); toast("Copied."); } catch {
    const t = h("textarea", { value: text }); document.body.append(t); t.select(); document.execCommand("copy"); t.remove(); toast("Copied.");
  }
}

function settingsFor(ui, c, all, change, base) {
  const others = all.concepts.filter((x) => x.id !== c.id);
  const points = h("textarea", { value: c.own_points.join("\n"), spellcheck: "false" });
  const skills = h("div", {}, skillPicker(c.skills));
  const needs = h("fieldset", {}, h("legend", {}, "What should come first?"), h("div", { class: "tight" }, others.map((o) => h("label", { class: "tick" }, h("input", { type: "checkbox", name: "need", value: o.id, checked: c.needs.some((n) => n.id === o.id) }), o.title))));
  const names = h("input", { type: "text", value: c.names.join(", "), maxlength: 600 }), title = h("input", { type: "text", value: c.title, maxlength: 200 });
  const subject = h("select", {}, all.subjects.map((s) => h("option", { value: s.id, selected: s.id === c.subject_id }, s.name)));
  return h("details", {}, h("summary", {}, "Change this concept"), h("div", { class: "card stack" },
    h("div", { class: "row" }, button("Study this next", () => change({ first: true }, "Moved to the top of your list.")), c.status === "active" && button("Put it aside", () => change({ status: "parked" }, "Put aside. Nothing is lost.")),
      c.origin === "own" && !c.attempts.length && button("Remove it", async () => { await del(base); location.hash = "#/concepts"; }, "link")),
    c.origin === "own" && h("label", { class: "field" }, h("span", {}, "Name"), title),
    h("label", { class: "field" }, h("span", {}, "Other names, separated by commas"), names), h("label", { class: "field" }, h("span", {}, "Subject"), subject),
    c.origin === "own" && h("label", { class: "field" }, h("span", {}, "Your key points, one on each line"), points), skills, others.length > 0 && others.length <= 60 && needs,
    h("div", {}, button("Save changes", async () => {
      const s = pickedSkills(skills);
      if (!s.length) throw new Problem("Choose at least one skill.");
      await change({ skills: s, names: names.value.split(",").map((x) => x.trim()).filter(Boolean), subject_id: subject.value ? Number(subject.value) : null,
        ...(others.length <= 60 ? { needs: [...needs.querySelectorAll("input:checked")].map((x) => x.value) } : {}), ...(c.origin === "own" ? { title: title.value, points: points.value.split("\n").map((x) => x.trim()).filter(Boolean) } : {}) }, "Saved.");
    }, "main"))));
}

// One past answer, with everything needed to settle it.
export async function attempt(ui, id) {
  const a = await get(`/api/attempts/${id}`);
  ui.where.concept = a.concept_id;
  if (a.outcome === "open") { location.hash = `#/study/${enc(a.concept_id)}`; return; }
  const decide = (what, text) => async () => { await post(`/api/attempts/${id}/note`, what); toast(text); await ui.again(); };
  ui.show(p([link(a.title, `#/concepts/${enc(a.concept_id)}`), ` · ${SKILL[a.skill]} · ${day(a.day)}`], "soft"), h("h1", { class: "question" }, maths(a.question)),
    h("section", { class: "card stack" }, h("div", { class: "row between" }, h("h2", {}, OUTCOME(a)), a.after.state && stateTag(a.after.state)),
      a.outcome === "review" && h("p", { class: "warn" }, a.stale ? "This question was corrected after you answered it, so your answer needs another look." : a.item_check === "unsure" ? "You were not sure that the question is sound. Check it with your book, then decide below." : "You thought your answer was also right. Check it with your book, then decide below."),
      a.note && p(`Your decision: ${{ pass: "count it as shown", miss: "count it as missed", ignore: "do not count it" }[a.note]}.`),
      p([a.confidence ? `You were ${a.confidence === "fairly" ? "fairly sure" : a.confidence}. ` : "", a.aided ? "You used help. " : "", a.seen_before ? "You had seen this question before." : ""], "soft")),
    h("section", { class: "compare" }, h("div", { class: "card stack" }, h("h2", {}, "Your answer"), h("p", { class: "reading keep" }, a.gave_up ? "You said that you did not know it yet." : a.answer)),
      h("div", { class: "card stack" }, a.gave_up && a.outcome === "miss" ? p("The answer stays hidden, so that you can still be asked this question.") : a.numeric ? [h("h2", {}, `Answer: ${a.right_answer}`), h("p", { class: "reading" }, maths(a.solution))]
        : [h("h2", {}, "What it had to show"), h("ul", { class: "reading plainlist" }, a.lines.map((x, i) => h("li", {}, maths(x), a.marked[i] && h("strong", {}, `  ${a.marked[i]}`)))), a.model_solution?.length > 0 && h("details", {}, h("summary", {}, "One way to answer it"), solution(a.model_solution))])),
    h("section", { class: "card stack" }, h("h2", {}, "Do you disagree?"), p("The original stays as it was. Your decision is kept beside it, and progress is worked out again.", "soft"),
      h("div", { class: "row" }, button("Count it as shown", decide({ decision: "pass" }, "Counted as shown.")), button("Count it as missed", decide({ decision: "miss" }, "Counted as missed.")), button("Do not count it", decide({ decision: "ignore" }, "Not counted.")), a.note && button("Undo my decision", decide({ decision: "clear" }, "Undone."), "link")),
      ["pack", "imported", "own"].includes(a.origin) && h("div", { class: "row" }, h("span", {}, "The question is:"), button("Sound", decide({ verdict: "sound" }, "Marked as sound.")), button("Faulty", decide({ verdict: "faulty" }, "Withdrawn. It will not be asked again.")))));
}
