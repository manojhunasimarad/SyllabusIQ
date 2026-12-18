# UX design

Screens marked **R1** belong to the first release. The rest arrive as [the roadmap](PRODUCT_ROADMAP_V2.md) says. All wording and layouts are proposals to be tested with paper sketches first.

## Principles

1. **One next step.** The home screen offers a session, not a menu of features.
2. **Attempt before explanation**, except for beginners, who see a worked example first.
3. **The page stays quiet.** No AI text appears over or beside the book unless asked for.
4. **Say where everything came from.** Book, outside source and AI-generated content never look alike.
5. **The student decides.** Every plan, mark and suggestion can be changed.

## The student's journey

```mermaid
flowchart LR
  A[Set goal, date and hours] --> B[Short diagnostic]
  B --> C[Plan with a cut line]
  C --> D[Today's session]
  D --> E[Attempt unaided]
  E -->|gap| F[Read the pages that fix it]
  F --> G[Close the book and try a new question]
  E -->|solid| H[Schedule a retest]
  G --> H
  H --> D
  H --> I[Mixed mock round]
  I --> J[Readiness evidence]
  J --> C
```

## Before reading

### First use (R1)

Four questions, then a result. No account, model download or tour.

```
+----------------------------------------------------------+
|  What are you preparing for?                             |
|  (o) ML engineering interview   ( ) Exam   ( ) Learning  |
|                                                          |
|  When?   [30 January 2027]     Hours a day?  [2]         |
|  Rest or catch-up day?  [Sunday]                         |
|                                                          |
|  Add a book (optional)  [Choose PDF]                     |
|  Books stay on this computer.                            |
|                                         [Find my gaps]   |
+----------------------------------------------------------+
```

**Diagnostic (R1):** one question per concept, at most 12, about 25 minutes. Each has an "I don't know this yet" button, which is a normal answer and skips ahead. The diagnostic can be stopped and continued.

### Importing a book

- **R1:** Reads the outline, page labels and page count, and opens the book. If it is *Mathematics for Machine Learning*, the prepared concepts link to its pages. A different edition asks the student to confirm three pages.
- **Later:** For a book without a prepared pack, it shows the author's outline and index, and proposes page links for the student to confirm. It says plainly that no questions exist yet.

### Book overview (later)

```
+----------------------------------------------------------+
|  Mathematics for Machine Learning          417 PDF pages |
|                                                          |
|  IN YOUR PLAN                                            |
|  4.5 Singular Value Decomposition    p.119   Not tested  |
|      needs: 4.2 Eigenvalues          p.105   Holding     |
|  10.2 PCA: maximum variance          p.320   Not tested  |
|                                                          |
|  NOT NEEDED FOR THIS GOAL  (46 sections)      [Show]     |
+----------------------------------------------------------+
```

Difficulty is shown as "4 prerequisites, 2 not yet held", which the student can check. The app does not give a difficulty score.

### Plan and cut line (R1)

```
+----------------------------------------------------------+
|  26 concept hours until 30 January                       |
|                                                          |
|  THIS WEEK                                               |
|  1. Projection          unlocks PCA, least squares       |
|  2. Eigenvectors        unlocks SVD, PCA                 |
|  3. SVD                 explain, compare, derive         |
|  ...                                                     |
|  - - - - - - - - your time runs out here - - - - - - - - |
|  NOT PLANNED                                             |
|  Kernel methods         [Move up]                        |
+----------------------------------------------------------+
```

Moving one item up shows what drops below the line. A missed day causes a replan, with no penalty and no pile of overdue work.

### Book order or adaptive order?

**Both: goal-driven between sections, the author's order within a section.**

- Across sections, starting at page 1 wastes time on what the student knows or does not need.
- Within a section, the author builds notation and argument in sequence. Jumping between paragraphs breaks that.
- The evidence does not strongly favour either extreme. Giving learners full control over sequence has shown [effects near zero on average](LEARNING_SCIENCE_REVIEW.md), and adaptive ordering has mixed results.

A student can switch to "follow the book" at any time.

## During a session

### Today (R1)

```
+----------------------------------------------------------+
|  Thursday, week 2                          about 2 hours |
|                                                          |
|  1  Retest: projection, rank               15 min        |
|  2  Learn: singular value decomposition    50 min        |
|  3  Coding practice, elsewhere             45 min        |
|  4  Explain one thing from memory          10 min        |
|                                                          |
|  [Start]          Short on time? [25 minutes] [10]       |
+----------------------------------------------------------+
```

### Attempt, repair, check (R1)

**1. Attempt.** The book is closed.

