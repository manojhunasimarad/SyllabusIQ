"""Reads a course from its website. Runs as its own process, and only when the owner presses the button.

    fetch_course.py llm-from-zero            from the website
    fetch_course.py llm-from-zero FOLDER     from a copy on this laptop

This is the only code in SyllabusIQ that contacts the internet. It asks for four fixed files on one fixed address, sends nothing
about the owner, follows no link, and prints one line of JSON. Solutions, tests, quiz answers and notebooks are left on the website.
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SOURCES = {"llm-from-zero": "https://manojhunasimarad.github.io/llm-from-zero/"}
FILES = ("content/manifest.json", "content/lessons.json", "content/exercises.json", "content/learning-graph.json", "content/lists.json")
LARGEST = 4_000_000
ID = re.compile(r"[\w-]{1,60}")
KEPT = {"p", "h3", "h4", "ul", "ol", "li", "pre", "code", "strong", "em", "table", "thead", "tbody", "tr", "th", "td", "a", "br", "sub", "sup"}
SILENT = {"script", "style", "iframe", "object", "svg", "template"}


class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None                                            # a redirect would be another address


class Tree(HTMLParser):
    """Lesson text as nested lists, ["p", "text", ["code", "x"]]. Attributes are dropped, except the address of a web link."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root, self.open, self.skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        if tag in SILENT:
            self.skip += 1
        if self.skip or tag not in KEPT:
            return
        node = [tag]
        if tag == "a":
            href = dict(attrs).get("href") or ""
            node.append({"href": href if re.match(r"https?://[^\s\"'<>]+$", href) else ""})
        (self.open[-1] if self.open else self.root).append(node)
        if tag != "br":
            self.open.append(node)

    def handle_endtag(self, tag):
        if tag in SILENT:
            self.skip = max(0, self.skip - 1)
        elif not self.skip and any(n[0] == tag for n in self.open):
            while self.open.pop()[0] != tag:
                pass

    def handle_data(self, data):
        if not self.skip and (data.strip() or self.open):
            (self.open[-1] if self.open else self.root).append(data)


def tree(source):
    t = Tree()
    t.feed(str(source or ""))
    t.close()
    return t.root


def words(nodes):
    """The text of a tree, a block to a line, so that sentences and code stay apart."""
    out = []
    for n in nodes:
        if isinstance(n, str):
            out.append(n)
        elif isinstance(n, list):
            inside = words(n[1:])
            out.append(inside if n[0] in ("code", "strong", "em", "a", "sub", "sup") else " | " + inside if n[0] in ("td", "th") else f"\n{inside}\n")
    return re.sub(r"\n{3,}", "\n\n", "".join(out))


def line(x, longest=300):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", "", str(x or ""))).split())[:longest]


def ids(x):
    return [i for i in x if isinstance(i, str) and ID.fullmatch(i)] if isinstance(x, list) else []


def read_web(base):
    opener = urllib.request.build_opener(Stay)
    got = {}
    for name in FILES:
        with opener.open(urllib.request.Request(base + name, headers={"User-Agent": "SyllabusIQ"}), timeout=30) as r:
            raw = r.read(LARGEST + 1)
        if len(raw) > LARGEST:
            raise ValueError("too large")
        got[name.split("/")[1]] = json.loads(raw)
    return got


def read_folder(folder):
    return {name.split("/")[1]: json.loads((Path(folder) / name).read_text("utf-8")) for name in FILES}


def course(raw, base):
    """Only what SyllabusIQ shows, searches or links to."""
    lessons, readings = [], {}

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("i"), str) and isinstance(x.get("p"), list):
                link = next((p[1] for p in x["p"] if isinstance(p, list) and len(p) > 1 and str(p[1]).startswith("https://")), None)
                readings[x["i"]] = {"title": line(x.get("t")), "url": link}
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(raw["lists.json"])
    papers = [{"title": line(s.get("t")), "who": line(s.get("who"), 120), "url": s["u"]} for part in raw["lists.json"].get("papers", []) for s in part.get("subs", []) if str(s.get("u", "")).startswith("https://")]
    exercises = {e["id"]: {"title": line(e["title"]), "set": line(e.get("set"), 30), "difficulty": line(e.get("difficulty"), 20), "body": (t := tree(e.get("statement"))), "text": words(t).strip()[:4000],
                           "starter": str(e.get("starter") or "")[:3000], "lesson": e.get("lesson") if isinstance(e.get("lesson"), str) else None} for e in raw["exercises.json"]["exercises"] if ID.fullmatch(e["id"])}
    for x in raw["lessons.json"]["lessons"]:
        if ID.fullmatch(x["id"]):
            t = tree(x["html"])
            lessons.append({"id": x["id"], "title": line(x["title"]), "minutes": x.get("minutes") if isinstance(x.get("minutes"), int) else None, "body": t, "text": words(t).strip(), "exercises": ids(x.get("exercises")),
                            "reading": [readings[r] for r in x.get("reading", []) if r in readings and readings[r]["title"]]})
    stages = [{"id": c["id"], "title": line(c["title"]), "when": line(c.get("when"), 80), "lessons": ids(c.get("lessons"))} for c in raw["lessons.json"]["courses"]]
    topics = [{"id": n["id"], "title": line(n["title"]), "group": line(n.get("group"), 80), "needs": ids(n.get("needs")), "lessons": ids(n.get("lessons")), "practice": ids(n.get("practice")), "hours": n.get("hours") if isinstance(n.get("hours"), (int, float)) else 0,
               "summary": line(n.get("summary"), 900), "project": line(n.get("project"), 600), "source": n["source"] if str(n.get("source", "")).startswith("https://") else None} for n in raw["learning-graph.json"]["nodes"] if ID.fullmatch(n["id"])]
    if not lessons:
        raise ValueError("no lessons")
    return {"home": base, "version": line(raw["manifest.json"].get("version"), 40), "date": line(raw["manifest.json"].get("date"), 20), "stages": stages, "lessons": lessons, "exercises": exercises, "topics": topics, "papers": papers}


def main():
    try:
        base = SOURCES[sys.argv[1]]
        raw = read_folder(sys.argv[2]) if len(sys.argv) > 2 else read_web(base)
        out = course(raw, base)
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        out = {"error": "offline"}
    except Exception:
        out = {"error": "unreadable"}                          # the website's format changed
    sys.stdout.buffer.write(json.dumps(out, ensure_ascii=False).encode("utf-8"))


if __name__ == "__main__":
    main()
