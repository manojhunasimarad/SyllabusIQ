// Research projects. You write first; rules keep track of what is checked and what is missing; the AI only asks questions.
import { h, get, post, del, p, button, link, act, toast, day, Problem } from "./dom.js";
import { out } from "./course.js";
import { stream } from "./chat.js";

export async function research(ui) {
  const d = await get("/api/research");
  const title = h("input", { type: "text", maxlength: 200, required: true }), idea = h("textarea", { rows: 3, maxlength: 8000 });
  const form = h("form", { class: "stack", onsubmit: act(async () => { const r = await post("/api/research", { title: title.value, idea: idea.value }); location.hash = `#/research/${r.id}`; }) }, h("h2", {}, "Start a project"),
    h("label", { class: "field" }, h("span", {}, "Working title"), title), h("label", { class: "field" }, h("span", {}, "The interest, problem, observation or paper that you start from (optional)"), idea), h("div", {}, h("button", { class: "main" }, "Start")));
  ui.show(h("h1", {}, "Research"), p("From an idea to a paper, in any field. You write first. The app keeps track of what you checked, and what is still missing.", "soft"),
    d.projects.length > 0 && h("section", { class: "card stack" }, h("h2", {}, "Your projects"), h("ul", { class: "list" }, d.projects.map((x) => h("li", { class: "row between" }, h("span", {}, link(x.title, `#/research/${x.id}`), x.status === "parked" && h("span", { class: "soft small" }, "  put aside")), h("span", { class: "soft small" }, `${x.stage_name} · ${x.findings} ${x.findings === 1 ? "finding" : "findings"} · ${day(x.last_at)}`))))),
    h("section", { class: "card" }, form));
}

