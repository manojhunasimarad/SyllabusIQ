# SyllabusIQ V2: product vision

18 December 2026. Proposal for the owner's review. Nothing here is approved or built.

## Executive summary

**SyllabusIQ should be a study coach that decides what you do next, and proves what you can do without help.** The books are its source material. They are not its centre.

Our current plan builds a PDF reader first, then an AI teacher, and only reaches learning features at the third milestone. I recommend reversing that order, for three reasons:

1. **The learning evidence favours attempting, feedback and delayed retesting.** Highlighting and rereading, which a reader supports best, rank low. See [the review](LEARNING_SCIENCE_REVIEW.md).
2. **Our paragraph extraction fails on the real book.** I checked the 120 crops in your review sheet: 29 of 70 paragraphs and 25 of 50 equations were right. My earlier 95% figure came from synthetic documents and did not carry over. See [the critique](PRODUCT_CRITIQUE.md).
3. **The models your laptop can run are not yet trustworthy teachers.** In M0, the 2B model gave 4 fully correct answers out of 10 at best.

**The first release therefore uses no AI while you study.** It contains 12 carefully checked concepts from linear algebra to PCA. For each one you attempt a question, read only the pages that fix the gap, answer again unaided, and are retested days later. It tests whether the idea improves learning before we build the expensive parts.

**What I need from you:** approval of this direction, or changes to it. The decisions are in [ARCHITECTURAL_DECISIONS.md](ARCHITECTURAL_DECISIONS.md).

## The problem worth solving

A student has six weeks, two hours a day, several textbooks and a machine learning interview. Books explain, chatbots answer and question banks ask. The student still has to decide what to study, when to stop, and whether they are ready.

