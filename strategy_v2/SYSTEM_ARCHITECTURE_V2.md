# System architecture V2

The shape stays the same: one local web app, one Python process, one SQLite file. **The centre moves from the document to the capability**, and the AI and parsing layers become optional.

## First release

```mermaid
flowchart LR
  subgraph Laptop
    UI[React interface and PDF.js] --> API[FastAPI on 127.0.0.1]
    API --> DB[(SQLite)]
    API --> PDF[(PDF folder)]
    PACK[Checked concept pack files] --> API
  end
```

It uses no model, embeddings, background worker, paragraph parser or network connection.

## Later releases

```mermaid
flowchart LR
  UI[Interface] --> CORE[Study core: plan, attempts, evidence]
  CORE --> DB[(SQLite)]
  CORE -. optional .-> FIND[Finding pages: outline, index, text search]
  CORE -. if it passes tests .-> LLM[Ollama: hints, marking help]
  FIND -. if needed .-> VEC[Embeddings]
  FIND -. if needed .-> PARSE[Layout parser]
  USER((Student)) -- pastes a link and notes --> CORE
```

Dotted parts can be missing or broken and the study core still works.

## Modules

| Module | Owns | Release |
|---|---|---|
| `packs` | Loading and checking concept packs | 1 |
| `study` | Attempts, evidence states, retest dates | 1 |
| `planner` | Goal, hours, order, cut line | 1 |
| `books` | File, outline, page labels, page links | 1 |
| `marks` | Key, Stuck, Practise, notes | 2 |
| `interviews` | Sources, reports, evidence labels, mock rounds | 2 |
| `search` | Text search over pages | 3 |
| `assist` | Model hints and marking help | 4, if tests pass |

`study` and `planner` are ordinary functions that take data and return decisions. They do not touch the database or screen, so they can be tested thoroughly.

## Concept packs

A pack is a folder of text files, written and checked during development. It contains **our own wording only, never book text**, so it can live in Git and be shared.

```yaml
id: svd
title: Singular value decomposition
needs: [eigenvectors, orthogonality]
capabilities:
  - kind: compare
    target: true
    points:
      - SVD exists for every real matrix
      - Eigendecomposition needs a square matrix with enough independent eigenvectors
    items:
      - id: svd-compare-1
        role: check          # check, retest, or held_out
        question: How does the SVD differ from eigendecomposition?
        checked_by: null     # must be filled before use
books:
  - book: mml-2024-01-15
    pages: {from: 125, to: 135, printed_from: 119}
```

- **Seven kinds:** explain, apply, compare, compute, derive, edge case, implement.
- **At least three different items** per target capability, with some held out for evaluation.
- **`checked_by` is required.** The app refuses to show unchecked items as anything but "AI-generated, unchecked".
- Claude can draft packs during development from general knowledge. You check them. No private book text is needed.

This is the costliest part of V2. It replaces "AI generates everything" with material someone has verified.

## Data model for the first release

```mermaid
erDiagram
  GOAL ||--o{ PLAN_ENTRY : contains
  CONCEPT ||--o{ CAPABILITY : has
  CONCEPT ||--o{ PREREQUISITE : needs
  CAPABILITY ||--o{ ITEM : tested_by
  CAPABILITY ||--o{ PLAN_ENTRY : planned_as
  ITEM ||--o{ ATTEMPT : answered_in
  BOOK ||--o{ PAGE_LINK : has
  CONCEPT ||--o{ PAGE_LINK : found_at
```

| Table | Key fields |
|---|---|
| `goals` | type, date, hours per day, rest day |
| `concepts`, `prerequisites`, `capabilities`, `items` | Loaded from packs, with pack version |
| `plan_entries` | capability, position, above or below the cut line, student override |
| `attempts` | item, answer, confidence, points met, help used, book open, time |
| `books` | SHA-256, title, page count, file location |
| `page_links` | concept, book, first and last page, confirmed by student |

That is nine tables, plus the migration record.

**Attempts are only ever added.** States such as "holding" are calculated from them and never stored as facts. If the rules change, history can be recalculated. A correction adds a new record and keeps the old one.

## The two decision rules

**Planning.** Simple, visible rules instead of a hidden score:

1. Take the capabilities the goal needs.
2. Remove those already holding.
3. Put missing prerequisites first, starting with those that unlock the most planned concepts.
4. Order the rest by the student's priority, then the pack's default.
5. Draw the cut line where the hours run out.

Every entry can answer "why is this here?" in one sentence.

**Retesting.** After a first success, retest at 2, 7 and 14 days, and never after the goal date. After a failure, ask a different question the next day. After two failures, check the prerequisites.

FSRS, the algorithm in D-010, is designed to schedule flashcards from many reviews. With a few dozen capabilities and few attempts each, fixed intervals are easier to understand and judge. We can compare them later using the stored attempts.

