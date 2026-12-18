# A library of books, one learning record

Design proposal, 18 December 2026. Nothing here has been built or tested. It extends [FINAL_ARCHITECTURE.md](FINAL_ARCHITECTURE.md). R0 is unchanged.

## The rule everything follows

**Concepts hold your progress. Books hold places to read.** A link joins the two, and progress never passes through it.

So you can add, replace or delete a book, and what you have shown stays exactly the same.

```mermaid
flowchart LR
  subgraph L["Learning engine: knows no books"]
    C[Concept] --> Q[Questions and marking]
    Q --> A[Attempts] --> S[States and retests]
    C --> N[Prerequisites]
  end
  subgraph B["Book layer: knows no scores"]
    W[Book] --> E[Edition] --> F[File] --> P[Pages and sections]
  end
  C <-->|source link| P
  subgraph O["Optional intelligence: can be removed"]
    X[Search, embeddings, AI suggestions]
  end
  X -.->|suggests links| B
```

| Layer | Contains | May depend on | Release |
|---|---|---|---|
| **Learning engine** | Concepts, skills, prerequisites, questions, marking, retests, progress | Nothing else | R1 |
| **Book layer** | Files, editions, contents, page labels, source links, text quality | Concept IDs only | R1, small |
| **Optional intelligence** | Full-text search, embeddings, RAG, equation reading, cross-book synthesis, AI teaching | Both, but neither depends on it | R3 and later |

**The test of this design:** delete every book and every index, and the learning engine must still run with the same states.

## Was our design tied to one book?

Partly. The questions and attempts were already book-independent. These parts were not:

| Before | Now |
|---|---|
| `books` held one file with no separate edition | Book, edition and file are separate |
| Page links sat inside each content pack | A pack may *suggest* links. Your own links live in your library, so a pack works with any book or none |
| "Your PDF" | Any number of PDFs, grouped by subject, each primary or supplementary |
| Other books waited for R3 | Several books and hand-made links in R1. Search and automatic suggestions stay in R3 |

The three R0 packs keep their structure and IDs. Their links to *Mathematics for Machine Learning* become suggestions.

## The library

| Need | How it works |
|---|---|
| **Several books per subject** | A book can sit on more than one subject shelf |
| **Primary and supplementary** | Set per subject. A book can be primary for linear algebra and supplementary for statistics |
| **Several editions** | Each has its own pages and links. Links are never copied to a new edition without your check |
| **Lecture notes and papers** | Same as a book, with type "notes" or "paper". In R1 they must be PDF |
| **Same file added twice** | Recognised by its SHA-256. Nothing is added |
| **A second copy of the same edition** | You are asked whether it replaces the first. Page links are checked again, since PDF pages may differ |
| **Your right to use it** | You confirm that you may use the file. The app does not try to judge this, and never removes copy protection |

### Page references

Three numbers are kept apart: the **PDF page**, the **printed page**, and the **section**. A citation shows all that are known, with the edition:

> *Book title*, 2nd ed., section 3.8, p. 81 (PDF page 87)

If a file has no page labels, you give one matching pair, such as "PDF page 7 is printed page 1". Where numbering changes, you add another. The app then shows three pages for you to confirm.

### Scanned and damaged files

Each file gets a text quality, worked out from a sample of pages and open to your correction:

| Quality | Read and learn | Link by hand | Search (R3) |
|---|---|---|---|
| Digital text | Yes | Yes | Yes |
| Scan with a text layer | Yes | Yes | Yes, marked "text may be wrong" |
| Scan without text | Yes | Yes | Not until text recognition has run locally |
| Mixed | Yes | Yes | Page by page |

Reading and learning need only the page image, so a scan is a full member of the library from the start. Equations are always shown as the original page. Recognised text is never shown as a quotation unless you have checked it.

## Concepts across books

**One concept, one record.** PCA in four books is one concept with four source links.

Each link says what that place offers: introduces, derives, gives an example, gives exercises, or only mentions. It also records how closely the book's topic matches ours:

| Match | Meaning | Example |
|---|---|---|
| **Same** | Our questions fit this source | Two books on orthogonal projection |
| **Narrower or broader** | It covers part, or more | A chapter on projection onto lines only |
| **Related** | Useful, but a different concept | General, possibly slanted, projections |

