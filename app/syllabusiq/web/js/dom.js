// Small helpers. Text always goes in as text, never as HTML, so nothing a book or a question says can run.

export function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props ?? {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else if (k === "value") el.value = v;
    else if (k === "checked") el.checked = true;
    else el.setAttribute(k, v === true ? "" : v);
  }
  add(el, children);
  return el;
}
export function add(el, children) {
  for (const c of [children].flat(Infinity)) if (c !== null && c !== undefined && c !== false) el.append(c);
  return el;
}

export class Problem extends Error {}

export async function api(method, path, body) {
  let reply;
  try {
    reply = await fetch(path, { method, headers: { "X-SyllabusIQ": "1", ...(body ? { "Content-Type": "application/json" } : {}) },
      body: body ? JSON.stringify(body) : undefined, cache: "no-store" });
  } catch { throw new Problem("SyllabusIQ is not running. Start it again with SyllabusIQ.bat. What you typed is still here."); }
  const data = await reply.json().catch(() => ({}));
  if (!reply.ok) throw new Problem(data.error || "That did not work.");
  return data;
}
export const get = (p) => api("GET", p);
export const post = (p, b = {}) => api("POST", p, b);
export const del = (p) => api("DELETE", p, {});
export const enc = encodeURIComponent;

let timer;
export function toast(text) {
  const t = document.getElementById("toast");
  t.textContent = text;
  clearTimeout(timer);
  timer = setTimeout(() => { t.textContent = ""; }, 6000);
}

// Runs an action from a button. Shows a problem where the student is looking, and never loses input.
export function act(f) {
  return async (e) => {
    e?.preventDefault?.();
    const b = e?.submitter ?? e?.currentTarget;
    const button = b instanceof HTMLButtonElement ? b : null;
    if (button) button.disabled = true;
    try { await f(e); } catch (err) {
      if (!(err instanceof Problem)) console.error(err);
      toast(err instanceof Problem ? err.message : "That did not work. Try again.");
    } finally { if (button) button.disabled = false; }
  };
}
export const button = (text, f, kind = "plain") => h("button", { type: "button", class: kind, onclick: act(f) }, text);
export const link = (text, href, cls) => h("a", { href, class: cls }, text);
export const p = (text, cls) => h("p", { class: cls }, text);

export function choices(name, options, { value, onchange, label } = {}) {
  return h("div", { class: "choices", role: "radiogroup", "aria-label": label }, Object.entries(options).map(([k, text]) =>
    h("label", {}, h("input", { type: "radio", name, value: k, checked: k === value, onchange: () => onchange?.(k) }), h("span", {}, text))));
}
export const chosen = (root, name) => root.querySelector(`input[name="${name}"]:checked`)?.value ?? null;