## Finding the right pages

Use the cheapest reliable method first:

| Order | Method | Needs |
|---|---|---|
| 1 | Page links in the checked pack | Nothing |
| 2 | The author's outline and index | PDF metadata |
| 3 | Text search over pages (FTS5) | The PDF's text layer |
| 4 | Embeddings | A model, and proof that 1 to 3 are not enough |
| 5 | Paragraph and equation structure | A parser that passes on real books |

In M0, keyword search found the right section in its top five for 38 of 50 questions, and the chosen embedding model for 44. Embeddings help, but do not need to come first.

## Marks (second release)

Keep the sound parts of `M1_PLAN.md`: page coordinates in points from the top left of the cropped page, the explicit conversion formula, the stored quote with context, and the file's SHA-256. Keep test CO-1 as the first reader test.

Drop stored lines, extraction versions, correction journals and copying between editions. A mark comes from the text the student selects, so paragraph detection is not involved.

## Interview evidence (second release)

```mermaid
flowchart LR
  A[Student finds a public page] --> B[Pastes link, date and own paraphrase]
  B --> C[Chooses evidence label]
  C --> D[Links to concept and kind]
  D --> E{Same origin as another?}
  E -->|yes| F[Counted once]
  E -->|no| G[Added to local collection]
```

- **Nothing is scraped.** Glassdoor's terms [reportedly bar automated collection without consent](https://conductatlas.com/platform/glassdoor/glassdoor-terms-of-use/prohibition-on-scraping-and-commercial-use/), and Reddit [now requires approval](https://www.cpomagazine.com/digital/reddits-2026-api-changes-what-enterprise-data-and-privacy-teams-need-to-know/) for its data interface. I could not open either site's own policy page, so check both before any automated use.
- **Each report records:** link, date of the page, date of the interview if stated, role, company as stated, first-hand or not, and the student's paraphrase.
- **Reliability questions, shown rather than scored:** Is it first-hand? Is it dated? Is it specific? Does the writer sell something? Is it copied from another source?
- **Repositories, blogs and papers** are linked to a concept only as an explanation or implementation. A GitHub star count is not evidence that a question is asked.

## Where the model may help, and when

| Task | Allowed? |
|---|---|
| Deciding a capability state | Never alone |
| Marking numbers or code | No. Code does this |
| Suggesting which points an answer missed | Only after passing the marking test; the student confirms |
| Rephrasing a checked explanation | After passing the explanation test |
| Explaining selected book text | After passing the explanation test, with a label |
| Drafting pack items | During development, then checked by a person |
| Planning or ordering | No. Rules do this |

Agents are not needed. Every flow above is a fixed sequence of steps.

## What runs where

| Must be local | Optional, off by default | Never |
|---|---|---|
| Books, marks, answers, plans, history | Opening a public link in the browser | Sending book text, answers or history |
| Concept packs | Downloading a new pack by hand | Background searches |
| Models, if installed | Model downloads through Ollama | Cloud models as a fallback |

After installation, the whole first release works offline.

## Privacy and security

Keep from `M1_PLAN.md`: listening only on `127.0.0.1`, Host and Origin checks, the strict content security policy, offline PDF.js assets, and tests PR-1 to PR-10. Add:

- **No code execution in the app.** Coding tasks come with a small test file that runs in the student's own editor.
- **Check telemetry in every dependency.** MinerU, a candidate parser, has it [on by default](https://raw.githubusercontent.com/opendatalab/MinerU/master/README.md).
- **Export and delete everything** as plain files from the first release.

## Hardware

| Machine | Role |
|---|---|
| This laptop (8 GB RAM, GTX 1650) | Runs the first three releases without its GPU |
| More RAM | Cheapest likely improvement if models are used later. Needs a compatibility check first |
| Jetson Orin Nano Super | Possible separate model server. NVIDIA reports about [19 tokens/s for an 8B model](https://developer.nvidia.com/blog/nvidia-jetpack-6-2-brings-super-mode-to-nvidia-jetson-orin-nano-and-jetson-orin-nx-modules) |
| Tesla V100 | Not recommended. A data centre card that does not fit a laptop, and CUDA 13 [dropped its architecture from the toolkit](https://developer.nvidia.com/blog/navigating-gpu-architecture-support-a-guide-for-nvidia-cuda-developers) |

No purchase is justified until a model passes the tests and speed is the remaining problem.

## Risks in this architecture

| Risk | Response |
|---|---|
| Packs go out of date with a new book edition | Pack names the edition; three pages are confirmed by the student |
| Only prepared topics work at first | Say so clearly. Test demand before widening |
| Self-marking inflates evidence | Point-level marks, blind re-marking, separate "self-marked" label |
| Rules make poor plans | Every choice has a reason and an override; overrides are reviewed |
