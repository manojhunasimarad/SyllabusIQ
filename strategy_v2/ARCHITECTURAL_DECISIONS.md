# Product and architecture decisions for V2

**Status: all proposed.** `DECISIONS.md` is unchanged. If you approve, I will add these there as new entries and mark which older ones they replace.

**Confidence** is my judgement: high means I would be surprised to be wrong. **Prototype** says what must be tried before building fully. Numbered evidence refers to [LEARNING_SCIENCE_REVIEW.md](LEARNING_SCIENCE_REVIEW.md).

## The four that matter most

### V2-01: Build a study coach, not a PDF reader or chatbot

- **Choice:** Plan, attempt, repair and retest are the product. Books supply the repair.
- **Why:** Deciding what to do and proving it are the gaps that existing tools leave.
- **Alternatives:** Reader with AI panel; adaptive professor; general learning system.
- **Trade-off:** Less impressive at first sight, and it asks more of the student.
- **Evidence:** Findings 1 to 3, 14 and 17. Weaker for mathematics than in general.
- **Confidence:** Medium-high. **Prototype:** Yes, on paper (R0).

### V2-02: Use checked content before AI-generated content

- **Choice:** Concept packs written in development and checked by a person. No model runs in R1.
- **Why:** The models on this laptop gave at most 7 fully correct answers of 10, and the best AI tutoring result relied on expert solutions.
- **Alternatives:** Generate questions live; a cloud model; a larger local model.
- **Trade-off:** Only 12 concepts at first, and hours of checking.
- **Evidence:** M0; findings 18 to 20.
- **Confidence:** High for R1, medium that it scales. **Prototype:** Yes, 3 packs.

### V2-03: Measure capabilities, with evidence

- **Choice:** Track concept and kind of performance. Count only unaided attempts. Show states, never percentages.
- **Why:** "Understands SVD" cannot be observed. "Compared SVD with eigendecomposition, unaided, twice" can.
- **Alternatives:** Pages read; one mastery score; a statistical student model.
- **Trade-off:** More detail to present. Self-marking can be generous.
- **Evidence:** Findings 15 to 17. The exact "holding" rule is my hypothesis.
- **Confidence:** High on the principle, medium on the rule. **Prototype:** Yes.

### V2-04: Stop M1 and remove paragraph extraction from the critical path

- **Choice:** Link concepts to pages. Use the student's own text selection. Choose a parser later, by comparison.
- **Why:** 29 of 70 real paragraphs and 25 of 50 equation detections were right.
- **Alternatives:** Improve our rules now; adopt MinerU or Docling now.
- **Trade-off:** No clickable paragraphs, and less precise page references.
- **Evidence:** Real-book grading in [VALIDATION_STRATEGY.md](VALIDATION_STRATEGY.md).
- **Confidence:** High. **Prototype:** No.

## Learning experience

| ID | Choice | Why | Alternatives | Trade-off | Evidence | Confidence | Prototype |
|---|---|---|---|---|---|---|---|
| V2-05 | Goal order between sections, author's order within | Saves time without breaking the argument | Book order; fully adaptive | Student may feel they skip the book | Weak: finding 21, and the book's links | Medium | R0 |
| V2-06 | Novices see an example first; others attempt first | The same help can aid one and slow another | One opening for all | Depends on a short diagnostic | Findings 9, 10 | High | R0 |
| V2-07 | AI is quiet: one question before, one after, help on request | Protects attention and effort | Explain every paragraph; wait always | Some students want more guidance | Findings 11, 17. The exact mix is a hypothesis | Medium | Sketches |
| V2-08 | Help opens in layers, starting with a question | Keeps some thinking with the student | Full explanation at once | An extra click for those in a hurry | Findings 8 to 10 | Medium | Sketches |
| V2-09 | Three marks: Key, Stuck, Practise | Easier to choose, and each leads to a task | Seven colours; two; free colours | Loses categories at a glance | Finding 13; accessibility guidance. The number three is a hypothesis | Medium | Sorting exercise with 5 people |
| V2-10 | Highlighting is by the student. Suggestions only on request, after reading | Automatic marks remove the choosing | Automatic; none | Instructor-made highlights did help comprehension (g = 0.44), so good suggestions may have value later | Finding 13 | Medium | R2 |
| V2-11 | Fixed retests at 2, 7, 14 days | Simple and explainable with little data | FSRS; student's choice | Not personal | Findings 3 to 5. Intervals are a hypothesis | Medium | Compare later |
| V2-12 | Prerequisites as "Needs" and "Unlocks" links, not a large graph | Answers the question the student has | Interactive graph screen | Less striking | Reasoning; finding 12 favours building maps over viewing | High | No |

