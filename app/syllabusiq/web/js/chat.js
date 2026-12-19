// The conversation panel. Used beside a book and beside code.
import { h, get, post, del, button, p, act, toast, api, Problem } from "./dom.js";
import { rich, loadMaths } from "./rich.js";

let capture = false;                                  // "Keep teaching examples" is a switch in Settings, off until you turn it on
const MODES = { explain: "Explain", beginner: "From the beginning", maths: "With the mathematics", guide: "Guide me, no answers", exam: "For an exam" };

// Reads a streamed reply, one line of JSON at a time.
export async function stream(path, body, each, signal) {
  let reply;
  try { reply = await fetch(path, { method: "POST", headers: { "X-SyllabusIQ": "1", "Content-Type": "application/json" }, body: JSON.stringify(body), signal, cache: "no-store" }); }
  catch (e) { if (signal?.aborted) throw e; throw new Problem("SyllabusIQ is not running. Start it again with SyllabusIQ.bat."); }
  if (!reply.ok) throw new Problem((await reply.json().catch(() => ({}))).error || "That did not work.");
  const reader = reply.body.getReader(), text = new TextDecoder();
  let rest = "";
  for (;;) {
    const { done, value } = await reader.read();
    rest += done ? text.decode() : text.decode(value, { stream: true });
    const lines = rest.split("\n");
    rest = lines.pop();
    for (const line of lines) if (line) { const e = JSON.parse(line); if (e.t === "error") throw new Problem(e.v); each(e); }
    if (done) return;
  }
}

export function aiStatus(onready) {
  const box = h("div", { class: "ai-status small", role: "status" });
  const draw = async () => {
    let s;
    try { s = await get("/api/ai"); } catch { box.replaceChildren(); return null; }
    const parts = [];
    if (s.state === "ready") parts.push(h("span", {}, h("i", { class: "lamp on" }), s.loaded ? `Local AI ready${s.loaded.gpu < 50 ? ", on the processor" : ""}` : "Local AI ready. The first answer takes longer"), s.message && p(s.message, "soft"));
    else {
      parts.push(h("span", {}, h("i", { class: "lamp" }), s.message));
      if (s.command) parts.push(p(["To get it, run this in a terminal: ", h("code", {}, s.command)]));
      if (s.can_start) parts.push(button("Start the local AI", async () => { box.replaceChildren(h("span", {}, "Starting…")); try { await post("/api/ai/start"); } finally { await draw(); } }));
      else if (s.state === "off") parts.push(button("Check again", draw, "link"));
    }
    box.replaceChildren(...parts.filter(Boolean));
    onready?.(s);
    return s;
  };
  box.refresh = draw;
  draw();
  return box;
}

