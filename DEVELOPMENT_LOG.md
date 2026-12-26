# Development log

## 2026-12-26: bounded public-source discovery
- Added an opt-in GitHub repository API search and a refresh for the 11 repositories supplied by the owner. Only explicit query words and public repository metadata pass through the fixed-host `public_github.py` boundary; no credentials, project notes, book text or repository contents are sent.
- Search results remain leads. The research database records project-scoped daily star snapshots for measured star growth, and the UI distinguishes that from GitHub's official weekly Trending page.
- Added ten browser-only social/developer discovery links. They are not scraped and cannot be treated as primary evidence; detected repository-code licenses do not automatically license documentation, quiz text or paid services.
- Added the GitHub metadata boundary to the architecture and recorded this narrow exception to BD-32. Tests use fake responses; no external metadata or user research data is copied into the repository.

## 2026-12-18: technical discovery
- Inspected Windows and WSL2 with read-only commands. Nothing was installed.
- Ran throwaway extraction probes on `mml-book.pdf` outside this folder, using the installed PyMuPDF. Output was counts only, except 12 contents headings.
- Results: 417 pages, 104 contents entries, about 2,100 body paragraphs, 7,338 of 12,198 blocks dominated by mathematics, 223 of 300 sampled rectangles recovered at least 98% of their text.
- Keyword search under 0.3 ms per query; exact search of 5,000 random 768-dimension vectors about 1 ms.
- Not measured: model speed, embedding quality, equation grouping, table accuracy.
- Created these six documents as proposals. No application code, tests or Git repository yet.

## 2026-12-18: M0 benchmarks
- Owner approved M0 and SQLite with NumPy vectors.
- Created the repository; `.gitignore` was the first commit.
- Installed Ollama 0.40.23 for the current user. Set `OLLAMA_NO_CLOUD=1` and `OLLAMA_MAX_LOADED_MODELS=1`; the server log confirms that cloud is disabled. It listens on 127.0.0.1 only.
- Downloaded five models, about 6.5 GB.
- Ran speed, stability, teaching, equation, embedding and extraction tests. Results: `M0_RESULTS.md`; raw data: `benchmarks/results/`.
- Book text was processed locally and only counts were printed.
- Fixed during the work: position markers recorded before paragraphs began; tall brackets dropped as control characters.
- Not done: hand check of the real-book sample.

## 2026-12-18: M1 planning
- Wrote `M1_PLAN.md`. No application code was written and nothing was installed.
- Ran the plan's migration SQL on a throwaway database: reached version 4, rolled back a failing migration, rejected 8 of 8 invalid rows, left no rows after deleting a book.
- Checked coordinates on a synthetic cropped page at four rotations. PyMuPDF text coordinates were constant; its transformation matrix lost the crop offset when the page was rotated.

## 2026-12-18: R0 preparation and multi-book design

- Wrote the eigenvector and SVD packs, and extended the projection pack. All three are drafts.
- Added a checker for the packs, and a builder for printable sheets. Both are document tools, not application code. Nothing was installed.
- The checks passed. A fault in the sheet builder had let old PDFs pass for new ones. It was found by looking at the pages, and fixed.
- Designed the library so that progress belongs to concepts, and not to books.

## 2026-12-19: R0 revision 3 corrections

- Checked the R0 materials in a separate session: `r0/INDEPENDENT_CHECK.md`. The owner approved its seven corrections.
- Applied them as revision 3. Placement now follows the learning model; a repeated question is no longer counted; retention retests are reported apart from new-problem retests; two duplicate SVD variants were replaced; one SVD fact was reworded; i and -i are accepted; eigenvalue pairs are accepted in either order. Details: `r0/CHANGELOG_REVISION_3.md`.
- Added `r0/tools/test_revision3.py`, a document test. Nothing was installed, no application code was written, and nothing was committed.
- The original checker passed 82 checks with 0 failures, then stopped at its book-overlap step because PyMuPDF is missing in the Linux shell; the overlap rule run with pdftotext found 0 shared 8-word runs. The new tests pass on revision 3 and fail 52 times on revision 2. Details: `r0/REVISION_3_VALIDATION_REPORT.md`.
- The revision 2 sheets were moved to `r0/print/revision2_baseline/`.
- Not done: any person's check of the packs; rebuilding the sheets with Edge on Windows.

## 2026-12-19, evening: state verified, and single-user redesign

- The owner reported a later Windows session: original checker 85 passed and completed; revision 3 tests 207 passed, 1 skipped; one failure when rebuilding with Edge; 48 failures against revision 2. These replace the figures in the entry above.
- Ran both test programs again in the laptop's Linux shell: 82 passed before the missing PyMuPDF stopped the original checker; 207 passed and 1 skipped; 52 failures against revision 2. The difference between 48 and 52 is not explained. Details: `r0/REVISION_3_VALIDATION_REPORT.md`, section 8.
- Backed up revision 3 to `private/`, which Git ignores. All 33 files matched their checksums after unpacking, and the patch applies to `283dfbe`.
- The owner decided that SyllabusIQ is for their use alone. Wrote `final_spec/SINGLE_USER_REDESIGN.md` as a proposal, and aligned nine documents in `final_spec/`. The R0 section of the validation plan, the R0 checklist, `DECISIONS.md` and `ROADMAP.md` were not changed.
- Brought `PROJECT_HANDOFF.md` up to revision 3.
- No pack, sheet, tool or test was changed. Nothing was installed or pushed.
- The owner then approved two local commits: revision 3 with the project notes, and the single-user proposal. The proposal itself is not approved.

