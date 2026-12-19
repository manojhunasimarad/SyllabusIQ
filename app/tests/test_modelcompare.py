"""The comparison harness: a tuned model is only recommended when nothing got worse, and never replaces the base."""
import json
import tempfile
import unittest
from pathlib import Path

from .fake_ollama import FakeOllama, GB
from syllabusiq import modelcompare as mc
from syllabusiq.localai import LocalAI
from syllabusiq.tutor import RULES

BOOK = "<book>\n[1] The residual x minus p is orthogonal to every vector in U.\n</book>"


def record(i, kind, user, reference):
    return {"messages": [{"role": "system", "content": RULES}, {"role": "user", "content": user}, {"role": "assistant", "content": reference}], "meta": {"id": i, "kind": kind}}


RECORDS = [record(1, "explanation", BOOK + "\n\nThe student asks: Explain this.", "The residual is orthogonal [1]."),
           record(2, "socratic", BOOK + "\n\nThe student asks: I am stuck on 2 plus 2.", "What do you get if you add 2 to itself?"),
           record(3, "maths", BOOK + "\n\nThe student asks: What is half of 9 plus 1?", "Half of 9 is 4.5, plus 1 gives 5.5.")]


class Score(unittest.TestCase):
    def test_a_made_up_quotation_source_and_page_are_all_noticed(self):
        s = mc.score("explanation", 'The book says "every vector is always orthogonal to nothing at all" [4] on page 9.', RECORDS[0])
        self.assertTrue(s["false_quote"] and s["unknown_source"] and s["names_page"] and s["hallucinated"])

    def test_a_grounded_answer_is_clean(self):
        s = mc.score("explanation", "The residual is orthogonal to every vector in U [1]. That is why p is closest.", RECORDS[0])
        self.assertFalse(s["hallucinated"] or s["no_citation"])

    def test_hints_must_be_questions_that_do_not_give_the_result(self):
        self.assertFalse(mc.score("socratic", "What happens if you add the number to itself?", RECORDS[1])["hint_bad"])
        self.assertTrue(mc.score("socratic", "The answer is 4. Does that help?", RECORDS[1])["hint_bad"])
        self.assertTrue(mc.score("socratic", "Think about adding.", RECORDS[1])["hint_bad"])

    def test_maths_is_compared_with_the_owners_numbers(self):
        self.assertFalse(mc.score("maths", "Half of 9 is 4.5, so the total is 5.5.", RECORDS[2])["missing_reference_numbers"])
        self.assertTrue(mc.score("maths", "Half of 9 is 4, so the total is 5.", RECORDS[2])["missing_reference_numbers"])


class Compare(unittest.TestCase):
    def setUp(self):
        self.fake = FakeOllama()
        self.addCleanup(self.fake.close)
        self.fake.models.append({"name": "siq-tuned", "digest": "c", "size": int(1.9 * GB), "can": ["completion", "vision"]})
        self.ai = LocalAI(port=self.fake.port)
        self.out = Path(tempfile.mkdtemp(prefix="siq-cmp-"))

    def reply(self, good, bad):
        self.fake.reply = lambda b: (bad if b["model"] == "siq-tuned" else good)(b)

    @staticmethod
    def sensible(b):
        u = b["messages"][-1]["content"]
        if "stuck" in u:
            return "What do you get if you add 2 to itself?"
        if "half" in u:
            return "Half of 9 is 4.5, plus 1 gives 5.5."
        return "The residual is orthogonal to every vector in U [1]."

    def test_a_tuned_model_that_makes_things_up_is_not_recommended(self):
        self.reply(self.sensible, lambda b: 'The book says "the residual is never anything but a very large number indeed" [5].')
        r = mc.run(self.ai, "qwen3.5:2b-q4_K_M", "siq-tuned", RECORDS, self.out)
        self.assertEqual(r["verdict"]["recommend"], "keep_base")
        self.assertTrue(any("makes things up" in x for x in r["verdict"]["reasons"]))

    def test_an_equal_model_still_waits_for_the_owner_then_follows_the_blind_choices(self):
        self.reply(self.sensible, self.sensible)
        r = mc.run(self.ai, "qwen3.5:2b-q4_K_M", "siq-tuned", RECORDS, self.out)
        self.assertEqual(r["verdict"]["recommend"], "needs_owner_review")
        sheet = json.loads((self.out / "blind_review.json").read_text("utf-8"))
        self.assertEqual(len(sheet), 3)
        self.assertNotIn("tuned", json.dumps(sheet).lower().replace("siq-tuned", ""), "the sheet must not say which answer is which")
        key = json.loads((self.out / "compare.json").read_text("utf-8"))["key"]
        for item in sheet:                                         # the owner always prefers the tuned answer
            item["choice"] = "A" if key[str(item["id"])] == "A=tuned" else "B"
        (self.out / "blind_review.json").write_text(json.dumps(sheet), "utf-8")
        out = mc.reveal(self.out)
        self.assertEqual((out["wins"]["tuned"], out["recommend"]), (3, "consider_tuned"))

    def test_unfinished_review_is_not_counted(self):
        self.reply(self.sensible, self.sensible)
        mc.run(self.ai, "qwen3.5:2b-q4_K_M", "siq-tuned", RECORDS, self.out)
        with self.assertRaises(SystemExit):
            mc.reveal(self.out)

    def test_the_base_model_is_never_touched(self):
        self.reply(self.sensible, self.sensible)
        mc.run(self.ai, "qwen3.5:2b-q4_K_M", "siq-tuned", RECORDS, self.out)
        names = {b["model"] for b in self.fake.asked}
        self.assertEqual(names, {"qwen3.5:2b-q4_K_M", "siq-tuned"})


if __name__ == "__main__":
    unittest.main()
