# Testing the multi-book design

Plan, 18 December 2026. **None of these tests has been written or run.** R0 does not change, and keeps its three concepts from *Mathematics for Machine Learning*.

## Three stages

| Stage | When | Question |
|---|---|---|
| **MB-1. Automated checks** | While building R1 | Are progress and books really separate? |
| **MB-2. Two real books** | After R1a, before R2 | Does the model survive real books that differ? |
| **MB-3. Search across books** | R3 | Can the app find the right place in the right book? |

MB-2 is the new milestone. If it fails, the model is corrected before marks and notes are built on it in R2. It does not delay R1a or R1c, which use one book.

## MB-1: automated checks

These use synthetic PDFs that we generate, so they can live in Git.

| Test | Passes when |
|---|---|
| **B-1. Progress ignores books** | States are the same before and after adding, swapping and deleting books, and with no books at all |
| **B-2. Pages are right** | Roman numerals, a restart at 1, and missing labels all open the intended page |
| **B-3. Editions stay apart** | The second edition moves every section by 12 pages. No link from the first is used for it |
| **B-4. Same file twice** | It is recognised, and nothing is duplicated |
| **B-5. Replaced file** | Its links are marked "check again" |
| **B-6. Scans** | An image-only PDF can be added, linked and opened. The app does not claim to search it |
| **B-7. Merge and split** | Every attempt is still there afterwards, and undoing gives back the original states |
| **B-8. Offline and private** | The whole run passes with networking off, and S-1 to S-9 still pass |

These cover rules M-1 to M-10 in the [data model](BOOK_AND_CONCEPT_DATA_MODEL.md).

## MB-2: two real books

### The books

| | Book | Why |
|---|---|---|
| **A** | *Mathematics for Machine Learning* | Already used. Applied, and digital |
| **B** | *Linear Algebra Done Right*, 4th edition, by Sheldon Axler | Takes an abstract approach, and [leaves determinants to the end](https://linear.axler.net/). The author offers the electronic version free, under a Creative Commons BY-NC licence |
| **C** | A scan | Made on this laptop by turning 20 pages of book B into tilted, grainy images. It is kept private |

Book B has not been downloaded. I would ask you first. I have not checked that it covers all eight concepts below, so that is the first step. Your own lecture notes would be a good fourth source, if you may use them.

### The concepts

Orthogonal projection, eigenvectors, SVD, rank and null space, orthonormal bases, linear independence, positive definite matrices, and determinant. If book B lacks one, it stays in the test as a **missing source** case.

### Steps

1. Link each concept in both books by hand. Time it.
2. Open every link, and compare the page with the citation.
3. For each concept, write down differences in notation, form, assumption and definition.
4. Take every question from the packs used here. Answer it using each book's definitions. Would a correct answer be rejected?
5. Study one concept from book A and pass a question. Switch to book B, and pass a different one. Check the record.
6. Repeat steps 1 and 2 with the scan.
7. Remove book A. Check that nothing was lost except its links.

You repeat step 3 for three concepts a week later, without looking at your first list. This replaces a second person, and is weaker, because you may miss the same thing twice.

### Measures

| What | Go | Fix first | Rethink |
|---|---|---|---|
| Links that open the cited page | All | 1 or 2 wrong, with a clear cause | More |
| Concepts that fit "one record, several sources" | 7 or 8 of 8 | 5 or 6 | 4 or fewer |
| Differences the model could not record | 0 | 1 or 2 | 3 or more |
| Questions that reject an answer valid in book B | 0 | Any. Correct the question | More than 1 in 10 |
| Progress after switching or removing a book | Unchanged | – | Any change |
| Minutes to link one concept in one book | 5 or less | 6 to 10 | Over 10 |
| Differences found the second time and missed the first | 0 or 1 | 2 or 3 | 4 or more |

**My guess is that question wording will cause the most trouble**, because packs were written with one book open. This stage exists to find that out early.

### Effort

About 4 to 6 hours of your time: 16 links, 8 comparisons and the switching test. This is an estimate.

### What it cannot show

Two books on one subject do not represent a whole library. It says nothing about other subjects or languages, or whether using two books helps anyone learn. That last question would need its own trial.

## MB-3: search across books (R3)

**First, the test set.** A person writes 60 questions before any tuning:

| Type | Number | Correct result |
|---|---|---|
| Answer in book A only | 15 | The right section of A |
| Answer in book B only | 15 | The right section of B |
| Covered by both | 15 | A place in each |
| The books differ | 5 | Both places, not one |
| In neither book | 10 | "Not in your library" |

Keep 20 of them unseen until the end.

| Measure | Target |
|---|---|
| Right section in the top five | At least 85% |
| Both books found, when both cover it | At least 80% |
| Results from a book that was filtered out | 0 |
| Citations with a wrong edition or page | 0 |
| "Not in your library", when that is true | At least 8 of 10 |
| The same passage shown twice | 0 in the top five |

**Compare in order of cost:** confirmed links only, then keywords, then embeddings, then both. Keep the simplest one that is not clearly worse. With 60 questions, a difference of three or four means little.

Scanned pages are scored separately, so that poor text recognition is not mistaken for poor search.

### Finding conflicts automatically (experimental)

Plant 20 pairs of passages: 10 that truly conflict, and 10 that only look different, such as a change of notation. A model may *suggest* a conflict only if it finds at least 8 of the 10, and raises no more than 2 false alarms. A person always decides.

**All targets are my proposals**, not published standards.
