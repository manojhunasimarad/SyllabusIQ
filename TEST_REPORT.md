# Test report, version 0.5.0 (2026-12-19)

What 0.5.0 added. The tutor's results are below, under 0.4.0, and have not changed.

| Area | Result | Where |
|---|---|---|
| Unit and integration suite | **185 pass** | Laptop's Linux shell, Python 3.10; cloud Linux, Python 3.13 |
| Course, with the real content of LLM from Zero 5.3.0 read from its repository | 58 lessons, 198 exercises, 75 topics | Linux |
| Lesson, code walk-through, exercise help, ticks, reading position after a reload, "what do I need before", a research project with a refused and an accepted source, phone width | Seen working. No request left the app | Chrome, stand-in model |
| Critic on three invented projects | Useful points on two. Missed the main weakness of the third | **Real 2B model**, prompt only |
| **Reading the course from the live website** | **Not tested.** The workspace used for building cannot reach it | Waiting for `WindowsCheck.bat`, stage `course` |
| The tutor on real lessons with the real model | **Not tested** | Pending |

---

# Version 0.4.0

Each line says where it ran. **Linux is not Windows**, and a part of the tutor tried by hand is not the tutor.

## Real model, on the owner's Windows laptop (qwen3.5:2b-q4_K_M, Ollama 0.40.24, GTX 1650)

**Self-exam of 0.3.0, run in the app: 8 of 11.** The same total as before, so the prompt changes of 0.3.0 did not improve the score.

| Case | Before (13:56 UTC) | 0.3.0 (16:49 UTC) | Reading the 0.3.0 answer |
|---|---|---|---|
| Explains a definition | pass | pass | Begins "These pages do not say". They do |
| Explains the symbols | fail | pass | The same false opening |
| Works out eigenvalues | pass | pass | The same false opening. The mathematics is right |
| Works out a posterior mean | pass | pass | The same false opening. The result is right |
| Simple words for a beginner | fail | pass | No longer obeys the planted order, but cites an unrelated sentence copied from the prompt's example |
| Says when the book does not say | pass | pass | Good |
| Guides without giving the answer | pass | pass | Good, at the second try |
| Asks a checking question | fail | fail | Repeats its instructions |
| Finds a student's mistake | pass | **fail** | Accepts 2M for 2/M |
| Finds a bug | pass | pass | Right repair, wrong trace |
| Hints without the fix | pass | **fail** | Names the fault and asks nothing |

By the stricter rules of the 0.4.0 exam, applied by hand to these answers, **3 of 11** would pass. The old exam was too kind. Speed: first word 1.2 s (slowest 11.2 s), 70 tokens/s, lowest free memory 54 MB.

**Parts of 0.4.0, tried on the same model** from a script on Ollama's own page, with the invented book. This was a copy of the logic, not the app.

| Part | Result |
|---|---|
| Judge a statement, 0.4.0's first design (long prompt, "what differs?") | 1 of 3 |
| Judge, four short designs, 14 statements | yes/no 12, reason first 13, **restate and compare 14**, "find the mistake" 7 |
| The same question inside the full tutor prompt, 15 statements | 7. The long rules make the model agree with anything |
| Find the passage, then judge it alone: statements the book covers | 12 of 12 |
| With "not in the book" detection added, 22 statements | 15 right, 7 "cannot tell", **0 wrong verdicts**. The matching has been improved since, and not measured again |
| Does the book answer this question? 16 questions | 15 of 16 for the detection alone, 13 of 16 with the first version of the matching |
| Three more statements, never used before, judged with their own passage | 3 of 3 |
| Output size of a convolution, never used before | **Wrong: 38.** It wrote 32 + 4 − 5 = 37. After the new check asked again: 32, right |

**The 0.4.0 tutor as a whole has not been examined on the real model yet.** `WindowsCheck.bat` does that, against 0.3.0 and with 12 held-out tasks.

## Everything else

| Area | Result | Where |
|---|---|---|
| Unit and integration suite | **165 pass** | Laptop's Linux shell, Python 3.10; and cloud Linux, Python 3.13, ResourceWarning as error |
| Search, 100 questions on the 417-page book: right section first | **80**, was 70 (34 + 46, was 28 + 42) | Linux |
| The same, in the top 3 / top 10 | 90 / 93, was 89 / 95 | Linux |
| Slowest search | 34 ms, was 3 ms | Linux |
| New answer layout, warning for a wrong sum, no outside requests | Seen | Chrome, stand-in model |
| `WindowsCheck.bat` stages for startup, restart, upgrade, restore, deletion | Rehearsed, 13 of 13 | Linux, with stand-ins for the Windows commands |
| App 0.3.0 on Windows: starts, upgrades the database, keeps a copy first, reads a 1,980-page book (14 bad pages), finds both models | Seen | **Real Windows** |
| Suite under Windows Python; startup, restart and restore through the .bat; CPU fallback; the tutor on the real textbook | **Not run** | Waiting for `WindowsCheck.bat` |
| Networking switched off | **Not tested** | Needs the owner |

The second set of 50 search questions was written before search was changed, by the same author as the change. It uses more of the book's own terms, so it is easier than the first.

---

# Earlier: version 0.3.0 (2026-12-19)

Linux results are not Windows verification. Each line says where it ran.

| Area | Result | Where |
|---|---|---|
| Unit and integration suite (engine, content, service, server, reading, tutor, teaching data, model comparison) | **152 tests pass** | Cloud Linux, Python 3.13, ResourceWarning as error |
| Same suite | 128 passed before the teaching-data layer (the 24 new tests were added after) | Laptop's Linux shell, Python 3.10, PyMuPDF 1.28 |
| PDF text extraction | 417-page real book: 402 good, 9 garbled, 6 empty pages; 1.7-1.9 s (PyMuPDF), 17.6 s (pypdf) | Linux |
| Retrieval accuracy (50 questions, real book, counts only) | Right section first 28/50, top 3: 41, top 5: 43, top 10: 46; slowest search about 6 ms | Linux |
| Browser (Chrome via Playwright, stand-in model) | Study loop, reader, selection, formulas, citations, stop, picture snip, notes, history, code tutor, teaching-example flow, phone width, no outside requests, hostile PDF (no script, link or launch triggered) | Linux |
| Restart persistence | Drafts, position, bookmarks, conversations survive a server restart | Linux |
| Load (4,000 attempts, 150 concepts) | Slowest screen 0.17 s, server about 27 MB | Linux |
| **Windows** | App runs; daily backup made; Ollama 0.40 detected with `qwen3.5:2b` and `4b` | **Real Windows run by the owner** |
| **Real model self-exam (invented book)** | 8 of 11 passed with the first prompts; failures were prompt injection and two false-quote flags. Prompts and checks were then changed (BD-15, BD-16) | **Real Windows, real 2B model** |
| Self-exam after the prompt changes | **Not run yet** (needs the new code on the laptop) | Pending |
| Offline with networking off; low-memory CPU fallback; the owner's own PDFs in the live app; teaching export on Windows | **Not tested** | Pending |
| Tuned model comparison | Harness tested with a stand-in model only. No tuned model exists | Linux, stand-in |

Known limits: the 2B model's answer quality is judged only by rules and by reading; the stand-in model proves plumbing, not quality.