This borrows from [SKOS](https://www.w3.org/TR/skos-reference/), a W3C standard for linking vocabularies. SKOS does not treat "close match" as passing from one link to the next, because errors would build up. We follow that: if A is close to B and B to C, the app concludes nothing about A and C.

### When books disagree

Never average them, and never pick a winner silently. A difference is recorded by kind:

| Kind | Example | What the app does |
|---|---|---|
| **Notation** | `A^T` or `A'` | Shows both. Either is accepted in answers |
| **Form** | Full or reduced SVD | One concept. The question says which form it wants, or accepts both |
| **Assumption** | Real matrices only, or complex | The question states its setting |
| **Definition** | "Projection" meaning any map with PP = P, or only orthogonal ones | Two concepts, linked as related |
| **Claim** | Two sources cannot both be right | Shown as "Sources disagree", with both pages. Questions that depend on it are paused until you settle it |

**One concept or two?** Ask: could a correct answer by one book be marked wrong by the other? If stating the setting in the question fixes that, it is one concept. If not, it is two.

In R1 you record a difference when you notice one. The app does not find them.

### Prerequisites

Prerequisites belong to concepts, not to chapter order, because books order topics differently. One well-known book leaves [determinants to the end](https://linear.axler.net/), while others use them early for eigenvalues. Chapter order can suggest a prerequisite. A person confirms it.

## Searching several books (R3)

This is a direction, not a commitment. Each step must beat the simpler one on a test.

```mermaid
flowchart LR
  Q[Question] --> F[Filter: subject, book, edition]
  F --> L[1 Confirmed links]
  F --> K[2 Keyword search]
  F --> V[3 Embeddings, optional]
  L & K & V --> M[Merge, remove copies] --> G[Group by book, primary first] --> R[Places, each with edition and page]
```

| Requirement | Approach |
|---|---|
| **Book filter** | Applied before searching, so an excluded book cannot influence the result |
| **Across books** | Search by concept names, aliases and notation, then group by book |
| **Citations** | Every result carries file, edition, section and page. Without them it is not shown |
| **Editions** | One edition per book by default. Others on request |
| **Priority** | Primary books come first. A supplementary book with a better match is still shown, labelled |
| **Copies** | The same file is removed exactly. Nearly identical passages are folded together, with all their sources listed |
| **Conflicts** | Sources are shown side by side. Recorded differences appear with them |
| **Nothing found** | "None of your 6 books seems to cover this", with what was searched. No answer from general knowledge in its place |

**Why side by side, not one blended answer?** In [one study of conflicting sources](https://arxiv.org/abs/2506.08500), language models often failed to resolve disagreements properly. Prompting helped, and left much room for improvement. Our local models are smaller, so a blended explanation would hide exactly what a student needs to see.

### What it might cost on your laptop

M0 measured one book of 2,110 paragraphs. Scaling that up is arithmetic, not a measurement:

| | One book | 30 similar books |
|---|---|---|
| Paragraphs | 2,110 | About 63,000 |
| Embeddings, 768 numbers each | 6 MB | About 195 MB |
| Indexing on the CPU, at 8.4 a second | 4 min | About 2 hours |

That is within reach for SQLite and NumPy, so a separate vector database is still not needed. In M0, embeddings put the right section in the top five for 44 of 50 questions, against 38 for keywords. Combining them did not clearly help. All 50 questions were about **one** book, so this says nothing about telling books apart.

## Privacy

- Books, text, links and notes stay on the laptop. There is no upload feature.
- Adding, reading and learning work with networking off.
- Looking up a title or ISBN online would reveal what you own, so it is not included. You type the details, or accept what the PDF says.
- Deleting a book removes its file, text, links and index. It keeps your attempts. It stays in backups until they expire, and the app says so.

## What goes where

| | Features |
|---|---|
| **R1: must have** | Book, edition and file kept apart. Several PDFs. Subjects, primary and supplementary. Page labels with manual correction. Links made by hand, several per concept. Search of concept names and aliases, listing every linked place. Open at the page. Progress independent of books |
| **R2** | Marks and notes tied to a file. Difference notes shown while answering |
| **R3** | Full-text search in your books. Suggested links. Moving links to a new edition. Near-copy detection. Local text recognition. EPUB. Embeddings, only if they beat keywords |
| **Experimental** | Finding conflicts automatically. Cross-book explanations. Reading equations. AI teaching from several books |
| **Not planned** | Uploading books, sharing libraries, downloading books, removing copy protection |

**What R1 search does not do:** it searches concept names, not the text inside books. The screen must say so.

## Risks

| Risk | Response |
|---|---|
| Making links by hand is tedious | Link only when needed, one section at a time. Measure the time in the [validation plan](MULTI_BOOK_VALIDATION_PLAN.md) |
| Too many sources overload the student | Show one primary source first. Others sit behind "Other books (2)" |
| Two records for one concept | Warn when names or aliases overlap. Allow merging |
| Our questions favour one book's approach | Marking lists say what to establish, not how. Test this with a second book |
| The library becomes the product | R1 gets one library screen and no more |

The tables are in [BOOK_AND_CONCEPT_DATA_MODEL.md](BOOK_AND_CONCEPT_DATA_MODEL.md).