// kind: "book" or "code". context(): extra fields for each question. go(source): show a place in the book.
export function chat({ kind, context, go, onSaved, placeholder, conversation = null, empty }) {
  get("/api/teaching").then((t) => { capture = t.capture; }).catch(() => {});
  let id = conversation, running = null, stick = true;
  const list = h("div", { class: "messages", tabindex: 0, "aria-label": "Conversation" });
  const status = aiStatus();
  const box = h("textarea", { placeholder, maxlength: 4000, rows: 2, spellcheck: "false", "aria-label": "Your question" });
  const send = h("button", { class: "main" }, "Ask");
  const stop = h("button", { type: "button", class: "plain", hidden: true, onclick: () => running?.abort() }, "Stop");
  const mode = kind === "book" ? h("select", { class: "auto", "aria-label": "How should it teach?" }, Object.entries(MODES).map(([k, t]) => h("option", { value: k }, t))) : null;
  if (mode) { try { mode.value = localStorage.getItem("siq-mode") || "explain"; } catch { /* not kept */ } if (!mode.value) mode.value = "explain"; mode.onchange = () => { try { localStorage.setItem("siq-mode", mode.value); } catch { /* not kept */ } }; }
  const form = h("form", { class: "composer", onsubmit: (e) => { e.preventDefault(); if (box.value.trim()) ask({ question: box.value }); } }, box, h("div", { class: "row between" }, mode ?? h("span", {}), h("span", { class: "row" }, stop, send)));
  box.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); form.requestSubmit(); } });
  list.addEventListener("scroll", () => { stick = list.scrollHeight - list.scrollTop - list.clientHeight < 60; });
  const down = () => { if (stick) list.scrollTop = list.scrollHeight; };
  const blank = () => list.replaceChildren(h("div", { class: "empty soft" }, empty));

  const citer = (sources) => (n) => { const s = sources?.find((x) => x.n === n); return s && h("button", { type: "button", class: "cite", title: `${place(s)}. Show it in the book`, onclick: () => go?.(s) }, place(s, true)); };
  const place = (s, short) => (/^[a-z]\w*-\d+$/i.test(s.place ?? "") ? `lesson ${s.place}` : s.place ? `p. ${s.place}` : `PDF ${s.page}`) + (short || s.why === "here" ? "" : `, ${s.book}`);

  // The sentence the answer starts from. It is copied from the page by code, so it is always the book's own.
  const said = (f, sources) => { const s = sources?.find((x) => x.n === f.n); return h("figure", { class: "said" }, h("blockquote", {}, f.sentence), h("figcaption", { class: "small soft" }, "From the book, ", s ? h("button", { type: "button", class: "link", onclick: () => go?.(s) }, place(s)) : `PDF ${f.page}`)); };

  function mine(text, about = {}) {
    return h("div", { class: "msg you" }, about.selection && h("blockquote", {}, about.selection.length > 260 ? about.selection.slice(0, 250) + "…" : about.selection), about.picture && p("A picture from the page", "small soft"), about.code && h("details", {}, h("summary", { class: "small" }, "The code I sent"), h("pre", {}, h("code", {}, about.code))), h("p", { class: "keep" }, text));
  }
  // The finished answer, with what could be checked about it.
  function theirs(m) {
    const a = m.about, c = a.checks ?? {}, sources = a.sources ?? [];
    const warn = [];
    if (kind === "book") {
      if (c.unknown?.length) warn.push(`It names ${c.unknown.length === 1 ? "a source" : "sources"} that ${c.unknown.length === 1 ? "does" : "do"} not exist: ${c.unknown.map((n) => `[${n}]`).join(", ")}.`);
      if (c.false_quotes?.length) warn.push(`These words are in quotation marks, but are not in the passages it was given: “${c.false_quotes[0]}”.`);
      if (c.unknown_pages?.length) warn.push(`It mentions page ${c.unknown_pages.join(", ")}, which it was not shown.`);
      if (!c.cited?.length && !a.found && m.mode !== "guide" && a.ask !== "check" && m.text.length > 200) warn.push("It names no page as its source. Treat all of it as the AI's own explanation.");
    }
    for (const s of c.sums ?? []) warn.push(`The arithmetic is wrong: “${s.wrote}” should give ${s.is}. Do not rely on what follows from it.`);
    if (a.run?.cut_off) warn.push("It ran out of room. Ask it to continue.");
    const buttons = h("div", { class: "row small after" });
    const rate = (k, text, said) => button(text, async () => { await post(`/api/messages/${m.id}/rate`, { rating: k }); m.rating = k; drawButtons(); toast(said); onSaved?.(); if (k === "unclear") ask({ ask: "simpler" }); }, "link");
    const drawButtons = () => buttons.replaceChildren(...[
      button(m.saved ? "Saved" : "Save to notes", async () => {
        if (m.saved) return;
        const s = sources.find((x) => x.why === "selected") ?? sources[0], ctx = context?.() ?? {};
        await post("/api/notes", { kind: "explanation", text: m.text, file_id: s?.file_id ?? ctx.file_id ?? null, page: s?.page ?? ctx.page ?? null, quote: s?.why === "selected" ? s.text.slice(0, 2000) : "", message_id: m.id });
        m.saved = true; drawButtons(); toast("Saved to your notes."); onSaved?.();
      }, "link"),
      ...(capture && !m.offered && a.user && !a.picture ? [button("Offer as a teaching example", async () => { await post(`/api/messages/${m.id}/keep`, {}); m.offered = true; drawButtons(); toast("Offered. Review it in Settings before it counts."); }, "link")] : []),
      ...(m.rating ? [h("span", { class: "soft" }, { clear: "Marked as clear", unclear: "Kept on your list of hard parts", wrong: "Marked as wrong" }[m.rating])]
        : kind === "book" ? [rate("clear", "Clear now", "Good."), rate("unclear", "Still unclear", "Kept on your list. Trying a simpler way."), rate("wrong", "It's wrong", "Noted. Trust the book.")] : [rate("clear", "Helped", "Good."), rate("wrong", "It's wrong", "Noted.")]),
    ]);
    drawButtons();
    return h("div", { class: "msg ai" }, a.found && said(a.found, sources), rich(m.text, citer(sources)), a.stopped && p("You stopped it here.", "small soft"), a.static && p(a.static, "small soft"),
      warn.length > 0 && h("div", { class: "warn small" }, warn.map((w) => p(w))),
      sources.length > 0 && h("details", { class: "small" }, h("summary", {}, `What the book says (${sources.length} ${sources.length === 1 ? "passage" : "passages"})`),
        sources.map((s) => h("div", { class: "passage" }, h("button", { type: "button", class: "link", onclick: () => go?.(s) }, `[${s.n}] ${place(s)}`), p(s.text.length > 700 ? s.text.slice(0, 690) + "…" : s.text)))),
      buttons);
  }

  async function ask(body) {
    if (running) return;
    const extra = context?.(body) ?? {};
    const sent = { ...extra, ...body, conversation: id };
    if (mode) sent.mode = body.mode ?? mode.value;
    const shown = body.question?.trim() || body.shown || "…";
    delete sent.shown;
    if (!id) list.replaceChildren();
    const asked = mine(shown, sent), live = h("div", { class: "msg ai live" }, p("Finding the right pages…", "soft"));
    list.append(asked, live);
    stick = true; down();
    const typed = box.value;
    if (body.question) box.value = "";
    running = new AbortController();
    send.hidden = true; stop.hidden = false;
    let text = "", sources = [], found = null, drawn = 0, ended = null, queued = null;
    const draw = () => { queued = null; drawn = performance.now(); live.replaceChildren(...[found && said(found, sources), rich(text, citer(sources))].filter(Boolean)); down(); };
    try {
      await stream(kind === "book" ? "/api/ask" : "/api/code", sent, (e) => {
        if (e.t === "start") { id = e.conversation; sources = e.sources; live.replaceChildren(p(sources.length ? "Reading the page…" : "Thinking…", "soft"), e.static && p(e.static, "small soft")); }
        else if (e.t === "found") { found = e; live.replaceChildren(said(found, sources), p("Explaining it…", "soft")); down(); }
        else if (e.t === "wait" && !text && !found) live.replaceChildren(p(e.seconds > 8 ? `Waking the model up, ${e.seconds} s. The first answer takes longest.` : "Thinking…", "soft"));
        else if (e.t === "text") { text += e.v; if (/[$\\]/.test(e.v)) loadMaths(); queued ??= setTimeout(draw, Math.max(0, 90 - (performance.now() - drawn))); }
        else if (e.t === "again") { text = ""; clearTimeout(queued); queued = null; live.replaceChildren(...[found && said(found, sources), p("A sum was wrong. Working it out again…", "soft")].filter(Boolean)); }
        else if (e.t === "end") ended = e.message;
      }, running.signal);
      await loadMaths();
      if (ended) live.replaceWith(theirs(ended));
    } catch (e) {
      if (running.signal.aborted) {
        await new Promise((r) => setTimeout(r, 400));                    // the app saves what was written before it stopped
        if (id) { await open(id).catch(() => {}); } else live.replaceChildren(p("Stopped.", "soft"));
      } else {
        if (!(e instanceof Problem)) console.error(e);
        live.replaceChildren(text ? rich(text, citer(sources)) : "", h("p", { class: "error" }, e instanceof Problem ? e.message : "Something went wrong. Try again."));
        if (!box.value) box.value = typed;
      }
    } finally {
      clearTimeout(queued);
      running = null; send.hidden = false; stop.hidden = true;
      down();
      status.refresh();
      onSaved?.();
    }
  }
  async function open(n) {
    const c = await get(`/api/conversations/${n}`);
    await loadMaths();
    id = c.id;
    list.replaceChildren(...c.messages.map((m) => m.role === "you" ? mine(m.text, m.about) : theirs(m)));
    stick = true; down();
    return c;
  }
  function fresh() { running?.abort(); id = null; blank(); box.focus(); }
  async function history(file) {
    const r = await get(`/api/conversations?kind=${kind}${file ? `&file=${file}` : ""}`);
    list.replaceChildren(h("div", { class: "stack" }, h("h3", {}, "Earlier conversations"), r.conversations.length ? h("ul", { class: "list" }, r.conversations.map((c) => h("li", { class: "row between" }, h("button", { type: "button", class: "link", onclick: act(() => open(c.id)) }, c.title), button("Remove", async () => { await del(`/api/conversations/${c.id}`); if (id === c.id) id = null; await history(file); }, "link small")))) : p("None yet.", "soft"), button("Back", () => id ? open(id) : blank(), "link")));
  }
  const root = h("section", { class: "chat", "aria-label": "Local AI" }, status, list, form);
  blank();
  if (conversation) open(conversation).catch(() => blank());
  return { root, ask, fresh, history, focus: () => box.focus(), stop: () => running?.abort(), get conversation() { return id; }, setQuestion: (t) => { box.value = t; box.focus(); } };
}
