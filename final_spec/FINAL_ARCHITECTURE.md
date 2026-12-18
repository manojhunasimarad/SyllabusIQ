# Final architecture

One local web app, one Python process, one SQLite file, and a folder of content packs. This confirms V2's structure, and adds what your fourth challenge showed was missing: how content is written, checked, reused and updated.

## System

```mermaid
flowchart LR
  subgraph App["Runs on the laptop, offline"]
    UI[React and PDF.js] --> API[FastAPI on 127.0.0.1]
    API --> CORE[Study rules]
    API --> DB[(SQLite)]
    API --> PDF[(Your PDFs)]
    CORE --> CHECK[Answer checks]
  end
  subgraph Make["Done in advance"]
    D[AI or person drafts] --> V[Automatic checks] --> H[Person checks] --> PACK[Content pack]
  end
  PACK --> API
```

**AI is on the preparation side only.** The running app contains no model in release 1.

| Part | Choice |
|---|---|
| Interface | React, TypeScript, Vite, PDF.js |
| Server | Python, FastAPI |
| Storage | SQLite |
| Book access | PyMuPDF, for the outline, labels and page count |
| Study rules | Plain functions, with no database or screen access |
| Answer checks | A short fixed list of NumPy functions |
| Model, search, parser, vectors | None in release 1 |

The privacy measures in `M1_PLAN.md` stay: local address only, Host and Origin checks, strict content policy, offline assets and network tests.

## Content packs

I drafted one pack, [orthogonal projection](sample_pack/projection.yaml), to test this structure.

### The key idea: write each fact once

A pack is built from **points**. A point is one fact, with its own ID, hint and common misconception. Everything else refers to points.

```mermaid
flowchart TB
  P[Point: residual] --> E[Explanation]
  P --> W[Worked example]
  P --> Q1[Question explain-1]
  P --> Q2[Question reason-3]
  P --> R[Hint when missed]
```

| Need | How points solve it |
|---|---|
| **Reuse** | A missed point finds its own hint, explanation and other questions |
| **No duplication** | A point belongs to one concept. Others link to it |
| **Marking** | The points are the marking list |
| **Repair** | The app knows which point was missed |
| **Coverage** | A script lists points that no question tests |

In the sample, 8 points support 8 written questions and 2 numeric templates. Every point is tested at least once.

### What each pack contains

- 5 to 9 points.
- One explanation, one prediction, one worked example.
- For each written skill, **four questions**: one in the same form, two changed, one unfamiliar.
- For Compute, **templates with fixed, checked variants**.
- Links to book sections. No book text.

**Why four?** Placement, the first check, the two-day retest and the one-week retest each need a new question. If a student misses and needs a fifth, the oldest question returns after at least 14 days, marked as seen before. It then counts as practice. If that happens often, the pack needs more questions.

### Avoiding duplicates

An automatic check flags repeated IDs, points with very similar wording, and questions that share the same points, skill and distance. A person decides. Similar wording can be fine, and different wording can hide the same question.

## Checking answers by program

### While preparing content

| Content | Check | Catches |
|---|---|---|
| Numeric answers | Recompute exactly with SymPy | Arithmetic errors |
| Algebraic identities | Simplify the difference, and try random values | Most false identities |
| Claims such as "always" | Try special cases: zero, repeated values, rank-deficient | Some false generalisations |
| Worked examples | Recompute each step | Wrong steps |
| Explanations, points, wording | **A person** | What code cannot |

**What I ran:** SymPy recomputed all 7 numeric variants in the sample and they were right. It also confirmed the worked example, the prediction, and that a non-symmetric projection matrix exists, which the final reasoning question relies on.

**What code missed:** my first worked example was mathematically correct and educationally poor. The point already lay in the plane, so the leftover was zero and the example showed nothing. I replaced it after rereading. This is why "passed by code" must never be shown as "checked by a person".

### While the student studies

The app accepts numbers, vectors and matrices. It tests the property that matters:

| Question | Check |
|---|---|
| A number or vector | Equal within a stated tolerance |
| A unit eigenvector | Unit length, and A v = λ v. Either sign is accepted |
| A basis | Right size, independent, spans the same space |
| An SVD | Orthonormal columns, non-negative singular values, and the product gives back A |

**Typed algebra is not accepted in release 1.** SymPy's own documentation says its text converter uses `eval`, and should not be given unsanitised input. Working on paper and comparing key steps is safer, and closer to an interview.

