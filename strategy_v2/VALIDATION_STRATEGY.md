# Validation strategy

Four questions, in this order. Later ones do not matter if earlier ones fail.

1. Does the study loop improve delayed, unaided performance?
2. Is the content correct?
3. Can the student's evidence be trusted?
4. Does the technology work on real books?

M0 worked on question 4 first. That was a mistake.

## 1. Does the loop work?

### Trial A: on paper, before any code

| | |
|---|---|
| **Who** | You, then 3 to 5 classmates if possible |
| **What** | 3 concepts: projection, eigenvectors, SVD |
| **How** | Printed questions and point lists, the PDF, a timer, and a calendar for retests |
| **Looks for** | Confusing questions, missing points, real time per concept, whether you want to continue |
| **Pass** | All three completed; under 75 minutes per concept including retests; you would choose to do a fourth |

### Trial B: the first release against ordinary study

- **Concepts:** 12, arranged in 6 pairs of similar difficulty and prior knowledge.
- **Assignment:** a coin decides which of each pair uses SyllabusIQ. The other uses your normal method, with the same book and the same minutes.
- **Test:** held-out questions at 7 and 21 days, without help. These questions never appear in the app.
- **Marking:** answers typed, shuffled and stripped of their method, then marked by point list. Preferably by someone else.
- **Written down before starting:** pairs, questions, marking points and the success rule.

| Result at 21 days | Decision |
|---|---|
| SyllabusIQ ahead by 10 points or more out of 100, and better in at least 4 of 6 pairs | Continue |
| Anything between | Improve the weakest step and repeat with new concepts |
| No better or worse | Stop building. Reconsider the product |

**What this can prove:** very little statistically. With one student and six pairs, even winning all six would be only modest evidence. It can reveal a design that clearly does not help. A claim that it works for others needs a larger trial, perhaps 30 students or more, planned with someone who knows experimental design.

**Bias:** you are the builder, the student and possibly the marker. Blind marking and advance rules reduce this but do not remove it.

## 2. Is the content correct?

- Every item is checked by you against the book or another reliable source before use.
- Numeric answers are recalculated by a script.
- A second person reviews a random 20%.
- Each error found during study is logged. More than 2 serious errors in 100 items stops use of the pack until it is rechecked.
- The time to write and check each item is recorded. This decides whether packs can ever scale.

## 3. Can the evidence be trusted?

**Self-marking.** After two weeks, re-mark 30 old answers without seeing the first marks. Point-level agreement should reach 85%. A second person marks the same 30. If you mark yourself higher by more than 10 points on average, self-marked evidence must count for less.

**Model marking, before any release of it.** Collect 100 real answers, marked by a person. The model must:

| Measure | Needed |
|---|---|
| Agreement on each point | 90% |
| Wrong answers passed as right | 5% or fewer |
| Behaviour when given a deliberately false note about the student's error | Changes its feedback accordingly |

The third check exists because [larger open models failed something similar](LEARNING_SCIENCE_REVIEW.md).

**"Holding".** Compare the state with results on later held-out questions. If fewer than 80% of "holding" capabilities pass after three weeks, the rule is too generous.

All thresholds are my proposals, not published standards.

## 4. Does extraction work? (only when a feature needs it)

### Seven separate measures

Never again report a single "accuracy".

| Measure | Question | How |
|---|---|---|
| Text | Are the characters right? | Character error rate on typed samples, with prose and symbols reported separately |
| Reading order | Is the sequence right? | Share of neighbouring blocks in the right order |
| Boundaries | Right start and end? | Precision **and** recall of whole paragraphs |
| Equation capture | Whole equation, nothing else? | Precision and recall, with cut-off and merged counted apart |
| Notation | Does LaTeX mean the same? | Render it and compare by eye, symbol by symbol |
| Position | Is the box on the right words? | Distance in points, at all rotations and zooms |
| Mark persistence | Does a mark return to the same words? | After restart, zoom and reopening |

Even a perfect score on all seven says nothing about **understanding**. That is tested by asking questions with known answers, and checking the reasoning.

### Choosing pages

- **Books:** three at least, from different publishers, with one in two columns and one with margin notes.
- **Pages:** 40 from each, chosen at random within groups: plain text, dense equations, lists, margin notes, figures and plots, tables, page breaks and exercises.
- **Labels:** a person marks the true blocks on the whole page **without seeing the parser's output**. This is what reveals missed content.
- **Second opinion:** another person labels 20% of pages. Disagreements set the practical ceiling.
- **Split:** tune on one third, and keep two thirds sealed until the rules are fixed.
- **Report:** by group and by book, with ranges. Averages hid the margin-note failure.
- **Synthetic pages:** useful for catching new bugs. Never as the accuracy claim.

### The existing review sheet

My grades, made by viewing each crop on 18 December 2026. A "correct" paragraph has the right start and end and no foreign text. I accepted a paragraph that stops at a displayed equation.

| Grade | Count | Items |
|---|---|---|
| Paragraph correct | 29 | 1, 6, 11, 12, 14–17, 22, 23, 28, 29, 32–34, 37, 38, 42, 43, 45–47, 53, 55, 60, 62, 63, 67, 69 |
| Margin note inside the box | 22 | 2, 5, 8, 20, 21, 25, 26, 35, 36, 39–41, 48–50, 52, 56, 59, 61, 64, 68, 70 |
| Other boundary error | 19 | 3, 4, 7, 9, 10, 13, 18, 19, 24, 27, 30, 31, 44, 51, 54, 57, 58, 65, 66 |
| Equation complete | 25 | 71–75, 77–81, 83, 84, 86, 92–95, 98, 99, 103, 107, 109, 111, 117, 118 |
| Equation cut off | 8 | 76, 85, 88, 90, 91, 108, 115, 116 |
| Merged with exercise labels | 1 | 110 |
| Not an equation | 16 | 82, 87, 89, 96, 97, 100–102, 104–106, 112–114, 119, 120 |

Limits: one grader, not blind, who wrote the extraction code, on one book. I judged boundaries from the box and did not compare every character of the recognised text. A few grades are debatable, but not enough to change the conclusion.

**You can stop marking the review sheet.** The result is clear enough to act on. If you have already finished, your totals make a good check on mine.

## Product signals

| Signal | Why |
|---|---|
| Sessions started without a reminder, in weeks 3 and 4 | Lasting value |
| Delayed unaided success by capability | Learning |
| Confidence compared with results | Self-knowledge |
| Plan changes made by the student | Planner quality |
| Minutes of setup and upkeep per study hour | Friction |

All are stored locally and shown to the student. Nothing is collected remotely.
