# Final decision register

**All decisions are proposed until you approve the set.** `DECISIONS.md` has not been changed. On approval, I will add these there and note which older entries they replace.

Confidence is my own judgement. "Evidence" means published findings or our measurements. Anything else is called a hypothesis. Sources are in [the learning model](FINAL_LEARNING_MODEL.md).

**19 December 2026:** SU-01 to SU-06, at the end, adapt these decisions to a single user. F-01 to F-20 are kept as written.

## What needs you

[FINAL_DECISIONS_REQUIRED.md](FINAL_DECISIONS_REQUIRED.md) lists the decisions that need you, and when. I have decided everything else here, and you can overrule any of it.

## Product

### F-01. Build a study coach, centred on attempts and evidence

- **Rationale:** choosing what to do and proving you can do it are the gaps that readers and chatbots leave.
- **Evidence:** testing and spacing help learning in general. For mathematics, spacing is supported, and testing is less certain.
- **Confidence:** medium-high.
- **Limits:** it asks more effort than reading, and no students have been asked yet.
- **Would change it:** students in R0 would not use it again, or R1 shows no advantage after one improvement.

### F-02. Nine concepts in the first release

- **Rationale:** three for the paper trial, plus one from each of six pairs for the comparison, is the smallest set that answers the question. Each has two written skills and Compute, making 72 written questions and 18 templates in all.
- **Evidence:** the effort estimate from one drafted pack.
- **Confidence:** high.
- **Limits:** too few for a real interview. The six chosen by coin will not form one neat topic.
- **Would change it:** checking a pack takes well under 1.5 hours, or over 3.

## Learning

### F-03. Three entry paths, chosen per concept by performance

- **Release:** first learning and revision in R1. Interview or exam preparation, with its mixed rounds, in R2.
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

### F-07. Students mark themselves point by point, and any valid route is accepted

- **Rationale:** lists say what an answer must establish, not which steps to use. A disputed answer waits as "needs review". It works offline, without a model, and shows what a good answer contains.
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

### F-17. Record the answer, the reasoning and independence separately

- **Rationale:** a right number from a wrong method, and a sound argument with a slip, need different help.
- **Evidence:** reasoning only. The rounding limits and the handling of each case are design choices.
- **Confidence:** high on the separation, medium on the details.
- **Limits:** in R1 the student still judges their own reasoning.
- **Would change it:** R0 students find the extra question confusing, or "needs review" is used on more than 1 in 5 written answers.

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

### F-18. R1 is accepted only when nine security and privacy tests pass

- **Rationale:** the app will hold private answers and books, and other websites can try to reach a local server.
- **Evidence:** requirements reused from `M1_PLAN.md`, plus new ones for YAML, restore, deletion and logs.
- **Confidence:** high.
- **Limits:** tests reduce risk but cannot prove that nothing ever leaks. None exists yet.
- **Would change it:** a new threat or dependency adds a test. None should be dropped.
- **Change from V2:** PDFs are opened in a separate process again (D-022), so that a damaged file cannot stop the app.

### F-19. Progress belongs to concepts, never to books

- **Rationale:** you asked for a system that works across a whole library. One record per concept means that changing books loses nothing.
- **Evidence:** your requirement, and reasoning. Linking by kind of match borrows from the SKOS standard.
- **Confidence:** high on the separation. Medium on one record fitting every book.
- **Limits:** books sometimes use one name for different ideas. Then there must be two concepts.
- **Would change it:** in MB-2, 4 or fewer of 8 concepts fit the model.

### F-20. Several books in R1, linked by hand; search in R3

- **Rationale:** the structure is costly to change later, and the search is not. So the structure comes first.
- **Evidence:** M0 tested search on one book only.
- **Confidence:** medium. Linking by hand may prove tedious.
- **Limits:** R1 search covers concept names, not book text.
- **Would change it:** linking one concept takes more than 10 minutes.
- **Change from earlier:** other books were planned for R3.

## Later releases

### F-14. Three marks: Key, Stuck and Practise (needs your approval)

- **Rationale:** each mark leads to an action. The seven colours mix importance, subject, demand and confusion.
- **Evidence:** highlighting your own text has a small average benefit. That three is the right number is a hypothesis.
- **Confidence:** medium.
- **Limits:** some students like rich categories. Tags remain possible.
- **Would change it:** the R0 comparison favours seven, or students cannot place what they want to mark.

### F-15. Interview evidence is pasted by the student, with a source and label

- **Rationale:** it respects site rules, and keeps every claim traceable.
- **Evidence:** platform restrictions, partly from secondary sources.
- **Confidence:** high.
- **Limits:** a small, uneven collection. "Reported" is never "verified".
- **Would change it:** a source clearly permits automatic use.

### F-16. Buy no hardware

- **Rationale:** R0 to R3 need no GPU.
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

V1 decisions are treated as [V2 proposed](../strategy_v2/ARCHITECTURAL_DECISIONS.md). In particular, D-014 (our extraction rules) would be withdrawn, and D-010 (FSRS) delayed. The one exception is D-022, now kept by F-18.

## Single-user decisions (proposed 19 December 2026)

The owner decided that SyllabusIQ is for their use alone. The entries below are my proposals for what follows from that. Reasons and limits are in [SINGLE_USER_REDESIGN.md](SINGLE_USER_REDESIGN.md).

| ID | Proposal | Changes | Confidence | Would change it |
|---|---|---|---|---|
| **SU-01** | Design for one known person. No accounts, sharing or claims about others | F-01, scope only | High | You want to offer it to others |
| **SU-02** | Check each question just after its first use. An attempt counts only if the question is judged sound | F-02 (checking effort), F-07, F-10 | Medium. Untested | In R0, you miss errors that a later check finds, or learning and checking one concept takes over 3 hours |
| **SU-03** | No independent person is required. Every summary then says "No independent check" | F-13 | High on the label, low on the substitutes being enough | Someone offers to review |
| **SU-04** | R1a uses published exercises and delayed self-marking | F-13 | Medium | Too few suitable exercises exist |
| **SU-05** | R1c, four weeks of your own use, replaces R1b | F-13 | Medium-high | You want evidence about other people |
| **SU-06** | Your own trial of both systems decides marks or colours | F-14 | High | Nothing: it is your preference |

S-1 to S-9 (F-18) and the separation of progress from books (F-19) are not changed.
