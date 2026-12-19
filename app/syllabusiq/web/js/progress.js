import { h, get, post, p, button, link, enc, day, toast, stateTag, SKILL, Problem } from "./dom.js";
import { copy } from "./concepts.js";
import { stream } from "./chat.js";
import { rich, loadMaths } from "./rich.js";

const SURE = { guessing: "Guessing", fairly: "Fairly sure", certain: "Certain" };
const MISTAKE = { gap: "Did not know it", forgot: "Knew it once", slip: "Careless slip", misread: "Misread the question" };
const NOTE = { confusing: "Confusing", wrong: "Something is wrong", too_hard: "Too hard", too_easy: "Too easy", slow: "Takes too long", bug: "App problem", idea: "Idea", good: "This helped" };

export async function progress(ui) {
  const d = await get("/api/progress");
  const skills = ["explain", "compute", "reason", "state", "use"].filter((k) => d.concepts.some((c) => c.states.some((s) => s.skill === k)));
  const groups = [...d.subjects, { id: null, name: "No subject" }].map((s) => [s, d.concepts.filter((c) => c.subject_id === s.id)]).filter(([, cs]) => cs.length);
  const answered = d.calibration.filter((c) => c.answers), week = Object.entries(d.minutes_week).filter(([, v]) => v);
  const KINDS = { answering: "answering questions", lesson: "lessons", repair: "fixing gaps", reading: "the reading step" };
  ui.show(h("div", { class: "tight" }, h("h1", {}, "What you have shown"), p("Only answers given without help count. Reading and time never do.", "soft")),
    d.review.length > 0 && h("section", { class: "card stack" }, h("h2", {}, "Waiting for your decision"), h("ul", { class: "list" }, d.review.map((r) => h("li", {}, link(`${r.title}, ${SKILL[r.skill]}`, `#/answers/${r.id}`), h("span", { class: "soft small" }, `  ${day(r.day)}`))))),
    groups.map(([s, cs]) => h("section", { class: "card stack" }, h("h2", {}, s.name), h("div", { class: "scroll" }, h("table", {}, h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Concept"), skills.map((k) => h("th", { scope: "col" }, SKILL[k])))),
      h("tbody", {}, cs.map((c) => h("tr", {}, h("td", {}, link(c.title, `#/concepts/${enc(c.id)}`)), skills.map((k) => { const x = c.states.find((y) => y.skill === k); return h("td", {}, x ? stateTag(x.state) : h("span", { class: "soft small" }, "Not a target")); })))))))),
    d.never.length > 0 && h("section", { class: "card stack" }, h("h2", {}, "Started, but never tested"), p(d.never.map((n, i) => [i ? ", " : "", link(`${n.title}: ${SKILL[n.skill]}`, `#/study/${enc(n.id)}`)]))),
    h("section", { class: "card stack" }, h("h2", {}, "How you are doing"),
      answered.length ? h("table", {}, h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "When you were"), h("th", { scope: "col" }, "Answers"), h("th", { scope: "col" }, "Shown"))), h("tbody", {}, answered.map((c) => h("tr", {}, h("td", {}, SURE[c.confidence]), h("td", { class: "num" }, c.answers), h("td", { class: "num" }, c.passed))))) : p("Answer a few questions, and this will compare how sure you were with how it went.", "soft"),
      d.retention.tests > 0 && p(`Retests after five days or more: ${d.retention.kept} of the last ${d.retention.tests} passed.`),
      Object.keys(d.mistakes).length > 0 && p("When you missed: " + Object.entries(d.mistakes).map(([k, n]) => `${MISTAKE[k].toLowerCase()} ${n}`).join(", ") + "."),
      week.length > 0 && p("Minutes in the last seven days: " + week.map(([k, v]) => `${v} on ${KINDS[k]}`).join(", ") + ". This is effort, not progress.", "soft small")),
    h("section", { class: "card stack" }, h("h2", {}, "What the app changed because of you"), d.adapting.length ? h("ul", { class: "plainlist" }, d.adapting.map((x) => h("li", {}, x))) : p(`Nothing yet. Times adjust after three answers in a skill, and gaps between retests after ${d.retention.needed} delayed retests.`, "soft"), p("These are fixed rules that react to your results. Nothing here is machine learning.", "small soft")),
    h("section", { class: "card stack" }, h("div", { class: "row between" }, h("h2", {}, "Your notes"), button("Copy a report for Claude", async () => { const r = await get("/api/report"); await copy(r.text); })),
      p("The report holds counts, question IDs and your notes. It leaves out your answers and your books.", "small soft"),
      d.feedback.length ? h("ul", { class: "list" }, d.feedback.map((f) => h("li", { class: "row between" }, h("span", {}, h("strong", {}, NOTE[f.kind]), f.text && `: ${f.text}`, h("span", { class: "soft small" }, `  ${f.screen}, ${day(f.at)}`)), button(f.status === "open" ? "Mark as done" : "Done. Reopen", async () => { await post(`/api/feedback/${f.id}`, { status: f.status === "open" ? "done" : "open" }); await ui.again(); }, "link")))) : p("None yet. “Leave a note” is at the top of every screen.", "soft")));
}

