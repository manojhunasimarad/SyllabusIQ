# Final decision register

**All decisions are proposed until you approve the set.** `DECISIONS.md` has not been changed. On approval, I will add these there and note which older entries they replace.

Confidence is my own judgement. "Evidence" means published findings or our measurements. Anything else is called a hypothesis. Sources are in [the learning model](FINAL_LEARNING_MODEL.md).

## What needs you

### A. Adopt this specification and start R0

This replaces M1 to M6 and covers every decision below except F-14. R0 has no application code, and I would ask again before R1.

### B. Replace the seven permanent colours with three marks (F-14)

Your project instructions call the colours permanent, so I will not change them without your yes. R0 includes a quick comparison, and nothing depends on the answer until R2.

### C. Can you find one other person?

They would check some questions in R0, about an hour, and write and mark your final test in R1, about four hours. A classmate who knows linear algebra would do. Without them, the plan falls back on the book's own exercises and your own blind marking, and the result is weaker.

I have decided everything else.

## Product

### F-01. Build a study coach, centred on attempts and evidence

- **Rationale:** choosing what to do and proving you can do it are the gaps that readers and chatbots leave.
- **Evidence:** testing and spacing help learning in general. For mathematics, spacing is supported, and testing is less certain.
- **Confidence:** medium-high.
- **Limits:** it asks more effort than reading, and no students have been asked yet.
- **Would change it:** students in R0 would not use it again, or R1 shows no advantage after one improvement.

### F-02. Nine concepts in the first release

- **Rationale:** three for the paper trial and six for the comparison is the smallest set that answers the question.
- **Evidence:** the effort estimate from one drafted pack.
- **Confidence:** high.
- **Limits:** too few for a real interview. The six chosen by coin will not form one neat topic.
- **Would change it:** pack cost is well under, or over, the estimate.

## Learning

### F-03. Three entry paths, chosen per concept by performance

- **Rationale:** students know some concepts and not others. Goals should set the target, not the starting point.
- **Evidence:** help that suits novices can slow those with strong knowledge, and the reverse.
- **Confidence:** high on the principle, medium on one placement question being enough.
- **Limits:** a short placement will sometimes be wrong.
- **Would change it:** more than 1 in 5 placements need correcting.

### F-04. New learners guess first, then see a worked example

- **Rationale:** it shows why the concept matters, without leaving the student stuck.
- **Evidence:** mixed. Worked examples help novices. Problem-first teaching also wins on average, but in a fuller form than ours.
- **Confidence:** medium.
- **Limits:** I found no study of our short version.
- **Would change it:** students skip the guess or find it discouraging.

### F-05. Five skills and two conditions

- **Rationale:** State, Explain, Compute, Reason and Use can each be shown separately. Transfer and communication describe how the skill was shown.
- **Evidence:** similar strands appear in a major report on mathematics learning. Our exact five are a hypothesis.
- **Confidence:** medium-high.
- **Limits:** the skills overlap, and this is not a psychological measurement.
- **Would change it:** students or markers cannot classify questions consistently.

### F-06. Five evidence states, no score, and untested skills always named

- **Rationale:** an average hides what was never tested.
- **Evidence:** mainly reasoning. Research on spacing supports testing after a delay. The seven-day rule is a hypothesis.
- **Confidence:** high on the principle, medium on the rule.
- **Limits:** most evidence is self-marked. Concepts learned late may not reach Holding before a deadline.
- **Would change it:** more than 20% of Holding skills fail three weeks later.

### F-07. Students mark themselves point by point

- **Rationale:** it works offline, without a model, and shows what a good answer contains.
- **Evidence:** judging separate ideas reduced overconfidence about wrongly recalled definitions. That study did not test derivations.
- **Confidence:** medium.
- **Limits:** generosity remains likely.
- **Would change it:** agreement with a second marker falls below 85%.

## AI and content

### F-08. Use AI to prepare content, and not live in the first release

- **Rationale:** prepared hints can be checked, are instant and need no model in memory.
- **Evidence:** in one study, 32% of AI-written help failed checks, yet learners given help that passed gained about as much as with human help on an immediate test. In M0, 3 of 4 live hints revealed the answer.
- **Confidence:** high.
- **Limits:** prepared hints cannot respond to a student's exact words.
- **Would change it:** the live hint experiment passes, and students ask for it.

