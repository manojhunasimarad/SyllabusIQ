import json
import unittest
from fractions import Fraction as F

from . import helpers  # noqa: F401
from syllabusiq import answers, content


class Numbers(unittest.TestCase):
    def test_forms_people_type(self):
        for text in ("3/2, 3/2, 0", "(3/2, 3/2, 0)", "1.5 1.5 0", "p = [1.50; 1.5, 0]", " 3 / 2 , 1.5,0 ", "+1.5, 1.5, 0."):
            self.assertEqual(answers.numbers(text), [F(3, 2), F(3, 2), 0], text)
        self.assertEqual(answers.numbers("\u22121, - 2 and -.5"), [-1, -2, F(-1, 2)])

    def test_nothing_is_evaluated(self):
        for text in ("__import__('os')", "2**9", "1e999999", "sqrt(2)", "1/0", "", "9" * 500, "1/2/3", "3+4"):
            with self.assertRaises(answers.Unreadable, msg=text):
                answers.numbers(text)

    def test_tolerance(self):
        self.assertEqual(answers.check("2.22, 4.44, 4.44", ["20/9", "40/9", "40/9"]), "correct")
        self.assertEqual(answers.check("2.2, 4.4, 4.4", ["20/9", "40/9", "40/9"]), "close")
        self.assertEqual(answers.check("2, 4, 4", ["20/9", "40/9", "40/9"]), "incorrect")
        self.assertEqual(answers.check("1, 2", ["1"]), "incorrect")

    def test_order(self):
        self.assertEqual(answers.check("5, 2", ["2", "5"], "numbers_equal_any_order"), "correct")
        self.assertEqual(answers.check("5, 2", ["2", "5"], "numbers_equal"), "incorrect")


class Packs(unittest.TestCase):
    def test_the_three_packs_load_and_keep_their_question_ids(self):
        packs = {p["id"]: p for p in content.packs()}
        self.assertEqual(set(packs), {"projection", "eigenvectors", "svd"})
        for p in packs.values():
            self.assertEqual(len(p["items"]), 10)
            self.assertEqual(p["status"], "draft")

    def test_every_numeric_question_fills_its_template(self):
        for p in content.packs():
            for i in p["items"]:
                for v in i.get("variants", []):
                    self.assertNotIn("{", content.question_text(i, v))

    def test_bad_packs_are_refused_whole(self):
        good = content.packs()[0]
        for change in ({"surprise": 1}, {"id": "../x"}, {"points": {}}, {"items": good["items"] + good["items"][:1]}):
            with self.assertRaises(content.BadContent):
                content.check_pack(good | change)
        for text in ('{"a": 1, "a": 2}', '{"a": NaN}', "{", "[" * 100000, '"' + "x" * 1_100_000 + '"'):
            with self.assertRaises(content.BadContent):
                content.load_json(text)


class Sets(unittest.TestCase):
    GOOD = {"skill": "explain", "familiarity": "same", "question": "Why?", "must_show": ["a reason"], "model_answer": "Because."}

    def read(self, *qs):
        return content.read_question_set(json.dumps({"questions": list(qs)}), "c")

    def test_written_and_numeric(self):
        a, b = self.read(self.GOOD, {"skill": "compute", "question": "2 of 4?", "answer": ["1/2", -1], "any_order": True})
        self.assertEqual((a["kind"], b["kind"], b["body"]["variants"][0]["answer"]), ("written", "numeric", ["1/2", "-1"]))

    def test_the_whole_set_is_refused_if_one_part_is_wrong(self):
        for bad in ({"skill": "magic"}, {"question": ""}, {"must_show": []}, {"must_show": "x"}, {"extra": 1}, {"answer": ["x"]}, {"familiarity": "new"}):
            with self.assertRaises(content.BadContent, msg=bad):
                self.read(self.GOOD, self.GOOD | bad)

    def test_general_prompts_exist_for_every_skill(self):
        items = content.general_items("c", "Bayes' rule", list(content.GENERAL), ["my point"])
        self.assertEqual(len(items), 20)
        self.assertTrue(all("{t}" not in i["body"]["question"] and i["body"]["must_establish"] and "points" not in i["body"]["must_establish"] for i in items))

    def test_the_drafting_request_matches_what_is_accepted(self):
        text = content.drafting_prompt("X", ["explain"], [])
        shape = text[text.index('{"questions"'):]
        self.assertEqual(len(content.read_question_set(shape, "c")), 2)


if __name__ == "__main__":
    unittest.main()