On V2-10, finding 13 deserves an honest note: highlights supplied by an instructor did better than students' own. Those were made by people who knew the material. The local models have not earned that trust.

## Interview intelligence

| ID | Choice | Why | Alternatives | Trade-off | Evidence | Confidence | Prototype |
|---|---|---|---|---|---|---|---|
| V2-13 | Five evidence labels; "reported", never "verified" | We cannot confirm what was asked | One reliability score | More to read | Nature of the sources | High | No |
| V2-14 | The student collects public sources by link and paraphrase. No scraping | Respects terms, and keeps evidence traceable | Automatic crawling; buying data | Small, uneven collection | Platform terms, partly from secondary sources | High | R2 |
| V2-15 | Show counts in the local collection, never frequency | A handful of posts cannot show frequency | Popularity ranking | Less exciting | Your rules; basic sampling | High | No |
| V2-16 | Reserve time for coding and system design, but do not teach them yet | Interviews test them, and good tools exist | Build everything; ignore them | Sends the student elsewhere | Amazon's process page | High on need, low on the exact hours | R0 interviews |

## Technology

| ID | Choice | Why | Alternatives | Trade-off | Confidence | Prototype |
|---|---|---|---|---|---|---|
| V2-17 | Keep React, FastAPI, SQLite and PDF.js | Suitable, local and already agreed | Desktop app; notebook; plugin | Two languages | High | No |
| V2-18 | Find pages by pack, outline, index and text before embeddings | Cheaper and easier to check | Full RAG first | Weaker for vague questions | High | No |
| V2-19 | No agents, graph database or vector database | No flow needs them | Popular frameworks | None now | High | No |
| V2-20 | Models return only after passing tests on real answers | Fluent errors are the main danger | Release with a warning | Slower to feel like a "professor" | High | Any time after R1 |
| V2-21 | Buy no hardware now | R1 to R3 need no GPU | More RAM; Jetson; V100 | None now | High | No |

## Effect on existing decisions

| Existing | Proposed outcome |
|---|---|
| D-001, D-002, D-003, D-006, D-007, D-008, D-009, D-016 | Keep. Vector storage is not built until needed |
| D-004, D-005 | Already superseded or confirmed after M0 |
| D-010 FSRS | Delay. Replaced by V2-11 for now |
| D-011 2B default model | Keep as a measurement. No model is used in R1 |
| D-012 4B model as background checker | Withdraw until it passes the marking test |
| D-013 embedding model | Keep for when embeddings are needed |
| D-014 our extraction rules | **Withdraw.** Failed on the real book |
| D-015 checked hints | Keep. Now part of every pack |
| D-017, D-019, D-020 in `M1_PLAN.md` | Keep for R1 and R2 |
| D-018 lines, merge and split | Drop |
| D-021 server decides the quote | Reconsider in R2, because lines are no longer stored |
| D-022 import in a separate process | Drop for R1. Reading an outline is light |

Your standing project instructions call the seven colours permanent. V2-09 changes that, so it needs your explicit yes, and the instructions should then be updated.

## What I need you to decide

1. **Direction:** V2-01 to V2-04 together.
2. **Colours:** V2-09, three marks in place of seven.
3. **Starting R0:** the paper trial with three concepts, which needs a few hours of your time for checking and studying.

Rejecting V2-01 would change most of the rest. Rejecting V2-09 alone would change little.