```
+----------------------------------------------------------+
|  SVD · Compare                                           |
|  How does the SVD differ from eigendecomposition, and    |
|  when can you use one but not the other?                 |
|  +----------------------------------------------------+  |
|  | your answer                                        |  |
|  +----------------------------------------------------+  |
|  How sure are you?   [Guessing] [Fairly] [Certain]       |
|  [Hint]   [I don't know this yet]             [Check]    |
+----------------------------------------------------------+
```

**2. Mark.** The student sees the points a good answer needs and marks each one. Numeric answers are checked by code.

```
|  Your answer mentioned...                                |
|  [x] SVD exists for every matrix                         |
|  [ ] Eigendecomposition needs a square matrix with       |
|      enough independent eigenvectors                     |
|  [x] U and V have orthonormal columns                    |
|  You were "Certain" and missed a point. Worth a look.    |
```

**3. Repair.** The book opens at the pages for the missed point, next to a one-line purpose: "Read to find out when eigendecomposition fails. Pages 115 to 119."

**4. Check.** The book closes, and a *different* question tests the same point. Passing here means "shown once". The retest comes two days later.

### The reading workspace

In R1 the page fills the screen, with a slim bar holding the purpose and a "Done reading" button. Marks arrive in the next release.

```
+--------+--------------------------------------+----------+
| v      |                                      |          |
| Purpose|            the book page             |  (empty  |
| Pages  |                                      |  until   |
|        |   [selected text]                    |  asked)  |
|        |    Key · Stuck · Practise · Ask      |          |
+--------+--------------------------------------+----------+
```

### When should the AI speak?

**Hybrid, and quiet by default.** It acts unprompted at only two moments: one question before a section, and one after it. Everything else waits for the student. [Questions asked before reading help with what they cover, and hardly at all with anything else](LEARNING_SCIENCE_REVIEW.md), so they must target what matters.

### Help in layers: a paragraph on eigenvectors

The student selects text and chooses **Ask**. One layer opens at a time.

| Layer | What appears | Example |
|---|---|---|
| 0 | A question back | "What happens to the direction of this vector when A is applied?" |
| 1 | Intuition, in two sentences, with a picture if one exists | Directions that only stretch |
| 2 | The smallest numeric example | A 2 × 2 matrix, worked through |
| 3 | The skipped step in the derivation | Why the determinant must be zero |
| 4 | A menu: notation, prerequisite, common mistake, use in ML, interview use | One chosen item |

Layers 1 to 4 come from checked material where a concept pack covers them. Anything a model writes is labelled "AI-generated, may be wrong" and appears only after it passes [the marking and explanation tests](VALIDATION_STRATEGY.md).

## Marks and colours

**Decision: replace seven colours with three marks that say what the student wants to do next.**

| Mark | Look | Meaning | What happens |
|---|---|---|---|
| **Key** | Solid yellow highlight | I want to remember this | Offers a recall question in your own words |
| **Stuck** | Dashed magenta underline with "?" | I don't get this yet | Stays in a list until a later check is passed |
| **Practise** | Blue bar in the margin with a pencil | I should be able to do this myself | Becomes a closed-book task |

- **Why fewer:** the seven colours mix importance (green, grey), subject (blue, orange), outside demand (yellow) and the student's state (red). One equation can be four of those at once. The three marks ask a single question: what do I want to do with this?
- **Why action:** highlighting your own text had [a small average benefit for memory and a smaller one for comprehension](LEARNING_SCIENCE_REVIEW.md). Each mark therefore leads to an activity that has better evidence.
- **Interview relevance** becomes a small badge in the margin, because it describes outside evidence. It opens the sources behind it.
- **Who marks:** the student. Automatic highlighting is off. Suggestions may be requested after reading, at most three per section, each with a reason.
- **Accessible:** shape, line style and label carry the meaning, so colour is never needed. This follows [WCAG 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).
- **Lifelong:** the saved value is the mark's name, with the quoted text and page position. Marks export to plain text.

Your original categories are not lost:

| Was | Becomes |
|---|---|
| Green, core | Key |
| Blue, mathematics | Practise, when you must be able to do it |
| Yellow, interview | Badge with sources |
| Purple, advanced; orange, application | Optional note tags |
| Grey, supplementary | "Not planned", decided by the goal |
| Red, knowledge gap | Stuck |

No highlights exist yet, so nothing needs converting.

## After reading

