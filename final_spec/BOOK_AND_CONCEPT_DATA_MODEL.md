# Book and concept data model

Design proposal, 18 December 2026. No database exists. It replaces the `books` and `page_links` rows in [FINAL_ARCHITECTURE.md](FINAL_ARCHITECTURE.md). The reasons are in [MULTI_BOOK_ARCHITECTURE.md](MULTI_BOOK_ARCHITECTURE.md).

```mermaid
erDiagram
  WORK ||--o{ EDITION : has
  EDITION ||--o{ FILE : "stored as"
  FILE ||--o{ SECTION : contains
  FILE ||--o{ PAGE_LABEL : "numbered by"
  SUBJECT ||--o{ SHELF : groups
  EDITION ||--o{ SHELF : "sits on"
  CONCEPT ||--o{ CONCEPT_NAME : "known as"
  CONCEPT ||--o{ NEED : needs
  CONCEPT ||--o{ ITEM : "tested by"
  ITEM ||--o{ ATTEMPT : records
  CONCEPT ||--o{ SOURCE_LINK : "explained at"
  FILE ||--o{ SOURCE_LINK : "points into"
  CONCEPT ||--o{ DIFFERENCE : "treated differently"
```

**There is no line from ATTEMPT to any book table.** That gap is the design.

## Book layer

| Table | Main fields | Notes | Release |
|---|---|---|---|
| `works` | id, title, authors, type (book, notes, paper) | The book as an idea, whatever the edition | R1 |
| `editions` | id, work, label, year, publisher, ISBN, language | Only a label is required. "Unknown" is allowed | R1 |
| `files` | id (SHA-256), edition, page count, text quality, quality set by, added on, status | Status: ready, missing or replaced. The original file name is kept, but never logged | R1 |
| `page_labels` | file, first PDF page, printed label, style, source | One row for each run of numbering. Source: PDF, or student | R1 |
| `sections` | id, file, number, title, level, first and last PDF page, source | From the PDF's outline, or typed | R1 |
| `subjects`, `shelves` | subject; edition, subject, role, order | Role: primary or supplementary | R1 |

## Learning engine

| Table | Main fields | Notes | Release |
|---|---|---|---|
| `concepts` | id, title, short meaning, status, replaced by | The ID is permanent, such as `projection`. It never contains a book's name | R1 |
| `concept_names` | concept, name, kind, language | Kind: preferred, alias or abbreviation. One preferred name per language | R1 |
| `notations` | concept, symbol, meaning, also accept | From packs | R1 |
| `needs` | concept, needed concept, strength, basis, confirmed by | Basis: author's judgement, or suggested by a book's order. No loops | R1 |
| `points`, `items`, `attempts` | As before | Unchanged. An attempt stores concept, skill and question. It stores no book | R1 |

An attempt may record "opened a book: yes" as help. It does not record which book as evidence.

## Where they meet

| Table | Main fields | Notes | Release |
|---|---|---|---|
| `source_links` | id, concept, file, section, first and last PDF page, offers, match, status, made by, checked on | **Offers:** introduces, derives, example, exercises, mentions. **Match:** same, narrower, broader, related. **Status:** suggested, confirmed, broken | R1 |
| `source_notes` | link, kind, text | Kind: notation, assumption, depth or own note. In your own words, not copied passages | R1, optional |
| `differences` | id, concept, link A, link B, kind, description, decision, decided on | Kind: notation, form, assumption, definition or claim | R1 by hand, R3 suggested |

## Example

Book names and page numbers here are made up.

```
concept        projection      "Orthogonal projection"
names          orthogonal projection (preferred), projection onto a subspace
notation       p    also accept: x-hat, proj_U(x), P_U x

source links
  1  Book A, 1st ed.  section 3.8   PDF 87-94    derives      same      confirmed
  2  Book B, 4th ed.  section 6.3   PDF 224-231  introduces   same      confirmed
  3  Lecture 7                      PDF 3-6      example      narrower  suggested

difference     notation: link 1 writes pi_U(x), link 2 writes P_U x

attempts       explain-1  passed, unaided, 4 January     no book column
state          Explain: Shown once
```

Delete Book A, and link 1 goes with it. The attempt and its state do not change.

## Rules the database and tests must enforce

| ID | Rule |
|---|---|
| **M-1** | States are worked out from attempts alone. The function that does it cannot see a book table |
| **M-2** | Deleting a file, edition or work never deletes or changes an attempt |
| **M-3** | A link belongs to one file. Pages are never reused for another edition |
| **M-4** | Only confirmed links are offered as "Read". Suggestions are labelled |
| **M-5** | A link must fall within the file's pages |
| **M-6** | Replacing a file marks its links "check again" |
| **M-7** | Concept IDs are never reused or renamed. Titles may change |
| **M-8** | One preferred name per concept and language. An alias shared by two concepts gives a choice, not a guess |
| **M-9** | Prerequisites cannot form a loop |
| **M-10** | The learning engine starts and runs with an empty library |

## Changing concepts later

**Merging** (you made "PCA" and "principal components"): one ID stays active, and the other points to it. Links and attempts are shown together. State is worked out again, and you see what changed before accepting.

**Splitting** ("projection" turns out to cover two ideas): the old concept is retired and kept. Each question goes to the new concept it tests, and its attempts follow. A question that tests both is retired, and its attempts count for neither until you decide.

Both can be undone, because attempts are never edited.

## Content packs

A pack's `book_links` remain valid, as **suggestions**. On import, a suggestion is offered only if the library holds that exact edition, and it needs your confirmation. If it does not, the pack still works.

Packs may later add `aliases`. No existing field or ID changes.

## Why a shared concept is safe for evidence

One passed attempt shows that you can answer **that question**. It does not show that you know everything any book says about the topic. The state is already worded this way, so linking another book needs no change.

If a new book covers something our questions never test, that is a missing point in the pack. It must not be treated as shown.

## Not in this model

- **Paragraphs, highlights and notes on pages:** R2 and R3 add tables that point to a file. None is designed here.
- **Vectors:** R3, in their own table, tied to a file and a model. They can be deleted and rebuilt.
- **Who else owns a book:** this is a personal library.
