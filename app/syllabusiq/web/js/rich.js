// Shows what the model wrote: headings, lists, code and mathematics. Everything is built as text nodes and elements,
// never as HTML, so nothing in an answer or a book can run.
import { h } from "./dom.js";

let katex = null, loading = null;
export function loadMaths() {
  loading ??= import("/vendor/katex/katex.mjs").then((m) => {
    document.head.append(h("link", { rel: "stylesheet", href: "/vendor/katex/katex.min.css" }));
    katex = m.default;
  }).catch(() => {});
  return loading;
}
function tex(source, display) {
  const el = h(display ? "div" : "span", { class: display ? "tex block" : "tex" });
  if (!katex) { el.textContent = source; return el; }
  try { katex.render(source, el, { displayMode: display, throwOnError: true, trust: false, strict: "ignore", maxSize: 20, maxExpand: 200 }); }
  catch { el.className += " raw"; el.textContent = source; }                 // shown as written rather than guessed at
  return el;
}

const INLINE = /(`[^`\n]+`)|\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$(?!\s)((?:\\.|[^$\n\\])+?)(?<!\s)\$(?!\d)|\*\*([^\n]+?)\*\*|(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\w)|\[(\d{1,2}(?:\s*,\s*\d{1,2})*)\]/g;
function inline(text, cite) {
  const out = [];
  let at = 0;
  for (const m of text.matchAll(INLINE)) {
    if (m.index > at) out.push(text.slice(at, m.index));
    at = m.index + m[0].length;
    if (m[1]) out.push(h("code", {}, m[1].slice(1, -1)));
    else if (m[2] ?? m[3]) out.push(tex((m[2] ?? m[3]).trim(), true));
    else if (m[4] ?? m[5]) out.push(tex((m[4] ?? m[5]).trim(), false));
    else if (m[6]) out.push(h("strong", {}, inline(m[6], cite)));
    else if (m[7]) out.push(h("em", {}, inline(m[7], cite)));
    else {
      const found = m[8].split(",").map((n) => cite?.(Number(n)));
      out.push(found.every(Boolean) ? found : m[0]);
    }
  }
  out.push(text.slice(at));
  return out;
}

const BEYOND = /^\s*(?:#{1,6}\s*)?(?:\*\*)?\s*beyond the book\s*:?\s*(?:\*\*)?\s*:?\s*(.*)$/i;

// cite(n) returns an element for a source number that exists, or nothing.
export function rich(text, cite) {
  const root = h("div", { class: "rich" });
  let into = root, list = null, para = [];
  const lines = String(text ?? "").replace(/\r/g, "").split("\n");
  const flush = () => { if (para.length) { into.append(h("p", {}, inline(para.join("\n"), cite))); para = []; } };
  const end = () => { flush(); list = null; };
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    let m;
    if ((m = line.match(/^\s*```\s*([\w+#-]*)/))) {
      end();
      const code = [];
      while (++i < lines.length && !/^\s*```\s*$/.test(lines[i])) code.push(lines[i]);
      into.append(h("pre", {}, h("code", {}, code.join("\n"))));
    } else if (/^\s*(\$\$|\\\[)\s*$/.test(line)) {
      end();
      const block = [];
      while (++i < lines.length && !/^\s*(\$\$|\\\])\s*$/.test(lines[i])) block.push(lines[i]);
      into.append(tex(block.join("\n"), true));
    } else if ((m = line.match(BEYOND))) {
      end();
      into = h("div", { class: "beyond" }, h("p", { class: "tag" }, "Not from your book"));
      root.append(into);
      if (m[1]) para.push(m[1]);
    } else if ((m = line.match(/^\s*#{1,6}\s+(.*)$/))) { end(); into.append(h("h3", {}, inline(m[1], cite))); }
    else if (/^\s*([-*_])(\s*\1){2,}\s*$/.test(line)) end();
    else if ((m = line.match(/^(\s*)(?:([-*•])|(\d{1,3})[.)])\s+(.*)$/))) {
      flush();
      const kind = m[3] ? "ol" : "ul";
      if (!list || (list.tagName.toLowerCase() !== kind && m[1].length < 2)) { list = h(kind, kind === "ol" && m[3] !== "1" ? { start: m[3] } : {}); into.append(list); }
      list.append(h("li", m[1].length >= 2 ? { class: "deeper" } : {}, inline(m[4], cite)));
    } else if (!line.trim()) { flush(); if (list && !/^\s*(?:[-*•]|\d{1,3}[.)])\s/.test(lines[i + 1] ?? "")) list = null; }
    else if (list && /^\s{2,}/.test(line)) list.lastChild.append(" ", ...inline(line.trim(), cite).flat());
    else { list = null; para.push(line); }
  }
  end();
  return root;
}
