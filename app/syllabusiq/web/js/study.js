import { h, get, post, p, button, link, enc, act, toast, maths, solution, choices, chosen, SKILL, stateTag, evidence, pageLink, day, stopwatch, Problem } from "./dom.js";

const PURPOSE = { placement: "Finding your starting point", confirm: "One unfamiliar question", first: "Not tested yet", retest: "Retest", repair: "Another try", extra: "Extra practice" };
let more = false;

export async function study(ui, id) {
  const s = await get(`/api/study/${enc(id)}${more ? "?more=1" : ""}`);
  more = false;
  ui.where.concept = id;
  const screens = { question, mark: (u, x) => marking(u, x.attempt), learn, repair, done, rest: done };
  screens[s.do](ui, s);
}
const head = (s, text) => h("div", { class: "tight" }, p([h("a", { href: `#/concepts/${enc(s.concept.id)}` }, s.concept.title), text ? ` · ${text}` : ""], "soft"));
const go = (ui) => { window.scrollTo(0, 0); return ui.again().then(() => window.scrollTo(0, 0)); };
const timed = (ui, concept, kind) => { const w = stopwatch(); ui.onLeave(() => { w.stop(); const n = w.seconds(); if (n > 2) post("/api/time", { concept_id: concept, kind, seconds: Math.min(n, 7200) }).catch(() => {}); }); };

// ---------------------------------------------------------------- a question
function question(ui, s) {
  ui.where.key = s.key;
  const watch = stopwatch();
  let hints = 0, correction = false, saving;
  ui.onLeave(() => { watch.stop(); clearTimeout(saving); if (box.value !== s.draft && !sent) post("/api/draft", { key: s.key, text: box.value }).catch(() => {}); });
  let sent = false;
  const save = () => { clearTimeout(saving); saving = setTimeout(() => post("/api/draft", { key: s.key, text: box.value }).then(() => { s.draft = box.value; }).catch(() => {}), 800); };
  const box = s.numeric
    ? h("input", { type: "text", value: s.draft, autocomplete: "off", spellcheck: "false", maxlength: 400, oninput: save, "aria-describedby": "how" })
    : h("textarea", { class: "answer", value: s.draft, spellcheck: "false", maxlength: 20000, oninput: save });
  const helps = h("div", { class: "stack" });
  const problem = h("p", { class: "error", role: "alert" });
  const base = `/api/study/${enc(s.concept.id)}/answer`;
  const send = async (extra = {}) => {
    clearTimeout(saving);
    const r = await post(base, { key: s.key, purpose: s.purpose, answer: box.value, confidence: chosen(form, "sure"), hints, book_opened: form.querySelector("#book").checked, seconds: watch.seconds(), correction, ...extra });
    if (r.close) { correction = true; problem.textContent = "Close. Check your rounding, then send it once more."; box.focus(); return; }
    sent = true;
    await go(ui);
  };
  const form = h("form", { class: "stack", onsubmit: act(async () => {
    problem.textContent = "";
    if (!box.value.trim()) { problem.textContent = "Write something first, even a few words. If you worked on paper, say what you concluded."; box.focus(); return; }
    if (!chosen(form, "sure")) { problem.textContent = "Say how sure you are. It shows you later where you are over-confident."; return; }
    try { await send(); } catch (e) { if (e instanceof Problem) problem.textContent = e.message; else throw e; }
  }) },
    h("label", { class: "field" }, h("span", {}, "Your answer"), box),
    s.numeric && p("Numbers separated by commas. Use fractions, or two decimal places: 3/2, 0.67, -1", "small soft"),
    helps,
    h("fieldset", {}, h("legend", {}, "How sure are you?"), choices("sure", { guessing: "Guessing", fairly: "Fairly", certain: "Certain" })),
    h("label", { class: "tick" }, h("input", { type: "checkbox", id: "book" }), h("span", {}, "I looked at a book or notes ", h("span", { class: "soft" }, "(recorded as practice)"))),
    problem,
    h("div", { class: "row" }, h("button", { class: "main" }, "Lock my answer"),
      button("I don't know this yet", () => send({ gave_up: true, answer: box.value })),
      s.hints.length > 0 && button("Show a hint", (e) => {
        helps.append(h("p", { class: "reading warn" }, maths(s.hints[hints++])));
        if (hints === 1) helps.append(p("With a hint, this answer is practice. You will get a fresh question for evidence.", "small soft"));
        if (hints === s.hints.length) e.currentTarget?.remove();
      })));
  ui.show(head(s, `${SKILL[s.skill]} · ${PURPOSE[s.purpose]}`),
    h("section", { class: "card stack fresh" },
      h("h1", { class: "question" }, maths(s.question)),
      s.seen_before && p("You have seen this question before, so a pass counts as practice.", "warn"),
      form),
    h("div", { class: "row between small soft" }, h("span", {}, s.label), s.purpose !== "placement" && button("I need the basics first", async () => { await post(`/api/study/${enc(s.concept.id)}/path`, { choice: "basics" }); await go(ui); }, "link")),
    s.notation && h("details", {}, h("summary", {}, "What the symbols mean"), p(maths(s.notation.setting)), h("ul", { class: "plainlist" }, Object.entries(s.notation.symbols).map(([k, v]) => h("li", {}, h("strong", {}, maths(k)), ": ", maths(v))))));
  box.focus({ preventScroll: true });
}

