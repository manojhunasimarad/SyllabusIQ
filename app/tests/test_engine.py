"""The rules in final_spec/FINAL_LEARNING_MODEL.md, one by one."""
import ast
import unittest
from datetime import date, timedelta
from pathlib import Path

from . import helpers  # noqa: F401
from syllabusiq import engine
from syllabusiq.engine import Evidence, judge, skill_state

D = date(2027, 1, 4)


def ev(n, day, outcome="pass", key=None, **more):
    return Evidence(id=n, skill="explain", key=key or f"q{n}", day=D + timedelta(days=day), outcome=outcome, **more)


def state(*es, **more):
    return skill_state("explain", es, **more)


class States(unittest.TestCase):
    def test_nothing_is_not_tested(self):
        self.assertEqual(state().state, "not_tested")

    def test_one_pass_is_shown_once_with_a_retest_in_two_days(self):
        s = state(ev(1, 0))
        self.assertEqual((s.state, s.due), ("shown_once", D + timedelta(days=2)))

    def test_second_pass_before_seven_days_does_not_hold(self):
        s = state(ev(1, 0), ev(2, 6))
        self.assertEqual((s.state, s.due), ("shown_once", D + timedelta(days=7)))

    def test_second_pass_at_seven_days_holds(self):
        s = state(ev(1, 0), ev(2, 2), ev(3, 7))
        self.assertEqual((s.state, s.due), ("holding", D + timedelta(days=21)))

    def test_same_question_twice_never_holds(self):
        self.assertEqual(state(ev(1, 0, key="a"), ev(2, 9, key="a")).state, "shown_once")
        self.assertEqual(state(ev(1, 0), ev(2, 9, seen=True)).state, "shown_once")

    def test_help_is_practice_and_never_evidence(self):
        s = state(ev(1, 0, aided=True), ev(2, 9, aided=True))
        self.assertEqual((s.state, s.practice), ("not_tested", 2))

    def test_a_miss_restarts_the_seven_days(self):
        s = state(ev(1, 0), ev(2, 3, "miss"), ev(3, 4), ev(4, 8))
        self.assertEqual((s.state, s.first_pass), ("shown_once", D + timedelta(days=4)))

    def test_holding_then_miss_is_slipped_and_stays_slipped_until_a_pass(self):
        s = [ev(1, 0), ev(2, 7), ev(3, 21, "miss"), ev(4, 22, "miss")]
        self.assertEqual(state(*s[:3]).state, "slipped")
        self.assertEqual(state(*s).state, "slipped")
        self.assertEqual(state(*s, ev(5, 23)).state, "shown_once")

    def test_a_miss_on_a_seen_question_still_counts(self):
        self.assertEqual(state(ev(1, 0), ev(2, 7), ev(3, 30, "miss", seen=True)).state, "slipped")

    def test_review_and_ignored_count_neither_way(self):
        s = state(ev(1, 0), ev(2, 3, "review"), ev(3, 4, "ignored"), ev(4, 5, "open"))
        self.assertEqual((s.state, s.in_review, s.first_pass), ("shown_once", 1, D))

    def test_gaps_double_and_stop_at_ninety_days(self):
        days, es, due = [0, 7, 21, 49, 105], [], []
        for n, d in enumerate(days):
            es.append(ev(n, d))
            due.append((state(*es).due - D).days - d)
        self.assertEqual(due, [2, 14, 28, 56, 90])

    def test_guessing_brings_the_retest_forward(self):
        self.assertEqual(state(ev(1, 0, confidence="guessing")).due, D + timedelta(days=1))

    def test_placed_as_solid_waits_a_week(self):
        s = state(ev(1, 0, purpose="placement"), ev(2, 0, purpose="placement", familiarity="unfamiliar"))
        self.assertEqual((s.due, s.unfamiliar), (D + timedelta(days=7), True))

    def test_goal_date_pulls_a_retest_before_it(self):
        s = state(ev(1, 0), ev(2, 7), goal=D + timedelta(days=15))
        self.assertEqual(s.due, D + timedelta(days=12))

    def test_one_skill_says_nothing_about_another(self):
        self.assertEqual(skill_state("reason", [ev(1, 0), ev(2, 8)]).state, "not_tested")

    def test_the_rules_cannot_see_books_or_storage(self):
        tree = ast.parse(Path(engine.__file__).read_text("utf-8"))
        names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(names, {"__future__", "dataclasses", "datetime"})


class Judging(unittest.TestCase):
    def j(self, **more):
        base = dict(skill="explain", answer_result="not_applicable", gave_up=0, mark={"lines": ["yes", "yes"], "method": None, "also_right": 0},
                    note=None, check="sound", needs_check=True, stale=False)
        return judge(**(base | more))

    def test_written(self):
        self.assertEqual(self.j(), "pass")
        self.assertEqual(self.j(mark={"lines": ["yes", "partly"], "method": None, "also_right": 0}), "miss")
        self.assertEqual(self.j(mark={"lines": ["no", "no"], "method": None, "also_right": 1}), "review")
        self.assertEqual(self.j(mark=None), "open")
        self.assertEqual(self.j(gave_up=1, mark=None), "miss")

    def test_numbers_need_a_valid_method_too(self):
        m = lambda v: {"lines": [], "method": v, "also_right": 0}
        self.assertEqual(self.j(answer_result="correct", mark=m("valid")), "pass")
        self.assertEqual(self.j(answer_result="correct", mark=m("invalid")), "miss")
        self.assertEqual(self.j(answer_result="correct", mark=m("unsure")), "review")
        self.assertEqual(self.j(answer_result="incorrect", mark=m("valid")), "miss")

    def test_the_question_must_be_sound(self):
        self.assertEqual(self.j(check=None), "review")
        self.assertEqual(self.j(check="unsure"), "review")
        self.assertEqual(self.j(check="faulty"), "ignored")
        self.assertEqual(self.j(check=None, needs_check=False), "pass")
        self.assertEqual(self.j(stale=True), "review")

    def test_the_student_has_the_last_word(self):
        self.assertEqual(self.j(check="unsure", note="pass"), "pass")
        self.assertEqual(self.j(note="miss"), "miss")
        self.assertEqual(self.j(note="ignore"), "ignored")


