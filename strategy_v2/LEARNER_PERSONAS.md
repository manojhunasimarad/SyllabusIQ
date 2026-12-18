# Learner personas

**These are hypotheses, not research findings.** I have interviewed nobody. They describe situations rather than personality types, because the same student moves between them. The product does not use "learning styles": a major review found [no adequate evidence](https://pubmed.ncbi.nlm.nih.gov/26162104/) for matching teaching to them.

## Primary: the six-week candidate

- **Situation:** Machine learning interview in six weeks. Two hours a day, often after work. Owns several textbooks. Saw most of the material years ago.
- **Believes:** "I should reread the book properly before practising."
- **Actually struggles with:** Choosing, stopping, and explaining aloud something that looked obvious on the page.
- **Needs:** A cut list, questions before reading, retests, and an honest account of readiness.
- **Would leave if:** Setup takes an evening, or the plan collapses after one missed day.
- **Success:** Explains, compares and derives the planned concepts unaided, weeks after learning them.

The first release is designed for this person. You are close to this situation, which makes you a useful first tester but also a biased one.

## Secondary: the struggling reader

- **Situation:** Opens a chapter on eigenvectors and stops at the second paragraph. Symbols arrive faster than meaning.
- **Believes:** "I am not a maths person."
- **Actually struggles with:** One or two missing prerequisites, unfamiliar notation, and steps the author skipped.
- **Needs:** The missing prerequisite named, a small worked example before abstraction, and one step at a time.
- **Would leave if:** The first screen is a test that feels like failure.
- **Success:** Solves a slightly changed example, then follows the original paragraph.

This person needs the opposite opening from the candidate: an example first, not a question first. The diagnostic decides which opening to use for each concept.

## Secondary: the course student

- **Situation:** Studying over a semester, with a fixed syllabus and an exam.
- **Needs:** The course's order, steady spacing, and interleaved problems before the exam.
- **Different because:** The syllabus, not the interview, sets what is in scope. Skipping is less acceptable.
- **Success:** Performs on mixed problems where the method is not announced.

## Later: the returning practitioner

- **Situation:** Uses machine learning at work and wants the theory to last.
- **Needs:** Ten minutes of retests a week, and depth on demand.
- **Success:** Still holds the concepts three months later.

## Not designed for yet

Complete beginners without school algebra, children, teachers managing classes, and groups. Each would need different content, safeguards or features.

## What changes between them

| | Candidate | Struggling reader | Course student | Practitioner |
|---|---|---|---|---|
| Opening move | Unaided question | Worked example | Section preview question | Retest |
| Order | By gap and deadline | By missing prerequisite | By syllabus | By what is fading |
| Can skip? | Yes, encouraged | Not prerequisites | Rarely | Freely |
| Session | Two hours | 25 to 40 minutes | One hour | Ten minutes |

The product adapts to **the goal, the deadline and demonstrated knowledge**. It never asks what kind of learner you are.

## How to replace guesses with evidence

Before building, speak to five people preparing for machine learning interviews. Ask each to show their last study session rather than describe their habits. Watch for:

- how they chose what to study;
- what made them stop;
- how they decided they knew something;
- what they tried and abandoned.

If fewer than three of the five have trouble choosing or judging readiness, the central premise of V2 is weak and should be reconsidered.
