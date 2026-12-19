import { h, get, post, p, button, link, day, enc } from "./dom.js";

// Where you stopped reading comes first: opening the book is the usual way in.
const reading = (t) => t.reading.length > 0 && h("section", { class: "card stack" }, h("h2", {}, "Continue reading"), t.reading.map((r, i) => h("div", { class: "row between" }, h("span", {}, h("strong", {}, r.title), h("span", { class: "soft" }, `  ${r.course ? "" : r.place ? `p. ${r.place}, ` : `page ${r.page}, `}${r.section ?? ""}`.replace(/, $/, ""))), link(i ? "Open" : "Continue", r.course ? `#/course/${r.file_id}/${r.page}` : `#/read/${r.file_id}`, i ? "button" : "button main"))));
const hard = (t) => t.hard.length > 0 && h("section", { class: "card stack" }, h("h2", {}, "You said these are still hard"), h("ul", { class: "list" }, t.hard.slice(0, 5).map((x) => h("li", { class: "row between" }, h("span", {}, x.text.length > 110 ? x.text.slice(0, 105) + "…" : x.text, x.book && h("span", { class: "soft small" }, `  ${x.book}`)), h("span", { class: "row" }, x.file_id && link("Go there", `#/read/${x.file_id}/${x.page ?? 1}`), button("Clear now", async () => { await post(`/api/hard/${x.id}/clear`); location.reload(); }, "link"))))));

const KIND = { retest: "Retest", repair: "Fix", continue: "Continue", new: "New" };
let only = null;

async function start(t, source) {
  await post(`/api/study/${enc(t.concept)}/start`, { source });
  location.hash = `#/study/${enc(t.concept)}`;
}
const task = (t, i, source) => h("li", {},
  h("div", {}, h("strong", {}, `${KIND[t.kind]}: ${t.title}`), h("span", { class: "soft num" }, `  about ${t.minutes} min`)),
  h("div", { class: "why" }, t.reason),
  i === 0 && source === "plan" ? null : h("div", { class: "go" }, button("Start", () => start(t, source === "plan" ? "plan" : "list"))));

export async function today(ui) {
  const t = await get("/api/today" + (only ? `?minutes=${only}` : ""));
  const date = new Date(t.date + "T00:00").toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" });
  const first = t.today[0];
  ui.show(
    h("div", { class: "tight" }, h("h1", {}, date),
      first && p(t.first_time ? "Start with one question. Not knowing the answer is fine: it only decides where you begin." : t.away ? "Welcome back. Here is a short way in." : `${t.today.length === 1 ? "One thing" : `${t.today.length} things`} for today, about ${t.minutes} minutes.`, "soft")),
    reading(t),
    first ? h("section", { class: "card stack" }, t.reading.length > 0 && h("h2", {}, "Practise and revise"),
      h("ol", { class: "plan" }, t.today.map((x, i) => task(x, i, "plan"))),
      h("div", { class: "row" }, button(`Start: ${first.title}`, () => start(first, "plan"), t.reading.length ? "plain" : "main"),
        only ? button(`Back to ${t.usual_minutes} minutes`, () => { only = null; return ui.again(); }, "link") : button("Only have 10 minutes?", () => { only = 10; return ui.again(); }, "link")))
      : h("section", { class: "card stack" }, h("h2", {}, "Nothing is due today"), p("Add concepts from a book, or rest. Retests come back on their own dates."), h("p", {}, link("Add from a book", "#/library", "button main"))),
    hard(t),
    !t.has_books && h("section", { class: "card stack" }, h("h2", {}, "Use your own books"),
      p("Add a PDF and start reading. Select anything you do not understand, and your local AI explains it from the book."),
      h("p", {}, link("Add a book", "#/library", "button"))),
    t.needs_review > 0 && h("p", {}, link(`${t.needs_review} ${t.needs_review === 1 ? "answer is" : "answers are"} waiting for your decision`, "#/progress")),
    t.later.length > 0 && h("details", {}, h("summary", {}, `Not today: ${t.later.length}`),
      h("ol", { class: "plan" }, t.later.map((x, i) => task(x, i, "list")))));
}