### F-09. Keep assessment independent of any model

- **Rationale:** a fluent wrong mark would corrupt the plan and the student's trust.
- **Evidence:** M0's small models made errors. I found no adequate test of small models marking conceptual mathematics.
- **Confidence:** high.
- **Limits:** more work for the student.
- **Would change it:** strong agreement with human markers over many topics. Passing our first marking test would allow suggestions only.

### F-10. Build packs from reusable points

- **Rationale:** each fact is written once, and serves explanation, hints, questions, marking and repair.
- **Evidence:** the structure worked for one drafted pack, which no person has checked.
- **Confidence:** medium-high.
- **Limits:** it fits open design questions badly.
- **Would change it:** other kinds of topic do not fit in R0 or R2.

### F-11. Permanent IDs, copies in attempts, and calculated states

- **Rationale:** content will have errors. Fixing one must not rewrite history.
- **Evidence:** engineering reasoning. STACK, an established testing system, also warns about some changes after students have answered.
- **Confidence:** high.
- **Limits:** slightly more storage, and authors must label each change honestly.
- **Would change it:** recalculating becomes slow or confusing in use.

## System and validation

### F-12. Local web app with SQLite. No parser, search, vectors, agents or model in R1

- **Rationale:** no first-release feature needs them.
- **Evidence:** on the real book, our extraction got 29 of 70 paragraphs and 25 of 50 detected equations right.
- **Confidence:** high.
- **Limits:** only prepared concepts work. Gaps point to pages, not paragraphs.
- **Would change it:** a later feature needs paragraphs, and a parser passes on three real books.

### F-13. Separate seven measures, and claim no proof from a small trial

- **Rationale:** usability, engagement and learning can move in different directions.
- **Evidence:** with no real effect, 4 or more wins out of 6 happens 34% of the time.
- **Confidence:** high.
- **Limits:** we may continue with something that does not work, or stop something that does.
- **Would change it:** enough students for a proper comparison.

## Later releases

### F-14. Three marks: Key, Stuck and Practise (needs your approval)

- **Rationale:** each mark leads to an action. The seven colours mix importance, subject, demand and confusion.
- **Evidence:** highlighting your own text has a small average benefit. That three is the right number is a hypothesis.
- **Confidence:** medium.
- **Limits:** some students like rich categories. Tags remain possible.
- **Would change it:** students in R0 prefer seven, or cannot place what they want to mark.

### F-15. Interview evidence is pasted by the student, with a source and label

- **Rationale:** it respects site rules, and keeps every claim traceable.
- **Evidence:** platform restrictions, partly from secondary sources.
- **Confidence:** high.
- **Limits:** a small, uneven collection. "Reported" is never "verified".
- **Would change it:** a source clearly permits automatic use.

### F-16. Buy no hardware

- **Rationale:** R1 to R3 need no GPU.
- **Evidence:** M0 measurements, and NVIDIA's support plans for the V100.
- **Confidence:** high.
- **Limits:** live AI would stay small and slow.
- **Would change it:** a model passes its tests, and speed is the only obstacle.

## Changes to V2 decisions

| V2 | Now |
|---|---|
| V2-01, V2-04, V2-05, V2-07, V2-12 to V2-19, V2-21 | Confirmed |
| V2-02 checked content | Confirmed, with nine packs and a higher cost |
| V2-03 seven capabilities | Replaced by F-05 and F-06 |
| V2-06 example first | Refined by F-04 |
| V2-08 layered help | Kept. Hints are prepared in advance |
| V2-09, V2-10 marks | Same proposal, now F-14 |
| V2-11 retests at 2, 7 and 14 days | Two days, then a week after the first pass, then before the date |
| V2-20 models after tests | Kept. One small experiment moves earlier |

V1 decisions are treated as [V2 proposed](../strategy_v2/ARCHITECTURAL_DECISIONS.md). In particular, D-014 (our extraction rules) would be withdrawn, and D-010 (FSRS) delayed.
