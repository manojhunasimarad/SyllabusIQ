# Critique of the current plan

Reviewed: all project documents, the M0 scripts and results, `M1_PLAN.md`, `mml-book.pdf`, `review.html` and its 143 crops. I wrote most of this work, so treat this as self-criticism. An outside reviewer would add something.

## The main findings

1. **The order of work is wrong.** Three milestones pass before anything tests whether a student learned.
2. **The extraction result does not hold on the real book.** The synthetic test was too easy and I trusted it too much.
3. **The plan assumes a local AI professor that M0 did not show to be possible.**

## What the real book shows

I viewed all 120 items in your review sheet, because you asked for the crops to be inspected and had already added this book to the project. Item-by-item grades are in [VALIDATION_STRATEGY.md](VALIDATION_STRATEGY.md).

| | Synthetic test (M0) | Real book | 95% range for the real book |
|---|---|---|---|
| Paragraphs correct | 179 of 189 (95%) | **29 of 70 (41%)** | 31% to 53% |
| Detected "equations" that are complete equations | 93 of 93 | **25 of 50 (50%)** | 37% to 63% |

`M1_PLAN.md` said to stop and rethink extraction if fewer than 60 paragraphs or 38 equations passed. By my grading, both conditions are met. Your own marks are still useful as a second opinion.

**What went wrong with paragraphs**

| Cause | Items |
|---|---|
| Notes in the page margin merged into the paragraph | 22 |
| Other boundary errors, including list items cut to one line and missing first or last lines | 19 |

The book has wide margins with notes in them, and my synthetic layouts had none. The rule for detecting a new paragraph by its indent also treats each line of a bulleted list as a new paragraph. Across the whole book, 393 of 2,590 detected paragraphs (15%) are wider than the text column, which indicates the same margin problem.

**What went wrong with equations**

| Grade | Items |
|---|---|
| Complete | 25 |
| Cut off | 8 |
| Merged with exercise labels | 1 |
| Not an equation: plot axes, diagram labels, page numbers, pieces of ordinary sentences | 16 |

Numbered equations are found well: 1,075 of 1,144 set-apart equation numbers (94%) lie inside a detected equation region. The trouble is the many false detections and incomplete boxes.

**What the review sheet could not show**

- It left out paragraphs of 60 characters or fewer, which are 19% of all detected paragraphs and probably the worst.
- It sampled only what was detected, so missed content is invisible.
- It did not show the recognised text of equations.
- Red boxes from earlier items appear in some later images, which could mislead a reviewer.
- Marks disappear when the page is closed.

## Text quality is not mathematical understanding

| Question | Status |
|---|---|
| Are the characters right? | Mostly, for prose. 2,204 symbols use private codes and 1,033 are control characters, out of 735,787 |
| Is the reading order right? | Tested on synthetic pages only |
| Are paragraph boundaries right? | No, on this book |
| Are equations captured whole? | Half of the sampled detections |
| Is the notation understood? | Seven clean synthetic images only |
| Are positions right? | Good on synthetic pages. Real positions are accurate for the wrong groupings |
| Do highlights survive? | Designed, never built or tested |
| Does the software understand the mathematics? | **Never tested. Nothing above implies it** |

## Verdict on each part

### Sound: keep

- Local storage in one SQLite file, and no agent framework, Docker or vector database.
- Original equation images as the truth, with LaTeX as an interpretation.
- Coordinates tied to the page, and the original PDF never changed.
- Evidence classes for interview questions, and no frequency claims.
- Measuring models on the actual laptop.
- Network isolation tests.
- Reproducible benchmarks, which is why this failure could be found.

### Too complicated: cut or delay

- Fifteen tables, 21 API routes and a correction journal before any learning feature.
- Merge, split, undo and replay tools. They make the student repair our parser.
- Copying highlights between editions, before anyone has made a highlight.
- Seven highlight colours.
- A 4B model checking a 2B model in the background, on a laptop with 8 GB of memory.
- A knowledge graph as a separate milestone and screen.

### Not validated

- That students learn more with it. This is the largest gap.
- That anyone would return after the first week.
- That local models can judge a student's reasoning. M0 tried four cases.
- Extraction on any second real book.
- The 50 embedding questions, which I wrote from the book's outline.

### Redesign

- **Start from capabilities, not documents.**
- **Let the author's structure do the work.** This book already contains a three-level outline, an index, and internal links. Links from one chapter to another point backwards 282 times and forwards 146 times, among chapters 2 to 12. That is a free first draft of the prerequisite map.
- **Link concepts to pages, not to detected paragraphs.**
- **Use the text the student selects** when an explanation is needed. The PDF's own text layer makes this possible without knowing where paragraphs begin.

### Discard

- M1 as planned.
- The claim that our rules give 95% paragraph accuracy. It is true only of my synthetic documents.
- "Every paragraph explained" as a product goal.
- An automatic, AI-written mastery score.

### Needs research

- Ready-made layout tools compared with our rules on real pages.
- Whether a local model can mark explanations against a written rubric.
- How long it takes to write and check one good concept.

## Where I disagree with the original brief

| Assumption | My view |
|---|---|
| The professor should read the textbook paragraph by paragraph | Useful for an indexer, wrong for a student. It invites passive reading |
| Seven permanent colours | Too many, and they mix three different ideas: importance, subject and the student's own state |
| A knowledge graph is a feature | It is useful as data. A large diagram mostly impresses |
| Connecting blogs, GitHub and papers adds value | Only when one of them repairs a specific gap. More sources usually means more to ignore |
| Interviews come after the learning platform | The interview supplies the goal, the deadline and the test. It belongs at the start |
| A textbook prepares you for the interview | Only for part of it. Coding and system design need their own time |
| Local AI should teach from day one | The available models are not reliable enough yet |

## What would change my mind

- If the paper trial shows no benefit over normal study, the loop needs redesign, and a good reader may be the better product.
- If a local model passes the marking test, AI feedback should move earlier.
- If a ready-made parser passes on three real books, paragraph features become cheap and can return.