| What the student should be able to do | How it is checked | Who decides |
|---|---|---|
| Explain, compare, apply, edge case | Written answer against specific points | Student, point by point |
| Compute | Number entered | Code |
| Derive | Steps on paper, then compare key steps | Student, step by step |
| Implement | Written in their own editor and run against a small supplied test file | The test file |

Each capability has one of five states:

| State | Evidence |
|---|---|
| Not tested | None |
| Learning | Last unaided attempt failed, or only succeeded with help |
| Shown once | One unaided success |
| Holding | Two unaided successes on different questions, at least three days apart, with no retest overdue |
| Slipped | Was holding, then failed |

An answer given with a hint or an open book is practice. It never counts as evidence. Even "Holding" is evidence of performance on those questions, not proof of understanding.

## Coming back

| After | The student sees |
|---|---|
| One day | Today's session. A quick retest of anything just learned comes at two days |
| One week | "5 retests, about 15 minutes", mixed across topics, then the next concept |
| One month | No pile of overdue work. A 15-minute sample of concepts that others depend on, then a new plan. "Holding" becomes "Retest due" rather than "Lost" |

A failure brings a different question the next day, and checks the prerequisite if it fails again. Passing widens the gap: 2, 7, then 14 days, always before the interview date. These intervals are a starting guess.

## Interview preparation

### Concept page: SVD (basic version in R1)

```
+----------------------------------------------------------+
|  Singular value decomposition                            |
|  Needs  Eigenvectors · Orthogonality      Unlocks  PCA   |
|                                                          |
|  Explain     What is it, in words?           Holding     |
|  Apply       Why is it useful?               Shown once  |
|  Compare     Versus eigendecomposition       Slipped     |
|  Compute     Find the singular values        Not tested  |
|  Derive      PCA from the SVD                Learning    |
|  Edge case   What if rank is deficient?      Not tested  |
|  Implement   PCA using a library SVD         Not tested  |
|                                                          |
|  Book  p.119-129    Interview evidence: none collected   |
+----------------------------------------------------------+
```

This page is also the concept explorer. "Needs" and "Unlocks" are links, which do the job of a knowledge graph. A drawn map appears only on request, and shows one concept with its direct neighbours.

### Evidence labels (interview release)

| Label | Meaning |
|---|---|
| **Official** | Published by the employer. Usually about the process, rarely actual questions |
| **Reported** | A named or anonymous person says they were asked this. Shows date, company as stated, and link |
| **Practitioner** | Written by someone with stated hiring experience |
| **Educational** | Teaches the topic. Makes no interview claim |
| **AI-generated** | Practice only |

"Reported" does not mean verified. We cannot confirm what happened in an interview. The app says "2 reports in your collection, 2024 and 2026", never "frequently asked".

### Mock round (interview release)

Five mixed questions in 45 minutes, with no topic names, no hints and follow-ups such as "why?" and "what if the matrix is not full rank?". Speaking aloud is encouraged. The result lists what was shown, what was missed and **what was not tested**.

### Readiness

```
|  30 January · 12 days left                               |
|  Planned capabilities: 58                                |
|    Holding 37    Shown once 11    Slipped 4    Not tested 6 |
|  Last mock: 3 of 5 complete answers                      |
|  Biggest risk: derivations (2 of 7 holding)              |
|  Not covered here: coding speed, system design           |
```

There is no readiness percentage and no prediction.

## Revision and progress

The revision list is part of Today, not a separate dashboard. One progress page shows states by concept, confidence against results, and time by activity. It leaves out pages read, streaks, badges and comparisons with other people.

## Screen sizes and accessibility

| Size | Layout |
|---|---|
| Wide (1200 px and over) | Page plus one panel |
| Laptop or tablet (768 to 1199 px) | Page, with the panel sliding over it |
| Phone-sized window | Today, retests and concept pages. Book pages open but are not optimised |

The app runs on the laptop and is not reachable from a phone in these releases.

- Everything works by keyboard, with visible focus and no drag-only actions.
- Text resizes to 200%, and the page has light, dark and sepia surrounds.
- Equation images carry a text description where a checked one exists, and otherwise say "Equation, description unavailable".
- Motion is minimal and follows the system setting. No timer is shown except in mock rounds, where it can be turned off.

## What each release shows

| Area | First release | Next | Later |
|---|---|---|---|
| Goal, diagnostic, plan, Today | Yes | | |
| Attempt, repair, check, retest | Yes | | |
| Book page opened at the right place | Yes | | |
| Concept page and simple progress | Yes | | |
| Three marks and notes | | Yes | |
| Interview evidence and mock rounds | | Yes | |
| AI help and feedback | | | If tests pass |
| Books without a prepared pack | | | Yes |