export async function project(ui, id, wanted) {
  const x = await get(`/api/research/${id}`), api = `/api/research/${id}`;
  const stage = x.stages.find((s) => s.id === wanted) ?? x.stages.find((s) => s.id === x.stage);
  const chip = (t) => h("span", { class: `chip ${t}` }, x.tags[t].name), gaps = x.findings.filter((f) => f.tag === "gap");
  const steps = h("nav", { class: "steps", "aria-label": "Stages" }, x.stages.map((s) => h("a", { href: `#/research/${id}/${s.id}`, "aria-current": s.id === stage.id && "page" }, s.name, h("span", { class: "small soft" }, s.todo.length ? ` ${s.todo.length} to do` : " ✓"))));

  const questions = stage.questions.map((q) => { const t = h("textarea", { rows: 3, maxlength: 12000, value: q.answer, onchange: act(async () => { await post(`${api}/answer`, { question: q.id, text: t.value }); q.answer = t.value; toast("Saved."); }) }); return h("label", { class: "field" }, h("span", {}, q.text), t); });
  const asked = h("div", { class: "stack", "aria-live": "polite" });
  const challenge = button("Question my thinking", async () => {
    asked.replaceChildren(p("Reading your notes…", "soft"));
    let end = null;
    try { await stream("/api/research/challenge", { project: Number(id), stage: stage.id }, (e) => { if (e.t === "end") end = e; }); } catch (e) { asked.replaceChildren(); throw e; }
    asked.replaceChildren(h("div", { class: "beyond" }, h("p", { class: "tag" }, "Questions from your local AI. It has read no paper"), h("ol", {}, end.questions.map((q) => h("li", {}, q)))));
  });

  // ---- searching: catalogue and community searches open in the browser; GitHub API sends only these words
  const words = h("input", { type: "text", maxlength: 300, "aria-label": "Search words", placeholder: "Words to search for" });
  const searchButtons = (sources) => h("div", { class: "row" }, sources.map((c) => h("button", { type: "button", class: "plain small", onclick: act(async () => {
    if (!words.value.trim()) throw new Problem("Type the words first.");
    const tab = open("", "_blank"); if (tab) tab.opener = null;
    try { const r = await post(`${api}/searches`, { words: words.value, catalogue: c }); tab ? tab.location.replace(r.url) : location.assign(r.url); } catch (e) { tab?.close(); throw e; }
    const kept = words.value; await ui.again(); const again = document.querySelector('input[aria-label="Search words"]'); if (again) again.value = kept;
  }) }, c)));
  const repoWords = h("input", { type: "text", maxlength: 120, "aria-label": "GitHub repository search", placeholder: "e.g. federated learning edge aggregation" });
  const repoSort = h("select", { "aria-label": "Sort GitHub repositories" },
    h("option", { value: "stars" }, "Most stars"), h("option", { value: "updated" }, "Recent activity"), h("option", { value: "trending" }, "Star growth since last lookup"));
  const repoLicense = h("select", { "aria-label": "GitHub repository license" },
    h("option", { value: "open" }, "Recognized open-source license"), h("option", { value: "MIT" }, "MIT"), h("option", { value: "Apache-2.0" }, "Apache-2.0"),
    h("option", { value: "BSD-3-Clause" }, "BSD-3-Clause"), h("option", { value: "GPL-3.0" }, "GPL-3.0"));
  const repoResults = h("div", { class: "stack", "aria-live": "polite" });
  const showRepos = (repositories, trendAvailable, unavailable = []) => {
    const trendNote = repoSort.value === "trending"
      ? p(trendAvailable ? "Trend means net stars since the previous daily snapshot for this project; it is not GitHub's official Trending list." : "No earlier snapshot yet. This lookup establishes the baseline; repeat it on another day to measure star growth.", "small soft")
      : null;
    const rows = repositories.map((r) => {
      const license = r.license || "Not detected";
      const change = r.star_change == null ? "No earlier snapshot" : `${r.star_change > 0 ? "+" : ""}${r.star_change} stars since ${r.previous_snapshot}`;
      const save = button(x.findings.some((f) => f.tag === "lead" && f.url === r.url) ? "Lead already saved" : "Save as lead", async () => {
        await post(`${api}/findings`, { tag: "lead", title: r.full_name, url: r.url, place: "Repository page",
          text: "Public repository metadata only. Inspect the original project and the license that applies to its code and content before citing or reusing it." });
        toast("Saved as an unchecked lead."); await ui.again();
      }, "link");
      if (x.findings.some((f) => f.tag === "lead" && f.url === r.url)) save.disabled = true;
      return h("li", { class: "tight" }, h("div", { class: "row between" }, h("strong", {}, h("a", { href: r.url, target: "_blank", rel: "noopener noreferrer" }, r.full_name)),
        h("span", { class: "small" }, `${r.stars.toLocaleString()} stars · ${license}`)), r.description && p(r.description, "small"),
        p(`Last push: ${r.pushed_at ? new Date(r.pushed_at).toLocaleDateString() : "unknown"} · ${change}`, "small soft"), save);
    });
    repoResults.replaceChildren(p(`${repositories.length} public metadata result${repositories.length === 1 ? "" : "s"}. Search rankings are not a quality judgement.`, "small soft"),
      ...(trendNote ? [trendNote] : []), ...(unavailable.length ? [p(`No longer public or unavailable: ${unavailable.join(", ")}`, "small soft")] : []),
      ...(rows.length ? [h("ol", { class: "list" }, rows)] : [p("No matching public repositories. Try different words or a broader license filter.", "soft")]));
  };
  const repoSearch = button("Search public GitHub repositories", async () => {
    if (!repoWords.value.trim()) throw new Problem("Type a specific repository topic first.");
    repoResults.replaceChildren(p("Searching public repository metadata…", "soft"));
    const result = await post(`${api}/github`, { query: repoWords.value, sort: repoSort.value, license: repoLicense.value });
    showRepos(result.repositories, result.trend_available);
  }, "main");
  const starterSearch = button("Refresh the 11 repositories you shared", async () => {
    repoResults.replaceChildren(p("Refreshing public metadata…", "soft"));
    const result = await post(`${api}/github/starter-list`, { sort: repoSort.value });
    showRepos(result.repositories, result.trend_available, result.unavailable);
  });
  const github = stage.id === "search" && h("section", { class: "card stack" }, h("h2", {}, "Open-source GitHub projects"),
    p("Only the words you enter and public repository metadata go to api.github.com. The app does not send project notes, book text, or your GitHub credentials.", "small soft"),
    p(["GitHub's official weekly Trending page: ", h("a", { href: x.github_weekly_trending, target: "_blank", rel: "noopener noreferrer" }, "open in your browser")], "small"),
    h("label", { class: "field" }, h("span", {}, "Search words"), repoWords),
    h("div", { class: "row" }, h("label", { class: "field" }, h("span", {}, "Sort"), repoSort), h("label", { class: "field" }, h("span", {}, "License"), repoLicense)),
    h("div", { class: "row" }, repoSearch, starterSearch), repoResults,
    p("Star growth starts after repeated lookups. GitHub's detected license applies to repository files it classifies, not automatically to interview books, quiz text, datasets, or paid services.", "small soft"));
  const searching = stage.id === "search" && h("section", { class: "card stack" }, h("h2", {}, "Search original-source catalogues"), words,
    searchButtons(x.catalogues), p("These open in your browser for your own library access. Only the words are sent, and the search is recorded.", "small soft"),
    h("h3", {}, "Social and developer communities · discovery leads only"), searchButtons(x.discovery_sources || []),
    p("Posts and community results can suggest search terms, but are not primary research evidence. Search is opened in your browser; nothing is scraped.", "small soft"),
    x.searches.length > 0 && h("ul", { class: "list" }, x.searches.map((s) => { const t = h("input", { type: "text", maxlength: 1000, value: s.outcome, placeholder: "What did it find? “Nothing” counts too", "aria-label": `What ${s.catalogue} found for ${s.words}`, onchange: act(async () => { await post(`${api}/searches/${s.id}`, { outcome: t.value }); toast("Saved."); }) }); return h("li", { class: "tight" }, h("span", {}, h("strong", {}, s.words), h("span", { class: "soft small" }, `  ${s.catalogue}, ${day(s.at)}`)), t); })));

  // ---- findings
  const editor = (f = null, first = stage.tags[0]) => {
    const v = (k) => f?.[k] ?? "", field = (k, text, more = {}) => h("label", { class: "field" }, h("span", {}, text), h("input", { type: "text", name: k, value: v(k), maxlength: 500, ...more }));
    const dt = (k, text) => h("label", { class: "field" }, h("span", {}, text), h("input", { type: "text", name: `d-${k}`, value: f?.details?.[k] ?? "", maxlength: 1500 }));
    const kind = h("select", { name: "tag" }, Object.entries(x.tags).map(([k, t]) => h("option", { value: k, selected: k === (f?.tag ?? first) }, t.name)));
    const about = h("p", { class: "small soft" }), source = h("div", { class: "stack" }), extra = h("div", { class: "stack" }), read = h("input", { type: "checkbox", name: "read", checked: !!f?.read_on });
    const gap = h("select", { name: "about" }, h("option", { value: "" }, "Not about a gap"), gaps.filter((g) => g.id !== f?.id).map((g) => h("option", { value: g.id, selected: g.id === f?.about_id }, g.text.slice(0, 70)))), stands = h("select", { name: "stands" }, [["for", "Speaks for it"], ["against", "Speaks against it"]].map(([k, t]) => h("option", { value: k, selected: k === f?.stands }, t)));
    source.append(field("title", "Title"), h("div", { class: "row" }, field("authors", "Authors (as printed; separate with ;)"), field("year", "Year", { maxlength: 10 }), field("venue", "Journal or conference")), h("div", { class: "row" }, field("url", "Link to the original", { placeholder: "address of the paper or DOI page" }), field("place", "Where in it", { placeholder: "section 3, table 2" })));
    const tick = h("label", { class: "tick" }, read, h("span", {}));
    const draw = () => { const t = kind.value; about.textContent = x.tags[t].about; tick.lastChild.textContent = ["venue", "cost"].includes(t) ? "I read this on the official page today" : "I opened the original and found this there"; tick.hidden = !["verified", "metric", "venue", "cost", "conflict"].includes(t); source.hidden = t === "blocker"; gapRow.hidden = !gaps.length || ["gap", "blocker", "venue", "cost"].includes(t);
      extra.replaceChildren(...(t === "verified" ? [h("div", { class: "row" }, dt("method", "Method"), dt("data", "Data")), h("div", { class: "row" }, dt("result", "Result"), dt("limits", "Limits"))] : t === "blocker" ? [h("div", { class: "row" }, dt("affects", "Which task does it stop?"), dt("severity", "How bad is it?")), h("div", { class: "row" }, dt("alternatives", "What else could you do?"), dt("cost", "What would it cost?"))] : t === "venue" ? [h("div", { class: "row" }, dt("deadline", "Deadline"), dt("cost", "Fees"))] : [])); };
    const gapRow = h("div", { class: "row" }, gap, stands), text = h("textarea", { name: "text", rows: 3, maxlength: 4000, required: true, value: v("text") });
    kind.onchange = draw;
    const form = h("form", { class: "stack", onsubmit: act(async () => {
      const g = (n) => form.querySelector(`[name="${n}"]`)?.value ?? "", details = Object.fromEntries([...form.querySelectorAll('[name^="d-"]')].map((e) => [e.name.slice(2), e.value]));
      const same = read.checked && f?.read_on && g("url") === f.url;                 // ticking it again for another link means today
      await post(f ? `${api}/findings/${f.id}` : `${api}/findings`, { tag: kind.value, text: text.value, title: g("title"), authors: g("authors"), year: g("year"), venue: g("venue"), url: kind.value === "blocker" ? "" : g("url").trim(), place: g("place"), details, about_id: !gapRow.hidden && gap.value ? Number(gap.value) : null, stands: !gapRow.hidden && gap.value ? stands.value : null, ...(same ? { read_on: f.read_on } : { read: read.checked && !tick.hidden }) });
      toast("Saved."); await ui.again();
    }) }, h("label", { class: "field" }, h("span", {}, "Kind"), kind), about, h("label", { class: "field" }, h("span", {}, "What did you find? In your own words"), text), source, extra, gapRow, tick, h("div", { class: "row" }, h("button", { class: "main" }, "Save"), f && button("Remove", async () => { await del(`${api}/findings/${f.id}`); await ui.again(); }, "link")));
    draw();
    return form;
  };
  const line = (f) => h("li", {}, h("details", {}, h("summary", {}, chip(f.tag), " ", f.text.length > 150 ? f.text.slice(0, 145) + "…" : f.text, f.old && h("span", { class: "small due" }, "  check again"), f.status === "settled" && h("span", { class: "soft small" }, "  settled")),
    f.url && p([out(f.title || f.url, f.url), f.place && `, ${f.place}`, f.read_on && `, read ${day(f.read_on)}`], "small"), f.about_id && p(`Speaks ${f.stands}: ${gaps.find((g) => g.id === f.about_id)?.text ?? ""}`, "small soft"),
    ["lead", "conflict", "blocker"].includes(f.tag) && button(f.status === "open" ? "Settled" : "Open again", async () => { await post(`${api}/findings/${f.id}`, { settled: f.status === "open" }); await ui.again(); }, "link"), editor(f)));
  const here = x.findings.filter((f) => stage.tags.includes(f.tag)), rest = x.findings.filter((f) => !stage.tags.includes(f.tag));
  const read = x.findings.filter((f) => f.tag === "verified");
  const matrix = stage.id === "comparison" && read.length > 0 && h("section", { class: "card stack" }, h("h2", {}, "Side by side"), h("div", { class: "scroll-x" }, h("table", {}, h("thead", {}, h("tr", {}, ["Work", "Method", "Data", "Result", "Limits"].map((t) => h("th", {}, t)))), h("tbody", {}, read.map((f) => h("tr", {}, h("td", {}, out(f.title || f.text.slice(0, 60), f.url)), ["method", "data", "result", "limits"].map((k) => h("td", { class: f.details[k] ? "" : "soft" }, f.details[k] || "missing"))))))));

  // ---- learning for the project
  const learn = h("section", { class: "card stack" }, h("h2", {}, "Learn this first"),
    x.learn.length ? h("ol", { class: "list" }, x.learn.map((t) => h("li", { class: "row between" }, h("span", {}, t.lessons[0] ? link(t.title, `#/course/${t.file_id}/${t.lessons[0]}`) : t.title, t.books[0] && h("span", { class: "small soft" }, "  also ", link(`${t.books[0].book}, ${t.books[0].place ? `p. ${t.books[0].place}` : `PDF ${t.books[0].page}`}`, `#/read/${t.books[0].file_id}/${t.books[0].page}`))), h("span", { class: "small soft" }, t.state === "studied" ? "studied" : t.hours ? `about ${t.hours} h` : "")))) : p("Choose the topics that this project needs. Your course then shows what to learn before them.", "soft"),
    x.links.length > 0 && p(["Because this project needs: ", x.links.map((l) => h("span", {}, l.label, " ", button("×", async () => { await del(`${api}/links/${l.id}`); await ui.again(); }, "link"), " "))], "small"),
    x.suggested.length > 0 && h("div", { class: "row" }, h("span", { class: "small soft" }, "Does it need"), x.suggested.map((t) => button(`+ ${t.title}`, async () => { await post(`${api}/links`, { kind: "topic", file_id: t.file_id, ref: t.id, label: t.title }); await ui.again(); }, "plain small"))));

  const save = (kind, text) => button(text, async () => { const r = await get(`${api}/export/${kind}`), a = h("a", { href: URL.createObjectURL(new Blob([r.text], { type: "text/plain" })), download: r.name }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); }, "link");
  const sure = h("span", {}, button("Remove this project", () => sure.replaceChildren("Everything in it will go. ", button("Remove it", async () => { await del(api); location.hash = "#/research"; }, "link"), " ", button("Keep it", () => ui.again(), "link")), "link"));
  ui.show(p(link("Research", "#/research"), "soft"), h("h1", {}, x.title), steps, p(stage.about, "lead"),
    h("section", { class: "card stack" }, questions, h("div", { class: "row" }, challenge), asked), searching, github, matrix,
    h("section", { class: "card stack" }, h("h2", {}, "Findings"), here.length > 0 && h("ul", { class: "list" }, here.map(line)), h("details", { open: !here.length && stage.id !== "idea" }, h("summary", {}, "Add a finding"), editor()), rest.length > 0 && h("details", {}, h("summary", {}, `Other findings in this project: ${rest.length}`), h("ul", { class: "list" }, rest.map(line)))),
    h("section", { class: "card stack" }, h("h2", {}, stage.todo.length ? "Still to do here" : "Nothing obvious is missing here"), stage.todo.length ? h("ul", {}, stage.todo.map((t) => h("li", {}, t))) : p("That is not a judgement of the work. Have someone who knows the field read it.", "soft"),
      x.stage !== stage.id && h("div", {}, button("I am working on this stage now", async () => { await post(api, { stage: stage.id }); await ui.again(); }))),
    learn, p(["Take it with you: ", save("md", "Markdown"), " ", save("csv", "CSV"), " ", save("bib", "BibTeX"), "  ", button(x.status === "active" ? "Put aside" : "Take up again", async () => { await post(api, { status: x.status === "active" ? "parked" : "active" }); await ui.again(); }, "link"), "  ", sure], "small soft"));
}