// ---------------------------------------------------------------- comparing
const SOUND = { sound: "Yes", unsure: "Not sure", faulty: "No, it is faulty" };
const WHY = { gap: "I did not know it", forgot: "I knew it once", slip: "Careless slip", misread: "Misread the question" };

function marking(ui, a) {
  ui.where.key = null;
  const lines = a.lines.map(() => null);
  const why = h("fieldset", { hidden: true }, h("legend", {}, "What went wrong? (optional)"), choices("why", WHY));
  const missed = () => a.numeric ? a.result === "incorrect" || chosen(form, "method") === "invalid" : lines.some((v) => v && v !== "yes");
  const refresh = () => { why.hidden = !missed(); };
  const problem = h("p", { class: "error", role: "alert" });
  const form = h("form", { class: "stack", onsubmit: act(async () => {
    problem.textContent = "";
    if (!a.numeric && lines.includes(null)) { problem.textContent = "Answer every line first."; return; }
    if (a.numeric && !chosen(form, "method")) { problem.textContent = "Say whether your method was valid."; return; }
    const verdict = chosen(form, "sound");
    if (a.needs_check && !verdict) { problem.textContent = "Say whether the question itself is sound. No person has checked it yet."; return; }
    const r = await post(`/api/attempts/${a.id}/mark`, { lines: a.numeric ? null : lines, method: chosen(form, "method"), also_right: form.querySelector("#also")?.checked ?? false,
      mistake: missed() ? chosen(form, "why") : null, difficulty: chosen(form, "felt"), verdict });
    result(ui, r);
  }) },
    a.numeric
      ? h("div", { class: "stack" },
        h("h2", {}, a.result === "correct" ? `${a.answer.trim()} is correct` : `The answer is ${a.right_answer}`), p("Checked by code.", "small soft"),
        h("div", {}, h("h3", {}, "One way to do it"), a.how && h("p", { class: "reading" }, maths(a.how)), h("p", { class: "reading keep" }, maths(a.solution))),
        h("fieldset", {}, h("legend", {}, "Was your method valid?"), choices("method", a.result === "correct" ? { valid: "Yes", invalid: "No, or I guessed", unsure: "Not sure" } : { valid: "Yes, I slipped", invalid: "No", unsure: "Not sure" }, { onchange: refresh })))
      : h("div", { class: "compare" },
        h("div", { class: "stack" }, h("h2", {}, "Your answer"), h("p", { class: "reading keep" }, a.answer)),
        h("div", { class: "stack" }, h("h2", {}, "Did you show this?"),
          h("ul", { class: "lines" }, a.lines.map((text, i) => h("li", {}, h("span", { class: "reading" }, maths(text)),
            choices(`line${i}`, { yes: "Yes", partly: "Partly", no: "No" }, { label: text, onchange: (v) => { lines[i] = v; refresh(); } })))),
          p("Any wording or valid route counts.", "small soft"))),
    !a.numeric && a.model_solution && a.model_solution.length > 0 && h("details", {}, h("summary", {}, "One way to answer it"), solution(a.model_solution), a.illustration && h("p", { class: "reading" }, maths(a.illustration)),
      a.also_valid.length > 0 && [h("h3", {}, "Also valid"), h("ul", { class: "reading plainlist" }, a.also_valid.map((x) => h("li", {}, maths(x))))],
      a.not_enough && h("p", { class: "reading" }, "Not enough: ", maths(a.not_enough))),
    why,
    !a.numeric && h("label", { class: "tick" }, h("input", { type: "checkbox", id: "also" }), h("span", {}, "I think my answer is also right, though it does not match ", h("span", { class: "soft" }, "(waits for your review)"))),
    a.needs_check && h("fieldset", { class: "warn" }, h("legend", {}, "Is this question sound?"), p(a.origin === "pack" ? "AI wrote it, and no person has checked it yet. You are the first. Use your book if you doubt it." : a.written_by ? `It was written by ${a.written_by}, which makes mistakes. Compare it with your book.` : "It was pasted in and nobody has checked it yet.", "small"), h("div", {}, choices("sound", SOUND))),
    h("fieldset", {}, h("legend", {}, "How did it feel? (optional)"), choices("felt", { easy: "Too easy", right: "About right", hard: "Too hard" })),
    problem, h("div", { class: "row" }, h("button", { class: "main" }, "Save")));
  ui.show(p(`${a.title} · ${SKILL[a.skill]}`, "soft"), h("section", { class: "card stack fresh" }, h("h1", { class: "question" }, maths(a.question)), form));
}

