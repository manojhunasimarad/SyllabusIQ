# Product roadmap V2

Each step answers a question. If the answer is no, the next step does not start. This would replace M1 to M6 if you approve it. I have left out dates, because the first two steps will show how long content really takes.

```mermaid
flowchart LR
  R0[R0 Paper trial] -->|worth doing| R1[R1 Study loop]
  R1 -->|better than normal study| R2[R2 Marks, interviews, mocks]
  R2 -->|used for a real goal| R3[R3 More books and topics]
  R3 --> R4[R4 Tested AI help]
  R1 -->|no better| X[Rethink]
```

## R0: paper trial

**Question:** Is the loop useful and bearable?

1. Draft three concept packs: projection, eigenvectors and SVD.
2. You check them. Record the minutes per item.
3. Run the loop by hand, with a printed sheet and a calendar.
4. Talk to five people preparing for interviews.

**Gate:** Trial A passes, and at least three of the five have trouble choosing what to study or judging readiness.

No application code is written in this step.

## R1: the smallest useful product

**Question:** Does it beat ordinary study for the same time?

**Twelve concepts**, forming one connected path from linear algebra to machine learning:

| Concept | Main pages in *Mathematics for Machine Learning* |
|---|---|
| 1. Rank and basis | Section 2.6 |
| 2. Linear mappings | 2.7 |
| 3. Orthogonality | 3.4 to 3.6 |
| 4. Projection | 3.8 |
| 5. Eigenvalues and eigenvectors | 4.2 |
| 6. Eigendecomposition | 4.4 |
| 7. Singular value decomposition | 4.5 |
| 8. Low-rank approximation | 4.6 |
| 9. Covariance | 6.4 |
| 10. Least squares | 9.2, 9.4 |
| 11. Principal component analysis | 10.2, 10.3 |
| 12. Overfitting and regularisation | 8.2, 9.2 |

With about three target capabilities each and three items per capability, that is **108 checked items**. At five minutes to check each, expect nine hours of your time, plus drafting. R0 will correct this estimate.

**Features:** goal and hours, diagnostic, plan with cut line, Today, attempt, marking, book opened at the right page, second question, retests, concept page, simple progress, export.

**Gate:**

- Trial B reaches its success rule at 21 days.
- You start sessions unprompted in weeks 3 and 4.
- The privacy tests pass, and everything works with networking off.

## R2: ready for a real interview

**Question:** Does it help someone through a real preparation period?

- Three marks and notes, after coordinate test CO-1 passes.
- Interview evidence collected by the student, with labels and dates.
- Mock rounds that mix concepts, with follow-up questions.
- Readiness page, and the plan adjusted to a job description by hand.
- More concepts, chosen by the goal: probability, optimisation, classification metrics, trees and neural network basics. Several need books other than MML.

**Gate:** one person uses it for a full preparation period and reports on it honestly. 80% of "holding" capabilities pass a later held-out test.

## R3: more books and topics

**Question:** Can it grow without weeks of manual work?

- Any PDF with an outline: page links proposed from the outline, index and text search, then confirmed by the student.
- EPUB books.
- A pack editor, and packs shared as files.
- A comparison of parsers on labelled pages, if paragraph features are still wanted.

**Gate:** a new 10-concept pack is created and checked within the time limit set after R1.

## R4: AI help that has earned its place

**Question:** Does a local model add learning beyond checked content?

- Suggested missing points in an answer, confirmed by the student.
- Layered explanations of selected text.
- Socratic follow-ups drawn from checked misconceptions.

**Gate:** the model passes the marking and explanation tests, **and** students using it do no worse on later unaided tests.

A small model experiment can run any time after R1, because real answers will exist to test on. If it passes, part of R4 moves earlier.

## Feature classes

| Class | Features |
|---|---|
| **Essential for the first release** | Checked packs, diagnostic, plan and cut line, attempts, page links, retests, evidence states, export, offline use |
| **Important next** | Marks, notes, interview evidence, mock rounds, readiness page, interleaved sets |
| **Advanced** | Pack editor, EPUB, text search, pages for any book, embeddings, scanned books |
| **Experimental** | Model marking, AI explanations, Socratic dialogue, parser-based paragraphs, concept maps drawn from memory, FSRS scheduling, handwriting, spoken answers |
| **Avoid** | Open chatbot as the main screen, automatic highlighting, seven colours, readiness percentage, interview frequency claims, scraping, streaks and leaderboards, agent frameworks, graph database, large graph screen, cloud sync, code execution in the app |

## Why not build the reader first?

A reader is enjoyable to build and to show. But you already have PDF readers, and ours would be worse for months. It would also not test whether the product helps anyone learn. R1 includes just enough reading to open the right page.

## Why not AI first?

A chatbot could be running quickly. It would be the least distinctive version, on hardware where the models gave at most 7 fully correct answers out of 10, and with evidence that [unguarded help can reduce later performance](LEARNING_SCIENCE_REVIEW.md).

## What happens to existing work

| Item | Outcome |
|---|---|
| M0 benchmarks and results | Kept and reproducible. They found the problem |
| Ollama and the five models | Kept, unused until R4. They can be removed to recover about 6.5 GB if you wish |
| `M1_PLAN.md` | Kept as a record. Migration runner, coordinate formula, privacy tests and highlight anchors are reused |
| Extraction rules | Frozen. Not used in R1 or R2 |
| `DECISIONS.md` | Unchanged until you approve the new decisions |

## Risks by step

| Step | Main risk | Early sign |
|---|---|---|
| R0 | Questions are poor or slow to write | More than 20 minutes per item |
| R1 | The loop shows no benefit | Results equal at 7 days |
| R2 | Interview evidence is too thin to be useful | Fewer than 20 dated reports after an honest search |
| R3 | Packs do not scale | Checking takes as long as writing |
| R4 | The model sounds right and is wrong | High agreement overall, but wrong answers passed |