function exam(ui, last) {
  const say = h("p", { class: "soft small", role: "status" }), out = h("div", { class: "stack" });
  const draw = (r) => r && out.replaceChildren(p(`Last check, ${day(r.at)}: ${r.passed} of ${r.of} passed with ${r.model}${r.held_out ? ` (${r.held_out.passed} of ${r.held_out.of} on questions never used to improve it)` : ""}. First word after ${r.first_word_s} s (slowest ${r.slowest_first_word_s} s), then ${r.tokens_per_s} tokens a second. Lowest free memory: ${r.free_ram_lowest_mb} MB.`),
    h("details", {}, h("summary", {}, "See every answer"), r.results.map((x) => h("div", { class: "passage" }, h("strong", {}, `${x.ok && !x.strict?.length ? "Passed" : "Look at this"}: ${x.name}`), x.why.concat(x.strict ?? []).length > 0 && p(x.why.concat(x.strict ?? []).join("; "), "small error"), rich(x.answer)))));
  draw(last);
  return [h("div", { class: "row" }, button("Check how well it teaches", async () => {
    let end = null;
    await loadMaths();
    try { await stream("/api/ai/check", {}, (e) => { if (e.t === "step") say.textContent = `${e.n} of ${e.of}: ${e.name}…`; else if (e.t === "end") end = e.report; }); } finally { say.textContent = ""; }
    draw(end);
  }), h("span", { class: "small soft" }, "Takes a few minutes. Uses an invented textbook, never yours.")), say, out];
}

async function aiSettings(ui, last) {
  const s = await get("/api/ai"), gb = (n) => `${(n / 1e9).toFixed(1)} GB`;
  const model = h("select", {}, h("option", { value: "" }, "Choose for me"), s.models.map((m) => h("option", { value: m.name, selected: m.name === s.chosen }, `${m.name}, ${gb(m.bytes)}${m.vision ? ", can see pictures" : ""}`)));
  const device = h("select", {}, [["auto", "Graphics card, or the processor if it does not fit"], ["cpu", "Processor only (slower, leaves the graphics card free)"]].map(([k, t]) => h("option", { value: k, selected: k === s.device }, t)));
  return h("section", { class: "card stack" }, h("h2", {}, "Local AI"),
    p(s.state === "ready" ? `Using ${s.model}.${s.loaded ? ` It is in memory now: ${s.loaded.mb} MB, ${s.loaded.gpu}% on the graphics card.` : " It is not in memory now."}${s.free_ram_mb ? ` Free memory: ${s.free_ram_mb} MB.` : ""}` : s.message), s.command && p(["Run this in a terminal: ", h("code", {}, s.command)]),
    s.models.length > 0 && [h("label", { class: "field" }, h("span", {}, "Model"), model), h("label", { class: "field" }, h("span", {}, "Run it on"), device),
      h("div", { class: "row" }, button("Save", async () => { await post("/api/ai", { model: model.value, device: device.value }); toast("Saved."); await ui.again(); }, "main"), s.loaded && button("Free its memory", async () => { await post("/api/ai/unload"); toast("Freed. The next answer will take longer to start."); await ui.again(); }))],
    s.can_start && h("div", {}, button("Start the local AI", async () => { await post("/api/ai/start"); await ui.again(); }, "main")),
    s.state === "ready" && exam(ui, last),
    p("Questions, answers and book pages go only to Ollama on this laptop. Cloud models are never offered.", "small soft"));
}