// Plain-text mathematics, made easier to read: B^T, x_i, lambda, sqrt(2).
const GREEK = { lambda: "λ", sigma: "σ", theta: "θ", alpha: "α", beta: "β", mu: "μ", epsilon: "ε" };
export function maths(text) {
  const out = document.createDocumentFragment();
  const tidy = String(text ?? "").replace(/(?<![A-Za-z])sqrt\(/g, "√(").replace(/<=/g, "≤").replace(/>=/g, "≥")
    .replace(/(^|[\s([,=/])-(?=[\d.A-Za-z(])/g, "$1−").replace(/ - /g, " − ")
    .replace(/(?<![A-Za-z])(lambda|sigma|theta|alpha|beta|mu|epsilon)(?![A-Za-z])/g, (m) => GREEK[m]);
  const token = /\^\(([^()]{1,20})\)|\^([-−]?\d+|[A-Za-z])(?![A-Za-z])|(?<=(?:^|[^A-Za-z])[A-Za-zλσθαβμε])_(\d+|[A-Za-z])(?![A-Za-z_])/g;
  let at = 0;
  for (const m of tidy.matchAll(token)) {
    out.append(tidy.slice(at, m.index));
    out.append(m[3] !== undefined ? h("sub", {}, m[3]) : h("sup", {}, (m[1] ?? m[2]).replace("-", "−")));
    at = m.index + m[0].length;
  }
  out.append(tidy.slice(at));
  return out;
}
export const solution = (s) => Array.isArray(s) ? h("ol", { class: "reading plainlist" }, s.map((x) => h("li", {}, maths(x)))) : h("p", { class: "reading keep" }, maths(s));

export const SKILL = { state: "State", explain: "Explain", compute: "Compute", reason: "Reason", use: "Use" };
export const SKILL_HELP = { explain: "Say it in your own words, with examples", compute: "Work out the right result", reason: "Derive, prove, handle edge cases",
  state: "Give definitions and conditions exactly", use: "Choose it, apply it, implement it" };
export const STATE = { not_tested: "Not tested", learning: "Learning", shown_once: "Shown once", holding: "Holding", slipped: "Slipped" };

// One dot is one pass. Two joined dots are two passes at least a week apart.
export function glyph(state) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  for (const [k, v] of Object.entries({ width: 30, height: 14, viewBox: "0 0 30 14", "aria-hidden": "true" })) svg.setAttribute(k, v);
  const put = (tag, o) => { const e = document.createElementNS(ns, tag); for (const [k, v] of Object.entries(o)) e.setAttribute(k, v); svg.append(e); };
  const ring = { fill: "none", stroke: "currentColor", "stroke-width": 1.75 };
  const dot = (cx, full, more = {}) => put("circle", { cx, cy: 7, r: 5, ...(full ? { fill: "currentColor" } : { ...ring, r: 4.2 }), ...more });
  if (state === "not_tested") dot(23, false, { "stroke-dasharray": "2.2 2.2" });
  if (state === "learning") { dot(23, false); put("path", { d: "M23 2.8a4.2 4.2 0 0 0 0 8.4z", fill: "currentColor" }); }
  if (state === "shown_once") dot(23, true);
  if (state === "holding") { dot(7, true); dot(23, true); put("path", { d: "M11 7h8", ...ring, "stroke-width": 2.5 }); }
  if (state === "slipped") { dot(7, true); dot(23, false); put("path", { d: "M12.5 7h2M17 7h1", ...ring }); }
  return svg;
}
export const stateTag = (state) => h("span", { class: `state ${state}` }, glyph(state), STATE[state]);

export function day(iso, { today = new Date() } = {}) {
  if (!iso) return "";
  const d = new Date(iso.slice(0, 10) + "T00:00"), t = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  const n = Math.round((d - t) / 864e5);
  if (n === 0) return "today";
  if (n === 1) return "tomorrow";
  if (n === -1) return "yesterday";
  if (n > 1 && n < 7) return d.toLocaleDateString("en-GB", { weekday: "long" });
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "long", ...(d.getFullYear() !== t.getFullYear() ? { year: "numeric" } : {}) });
}

export function evidence(states) {
  return h("div", { class: "evidence" }, states.map((s) => [
    h("strong", {}, SKILL[s.skill]), stateTag(s.state),
    h("span", { class: "small soft" }, s.due_now ? h("span", { class: "due" }, ["learning", "slipped"].includes(s.state) ? "Try again now" : "Retest due") : s.due ? (["learning", "slipped"].includes(s.state) ? "Try again " : "Retest ") + day(s.due) : "",
      s.unfamiliar ? "  Also on an unfamiliar question." : "", s.in_review ? `  ${s.in_review} waiting for review.` : ""),
  ]));
}
export const pageLink = (l, text) => h("a", { href: `/files/${l.file_id}.pdf#page=${l.first_page}`, target: "_blank", rel: "noopener", class: "button" }, text ?? `Open ${l.place}`);

// Counts seconds while the page is visible.
export function stopwatch() {
  let total = 0, from = document.hidden ? null : performance.now();
  const change = () => { if (document.hidden) { if (from !== null) total += performance.now() - from; from = null; } else from ??= performance.now(); };
  document.addEventListener("visibilitychange", change);
  return { seconds: () => Math.round((total + (from !== null ? performance.now() - from : 0)) / 1000), stop: () => document.removeEventListener("visibilitychange", change) };
}
export const skillPicker = (picked) => h("fieldset", {}, h("legend", {}, "What do you want to be able to do?"), h("div", { class: "tight" },
  ["explain", "compute", "reason", "state", "use"].map((k) => h("label", { class: "tick" }, h("input", { type: "checkbox", name: "skill", value: k, checked: picked.includes(k) }),
    h("span", {}, h("strong", {}, SKILL[k]), h("span", { class: "soft" }, "  " + SKILL_HELP[k]))))));
export const pickedSkills = (root) => [...root.querySelectorAll('input[name="skill"]:checked')].map((x) => x.value);