Those are the decisions students make worst alone, because [feeling fluent is not the same as having learned](https://pubmed.ncbi.nlm.nih.gov/31484770/).

## Purpose

> Turn the books you own and the time you have into capabilities you can demonstrate unaided, and show you honestly which ones you have.

The unit of progress is a **capability**: one concept plus one thing you can do with it. "Derive PCA from the SVD" is a capability. "Read chapter 10" is not.

## How it answers the six-week question

| Question | What SyllabusIQ does |
|---|---|
| What to learn first? | Runs a short diagnostic, then starts with the missing prerequisite that blocks the most planned concepts |
| What to read? | Opens the specific pages for the gap your attempt showed |
| What to understand deeply? | Sets a target per concept: explain, compare, apply, compute, derive, implement or handle edge cases |
| What to practise? | Gives unaided questions of that kind, then mixes topics |
| What to skip? | Draws a visible cut line where your hours run out, and lists everything below it |
| What to revise? | Retests what is due, with a different question each time |
| How to know you are ready? | Shows evidence per capability and the result of mixed mock rounds, never a percentage |

### The budget makes skipping unavoidable

Six weeks at two hours a day is 84 hours. Keeping one day a week for catching up leaves **72**.

An interview loop covers more than textbook theory. Amazon's [applied scientist page](https://atoz.amazon/en-us/jobs/hiring-process/interview-prep/applied-scientist), for example, lists coding, knowledge depth and breadth, and four interviews in the loop. A default split, adjustable to the job:

| Week | Concepts | Coding | ML system design | Mocks and project stories | Total |
|---|---|---|---|---|---|
| 1 | 7 | 4 | 0 | 1 | 12 |
| 2 | 7 | 4 | 1 | 0 | 12 |
| 3 | 5 | 4 | 2 | 1 | 12 |
| 4 | 4 | 4 | 3 | 1 | 12 |
| 5 | 2 | 3 | 3 | 4 | 12 |
| 6 | 1 | 3 | 3 | 5 | 12 |
| **Hours** | **26** | **22** | **12** | **12** | **72** |

At about an hour per concept, including retests, that is room for roughly **26 concepts**. The split and the hour are my assumptions, to be corrected by your own timings.

By comparison, reading the 384 pages of *Mathematics for Machine Learning* from chapter 1 to chapter 12 would take 19 to 38 hours at three to six minutes a page. Reading it all would consume most or all of the concept time without a single check.

SyllabusIQ teaches the concept hours. For coding and system design it reserves the time and records the result, but sends you elsewhere to practise.

## What it deliberately does not do

- Replace books, courses, a coding practice site or a human mock interviewer.
- Summarise books so that they need not be read.
- Chat about anything at any time.
- Predict interview success, or claim how often a question is asked.
- Reward time spent, pages read or streaks.
- Claim to detect understanding. It collects evidence of performance.

## How it differs

| Alternative | What it does well | What SyllabusIQ adds |
|---|---|---|
| PDF reader | Reading and marking | Decides which pages matter today, and checks the result |
| Gemini Notebook ([renamed from NotebookLM in July](https://blog.google/innovation-and-ai/products/gemini-notebook/notebooklm-gemini-notebook/)) | Answers, [quizzes and flashcards](https://blog.google/technology/google-labs/notebooklm-app-quizzes-flashcards/) from your sources | Plan against a deadline, delayed retests, local storage |
| Generic RAG chatbot | Quick answers | Makes you attempt first |
| Anki | Scheduling memory | Tests reasoning, derivation and transfer, with pages to repair gaps |
| [Math Academy](https://mathacademy.com/courses/mathematics-for-machine-learning) | 301 connected maths topics with diagnostics and spaced review | Your own books, interview capabilities, works offline |
| Interview sites | Large question banks | Links each question to the concept, pages and your evidence |

**Math Academy is the strongest competitor, and for pure mathematics it is far ahead of us.** If your only goal were the maths, I would suggest trying it first. SyllabusIQ earns its place by joining your own books, a deadline and interview-style proof in one private tool.

## Why someone would still use it in month three

Novelty fades, and [planning prompts alone rarely keep people going](https://news.cornell.edu/node/319503). My hypotheses for what lasts:

- **It removes a daily decision.** Opening it shows one session, already chosen.
- **It notices forgetting.** Retests find what slipped before an interviewer does.
- **It holds something personal.** Your past explanations, errors and proofs of skill accumulate.
- **It ends.** Each session has a finish line, and each goal has a date.

If students stop returning after two weeks without prompting, the product has failed, however good the technology is.

## Main risks

| Risk | Likelihood | Response |
|---|---|---|
| Writing and checking good questions takes too long | High | Start with 3 concepts, then 12; record the time for each |
| Students mark themselves too generously | High | Answer before reveal; mark point by point; blind re-marking; numeric answers checked by code |
| The loop works no better than ordinary study | Medium | Test this first, on paper, before building |
| Effort feels like failure, so people leave | Medium | Short sessions, honest framing, worked examples for beginners |
| It becomes an interview cramming tool | Medium | Delayed retests and new question forms |
| We rebuild what Math Academy already does | Medium | Stay with owned books, interviews and privacy |
| Scope grows back | High | Release gates and the avoid list in [the roadmap](PRODUCT_ROADMAP_V2.md) |

## Documents

| Document | Question it answers |
|---|---|
| [LEARNER_PERSONAS.md](LEARNER_PERSONAS.md) | Who is it for? |
| [LEARNING_SCIENCE_REVIEW.md](LEARNING_SCIENCE_REVIEW.md) | What does the research support? |
| [PRODUCT_CRITIQUE.md](PRODUCT_CRITIQUE.md) | What is wrong with the current plan? |
| [UX_DESIGN.md](UX_DESIGN.md) | What does the student see and do? |
| [SYSTEM_ARCHITECTURE_V2.md](SYSTEM_ARCHITECTURE_V2.md) | How is it built? |
| [TECHNOLOGY_RESEARCH.md](TECHNOLOGY_RESEARCH.md) | Which tools, and why? |
| [VALIDATION_STRATEGY.md](VALIDATION_STRATEGY.md) | How will we know it works? |
| [PRODUCT_ROADMAP_V2.md](PRODUCT_ROADMAP_V2.md) | What comes first? |
| [ARCHITECTURAL_DECISIONS.md](ARCHITECTURAL_DECISIONS.md) | What exactly am I asking you to approve? |
