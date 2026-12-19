# Final implementation roadmap

This would replace M1 to M6. `ROADMAP.md` stays unchanged until you approve.

> **19 December 2026: for one user.** R1b, the trial with classmates, is replaced by R1c, your own use. See [SINGLE_USER_REDESIGN.md](SINGLE_USER_REDESIGN.md). Proposed, not approved.

```mermaid
flowchart LR
  R0[R0 Paper trial] -->|your approval| R1[R1 Build the study loop]
  R1 --> A[R1a Your own trial] -->|promising| B[R1c Four weeks of real use]
  A -->|promising| MB[MB-2 Two real books] --> R2
  B -->|go| R2[R2 Marks and interviews] --> R3[R3 Library search] --> R4[R4 Live AI help]
  R1 -.-> L[Hint experiment, outside the app]
  L -.->|if it passes| R4
```

## R0: content and paper trial

**Question:** is the approach worth testing in R1? The five parts of that question, and the decision rule, are in [the validation plan](FINAL_VALIDATION_PLAN.md).

| Work | Who | Time (estimate) |
|---|---|---|
| Finish the projection pack. Draft eigenvectors and SVD | Claude | Not your time |
| Check three packs: 24 written questions and 6 templates | You | 4.5 to 6 h |
| Solve 10 of those 30 questions without the answers | An independent reviewer | About 1 h |
| Walk 3 to 5 students through the paper screens, including the marks comparison | You | 3 to 5 h |
| Short retest with each student, 2 to 3 days later | You | 0.75 to 1.25 h |
| Write up the results | You and Claude | 0.75 to 1.5 h |
| **Your total** | | **About 9 to 14 h** |

**No application code, installed packages, hardware or live AI.** The steps are in [FINAL_R0_CHECKLIST.md](FINAL_R0_CHECKLIST.md). R0 ends with a written go or stop recommendation. **R1 needs your separate approval.**

This table is R0 as approved. A version for one person, about 6 to 8 hours, is proposed in [SINGLE_USER_REDESIGN.md](SINGLE_USER_REDESIGN.md), section 3, and needs your decision.

## R1: the study loop

**Question:** is the method promising against your usual way of studying?

**In R1:** first learning and revision, written and untimed, on nine concepts, with a small library of your own books.
**Not in R1:** interview or exam mode, mixed rounds, timers, spoken answers, interview evidence, highlighting, live AI.

Built in five steps. Each one works before the next starts:

| Step | Delivers | Finished when |
|---|---|---|
| 1. Packs and storage | Safe pack loading, permanent concept IDs and revisions, separate book and concept tables, migrations, backup and restore | A bad pack is refused, an updated one keeps old attempts, and S-5 and S-6 pass |
| 2. Study rules | Placement, states, retest dates, plan, the three judgements of an answer | Tests cover every rule in [the learning model](FINAL_LEARNING_MODEL.md) |
| 3. Attempt loop | Answer, mark, "needs review", repair, retest, for revision first | You can complete a full revision session |
| 4. First learning and Today | First-learning screens, daily plan, gaps and prerequisites | Both paths work from start to finish |
| 5. Library and safety | Several PDFs, subjects, primary and supplementary, hand-made links, concept name search, right page, export, delete everything | **All of S-1 to S-9 and B-1 to B-8 pass** |

Local-only access and the network guard (S-1 to S-3) are in place from the first step that starts a server. The full list is in [the architecture](FINAL_ARCHITECTURE.md), with a map of what comes from `M1_PLAN.md`.

**Content:** packs 4 to 9, one from each R1a pair, written only after the coin is tossed. That is 48 written questions and 12 templates. Checked all at once, they would take an estimated 9 to 12 hours. Under the single-user proposal, you check each question just after its first use instead. All nine packs hold 72 written questions and 18 templates.

**Then two trials:**

