"""Study rules. Plain functions: no database, no screen, and no knowledge of books.

Everything the app says about progress is worked out here from attempts, so it can always be
recalculated. The rules follow final_spec/FINAL_LEARNING_MODEL.md; BUILD_DECISIONS.md lists
where they go further.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

POLICY = "rules-v1"
SKILLS = ("state", "explain", "compute", "reason", "use")
SKILL_NAMES = {"state": "State", "explain": "Explain", "compute": "Compute", "reason": "Reason", "use": "Use"}
FAMILIARITY = ("same", "changed", "unfamiliar")

HOLDING_DAYS = 7          # a second pass must be at least this long after the first
FIRST_RETEST = 2
HOLDING_GAP = 14          # first gap once a skill is holding; doubles with each further pass
MAX_GAP = 90
REUSE_AFTER = 14          # days before a question may be asked again
MISSES_PER_DAY = 2        # after this many misses on one skill in a day, stop for today
RETEST_MINUTES = 15       # at most this much of a day goes on retests
DEFAULT_MINUTES = {"state": 4, "explain": 5, "compute": 5, "reason": 7, "use": 10}


@dataclass(frozen=True)
class Evidence:
    """One assessed attempt, reduced to what the rules may look at."""
    id: int
    skill: str
    key: str                     # the question, including its variant
    day: date
    outcome: str                 # pass, miss, review (counts neither way), ignored
    aided: bool = False
    seen: bool = False
    familiarity: str = "same"
    confidence: str | None = None
    purpose: str = "first"
    mistake: str | None = None
    difficulty: str | None = None
    seconds: int = 0
    repaired: bool = False

    @property
    def counts(self) -> bool:
        return self.outcome in ("pass", "miss") and not self.aided


def judge(*, skill, answer_result, gave_up, mark, note, check, needs_check, stale) -> str:
    """Turn the separate facts about an attempt into one outcome.

    note: the student's own decision, which wins. check: is the question itself sound?
    """
    if note in ("pass", "miss"):
        return note
    if note == "ignore" or check == "faulty":
        return "ignored"
    if gave_up:
        return "miss"
    if mark is None:
        return "open"
    if stale or check == "unsure" or (needs_check and check is None):
        return "review"
    if mark["also_right"]:
        return "review"
    if answer_result != "not_applicable":              # checked by code, then the method by the student
        if answer_result == "incorrect":
            return "miss"
        return {"valid": "pass", "invalid": "miss"}.get(mark["method"], "review")
    return "pass" if mark["lines"] and all(v == "yes" for v in mark["lines"]) else "miss"


@dataclass
class SkillState:
    skill: str
    state: str = "not_tested"    # not_tested, learning, shown_once, holding, slipped
    first_pass: date | None = None
    last_pass: date | None = None
    last_miss: date | None = None
    due: date | None = None
    passes: int = 0
    misses: int = 0
    practice: int = 0
    in_review: int = 0
    unfamiliar: bool = False
    holding_passes: int = 0
    misses_in_a_row: int = 0
    last_miss_certain: bool = False
    last_mistake: str | None = None
    open_miss: int | None = None   # latest missed attempt that has not been repaired
    reasons: list = field(default_factory=list)


def skill_state(skill: str, evidence, gap_factor: float = 1.0, goal: date | None = None) -> SkillState:
    s = SkillState(skill)
    first_key = None
    solid = False                  # placed as solid, so the first retest is a week away
    last_confidence = None
    extra_pass = None
    seen_pass = None
    for e in sorted((e for e in evidence if e.skill == skill), key=lambda e: (e.day, e.id)):
        if e.outcome == "review":
            s.in_review += 1
            continue
        if e.outcome not in ("pass", "miss"):
            continue
        if e.aided:
            s.practice += 1                        # useful, never evidence, but a miss still needs repair
            s.open_miss = e.id if e.outcome == "miss" and not e.repaired else None
            continue
        if e.outcome == "miss":
            s.state = "slipped" if s.state in ("holding", "slipped") else "learning"
            s.misses += 1
            s.misses_in_a_row += 1
            s.last_miss, s.last_mistake = e.day, e.mistake
            s.last_miss_certain = e.confidence == "certain"
            s.open_miss = None if e.repaired else e.id
            s.first_pass, first_key, solid, s.holding_passes, extra_pass, seen_pass = None, None, False, 0, None, None
            continue
        # A pass. One on a question seen before is recorded, but cannot raise the state.
        s.misses_in_a_row = 0
        s.open_miss = None
        if e.seen:
            s.practice += 1
            seen_pass = e.day
            continue
        s.passes += 1
        s.last_pass, last_confidence = e.day, e.confidence
        s.unfamiliar = s.unfamiliar or e.familiarity == "unfamiliar"
        if s.state == "holding":
            s.holding_passes += 1
        elif s.state == "shown_once":
            if (e.day - s.first_pass).days >= HOLDING_DAYS and e.key != first_key:
                s.state, s.holding_passes = "holding", 1
            else:
                extra_pass = e.day
            solid = solid or (e.purpose == "placement" and e.day == s.first_pass)
        else:
            s.state, s.first_pass, first_key = "shown_once", e.day, e.key

    if s.state in ("learning", "slipped"):
        s.due = s.last_miss + timedelta(days=1)
    elif s.state == "shown_once":
        if solid or (extra_pass and extra_pass > s.first_pass):
            s.due = s.first_pass + timedelta(days=HOLDING_DAYS)
        elif last_confidence == "guessing":
            s.due = s.first_pass + timedelta(days=1)
            s.reasons.append("You were guessing last time, so the retest comes a day early.")
        else:
            s.due = s.first_pass + timedelta(days=FIRST_RETEST)
        if seen_pass and seen_pass >= s.due:      # no fresh question was left
            s.due = seen_pass + timedelta(days=HOLDING_DAYS)
    elif s.state == "holding":
        gap = HOLDING_GAP * 2 ** (s.holding_passes - 1) * gap_factor
        s.due = max(s.last_pass, seen_pass or s.last_pass) + timedelta(days=min(MAX_GAP, max(7, round(gap))))
    if goal and s.state in ("shown_once", "holding") and s.due and s.due > goal:
        before = goal - timedelta(days=3)
        if before > s.last_pass:
            s.due = before
            s.reasons.append("Moved forward so that you check it before your date.")
    return s


def retention(evidence) -> dict:
    """How often later retests succeed, across all concepts, and what that does to the gaps."""
    tests = []
    by_skill = {}
    for concept, e in evidence:
        by_skill.setdefault((concept, e.skill), []).append(e)
    for es in by_skill.values():
        last = None
        for e in sorted(es, key=lambda e: (e.day, e.id)):
            if not e.counts:
                continue
            if last is not None and (e.day - last).days >= 5 and not e.seen:
                tests.append((e.day, e.id, e.outcome == "pass"))
            if e.outcome == "pass":
                last = e.day
            else:
                last = None
    tests = sorted(tests)[-20:]
    n, kept = len(tests), sum(ok for *_, ok in tests)
    factor = 1.0
    if n >= 8:
        rate = kept / n
        factor = 0.7 if rate < 0.7 else 0.85 if rate < 0.8 else 1.25 if rate > 0.95 else 1.0
    return {"tests": n, "kept": kept, "factor": factor, "needed": 8}


def minutes_for(skill: str, evidence) -> int:
    """Your own median time once there are three answers, and a stated guess until then."""
    times = sorted(e.seconds for e in sorted((e for e in evidence if e.skill == skill and e.seconds >= 20),
                                             key=lambda e: e.id)[-10:])
    if len(times) < 3:
        return DEFAULT_MINUTES[skill]
    return max(1, min(20, round(times[len(times) // 2] / 60)))


def choose_question(candidates, *, purpose: str, state: SkillState | None, today: date, level: str | None = None):
    """Pick a question. Each candidate is a dict: key, familiarity, seen_on (date or None), generic, order,
    shown (how often it was shown). Returns (candidate, seen_before) or (None, False).
    """
    wanted = {"placement": ("same", "changed", "unfamiliar"),
              "confirm": ("unfamiliar", "changed", "same"),
              "first": ("same", "changed", "unfamiliar"),
              "repair": ("same", "changed", "unfamiliar"),
              "retest": ("changed", "unfamiliar", "same"),
              "extra": ("changed", "unfamiliar", "same")}[purpose]
    if level == "harder":
        wanted = ("unfamiliar", "changed", "same")
    elif level == "easier" or (state and state.misses_in_a_row >= 2):
        wanted = ("same", "changed", "unfamiliar")
    elif purpose == "retest" and state and state.state == "holding" and not state.unfamiliar:
        wanted = ("unfamiliar", "changed", "same")
    rank = {f: i for i, f in enumerate(wanted)}
    fresh = [c for c in candidates if c["seen_on"] is None]
    if fresh:
        return min(fresh, key=lambda c: (c["generic"], rank[c["familiarity"]], c["shown"], c["order"])), False
    old = [c for c in candidates if (today - c["seen_on"]).days >= REUSE_AFTER]
    if old:
        return min(old, key=lambda c: (c["seen_on"], c["order"])), True
    return None, False


def difficulty_level(evidence, skill) -> str | None:
    """What you said about the last two marked questions for this skill."""
    said = [e.difficulty for e in sorted(evidence, key=lambda e: e.id)
            if e.skill == skill and e.difficulty and e.outcome != "open"][-2:]
    last = [e for e in sorted(evidence, key=lambda e: e.id) if e.skill == skill and e.outcome != "open"][-1:]
    if len(said) == 2 and set(said) == {"easy"} and last and last[0].outcome == "pass":
        return "harder"
    if said and said[-1] == "hard" and last and last[0].outcome == "miss":
        return "easier"
    return None


def next_step(*, path, skills, states, misses_today, tested_today, has_question, today: date, wants_more=False) -> dict:
    """What to do now on one concept.

    path: None, or {"path", "stage"}. skills: target skills in order. has_question: skill -> bool.
    """
    if path is None:
        for skill in skills:
            if has_question.get(skill):
                return {"do": "question", "skill": skill, "purpose": "placement"}
        return {"do": "learn"}
    if path["path"] == "learn" and path["stage"] != "done":
        return {"do": "learn"}
    if path["stage"].startswith("confirm:"):              # placed well, so one unfamiliar question
        skill = path["stage"].split(":", 1)[1]
        if has_question.get(skill):
            return {"do": "question", "skill": skill, "purpose": "confirm"}

    blocked = []
    def can_ask(skill):
        if misses_today.get(skill, 0) >= MISSES_PER_DAY and not wants_more:
            blocked.append(skill)
            return False
        return has_question.get(skill, False)

    for skill in skills:                                  # 1. fix what was missed
        s = states[skill]
        if s.open_miss and misses_today.get(skill, 0) < MISSES_PER_DAY:
            return {"do": "repair", "skill": skill, "attempt": s.open_miss}
        if s.open_miss:
            blocked.append(skill)
    for skill in skills:                                  # 2. try again with another question
        if states[skill].state in ("learning", "slipped") and not states[skill].open_miss and can_ask(skill):
            return {"do": "question", "skill": skill, "purpose": "repair"}
    for skill in skills:                                  # 3. what is due
        s = states[skill]
        if s.state in ("shown_once", "holding") and s.due and s.due <= today and can_ask(skill):
            return {"do": "question", "skill": skill, "purpose": "retest"}
    for skill in skills:                                  # 4. what has never been tested
        if states[skill].state == "not_tested" and not states[skill].in_review and can_ask(skill):
            return {"do": "question", "skill": skill, "purpose": "first"}
    if wants_more:
        for skill in sorted(skills, key=lambda k: states[k].passes):
            if has_question.get(skill):
                return {"do": "question", "skill": skill, "purpose": "extra"}
    reason = "rest" if blocked else "done"
    return {"do": reason, "skills": sorted(set(blocked), key=skills.index)}


def plan(concepts, *, today: date, minutes: int, minutes_by_skill: dict) -> dict:
    """Build today's list. Each concept is a dict: id, title, path, skills, states, order, goal,
    waiting_for (titles of needed concepts not yet shown), started, misses_today.

    The score only orders the list. The reason is what the student sees.
    """
    tasks = []
    for c in concepts:
        states = c["states"]
        days_left = (c["goal"] - today).days if c["goal"] else None
        urgent = 0 if days_left is None or days_left < 0 else max(0, 30 - days_left) / 3
        if c["started"]:
            due = [k for k in c["skills"] if states[k].state in ("shown_once", "holding")
                   and states[k].due and states[k].due <= today]
            for k in due:
                s = states[k]
                late = (today - s.due).days
                tasks.append({"kind": "retest", "concept": c["id"], "title": c["title"], "skill": k,
                              "minutes": minutes_by_skill[k],
                              "score": 60 + min(late, 10) + (10 if s.state == "shown_once" else 0) + urgent,
                              "reason": (f"You showed this once, {_ago(s.first_pass, today)}. Is it still there?"
                                         if s.state == "shown_once" else
                                         f"Last shown {_ago(s.last_pass, today)}.")})
            missed = [k for k in c["skills"] if states[k].state in ("learning", "slipped")
                      and c["misses_today"].get(k, 0) < MISSES_PER_DAY]
            untested = [k for k in c["skills"] if states[k].state == "not_tested" and not states[k].in_review]
            learning = c["path"] and c["path"]["path"] == "learn" and c["path"]["stage"] != "done"
            if missed:
                worst = max(missed, key=lambda k: (states[k].state == "slipped", states[k].last_miss_certain))
                s = states[worst]
                why = ("This slipped after holding." if s.state == "slipped" else
                       "You were certain last time, and it was missed. That is worth fixing first." if s.last_miss_certain else
                       f"{SKILL_NAMES[worst]} was missed last time.")
                tasks.append({"kind": "repair", "concept": c["id"], "title": c["title"], "skill": worst,
                              "minutes": 5 + sum(minutes_by_skill[k] for k in missed),
                              "score": 82 + (15 if s.state == "slipped" else 0) + (10 if s.last_miss_certain else 0) + urgent,
                              "reason": why})
            elif learning or c["path"] is None or c["path"]["stage"].startswith("confirm:"):
                tasks.append({"kind": "continue", "concept": c["id"], "title": c["title"], "skill": None,
                              "minutes": 25 if learning else minutes_by_skill[c["skills"][0]], "score": 50 + urgent,
                              "reason": "You started this and have not finished it."})
            elif untested:
                names = ", ".join(SKILL_NAMES[k] for k in untested)
                tasks.append({"kind": "continue", "concept": c["id"], "title": c["title"], "skill": untested[0],
                              "minutes": sum(minutes_by_skill[k] for k in untested), "score": (35 if c["path"]["path"] == "solid" else 45) + urgent,
                              "reason": f"Never tested: {names}."})
        else:
            waiting = c["waiting_for"]
            tasks.append({"kind": "new", "concept": c["id"], "title": c["title"], "skill": None,
                          "minutes": 30, "waiting_for": waiting,
                          "score": 30 + urgent - (20 if waiting else 0) - min(c["order"], 100) / 100,
                          "reason": f"Best after {' and '.join(waiting)}." if waiting else
                                    "Next on your list." + (f" {days_left} days to your date." if urgent else "")})
    tasks.sort(key=lambda t: (-t["score"], t["title"]))
    chosen, rest, used, retests, new = [], [], 0, 0, 0
    for t in tasks:
        fits = not chosen or used + t["minutes"] <= minutes * 1.15
        if t["kind"] == "retest":
            fits = fits and (retests == 0 or retests + t["minutes"] <= RETEST_MINUTES)
        if t["kind"] == "new":
            fits = fits and new == 0 and (not t["waiting_for"] or not chosen)
        if fits:
            chosen.append(t)
            used += t["minutes"]
            retests += t["minutes"] if t["kind"] == "retest" else 0
            new += t["kind"] == "new"
        else:
            rest.append(t)
    return {"today": chosen, "later": rest, "minutes": used}


def _ago(then: date, today: date) -> str:
    n = (today - then).days
    return "today" if n <= 0 else "yesterday" if n == 1 else f"{n} days ago"


def calibration(evidence) -> list:
    rows = []
    for level in ("guessing", "fairly", "certain"):
        es = [e for e in evidence if e.counts and e.confidence == level]
        rows.append({"confidence": level, "answers": len(es), "passed": sum(e.outcome == "pass" for e in es)})
    return rows