class Adapting(unittest.TestCase):
    def after(self, passed, missed):
        es = []
        for n in range(passed + missed):
            es += [(f"c{n}", ev(2 * n, 0)), (f"c{n}", ev(2 * n + 1, 10, "pass" if n < passed else "miss"))]
        return engine.retention(es)

    def test_gaps_need_eight_retests_before_they_move(self):
        self.assertEqual(self.after(0, 7)["factor"], 1.0)
        self.assertEqual(self.after(4, 6)["factor"], 0.7)
        self.assertEqual(self.after(9, 1)["factor"], 1.0)
        self.assertEqual(self.after(10, 0)["factor"], 1.25)

    def test_factor_changes_later_gaps_only(self):
        self.assertEqual(state(ev(1, 0), gap_factor=0.7).due, D + timedelta(days=2))
        self.assertEqual(state(ev(1, 0), ev(2, 7), gap_factor=0.7).due, D + timedelta(days=17))

    def test_times_are_your_median_after_three(self):
        es = [ev(n, 0, seconds=s) for n, s in enumerate((120, 600))]
        self.assertEqual(engine.minutes_for("explain", es), 5)
        self.assertEqual(engine.minutes_for("explain", es + [ev(9, 0, seconds=480)]), 8)

    def pick(self, purpose, seen=(), st=None, level=None, today=D):
        cs = [{"key": k, "familiarity": f, "seen_on": dict(seen).get(k), "generic": g, "order": n, "shown": 0}
              for n, (k, f, g) in enumerate((("a", "same", False), ("b", "changed", False), ("c", "unfamiliar", False), ("g", "same", True)))]
        c, old = engine.choose_question(cs, purpose=purpose, state=st, today=today, level=level)
        return (c and c["key"], old)

    def test_question_choice(self):
        self.assertEqual(self.pick("placement"), ("a", False))
        self.assertEqual(self.pick("confirm"), ("c", False))
        self.assertEqual(self.pick("retest", [("a", D)]), ("b", False))
        self.assertEqual(self.pick("first", level="harder"), ("c", False))
        self.assertEqual(self.pick("retest", level="easier"), ("a", False))
        self.assertEqual(self.pick("first", [("a", D), ("b", D), ("c", D)]), ("g", False), "general prompts come last")

    def test_old_questions_return_only_after_fourteen_days(self):
        seen = [(k, D) for k in "abcg"]
        self.assertEqual(self.pick("retest", seen, today=D + timedelta(days=13)), (None, False))
        self.assertEqual(self.pick("retest", seen, today=D + timedelta(days=14)), ("a", True))


class Planning(unittest.TestCase):
    MIN = dict(engine.DEFAULT_MINUTES)

    def concept(self, cid, *es, started=True, **more):
        st = {k: skill_state(k, es) for k in ("explain", "reason")}
        return {"id": cid, "title": cid, "path": {"path": "revise", "stage": "done"} if started else None, "skills": ["explain", "reason"], "states": st,
                "order": 0, "goal": None, "started": started, "waiting_for": [], "misses_today": {}} | more

    def plan(self, *cs, minutes=45, today=D):
        return engine.plan(list(cs), today=today, minutes=minutes, minutes_by_skill=self.MIN)

    def test_fixing_comes_before_retests_before_new(self):
        p = self.plan(self.concept("new", started=False), self.concept("due", ev(1, -2)), self.concept("missed", ev(2, -1, "miss")), minutes=500)
        self.assertEqual([t["kind"] for t in p["today"]][:2], ["repair", "retest"])
        self.assertEqual(p["today"][-1]["kind"], "new")

    def test_one_new_concept_a_day_and_the_rest_is_listed(self):
        p = self.plan(*(self.concept(f"n{i}", started=False) for i in range(5)), minutes=500)
        self.assertEqual((len(p["today"]), len(p["later"])), (1, 4))

    def test_a_concept_waits_for_what_it_needs(self):
        p = self.plan(self.concept("svd", started=False, waiting_for=["eigen"]), self.concept("eigen", started=False, order=9))
        self.assertEqual(p["today"][0]["concept"], "eigen")

    def test_retests_are_capped_at_fifteen_minutes(self):
        p = self.plan(*(self.concept(f"c{i}", ev(1, -3)) for i in range(9)), minutes=500)
        self.assertLessEqual(sum(t["minutes"] for t in p["today"] if t["kind"] == "retest"), 15)

    def test_there_is_always_something_to_start(self):
        self.assertEqual(len(self.plan(self.concept("n", started=False), minutes=5)["today"]), 1)


if __name__ == "__main__":
    unittest.main()