- **R1a:** you, comparing 12 concepts. Six use packs 4 to 9, and six use your usual method.
- **R1c:** you, for four weeks of ordinary use on a real goal. It runs only if R1a is promising. It replaces R1b, the pilot with classmates.

**Optional, outside the app:** the hint-rewording experiment, using the models already installed. You would judge 100 short outputs. A pass makes live hints a candidate for R4. Bringing them forward would need your approval.

### MB-2: two real books

After R1a, link eight concepts in two very different books, and one scan. Check that pages, notation, conflicts and progress all hold up. It takes about 4 to 6 hours, and is set out in [MULTI_BOOK_VALIDATION_PLAN.md](MULTI_BOOK_VALIDATION_PLAN.md). It is separate from R0 and from R1c.

**Gate to R2:** R1a is promising, R1c meets its "go" criteria, and MB-2 finds no fault in the data model that is still open.

## R2: marks, interviews and exams

**Question:** does it help someone through a real preparation period?

- The marks you approve, and notes. Tests CO-1 and CO-2 from `M1_PLAN.md` come first.
- The third entry path: interview or exam preparation, with mixed opening rounds.
- Interview evidence that you paste in, with source, date and label.
- Mock rounds with follow-up questions, spoken or timed.
- PCA, least squares, regularisation and other concepts your target needs.

**Gate:** one person completes a full preparation period, and at least 80% of sampled Holding skills pass a later test.

## R3: search across the library

- Search inside your books, with filters by subject, book and edition.
- Page links proposed from the outline, index and text search, which you confirm.
- Moving links to a new edition, finding near-copies, and recognising text in scans, all locally.
- Embeddings, only if they beat keyword search across books (MB-3).
- EPUB.
- A pack editor, if packs are still worth their cost.
- A parser comparison, only if a feature needs paragraphs.

**Gate:** a new 10-concept topic can be added within the cost measured in R0.

## R4: live AI help

- Suggested missing points, and explanations of selected text.
- Only features that passed their tests.

**Gate:** with it, you do no worse on later unaided questions.

## Feature classes

| Class | Features |
|---|---|
| **First release (R1)** | Packs, placement, first learning and revision, plan, attempts, marking, prepared hints, repair, retests, concept page, library of several PDFs, several sources per concept, concept name search, export, backup, delete |
| **Next (R2)** | Marks, notes, interview and exam path, mixed and mock rounds, timed and spoken answers, interview evidence, more concepts |
| **Advanced** | Search inside books, suggested links, EPUB, pack editor, embeddings |
| **Experimental** | Live hints, AI marking suggestions, paragraph parsing, finding conflicts between books, cross-book explanations, handwriting, speech, adaptive retest timing |
| **Avoid** | Chatbot home screen, automatic highlighting, readiness percentage, interview frequency claims, scraping, streaks, leaderboards, agent frameworks, graph database, cloud sync, running student code in the app |

## Your time

| Stage | Hours | Basis |
|---|---|---|
| R0 | About 9 to 14 | The table above |
| R1 content | Not yet known | Checking moves into study time. R0 would measure it. Checked all at once: 9 to 12 |
| R1a trial | About 12 to 14 of study, plus 3 to 4 of tests, over several weeks | 12 concepts at 60 to 70 minutes, and 48 final questions |
| MB-2 | About 4 to 6 | Linking and comparing eight concepts in two books |
| R1c | Your normal study time | Four weeks of ordinary use |
| An independent person | None required. About 1, if someone offers | Solve 10 questions |

I have left out calendar dates, because R0 exists to replace these estimates with measurements.

## What happens to earlier work

| Work | Outcome |
|---|---|
| M0 benchmarks | Kept, and still reproducible |
| M1 plan | Not built as written. Its migration rules, backups and privacy tests are reused in R1, and its coordinate formula in R2 |
| Extraction rules | Frozen |
| Ollama and models | Kept for the optional hint experiment |
| V1 and V2 documents | Kept unchanged as history |