// ---------------------------------------------------------------- the result
function verdictText(a) {
  if (a.outcome === "ignored") return ["That question is withdrawn", "It will not be asked again, and your answer counts neither way."];
  if (a.outcome === "review") return ["Waiting for your review", "It counts neither way until you settle it. You can do that from Progress."];
  if (a.outcome === "pass") {
    if (a.aided) return ["Right, with help", "That is useful practice. Evidence needs one without help."];
    if (a.seen_before) return ["Still right", "You had seen this question before, so it is recorded as practice."];
    return { holding: ["You still have this one", "Shown without help, again, at least a week later."], shown_once: ["Shown without help", "Next is a different question on another day."] }[a.after.state] ?? ["Shown", ""];
  }
  if (a.numeric && a.result === "correct") return ["Right number, but not yet a reliable method", "Let's fix the method."];
  if (a.numeric && a.method === "valid") return ["Your method works. There was a slip", "Another set of numbers will settle it."];
  if (a.after.state === "slipped") return ["This one slipped", "That is what retests are for."];
  return ["Not yet", ""];
}
function result(ui, a) {
  ui.where.key = null;
  const [title, text] = verdictText(a);
  const missed = a.outcome === "miss";
  ui.show(p(`${a.title} · ${SKILL[a.skill]}`, "soft"),
    h("section", { class: "card stack fresh" },
      h("h1", {}, missed && !a.numeric && a.marked.every((v) => v === "no") ? "Not yet" : missed && !a.numeric ? `${a.marked.filter((v) => v === "yes").length} of ${a.lines.length} shown` : title), text && p(text),
      missed && a.missed.length > 0 && h("div", {}, h("h3", {}, "Still to show"), h("ul", { class: "reading plainlist" }, a.missed.map((x) => h("li", {}, maths(x))))),
      missed && a.confidence === "certain" && p("You were certain, so this one is worth fixing first.", "warn"),
      a.after.path === "learn" && a.after.stage !== "done" && missed && p(a.purpose === "placement" ? "We'll start this concept from the beginning." : "Two misses in a row. Let's go one step back, to the lesson."),
      h("div", { class: "row" }, stateTag(a.after.state), a.after.due && h("span", { class: "soft" }, `Next check: ${day(a.after.due)}`)),
      h("div", { class: "row" }, button(missed ? (a.after.path === "learn" && a.after.stage !== "done" ? "Go to the lesson" : "Fix this now") : "Continue", () => go(ui), "main"), link("Stop here", "#/", "button"))),
    p("Everything is saved.", "small soft"));
  window.scrollTo(0, 0);
}