## 2026-12-19, night: first version of the app

- The owner changed direction: build now, and learn from real use. R0's manual review was paused before anything was recorded.
- Built version 0.1.0 in `app/`: study loop with placement, lesson, repair and retests; five evidence states worked out from attempts; daily plan with reasons; book import and sections as concepts; concepts of the owner's own, marked against their key points; pasted question sets; notes from any screen; progress, backups, restore, export and deletion.
- Nothing was installed. The app uses Python's standard library, SQLite and the browser. Departures from the approved architecture are in `BUILD_DECISIONS.md`.
- Tests: 84, covering the study rules, whole sessions over several weeks, storage, access from other websites, and private text in logs. They pass on Python 3.13 in a cloud workspace and on Python 3.10 in the laptop's Linux shell.
- A run through the screens in Chrome, including a restart in the middle of an answer, found and fixed layout faults. No request left the app.
- Real textbook, in a throwaway folder: 417 pages and 104 sections read in 2 seconds, and the three packs' page suggestions matched sections 3.8, 4.2 and 4.5.
- With 4,000 made-up answers and 150 concepts, the slowest screen took under 0.2 seconds in the cloud workspace. The server used about 27 MB of memory.
- **Not done:** running under Windows Python, a session with networking off on Windows, a hostile PDF, and any use by the owner.

## 2026-12-19 (late): 0.3.0
- Tutor prompts hardened after the real-model self-exam (8 of 11): book text in `<book>` tags, citation example, "Yes, that is right / Not quite" judging, hand-trace prompt for bugs, stricter hint-leak and false-quote checks. Self-exam not yet re-run on the new code.
- Added opt-in teaching-data layer (candidates, owner-approved examples, local export), recurring-mistake report, base-vs-tuned comparison harness, and `LOCAL_KNOWLEDGE_AND_TUNING.md` (architecture, tuning research, decision gate). No fine-tuning was done: the data does not exist yet and the 4 GB GPU cannot train the 2B.
- Added `RUN_GUIDE.md`, `TEST_REPORT.md`, BD-15 to BD-19.

## 2026-12-19 (night, second session): 0.4.0
- Ran the self-exam of 0.3.0 in the running app on Windows: 8 of 11, no better than before. Reading the answers showed that the exam missed false "These pages do not say" openings and a citation copied from the prompt. Details: `TEST_REPORT.md`.
- Causes: three were prompts (a sentence dictated word for word, an example that was copied, a verdict asked for before any comparison), one was missing code (code hints were never checked), and one was the exam.
- Rebuilt how typed questions are answered: the model points to a sentence, code finds it in the book, and only then is the answer written. Statements are judged in a short prompt of their own. Code writes "Not quite." and "These pages do not say.", so they follow from what was found.
- Added a check of plain arithmetic (`sums.py`), after the model wrote 32 + 4 - 5 = 37. A wrong sum makes it answer again once, and is pointed out if it stays.
- Search now counts the section around a passage, and plays down index and reference pages: right section first for 80 of 100 questions, from 70. Embeddings were not added: M0's own figures show no clear gain over this, and a second model costs memory and 10 to 35 s for each switch.
- The exam has 28 tasks, 12 of them held out. The old 11 are still scored by the old rules.
- Added `WindowsCheck.bat`, `tools/windows_check.py` and `tools/check_book.py`. They have not run on Windows yet: opening File Explorer failed twice with a Windows error, and the owner had not started the file when this was written.
- Found: the only book in the app is a cookbook, as the main book for Linear algebra. `mml-book.pdf` is in the project folder and has never been added. The owner's library was not changed.
- Wrote `RESEARCH_FOUNDATION.md`: one design for the research, experiment and career parts. No code for it yet.

## 2026-12-19 (night, third session): 0.5.0
- Read the source of the owner's course, LLM from Zero 5.3.0 (`manojhunasimarad.github.io`, commit 95c96c6): 58 lessons in 15 stages, 198 exercises, 75 topics with what each one needs, 28 papers. IDs are promised never to change, and lessons and exercises have their own addresses. There is no licence for the course itself. It is the owner's own, and only its lessons and exercise texts are kept here, on this laptop.
- 58 of the 174 exercises named in lessons come from Open-Deep-ML. They are linked, not copied.
- Added the course to the library, with a lesson screen beside the tutor, help on exercises, reading position, ticks, "what do I need before", and suggestions from the owner's own books.
- Looked at the 27 research screenshots. They show a general method: every finding has one of nine tags, and nothing is verified until the original was opened. Built that for any field, in nine stages from idea to publication, with exports to Markdown, CSV and BibTeX.
- Tied the two together: a project's topics show what to learn first, in order, from the course and the owner's books.
- The critic was tried on the real 2B with three invented projects. It noticed a single run for each setting, and a cause claimed from a correlation. It did not notice a gap claimed after one search, which the rules do catch.
- The owner asked for this before the Windows check had run, so it was built without waiting for the tutor's gate. The gate still stands for calling the tutor reliable.