async function teachingSettings(ui) {
  const t = await get("/api/teaching"), review = h("div", { class: "stack" });
  const on = h("input", { type: "checkbox", checked: t.capture });
  if (t.capture) {
    const r = await get("/api/teaching/candidates");
    review.replaceChildren(...r.candidates.map((c) => {
      const text = h("textarea", { rows: 6, "aria-label": "Answer, as it will be kept" }, c.answer), ok = h("input", { type: "checkbox" });
      return h("div", { class: "passage stack" }, h("strong", {}, `${c.kind}: ${c.question}`),
        c.problems.length > 0 && h("p", { class: "small error" }, "Cannot be approved yet: " + c.problems.join(" ")),
        h("p", { class: "small soft" }, c.sources.map((x) => `${x.book}, page ${x.place ?? x.page}`).join("; ") || "No book pages."), text,
        h("label", { class: "row small" }, ok, h("span", {}, "I have read all of it and it is correct (you can edit it above first)")),
        h("div", { class: "row" }, button("Approve", async () => { await post(`/api/teaching/candidates/${c.id}`, { verdict: "approve", answer: text.value, read_and_correct: ok.checked }); toast("Approved."); await ui.again(); }, "main"), button("Reject", async () => { await post(`/api/teaching/candidates/${c.id}`, { verdict: "reject" }); await ui.again(); })));
    }), ...(r.examples.length ? [h("details", {}, h("summary", {}, `${r.examples.length} approved`), h("ul", { class: "list" }, r.examples.map((x) => h("li", { class: "row between" }, h("span", {}, `${x.kind}${x.edited ? ", your wording" : ""}, ${x.split}: ${x.question.slice(0, 80)}`), button("Take back", async () => { await del(`/api/teaching/examples/${x.id}`); await ui.again(); }, "link small")))))] : []));
  }
  return h("section", { class: "card stack" }, h("h2", {}, "Teaching examples (optional)"),
    p("Off by default. When on, an answer gets an \"Offer as a teaching example\" button. Nothing counts until you have read it here and approved it. Approved examples can be exported to a folder on this laptop to improve the local tutor's teaching style later. Your books stay in search; they are never trained into the model."),
    h("label", { class: "row" }, on, h("span", {}, "Keep teaching examples"), button("Save", async () => { await post("/api/teaching/capture", { on: on.checked }); await ui.again(); })),
    t.capture && p(`${t.candidates} waiting for your review, ${t.examples} approved (${t.train} to learn from, ${t.heldout} held back for testing). About ${t.needed_to_tune} are needed before tuning is worth trying.`, "small soft"),
    review,
    t.capture && h("div", { class: "row" }, t.examples > 0 && button("Export approved examples", async () => { const r = await post("/api/teaching/export"); toast(`Written to ${r.folder}`); }), button("Forget all of this", async () => { if (!confirm("Forget every offered and approved example? Your conversations stay.")) return; await post("/api/teaching/forget", { word: "FORGET" }); toast("Forgotten. Your conversations are untouched."); await ui.again(); }, "link")),
    p(`Private. Files stay in ${t.folder} and are never uploaded.`, "small soft"));
}

export async function settings(ui) {
  const d = await get("/api/settings"), ai = await aiSettings(ui, d.ai_check), teaching = await teachingSettings(ui);
  const minutes = h("input", { type: "number", min: 5, max: 600, value: d.daily_minutes }), word = h("input", { type: "text", autocomplete: "off", "aria-label": "Type DELETE to confirm" });
  const named = (n) => { const m = n.match(/^(\d{4}-\d\d-\d\d)_(\d\d)(\d\d)\d\d(?:_\d+)?_(.+)\.db$/); return m ? `${day(m[1])}, ${m[2]}:${m[3]}, ${{ daily: "daily", "by-hand": "made by you", "before-update": "before an update", "before-restore": "before a restore" }[m[4]] ?? m[4]}` : n; };
  const row = (b) => { const li = h("li", { class: "row between" }, h("span", {}, named(b.name), h("span", { class: "soft small num" }, `  ${Math.max(1, Math.round(b.bytes / 1024))} KB`)), button("Go back to this one", () => { li.replaceChildren(h("span", {}, "Answers given since then will be taken out. A backup of now is made first."), h("span", { class: "row" }, button("Go back", async () => { await post("/api/backups/restore", { name: b.name }); toast("Restored."); await ui.again(); }), button("Cancel", () => ui.again()))); }, "link")); return li; };
  ui.show(h("h1", {}, "Settings"), ai, teaching,
    h("section", { class: "card stack" }, h("label", { class: "field" }, h("span", {}, "Usual study time, in minutes a day"), minutes), h("div", {}, button("Save", async () => { await post("/api/settings", { daily_minutes: Number(minutes.value) }); toast("Saved."); }, "main"))),
    h("section", { class: "card stack" }, h("h2", {}, "Backups"), p("One is made each day you use the app, and the last seven are kept. They hold your answers, notes, conversations and progress, not your PDFs. They are on this laptop only, so copy an export somewhere else now and then."),
      h("div", { class: "row" }, button("Back up now", async () => { await post("/api/backups"); toast("Backed up."); await ui.again(); }), button("Export everything as a file", async () => { const e = await get("/api/export"); const a = h("a", { href: URL.createObjectURL(new Blob([JSON.stringify(e, null, 1)], { type: "application/json" })), download: `SyllabusIQ_export_${e.exported_at.slice(0, 10)}.json` }); document.body.append(a); a.click(); a.remove(); })),
      h("ul", { class: "list" }, d.backups.map(row))),
    h("section", { class: "card stack" }, h("h2", {}, "Delete everything"), p(`This removes ${d.attempts} ${d.attempts === 1 ? "answer" : "answers"}, ${d.books} ${d.books === 1 ? "book" : "books"} from this app, all notes and all backups. It cannot be undone. Your original PDFs are not touched.`), h("label", { class: "field" }, h("span", {}, "Type DELETE to confirm"), word),
      h("div", {}, button("Delete everything", async () => { if (word.value !== "DELETE") throw new Problem("Type DELETE first."); await post("/api/delete-everything", { confirm: "DELETE" }); toast("Everything was deleted."); location.hash = "#/"; }))),
    p(["Version ", d.version, ". Your data is in ", h("code", {}, d.folder)], "small soft"));
}