// ---------------------------------------------------------------- the lesson
function learn(ui, s) {
  timed(ui, s.concept.id, s.stage === "read" ? "reading" : "lesson");
  const next = (text = "Continue") => button(text, async () => { await post(`/api/study/${enc(s.concept.id)}/learned`, { stage: s.stage }); await go(ui); }, "main");
  const reveal = (text, body, after) => { const b = button(text, () => { b.replaceWith(body); after?.(); }); return b; };
  const body = {
    before: () => [h("h1", {}, "A quick look back"), p("This concept builds on a few things. Try these in your head. Nothing is marked."),
      s.checks.map((c) => h("div", { class: "tight" }, h("p", { class: "reading" }, maths(c.question)), h("div", {}, reveal("Show the answer", h("p", { class: "reading warn" }, maths(c.answer)))))),
      s.needs_text.length > 0 && p(`It uses ${s.needs_text.join(", ")}. If one of these is new, add it as its own concept.`, "small soft"), h("div", { class: "row" }, next())],
    guess: () => { const ok = next(); ok.hidden = true; return [h("h1", {}, "Try a guess"), h("p", { class: "question" }, maths(s.question)),
      h("label", { class: "field" }, h("span", {}, "Your guess"), h("input", { type: "text", spellcheck: "false" })), p("A guess is fine. It is not marked or saved.", "small soft"),
      h("div", {}, reveal("Show me", h("p", { class: "reading warn" }, maths(s.answer)), () => { ok.hidden = false; })), h("div", { class: "row" }, ok)]; },
    idea: () => [h("h1", {}, "The idea"), h("p", { class: "reading" }, maths(s.text)), s.intuition.map((x) => h("p", { class: "reading" }, maths(x))),
      h("details", {}, h("summary", {}, "The facts in full"), h("ul", { class: "reading plainlist" }, s.points.map((x) => h("li", {}, maths(x))))), p(s.written_by, "small soft"), h("div", { class: "row" }, next("Show an example"))],
    example: () => example(s, next("Continue")),
    read: () => [h("h1", {}, s.links.length ? "Read, with a purpose" : "Read about it"),
      s.links.map((l) => h("div", { class: "row" }, pageLink(l), h("span", {}, l.book, l.label ? h("span", { class: "soft" }, `  ${l.label}`) : ""))),
      s.suggested.map((x) => h("div", { class: "row" }, h("span", {}, `Suggested: ${x.label}, ${x.book}, ${x.place}`), button("Use this place", async () => { await post(`/api/concepts/${enc(s.concept.id)}/links`, { section_id: x.section_id }); await go(ui); }))),
      !s.links.length && !s.suggested.length && p(["None of your books is linked to this yet. ", link("Link a place", `#/concepts/${enc(s.concept.id)}`), s.own ? ", or read about it anywhere you like." : ". You can still carry on."]),
      h("div", {}, h("h3", {}, "Find out"), h("ul", { class: "reading plainlist" }, (s.own ? ["What problem does it solve?", "What exactly is it, and under which conditions?", "What is one example, and one case that looks similar and is not?", "Which step would you find hardest to explain?"] : s.objectives).map((x) => h("li", {}, maths(x))))),
      h("div", { class: "row" }, next(s.own ? "I've read it" : "Close the book and test me"))],
    points: () => {
      const box = h("textarea", { class: "answer", value: s.points_now.join("\n"), spellcheck: "false", placeholder: "One point on each line" });
      return [h("h1", {}, "Write down what matters"), p("Three to five key points, in your own words, one on each line. The book can stay open. Your later answers are marked against these, so make each one something you could check."),
        h("label", { class: "field" }, h("span", {}, "Key points"), box), s.links.length > 0 && h("div", { class: "row" }, s.links.map((l) => pageLink(l))),
        h("div", { class: "row" }, button("Close the book and test me", async () => {
          const points = box.value.split("\n").map((x) => x.replace(/^[-•*\d.)\s]+(?=\S)/, (m) => /^[-•*]|^\d+[.)]/.test(m) ? "" : m).trim()).filter(Boolean);
          if (!points.length) throw new Problem("Write at least one key point.");
          if (points.length > 12) throw new Problem("Keep it to 12 points or fewer. Choose what matters most.");
          await post(`/api/concepts/${enc(s.concept.id)}`, { points });
          await post(`/api/study/${enc(s.concept.id)}/learned`, { stage: "points" });
          await go(ui);
        }, "main"))];
    },
  }[s.stage]();
  ui.show(head(s, `Lesson, step ${s.number} of ${s.of}`), h("section", { class: "card stack fresh" }, body),
    h("div", { class: "row" }, button("I know this already. Test me", async () => { await post(`/api/study/${enc(s.concept.id)}/path`, { choice: "know" }); await go(ui); }, "link"), link("Stop here", "#/")));
}
function example(s, next) {
  const list = h("ol", { class: "reading plainlist" }), foot = h("div", { class: "row" });
  let n = 0;
  const item = (x) => h("li", {}, maths(x.do), h("details", {}, h("summary", { class: "small" }, "Why?"), maths(x.why)));
  const step = () => {
    if (n >= s.steps.length) return foot.replaceChildren(next);
    const x = s.steps[n++];
    if (x.leave_blank) {
      const mine = h("li", {}, h("strong", {}, "Your turn. What is the next step? Work it out on paper."));
      list.append(mine);
      foot.replaceChildren(button("Show the step", () => { mine.replaceWith(item(x)); foot.replaceChildren(button("Next step", step)); }));
    } else { list.append(item(x)); foot.replaceChildren(n >= s.steps.length ? next : button("Next step", step)); }
  };
  step();
  return [h("h1", {}, "A worked example"), h("p", { class: "question" }, maths(s.question)), list, foot];
}

