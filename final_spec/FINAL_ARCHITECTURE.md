# Final architecture

> **19 December 2026: for one user.** Each question gains a check status and date. The structure is unchanged. See [SINGLE_USER_REDESIGN.md](SINGLE_USER_REDESIGN.md). Proposed, not approved.

One local web app, one Python process, one SQLite file, a folder of content packs, and a library of your own books. **The learning engine does not depend on any book.** This confirms V2's structure, and adds what your fourth challenge showed was missing: how content is written, checked, reused and updated.

## System

```mermaid
flowchart LR
  subgraph App["Runs on the laptop, offline"]
    UI[React and PDF.js] --> API[FastAPI on 127.0.0.1]
    API --> CORE[Study rules]
    API --> DB[(SQLite)]
    API --> PDF[(Your library)]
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

The security and privacy requirements, including what is reused from `M1_PLAN.md`, are set out below.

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

In the sample, 9 points support 8 written questions and 2 numeric templates. Every point is tested at least once.

### What each pack contains

- 5 to 9 points.
- One explanation, one prediction, one worked example.
- Two written skills, with **four questions each**: one in the same form, two changed, one unfamiliar.
- Compute, with **two templates of four fixed, checked variants each**.
- Notation, with accepted alternatives.
- A record of who or what has checked it. "Machine" never means a person.
- Optional links to book sections, as suggestions. A pack works with any book, or none. No book text.

That makes 10 questions to check per pack, 30 for R0 and **90 for all nine packs**. The [learning model](FINAL_LEARNING_MODEL.md) has the full count.

**Why four?** Placement, the first check, the two-day retest and the one-week retest each need a new question. If a student misses and needs a fifth, the oldest question returns after at least 14 days, marked as seen before. A pass then counts as practice. If that happens often, the pack needs more questions.

### Avoiding duplicates

An automatic check flags repeated IDs, points with very similar wording, and questions that share the same points, skill and familiarity. A person decides. Similar wording can be fine, and different wording can hide the same question.

## Checking answers by program

### While preparing content

| Content | Check | Catches |
|---|---|---|
| Numeric answers | Recompute exactly with SymPy | Arithmetic errors |
| Algebraic identities | Simplify the difference, and try random values | Most false identities |
| Claims such as "always" | Try special cases: zero, repeated values, rank-deficient | Some false generalisations |
| Worked examples | Recompute each step | Wrong steps |
| Numeric variants | Try common mistakes on purpose | Variants where a wrong method gives the right answer |
| Explanations, points, wording | **A person** | What code cannot |

**What I ran on the corrected sample:** a throwaway script, not kept in the project, recomputed all 8 numeric variants, the worked example and the prediction. It tested every point on about 200 random cases, and the least-squares statement by calculus on one. Random cases support a statement but do not prove it. I also went through each proof by hand.

**What code caught:** two answers I had typed wrongly in new variants, and two older variants in which a common mistake gave the right answer.

**What code missed:** my first worked example was mathematically correct and educationally poor. The point already lay in the plane, so the leftover was zero and the example showed nothing. I replaced it after rereading. A later reading also found that the pack asked students to prove symmetry without stating it as a point anywhere, and that one question left an assumption out. This is why "passed by code" must never be shown as "checked by a person".

### While the student studies

The app accepts numbers, vectors and matrices. It tests the property that matters:

| Question | Check |
|---|---|
| A number or vector | Every part within 0.01 of the exact answer, unless the item says otherwise. Decimals and simple fractions are accepted |
| A unit eigenvector | Unit length, and A v = λ v. Either sign is accepted |
| A basis | Right size, independent, spans the same space |
| An SVD | Orthonormal columns, non-negative singular values, and the product gives back A |

How answers, reasoning and independence are judged is in section 4 of [the learning model](FINAL_LEARNING_MODEL.md).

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
| Draft the pack | Minutes of AI time | I drafted the sample in one pass, then corrected it twice |
| Run automatic checks | Seconds | Ran on the sample |
| Solve 8 written questions | 32 to 40 min | Assumes 4 to 5 min each |
| Check points, hints, misconceptions and notation | 15 to 20 min | Assumption |
| Check the explanation and worked example | 10 min | Assumption |
| Solve one variant of each template, and check the method | 8 to 10 min | Assumption |
| Compare with the book section | 15 to 20 min | Assumption |
| Correct and recheck | 10 to 20 min | Assumption |
| **A person's time, per concept** | **1.5 to 2 hours** | **Estimate. No person has checked the sample** |

The earlier figure of 70 to 95 minutes left too little time for comparing with the book.

**Outside comparison:** one study cites earlier work that puts writing hints by hand at [11 to 25 minutes per problem](https://pmc.ncbi.nlm.nih.gov/articles/PMC11125466/). It reports about 38 seconds to check one AI-written hint, for simpler algebra and statistics. Full tutoring systems have been estimated at [200 to 300 hours of work per hour of teaching](https://kilthub.cmu.edu/articles/journal_contribution/The_Cognitive_Tutor_Authoring_Tools_CTAT_Preliminary_Evaluation_of_Efficiency_Gains/6470495). Our packs are far simpler, and those figures are a warning against expanding them.

**Total for release 1:** 9 packs at 1.5 to 2 hours is **13.5 to 18 hours of checking**: 4.5 to 6 in R0, and 9 to 12 in R1. V2's nine hours for 12 concepts was too low.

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
| `attempts` | Copy of the question, answer, answer result, reasoning result, point marks, confidence, help, familiarity, checker, review status, time |
| `attempt_notes` | Corrections, "do not count this", second marker's view |
| `works`, `editions`, `files`, `sections`, `page_labels`, `shelves` | Your library. Files are identified by SHA-256 |
| `concept_names`, `source_links`, `differences` | Aliases, places in books, and where books differ |

Attempts are never edited. Notes are added beside them.

### Many books, one record

Concepts hold progress, and books hold places to read. An attempt stores no book, so adding, switching or deleting one cannot change what you have shown. [MULTI_BOOK_ARCHITECTURE.md](MULTI_BOOK_ARCHITECTURE.md) explains the design, and [BOOK_AND_CONCEPT_DATA_MODEL.md](BOOK_AND_CONCEPT_DATA_MODEL.md) gives the tables and ten rules, M-1 to M-10.

Release 1 needs no vector database, search index or model for this.

## What is reused from M1_PLAN.md

I reread the original file for this mapping. It has not been changed.

| Requirement | Where in `M1_PLAN.md` | Used in |
|---|---|---|
| **Migrations:** numbered SQL files, checksums, a backup first, one transaction each, refusal to start on error | Section 1; tests DB-1 to DB-4 | R1. The **rules** are reused. The SQL files are not, because their tables are for paragraphs, highlights and corrections |
| **Backups:** before each migration and daily, keeping seven | Section 6 | R1 |
| **File identity:** SHA-256, and files stored by hash | Sections 6 and 9 | R1 |
| **Import limits:** 500 MB, PDF signature, clear refusals | Sections 7 and 9; test EX-4 | R1 |
| **Separate process for opening PDFs** | Structure; D-022 | R1. V2 proposed dropping this. I now propose keeping it, so that a damaged file cannot stop the app |
| **PDF.js files served locally; scripts, forms and links off** | Section 2; test PR-6 | R1 |
| **Privacy and network tests** | Section 9; tests PR-1 to PR-10 | R1 |
| **Coordinate formula** | Section 3; tests CO-1 and CO-2 | **R2**, with marks. R1 only opens a page, so it stores no positions |
| **Highlight anchors and saving** | Section 4; tests AN-1 to AN-5 | R2, adapted to the approved marks |
| Paragraph extraction, merge and split, re-import copying | Sections 5 and 6; tests EX-1 to EX-3, BL, RE | Not reused |

`M1_PLAN.md` does **not** cover safe YAML loading, a tested restore, complete deletion including backups, or student answers in logs. Those requirements are new here.

## Security and privacy: conditions for accepting R1

R1 is not finished until every test passes. **None has been written or run.**

| ID | Requirement | Passes when | Source |
|---|---|---|---|
| **S-1** | Localhost only | The server listens on `127.0.0.1` alone, and refuses connections through the laptop's network address | PR-9 |
| **S-2** | No unexpected network use | Browser and server tests record no outside request, and a full session works with networking off | PR-1 to PR-5 |
| **S-3** | Other websites cannot use the app | Every request, including reads, needs the exact expected `Host`. That is the defence against DNS rebinding. A foreign `Origin` is refused, changes need our own header, and no cross-origin permission is granted | PR-8 |
| **S-4** | Safe PDF handling | Damaged, encrypted, oversized and non-PDF files get a clear refusal. Opening has a time limit and runs in its own process. If that process crashes, no answer is lost. A hostile PDF triggers no script, request or file access | PR-6, EX-4, D-022 |
| **S-5** | Safe pack loading | Only the safe YAML loader is used. Packs with object tags, aliases, duplicate or unknown keys, or over 1 MB are refused whole. Pack text is shown as text, never run as HTML | New |
| **S-6** | Backup and restore | A backup restored into an empty folder passes SQLite's integrity and foreign key checks, and every attempt matches. A failed restore leaves the current data untouched | Backup from section 6; restore is new |
| **S-7** | Complete deletion | After a confirmation listing what will go, the database and its side files, PDFs, **all backups**, logs, temporary files and browser drafts are gone. The app then starts empty | New |
| **S-8** | Private logs | Unique phrases planted in a PDF, its file name, an answer and a note appear in no log, error message, request address or crash report | PR-7, extended to answers |
| **S-9** | Nothing private in Git | PDFs, databases and the data folder are refused before a commit | PR-10 |

**Details that are easy to miss**

- FastAPI's standard validation errors can repeat what the user sent. Ours must not, or an answer could reach a log.
- A standard YAML loader silently keeps the last of two identical keys. A duplicated answer would go unnoticed.
- `M1_PLAN.md` lets a deleted book remain in backups until they expire. That still applies to deleting **one book**, and the app says so. "Delete everything" removes the backups too.
- Browser spell checking and translation can send typed text away, so both are turned off in answer boxes, as `M1_PLAN.md` requires for notes.

**Limits:** files exported elsewhere are the student's to delete. Deletion cannot promise that nothing is recoverable from an SSD with special tools, or from backups made by Windows or other software. Browser extensions can read any page.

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
- Book links depend on the edition. Each one belongs to a single file.
