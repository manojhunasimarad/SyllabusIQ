"""Text from PDFs, search, and reading memory."""
import unittest

from .helpers import BOOK, AppCase
from syllabusiq import textbook


class Text(unittest.TestCase):
    def test_cleaning(self):
        self.assertEqual(textbook.clean("eigen-\nvector \ufb01nds\u00ad x\x00"), "eigenvector finds x")
        self.assertEqual(textbook.clean("X-\nray and A-\nB"), "X-\nray and A-\nB", "only ordinary words are joined")

    def test_quality_is_honest(self):
        self.assertEqual(textbook.quality(BOOK[0]), "good")
        self.assertEqual(textbook.quality("", 1), "image")
        self.assertEqual(textbook.quality(""), "empty")
        self.assertEqual(textbook.quality("\ufffd\ue001 ab " * 40), "garbled")
        self.assertEqual(textbook.quality("( ) = + 1 2 3 { } [ ] ; : " * 30), "garbled")

    def test_pieces_keep_every_word_and_stay_short(self):
        text = " ".join(f"Sentence number {n} says something about topic {n % 7}." for n in range(200)) + " " + "x" * 3000
        got = textbook.pieces(text)
        self.assertTrue(all(len(p) <= textbook.CHUNK for p in got))
        self.assertTrue(all(any(f"number {n} says" in p for p in got) for n in range(200)))
        self.assertEqual(sum(p.count("x") for p in got), 3000)
        self.assertEqual(textbook.pieces(""), [])

    def test_search_words_are_never_operators(self):
        self.assertEqual(textbook.match(textbook.terms('the "projection" OR NEAR( onto* -x')), '"projection" OR "near" OR "onto"')
        self.assertEqual(textbook.terms("what is the of"), [])


class Reading(AppCase):
    def test_every_page_is_read_and_searchable(self):
        f = self.book()
        st = self.app.reading.status(f)
        self.assertEqual((st["status"], st["done"], st["bad"]), ("ready", 6, 0))
        self.assertEqual(self.app.reading.search("closest point of a subspace", f)[0]["page"], 3)
        self.assertEqual(self.app.reading.search("what happens when steps are too large", f)[0]["page"], 6)
        hit = self.app.reading.find("keeps its direction", f)["results"][0]
        self.assertEqual((hit["page"], hit["exact"]), (5, True))
        self.assertEqual(self.app.reading.find("zebra", f)["results"], [])
        self.assertEqual(self.app.reading.find('"; DROP TABLE pages --', f)["results"], [])

    def test_a_scan_says_so_and_is_never_quoted(self):
        f = self.book(words=["", "", ""], toc=())
        self.store.run("UPDATE pages SET quality = 'image'")
        self.store.run("UPDATE file_text SET pages_bad = 3")
        self.assertIn("OCR", self.app.reading.status(f)["message"])
        self.assertEqual(self.app.tutor.sources(f, 1, "", "vector", 5000), [])

    def test_a_damaged_file_fails_quietly(self):
        f = self.book()
        path = self.store.library / f"{f}.pdf"
        path.write_bytes(b"%PDF-1.4 broken")
        self.app.reading.add(f)
        self.app.reading.work()
        self.assertEqual(self.app.reading.status(f)["status"], "failed")
        self.assertEqual(self.app.reading.open(f)["pages"], 6)

    def test_work_cut_off_is_done_again(self):
        f = self.book()
        self.store.run("UPDATE file_text SET status = 'working', pages_done = 2")
        self.app.reading.start()
        self.assertTrue(self.app.reading.work())
        self.assertEqual(self.app.reading.status(f)["done"], 6)
        self.assertEqual(self.store.one("SELECT count(*) AS n FROM pages")["n"], 6)

    def test_position_bookmarks_notes_and_difficulties(self):
        f = self.book()
        r = self.app.reading
        self.assertEqual(r.open(f)["page"], 1)
        r.moved(f, 4, "1.25", 45, "2027-01-04")
        self.assertTrue(r.bookmark(f, 3))
        n = r.add_note("Remember the right angle", "note", f, 3, "The residual")
        r.hard("column space", f, 4)
        r.hard("column space", f, 4)
        o = r.open(f)
        self.assertEqual((o["page"], o["zoom"], len(o["bookmarks"]), o["notes"][0]["id"], len(o["hard"])), (4, "1.25", 1, n, 1))
        self.assertEqual(o["bookmarks"][0]["label"], "2 Orthogonal Projection")
        self.assertFalse(r.bookmark(f, 3), "pressing it again removes it")
        t = self.app.today()
        self.assertEqual((t["reading"][0]["page"], t["hard"][0]["text"]), (4, "column space"))
        self.assertEqual(len(r.notes(None, "right angle")), 1)
        self.assertEqual(r.notes(None, "nothing like it"), [])

    def test_notes_outlive_the_book(self):
        f = self.book()
        self.app.reading.add_note("Mine", "note", f, 3)
        self.app.remove_book(self.app.library_list()["books"][0]["id"])
        n = self.app.reading.notes()[0]
        self.assertEqual((n["text"], n["book_title"], n["page"], n["file_id"]), ("Mine", "Small Book", 3, None))
        for table in ("pages", "pieces", "pieces_fts", "file_text", "reading"):
            self.assertEqual(self.store.one(f"SELECT count(*) AS n FROM {table}")["n"], 0, table)

    def test_backups_leave_page_text_out_and_it_comes_back(self):
        f = self.book()
        self.app.reading.add_note("Mine", "note", f, 3)
        name = self.store.backup("by-hand").name
        self.assertFalse(b"BANANA" in (self.store.backups / name).read_bytes(), "page text is in the backup")
        self.store.restore(name)
        self.app.reading.start()
        self.assertEqual(self.app.reading.search("closest point", f), [])
        self.app.reading.work()
        self.assertEqual(self.app.reading.search("closest point", f)[0]["page"], 3)
        self.assertEqual(self.app.reading.notes()[0]["text"], "Mine")

    def test_reading_never_changes_what_has_been_shown(self):
        f = self.book()
        before = self.app.progress()["concepts"]
        for p in range(1, 7):
            self.app.reading.moved(f, p, "1", 600, "2027-01-04")
        self.assertEqual(self.app.progress()["concepts"], before)


if __name__ == "__main__":
    unittest.main()