// ---------------------------------------------------------------- repair
function repair(ui, s) {
  timed(ui, s.concept.id, "repair");
  const a = s.attempt, hints = s.essential.filter((e) => e.hint), box = h("div", { class: "stack" });
  let n = 0;
  const hintButton = hints.length > 0 && button("Give me a hint", (e) => { box.append(h("p", { class: "reading warn" }, maths(hints[n++].hint))); if (n === hints.length) hintButton.remove(); });
  ui.show(head(s, "Fix one thing"), h("section", { class: "card stack fresh" },
    h("h1", {}, a.gave_up ? `${SKILL[a.skill]}: let's build this up` : "What was missing"),
    h("p", { class: "reading soft" }, maths(a.question)),
    a.missed.length > 0 && h("ul", { class: "reading plainlist" }, a.missed.map((x) => h("li", {}, maths(x)))),
    a.numeric && !a.gave_up && h("p", { class: "reading" }, maths(a.solution)),
    box,
    h("div", { class: "row" }, hintButton, s.links.map((l) => pageLink(l, `Read ${l.place}`))),
    (s.essential.length > 0 || s.own_points.length > 0) && h("details", {}, h("summary", {}, "Short explanation"),
      h("ul", { class: "reading plainlist" }, s.own_points.map((x) => h("li", {}, maths(x))), s.essential.map((e) => h("li", {}, maths(e.text), e.misconception && h("p", { class: "small soft" }, "Common mistake: ", maths(e.misconception)))))),
    !a.gave_up && !a.numeric && a.model_solution && a.model_solution.length > 0 && h("details", {}, h("summary", {}, "One way to answer it"), solution(a.model_solution)),
    s.waiting_for.length > 0 && h("p", { class: "warn" }, "This may be hard because of an earlier gap: ", s.waiting_for.map((w, i) => [i ? ", " : "", link(w.title, `#/study/${enc(w.id)}`)]), "."),
    h("div", { class: "row" }, button("Close everything and try another question", async () => { await post(`/api/attempts/${a.id}/repaired`); await go(ui); }, "main"), link("Later", "#/", "button"))));
}

// ---------------------------------------------------------------- the end
function done(ui, s) {
  const names = (ks) => ks.map((k) => SKILL[k]).join(" and ");
  ui.show(head(s), h("section", { class: "card stack fresh" },
    h("h1", {}, s.shown_today.length ? `Today you showed: ${names(s.shown_today)}` : s.do === "rest" ? "Enough of this one for today" : "Nothing more to do here today"),
    s.do === "rest" && p(s.blocked.length && s.states.some((x) => s.blocked.includes(x.skill) && ["learning", "slipped"].includes(x.state)) ? `${names(s.blocked)} was missed twice today. A different question tomorrow will tell you more than a third try now.` : "Come back tomorrow for a different question."),
    evidence(s.states),
    s.never.length > 0 && p(`Never tested: ${names(s.never)}.`),
    h("div", { class: "row" }, link("Finish", "#/", "button main"), button("Another question anyway", async () => { more = true; await go(ui); }))));
}
