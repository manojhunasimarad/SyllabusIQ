# SyllabusIQ: final product specification

18 December 2026, corrected the same day before R0. Proposed for approval. Nothing has been built. Where this set and `strategy_v2/` differ, this set is the current proposal. The earlier documents are unchanged. [FINAL_CONSISTENCY_REVIEW.md](FINAL_CONSISTENCY_REVIEW.md) lists every correction.

> **19 December 2026: for one user.** This page now describes a tool for its owner alone. See [SINGLE_USER_REDESIGN.md](SINGLE_USER_REDESIGN.md). Proposed, not approved.

## Recommendation in brief

**Build a study coach that picks your next step, makes you attempt it, repairs the gap from your own books, and tests you again later without help.** It reports what you have shown, and says just as clearly what has never been tested.

**It belongs to you, not to one textbook.** Your library can hold many books, editions and notes. Each concept has one learning record, however many books explain it.

The first release covers **nine checked concepts**, runs offline, and uses no live AI.

## What changed since V2

Your seven challenges exposed real weaknesses in V2. These are the changes that matter:

| V2 said | Now | Why |
|---|---|---|
| Seven capability types | **Five skills**, plus two conditions: how unfamiliar the question was, and how the answer was delivered | Transfer and communication describe *how* you performed. They are not separate kinds of knowledge |
| One opening, varied by a diagnostic | **Three entry paths**, chosen by performance. Release 1 has two: first learning and revision. Interview or exam preparation is release 2 | The same student can be new to SVD and rusty on projection |
| Three questions per capability | **Four** for each written skill. Compute uses two numeric templates | Three run out: one to place you, one to check, two to retest |
| 12 concepts, 108 items | **9 concepts**, with 72 written questions and 18 numeric templates | Comparing six pairs of concepts needs only six new packs. The other six concepts use your usual method |
| "Holding" after two passes three days apart | Two passes **at least seven days apart** | Three days is weak evidence of keeping something |
| Success if 10 points better and ahead in 4 of 6 pairs | Ahead in 5 or 6 pairs, and only a signal to continue, **never proof** | With no real effect, chance alone gives 4 or more wins about 34% of the time |
| You check every question, and you are the test student | **Someone else**, or published exercises, must supply your final test | You cannot be fairly tested on questions you have checked |
| AI help arrives in release 4 | AI helps **write** hints now. A small live experiment can run beside release 1 | Pre-written hints can be checked before use. Live ones cannot |

## Who it is for

You, and nobody else: an engineer preparing for machine learning interviews alongside postgraduate study, with technical books, limited time and a date or goal.

It is not a product for other students. It has no accounts, sharing or onboarding for strangers, and it makes no claim about how well it would work for anyone else.

## The product in one loop

```mermaid
flowchart LR
  G[Goal, date, hours] --> P[Place each concept]
  P -->|new| F[First learning]
  P -->|rusty| R[Revision]
  P -->|solid| T
  F --> C[New question, book closed]
  R --> C
  C --> T[Retest days later]
  T -->|missed| X[Repair that point]
  X --> C
  T -->|shown again| E[Evidence]
  E -.-> M[Mixed mock round, release 2]
```

## The six-week question, answered

You have 84 hours. Keeping one day a week free for catching up leaves 72. V2 gave 26 of those to concepts, and the rest to coding, system design, mock interviews and project stories. That split remains.

This describes the full product, not release 1. The starting point of each concept changes how far 26 hours goes. **This example uses assumed times and an assumed mix, not measurements:**

| Path | Minutes each, with retests | Concepts | Hours |
|---|---|---|---|
| New | 70 | 13 | 15.2 |
| Rusty | 30 | 17 | 8.5 |
| Already solid | 10 | 14 | 2.3 |
| **Total** | | **44** | **26** |

If everything were new, only about 22 concepts would fit. Placing you correctly in week one could therefore save more time than any other feature.

| Question | Answer |
|---|---|
| Learn first? | The missing prerequisite that unlocks the most planned concepts |
| Read? | Only the pages for the point you missed. New concepts get the full section |
| Understand deeply? | Each concept has target skills. In release 1 every concept has three |
| Practise? | The target skills you have not yet shown |
| Skip? | Everything below a visible cut line, and reading for concepts you have already shown |
| Revise? | What is due, with a different question each time |
| Ready? | Evidence per skill, untested skills listed by name, and mock rounds from release 2 |

The first release demonstrates this on nine concepts. It does **not** yet cover a whole interview.

## First release

**Included**

- Goal, optional date, hours and placement.
- Two learning paths: first learning and revision.
- A daily plan with one start button and a cut line.
- Attempt, point-by-point marking, repair and retest.
- A library of your own PDFs, grouped by subject, each primary or supplementary.
- Several sources per concept, linked by hand, and opened at the right page.
- Search by concept name or alias, across your linked books.
- A concept page showing what is shown, what is not, and what it depends on.
- Checked hints, in order from smallest to largest.
- Export and delete everything.

