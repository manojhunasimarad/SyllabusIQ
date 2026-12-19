"""Prepared packs, general prompts for your own concepts, and question sets you paste in.

Pack text is data. It is checked against a fixed shape, refused whole if anything is unexpected,
and always shown as plain text.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import answers
from .engine import FAMILIARITY, SKILLS

FOLDER = Path(__file__).parent / "content"
MAX_BYTES = 1_000_000
ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,79}$")


class BadContent(ValueError):
    """Content was refused. The message is safe to show: it never repeats the content."""


def load_json(text: str):
    """JSON with duplicate keys refused, because the standard loader silently keeps the last one."""
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise BadContent("The text is larger than 1 MB.")

    def pairs(items):
        seen = {}
        for key, value in items:
            if key in seen:
                raise BadContent("The same name is used twice inside one object.")
            seen[key] = value
        return seen

    def no_constant(_):
        raise BadContent("NaN and Infinity are not allowed.")

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=no_constant)
    except json.JSONDecodeError as e:
        raise BadContent(f"This is not valid JSON. Check line {e.lineno}.") from None
    except RecursionError:
        raise BadContent("This is nested too deeply.") from None


def meaning(body: dict) -> str:
    """Changes when the question, its marking list or its answers change. Old attempts then need another look."""
    keep = {k: body.get(k) for k in ("question", "template", "essential", "must_establish", "check", "tolerance", "variants")}
    return hashlib.sha256(json.dumps(keep, sort_keys=True).encode()).hexdigest()


def packs() -> list:
    found = []
    for path in sorted(FOLDER.glob("*.json")):
        found.append(check_pack(load_json(path.read_text("utf-8"))))
    return found


PACK_KEYS = {"id", "revision", "title", "status", "written_by", "notation", "objectives", "needs", "needs_text",
             "prerequisite_checks", "aliases", "skills", "points", "explanation", "intuition", "prediction",
             "worked_example", "items", "book_links"}


def check_pack(p) -> dict:
    if not isinstance(p, dict) or set(p) - PACK_KEYS:
        raise BadContent("The pack has names this app does not know.")
    for key in ("id", "revision", "title", "skills", "points", "items"):
        if not p.get(key):
            raise BadContent(f"The pack has no {key}.")
    if not ID.match(p["id"]) or not set(p["skills"]) <= set(SKILLS):
        raise BadContent("The pack's ID or skills are not valid.")
    ids = [i["id"] for i in p["items"]]
    if len(ids) != len(set(ids)):
        raise BadContent("Two questions share an ID.")
    for item in p["items"]:
        if not set(item.get("essential", [])) <= set(p["points"]):
            raise BadContent("A question refers to a point that does not exist.")
        if item["skill"] not in p["skills"] or item["familiarity"] not in FAMILIARITY:
            raise BadContent("A question has an unknown skill or familiarity.")
        if "variants" in item:
            for v in item["variants"]:
                if answers.check(", ".join(v["answer"]), v["answer"], item["check"], item["tolerance"]) != "correct":
                    raise BadContent("A numeric answer cannot be read.")
        elif not item.get("must_establish"):
            raise BadContent("A written question has no marking list.")
    return p


# ---------------------------------------------------------------- showing a question

def show(value) -> str:
    """Vectors as (1, 2) and matrices as [[1, 2], [3, 4]]."""
    if isinstance(value, list):
        if value and isinstance(value[0], list):
            return "[" + ", ".join("[" + ", ".join(map(str, row)) + "]" for row in value) + "]"
        return "(" + ", ".join(map(str, value)) + ")"
    return str(value)


def question_text(body: dict, variant: dict | None) -> str:
    if variant is None or "template" not in body:
        return body["question"]
    text = body["template"]
    for key, value in variant.items():
        if key not in ("id", "answer", "solution"):
            text = text.replace("{" + key + "}", show(value))
    return text


# ---------------------------------------------------------------- general prompts

AGREES = "I compared it with my source, and nothing in it is wrong"

# One entry per skill: (familiarity, question, marking lines). {t} is the concept's title.
# "points" adds the key points the student wrote while reading.
GENERAL = {
    "explain": [
        ("same", "Without the book, explain “{t}” in your own words. Say what it is, and what it is for.",
         ["points", "It says what the idea is for, not only what it is", AGREES]),
        ("changed", "Give your own example of “{t}”, and something close to it that is not an example. What makes the difference?",
         ["The example really is one, checked against my source", "The second case fails for a reason I stated", "The examples are mine, not the book's"]),
        ("changed", "What would go wrong, or become harder, if “{t}” did not exist? Be specific.",
         ["It names a specific problem or task", "It says how the idea solves it", AGREES]),
        ("unfamiliar", "Connect “{t}” to something from a different topic, or from a project you have worked on. Where does the comparison hold, and where does it break?",
         ["The connection is about how it works, not only the name", "It says where the comparison breaks", AGREES]),
    ],
    "state": [
        ("same", "State “{t}” precisely, with every condition and symbol explained.",
         ["points", "Every condition in the source is there", "Every symbol is explained"]),
        ("changed", "Write the definition or main statement of “{t}” in symbols, then again in plain words, with nothing lost.",
         ["The symbolic version matches my source", "The plain version keeps every condition"]),
        ("changed", "Which conditions does “{t}” need? Write each one, and what it rules out.",
         ["Every condition in the source is listed", "Each one has a case that it rules out"]),
        ("unfamiliar", "Write a statement about “{t}” that looks right and is false. Then correct it.",
         ["The false statement really is false", "The correction is exact", "I can say which condition was broken"]),
    ],
    "compute": [
        ("same", "Choose one worked example on “{t}” from your source. Cover the solution, solve it, then compare. Which one did you use?",
         ["My result matches", "My method was valid at every step"]),
        ("changed", "Choose an exercise on “{t}” that you have not solved. Solve it without looking anything up. Which one did you use?",
         ["My result is right, checked against a solution or by substituting back", "My method was valid at every step"]),
        ("changed", "Change the numbers in an example on “{t}”. Predict the result roughly, then work it out.",
         ["My result is right, checked a second way", "I can explain any difference from my prediction"]),
        ("unfamiliar", "Choose the hardest exercise on “{t}” you can find. Solve as much as you can without help. Which one did you use?",
         ["I finished it, and checked the result", "My method was valid at every step"]),
    ],
    "reason": [
        ("same", "Starting from the definitions, rebuild the main argument or derivation behind “{t}”, with the book closed.",
         ["It starts only from things I stated", "Every step follows from the one before", "It reaches the result in my source"]),
        ("changed", "List the assumptions “{t}” depends on. For each one, show what fails without it.",
         ["No assumption in my source is missing", "Each one has a reason or an example of failure"]),
        ("changed", "Which step in the argument for “{t}” is the hardest to justify? Justify it fully.",
         ["I chose a step that really needs a reason", "The justification is complete", AGREES]),
        ("unfamiliar", "Change one condition in “{t}”. Predict what happens, and argue why.",
         ["The change is clear", "The prediction follows from an argument, not a guess", "I checked it with a case or a source"]),
    ],
    "use": [
        ("same", "Describe a real task where you would use “{t}”. What goes in, what comes out, and what would you check?",
         ["The task really needs this idea", "Inputs and outputs are specific", "The check would catch a wrong result"]),
        ("changed", "Use “{t}” on a small case of your own, on paper or in code. Say what you did and what came out.",
         ["It ran, or the working is complete", "I checked the result another way"]),
        ("changed", "When would “{t}” be the wrong choice? What would you use instead, and why?",
         ["The situation is specific", "The alternative is better there, for a reason I gave", AGREES]),
        ("unfamiliar", "An interviewer asks: “Where have you used {t}, and what would you do differently?” Answer as you would aloud.",
         ["It is specific and true", "It explains a decision, not only a result", "It names a limit or a trade-off"]),
    ],
}


def general_items(concept_id: str, title: str, skills, own_points) -> list:
    found = []
    for skill in skills:
        for n, (familiarity, question, lines) in enumerate(GENERAL[skill], 1):
            must = []
            for line in lines:
                if line == "points":
                    must += own_points or ["It covers the main idea as my source gives it"]
                else:
                    must.append(line)
            found.append({"id": f"{concept_id}~{skill}-{n}", "skill": skill, "familiarity": familiarity, "kind": "written",
                          "generic": True, "fresh_each_time": skill == "compute",
                          "body": {"question": question.replace("{t}", title), "must_establish": must, "essential": []}})
    return found


# ---------------------------------------------------------------- question sets pasted in by the student

def read_question_set(text: str, concept_id: str) -> list:
    """Turn a pasted question set into items. Refuses the whole set if any part is wrong."""
    data = load_json(text)
    if not isinstance(data, dict) or set(data) != {"questions"} or not isinstance(data["questions"], list):
        raise BadContent('Expected one object with the single name "questions".')
    if not 1 <= len(data["questions"]) <= 60:
        raise BadContent("A set needs between 1 and 60 questions.")
    return [own_item(q, concept_id, n) for n, q in enumerate(data["questions"], 1)]


def own_item(q, concept_id: str, n: int = 1) -> dict:
    where = f"Question {n}: "
    if not isinstance(q, dict):
        raise BadContent(where + "not an object.")
    allowed = {"skill", "familiarity", "question", "must_show", "model_answer", "answer", "any_order", "method"}
    if set(q) - allowed:
        raise BadContent(where + "has a name this app does not know.")

    def words(key, longest, needed=True):
        value = q.get(key, "")
        if not isinstance(value, str) or (needed and not value.strip()) or len(value) > longest:
            raise BadContent(where + f"{key.replace('_', ' ')} is missing, too long or not text.")
        return value.strip()

    skill, familiarity = q.get("skill"), q.get("familiarity", "changed")
    if skill not in SKILLS or familiarity not in FAMILIARITY:
        raise BadContent(where + "the skill or familiarity is not one this app knows.")
    body = {"question": words("question", 4000), "essential": []}
    if "answer" in q:
        want = q["answer"] if isinstance(q["answer"], list) else [q["answer"]]
        if not 1 <= len(want) <= 30:
            raise BadContent(where + "the answer needs between 1 and 30 numbers.")
        try:
            want = [str(answers.number(str(x).strip().replace("\u2212", "-"))) for x in want]
        except answers.Unreadable:
            raise BadContent(where + "the answer must be numbers, such as 3/2 or -1.") from None
        if not isinstance(q.get("any_order", False), bool):
            raise BadContent(where + "any_order must be true or false.")
        body |= {"check": "numbers_equal_any_order" if q.get("any_order") else "vector_equal", "tolerance": 0.01,
                 "method": words("method", 4000, False),
                 "variants": [{"id": "v1", "answer": want, "solution": words("model_answer", 8000, False)}]}
        kind, skill = "numeric", "compute"
    else:
        lines = q.get("must_show")
        if (not isinstance(lines, list) or not 1 <= len(lines) <= 12
                or not all(isinstance(x, str) and x.strip() and len(x) <= 500 for x in lines)):
            raise BadContent(where + "must_show needs 1 to 12 short lines.")
        body |= {"must_establish": [x.strip() for x in lines], "model_solution": words("model_answer", 8000, False)}
        kind = "written"
    tag = hashlib.sha256(json.dumps([skill, body], sort_keys=True).encode()).hexdigest()[:12]
    return {"id": f"{concept_id}~q-{tag}", "skill": skill, "familiarity": familiarity, "kind": kind, "body": body}


def drafting_prompt(title: str, skills, own_points) -> str:
    """Text the student may copy into any AI tool. It holds the concept's name and their own key points only."""
    points = "\n".join(f"- {p}" for p in own_points) or "- (none written yet)"
    return f"""Write practice questions on "{title}" for one postgraduate student who studies alone.

Key points, in the student's own words:
{points}

Write 4 questions for each of these skills: {", ".join(skills)}.
For each skill: 1 with familiarity "same", 2 "changed" and 1 "unfamiliar".
- state: definitions and conditions. explain: own words, examples. compute: get a number. reason: derive or prove. use: choose and apply.
- must_show lists what any valid answer must establish, in any wording. 1 to 5 short lines.
- For compute, give "answer" as a list of exact numbers, written as strings such as "3/2", and leave out must_show. Work each one out twice.
- Every question must be answerable from its own text. State every assumption.
- Use plain text for mathematics, such as B^T B, x_i and sqrt(2). No LaTeX and no Markdown.
- If you are not sure that an answer is right, leave the question out.

Reply with JSON only, exactly in this shape:
{{"questions": [
  {{"skill": "explain", "familiarity": "same", "question": "...", "must_show": ["...", "..."], "model_answer": "..."}},
  {{"skill": "compute", "familiarity": "changed", "question": "...", "answer": ["3/2", "-1"], "method": "...", "model_answer": "..."}}
]}}"""
