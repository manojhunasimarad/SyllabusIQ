# Final implementation roadmap

This would replace M1 to M6. `ROADMAP.md` stays unchanged until you approve.

```mermaid
flowchart LR
  R0[R0 Paper trial] --> R1[R1 Study loop] --> R2[R2 Marks and interviews] --> R3[R3 More books] --> R4[R4 Live AI help]
  R1 -.-> L[Hint experiment, outside the app]
  L -.->|if it passes| R2
```

## R0: content and paper trial

**Question:** can we make good content at a bearable cost, and do students find the loop usable?

| Work | Who |
|---|---|
| Finish the projection pack. Draft eigenvectors and SVD | Claude |
| Check three packs and record the time | You, about 4 to 6 hours |
| Check a third of the questions | A second person, about 1 hour |
| Walk 3 to 5 students through the paper screens | You, about an hour each, plus a short retest |
| Compare three marks with seven colours | The same students, 10 minutes |

**No application code.** The result is three packs, a measured cost, a list of UX changes, and a go or stop decision.

## R1: the study loop

**Question:** is the method promising against your usual way of studying?

Built in five steps. Each one works before the next starts:

| Step | Delivers | Finished when |
|---|---|---|
| 1. Packs | Load and check content, with permanent IDs and revisions | A bad pack is refused, and an updated one keeps old attempts |
| 2. Study rules | Placement, states, retest dates, plan | Tests cover every rule in [the learning model](FINAL_LEARNING_MODEL.md) |
| 3. Attempt loop | Answer, mark, repair, retest, for revision first | You can complete a full revision session |
| 4. Paths and Today | First learning, opening round, daily plan | All three paths work from start to finish |
| 5. Book and safety | PDF at the right page, export, delete, network tests | Everything works with networking off |

**Content:** the three R0 packs, plus six chosen by coin. Checking all nine takes an estimated 13.5 to 18 hours.

**Alongside, outside the app:** the hint-rewording experiment, using the models already installed. You would judge 100 short outputs. It can be skipped.

**Gate:** the result of your trial and the pilot criteria in [the validation plan](FINAL_VALIDATION_PLAN.md).

## R2: marks and interviews

**Question:** does it help someone through a real preparation period?

- Three marks and notes. The coordinate test from `M1_PLAN.md` comes first.
- Interview evidence that you paste in, with source, date and label.
- Mock rounds with follow-up questions, spoken or timed.
- PCA, least squares, regularisation and other concepts your target needs.

**Gate:** one person completes a full preparation period, and at least 80% of sampled Holding skills pass a later test.

## R3: more books

- Page links proposed from the outline, index and text search, which you confirm.
- EPUB.
- A pack editor, if packs are still worth their cost.
- A parser comparison, only if a feature needs paragraphs.

**Gate:** a new 10-concept topic can be added within the cost measured in R0.

## R4: live AI help

- Suggested missing points, and explanations of selected text.
- Only features that passed their tests.

**Gate:** students using it do no worse on later unaided questions.

## Feature classes

| Class | Features |
|---|---|
| **First release** | Packs, placement, three paths, plan, attempts, marking, hints, repair, retests, concept page, PDF page links, export |
| **Next** | Three marks, notes, interview evidence, mock rounds, more concepts |
| **Advanced** | Other books, EPUB, search, pack editor, embeddings |
| **Experimental** | Live hints, AI marking suggestions, paragraph parsing, handwriting, speech, adaptive retest timing |
| **Avoid** | Chatbot home screen, automatic highlighting, readiness percentage, interview frequency claims, scraping, streaks, leaderboards, agent frameworks, graph database, cloud sync, running student code in the app |

## Your time

| Stage | Hours | Basis |
|---|---|---|
| R0 | About 8 to 13 | Estimate: checking, sessions and notes |
| R1 content | About 9 to 12 | Six more packs |
| R1 trial | About 12 of study, plus tests, over several weeks | 12 concepts at about an hour |
| A second person | About 1 in R0 and 4 in R1 | To check content, then write and mark the final test |

I have left out calendar dates, because R0 exists to replace these estimates with measurements.

## What happens to earlier work

| Work | Outcome |
|---|---|
| M0 benchmarks | Kept, and still reproducible |
| M1 plan | Not built as written. Its migration method, coordinate formula and privacy tests are reused |
| Extraction rules | Frozen |
| Ollama and models | Kept for the hint experiment |
| V1 and V2 documents | Kept unchanged as history |