**Not included:** interview or exam mode, mixed rounds, timed or spoken answers, interview evidence, live AI, highlighting, paragraph detection, search inside book text, automatic linking, other topics, coding practice.

**Release 2:** marks, interview and exam preparation, mixed rounds, and interview evidence with sources.

**The nine concepts** are the three from the paper trial, plus one from each of six pairs, chosen by coin. The [validation plan](FINAL_VALIDATION_PLAN.md) lists them.

## What makes it different

I found no product that combines all five of these. Each exists separately elsewhere.

1. It tells you what has **never been tested**, instead of hiding it in an average.
2. It repairs gaps from **books you already own**.
3. It plans backwards from a date, and **shows what it left out**.
4. It tests explanation and derivation, as well as answers.
5. It is private and works offline.

**The honest comparison:** [Math Academy](https://mathacademy.com/courses/mathematics-for-machine-learning) is far ahead in breadth, with 301 mathematics topics, placement and spaced review. SyllabusIQ is only worth building if evidence of skill, your own books and interview preparation matter to you. If pure mathematics coverage is the goal, use Math Academy.

## Does it fit your hardware?

Release 1 needs a browser, a small Python server and one database file. It needs no GPU and loads no model. I expect the 8 GB laptop to be enough, and release 1 will measure it.

## Success and failure

The product succeeds if you can do more, unaided, weeks later, for the same study time. [The validation plan](FINAL_VALIDATION_PLAN.md) sets out what each trial can and cannot show.

**I would stop the project if** you would not use it again after the paper trial, if a pack keeps taking more than three hours to check, or if release 1 shows no advantage, and still shows none after one improved repeat.

## Main risks

| Risk | Likelihood | Response |
|---|---|---|
| Checking content takes too long | High | Measure the first three packs; stop rule above |
| Generous self-marking | High | Point-by-point marking, separate label, marking a sample again after two weeks |
| Checking questions uses them up | High | Check each question just after its first use, instead of all in advance |
| No independent checker is available | High | Program checks, comparison with the book, published exercises as the final test, and the label "No independent check" |
| Being wrong often is discouraging | Medium | Short sessions, honest wording, easier step after two misses |
| The method helps less in mathematics than elsewhere | Medium | The [evidence is thinner there](FINAL_LEARNING_MODEL.md), so we test before building more |
| The library grows into the product | Medium | One library screen in release 1. Search and suggestions wait for R3 |
| Features creep back in | High | Release gates and the avoid list in [the roadmap](FINAL_IMPLEMENTATION_ROADMAP.md) |

## The set

| Document | Answers |
|---|---|
| [SINGLE_USER_REDESIGN.md](SINGLE_USER_REDESIGN.md) | What changes with one user, and what is lost |
| [FINAL_LEARNING_MODEL.md](FINAL_LEARNING_MODEL.md) | Entry paths, skills, evidence and the role of AI |
| [FINAL_UX_SPEC.md](FINAL_UX_SPEC.md) | Screens and wording |
| [FINAL_ARCHITECTURE.md](FINAL_ARCHITECTURE.md) | System, content packs, answer checking and updates |
| [MULTI_BOOK_ARCHITECTURE.md](MULTI_BOOK_ARCHITECTURE.md) | How many books share one learning record |
| [BOOK_AND_CONCEPT_DATA_MODEL.md](BOOK_AND_CONCEPT_DATA_MODEL.md) | Tables and rules for books and concepts |
| [MULTI_BOOK_VALIDATION_PLAN.md](MULTI_BOOK_VALIDATION_PLAN.md) | How to test that design |
| [FINAL_VALIDATION_PLAN.md](FINAL_VALIDATION_PLAN.md) | What to measure, and what it can prove |
| [FINAL_IMPLEMENTATION_ROADMAP.md](FINAL_IMPLEMENTATION_ROADMAP.md) | Order, effort and gates |
| [FINAL_DECISION_REGISTER.md](FINAL_DECISION_REGISTER.md) | Every major decision, with its evidence and limits |
| [FINAL_DECISIONS_REQUIRED.md](FINAL_DECISIONS_REQUIRED.md) | The decisions that need you |
| [FINAL_R0_CHECKLIST.md](FINAL_R0_CHECKLIST.md) | How to run the paper trial |
| [FINAL_CONSISTENCY_REVIEW.md](FINAL_CONSISTENCY_REVIEW.md) | What was corrected before R0, and what remains uncertain |
| [sample_pack/projection.yaml](sample_pack/projection.yaml) | One drafted concept. **Not yet checked by a person** |