**Variants are fixed in advance**, not generated live. [STACK](https://docs.stack-assessment.org/en/STACK_question_admin/Deploying/), an established maths testing system, strongly advises the same, because random values can create impossible questions.

New numbers test Compute again. They never count as an unfamiliar question.

## Updating content without breaking records

Three rules:

1. **IDs are permanent.** A removed question is retired, and its ID is never reused.
2. **Each attempt keeps a copy** of the question, points and revision the student saw.
3. **States are calculated from attempts**, so they can be recalculated.

| Change | Example | Effect on past attempts |
|---|---|---|
| **Wording** | Fix a typo | None |
| **Meaning** | Add or correct an essential point, fix an answer | "Needs another look". Not counted until reviewed |
| **Retired** | The question was bad | Kept in history, not counted |
| **New** | Another question | None |

The author states the kind of change. A script refuses a "wording" change that touches an answer or the list of essential points, and asks about changes to a point's text.

For example, revision 2 of a question adds a missing condition. Your January answer stays visible beside the version you saw. The state may move from Holding to Shown once, with a message saying why, until you check that answer again.

## What one concept costs

| Step | Time | Basis |
|---|---|---|
| Draft the pack | Minutes of AI time | I drafted the sample in one pass, then replaced the worked example |
| Run automatic checks | Seconds | Ran on the sample |
| Solve 8 written questions | 32 to 40 min | Assumes 4 to 5 min each |
| Check points, hints and misconceptions | 10 to 15 min | Assumption |
| Check the explanation and worked example | 10 min | Assumption |
| Check templates and book links | 10 min | Assumption |
| Correct and recheck | 10 to 20 min | Assumption |
| **A person's time, per concept** | **About 70 to 95 min** | **Estimate. No person has checked the sample** |

Plan on **up to two hours** for each of the first packs.

**Outside comparison:** one study cites earlier work that puts writing hints by hand at [11 to 25 minutes per problem](https://pmc.ncbi.nlm.nih.gov/articles/PMC11125466/). It reports about 38 seconds to check one AI-written hint, for simpler algebra and statistics. Full tutoring systems have been estimated at [200 to 300 hours of work per hour of teaching](https://kilthub.cmu.edu/articles/journal_contribution/The_Cognitive_Tutor_Authoring_Tools_CTAT_Preliminary_Evaluation_of_Efficiency_Gains/6470495). Our packs are far simpler, and those figures are a warning against expanding them.

**Total for release 1:** 9 packs at 1.5 to 2 hours is **13.5 to 18 hours of checking**. V2's nine hours for 12 concepts was too low.

### Ways to lower it

1. Check the mathematics by code first, so a person reads only drafts that pass.
2. Reuse points across questions.
3. Use templates for Compute.
4. Write only the skills the goal needs.
5. Stop adding questions when each skill has four.

I rejected two shortcuts. Community writing needs a community we do not have. Automatic generation without checks gives up the product's main promise.

## Data

| Table | Holds |
|---|---|
| `goals` | Type, date, hours, rest day |
| `concepts`, `points`, `needs` | From packs |
| `targets` | Concept and skill wanted for a goal |
| `items` | Questions and variants, with revision and status |
| `plan_entries` | Order, path, above or below the cut line, student changes |
| `attempts` | Copy of the question, answer, point marks, confidence, help, distance, checker, delivery, time |
| `attempt_notes` | Corrections, "do not count this", second marker's view |
| `books`, `page_links` | Files by SHA-256, and page ranges |

Attempts are never edited. Notes are added beside them.

## Hardware

| | Release 1 | Later |
|---|---|---|
| This laptop | Expected to be enough; to be measured | A small model for rewording hints, if it passes |
| More RAM | Not needed | First thing to consider if a model passes its tests |
| Jetson Orin Nano Super | Not needed | Possible separate model server |
| Tesla V100 | No | No. NVIDIA's [CUDA 13 toolkit dropped it](https://developer.nvidia.com/blog/navigating-gpu-architecture-support-a-guide-for-nvidia-cuda-developers) |

## Known limits

- One person's check will miss errors. A second person sees only a sample.
- Points suit explanations and derivations with clear steps. They suit open design questions badly.
- Numeric checks cannot see a correct answer reached by wrong reasoning.
- Book links depend on the edition.
