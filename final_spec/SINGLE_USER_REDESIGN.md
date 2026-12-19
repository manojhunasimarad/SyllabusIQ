# SyllabusIQ for one person

Design proposal, 19 December 2026. **Nothing here is approved for building, and nothing has been tested.** It follows the owner's direction: *SyllabusIQ is for my personal use only. I am its only user and its only source of product feedback.*

R0 stays as approved until the owner decides otherwise (section 3). The R0 files are unchanged.

## 1. What removing other people takes away

| What other people gave us | Still needed? | Now |
|---|---|---|
| Opinions on the product (R0 students, R1b classmates) | No | The owner's own use |
| Evidence that it works for others | No | Not claimed at all |
| **Independent checks of the content** | **Yes** | Weaker substitutes, named as such (section 2) |
| Unseen final questions, and blind marking | **Yes** | Published exercises, and delayed marking (section 5) |

The app never had accounts, roles or sharing, so no such feature needs removing. The learning loop, the evidence states, the rule that concepts hold progress, and security conditions S-1 to S-9 all stay. S-1 to S-9 protect one person's private answers, so one user is no reason to drop them.

## 2. The main problem: checking uses up your questions

Two rules in the current plan collide when there is only one user:

1. You solve **every** question in a pack to check it.
2. A pass on a question you have **seen before** cannot raise a state.

After checking a pack, you would have no unseen written questions left in it. Every concept you checked would be one you could never be properly tested on. With classmates, the questions would still have been new to someone.

### Proposal: check each thing when you first use it

| Content | Checked before you see it | Checked by you |
|---|---|---|
| Numeric answers | By program, exactly | When you use one |
| Explanation, facts, worked example | By program where possible | When the session shows them, **compared with the book section you are reading** |
| Hints | By program, only for obvious giveaways | When you open one |
| Written questions and model answers | By program where possible | **After your answer is locked** |

After comparing your answer with the model answer, you say one more thing: **is this question sound?**

| You say | Effect |
|---|---|
| **Sound** | The question is marked as checked by you, with the date. Your attempt counts |
| **Faulty** | The question is withdrawn. Your attempt counts neither way |
| **Not sure** | "Needs review". The attempt counts neither way until you settle it with the book |

Until then, the screen says "Draft, not checked by a person". So the principle holds: **AI-written content stays a draft until a person checks it, and no draft question counts as evidence.**

**Cost.** The six R1 packs were estimated at 9 to 12 hours of checking before any study. Most of that was solving questions, which would now happen while you learn. The new cost is a few minutes for each question and each explanation. Nobody has measured this. Section 3 would.

### What this is worth, honestly

Checking a question just after reading its model answer is weaker than a second person solving it blind. A learner can also miss an error in something they are still learning. These reduce the risk, and do not remove it:

1. Program checks come first.
2. You compare with the book, and not with your own impression.
3. Any disagreement pauses the question.
4. If someone ever offers to solve ten questions, the reviewer worksheet is ready. Until then, every summary says **"No independent check"**.

Claude's review, another AI model, or a program never counts as that independent check.

## 3. R0 for one person (needs your decision)

R0 was approved with one reviewer and three to five students. One person cannot complete it:

| R0 question | Can you answer it alone? |
|---|---|
| 1. Reliable content at a reasonable cost? | Partly: your time, and the errors you find |
| 2. Is the loop understandable and usable? | Yes, for you |
| 3. Three marks or seven colours? | Yes. Your preference decides |
| 4. Can an independent reviewer verify the content? | **No. It stays "not answered"** |
| 5. Is R1 worth testing? | Only through a new rule, below |

### Proposed path, with the sheets that already exist

| Step | Do | Time (estimate) |
|---|---|---|
| **A** | Projection: the full owner check, exactly as in [OWNER_REVIEW_GUIDE.md](../r0/OWNER_REVIEW_GUIDE.md). This measures the **old** way of checking | 1.75 to 2.25 h |
| **B** | Eigenvectors: a real session as the learner, checking as you go. This measures the **new** way | 1.5 to 2 h |
| **C** | Marks comparison, on your own. Recall your marks' meanings the next day | 15 min |
| **D** | Retest for B, two or three days later | 15 min |
| **E** | SVD: as B, then its retest | 1.75 to 2.25 h |
| **F** | Write up what happened | 45 min |
| | **Total** | **About 6 to 8 h**, against 9 to 14 |

**Step A does not depend on this decision. Step B does**, and it departs from an approved rule: the facilitator guide says that a person must check a pack before any session. Here, the check and the session happen together, and the only person exposed to a possible error is you.

Opening `check_eigenvectors.pdf` or `check_svd.pdf` uses up those questions. So decide after step A, and before opening either file.

**Avoid spoilers before B and E.** Do not open those two files, the reviewer key, `CHANGELOG_REVISION_3.md`, `REVISION_3_VALIDATION_REPORT.md`, `INDEPENDENT_CHECK.md` or `DEVELOPMENT_LOG.md`. Between them they give away questions or answers from both packs.

**Running a session alone.** Use `student_….pdf`. Page 1 (PLACE) holds marking lines, so start at page 2.

1. Answer S1 on page 2. Only then open page 1, **covering its lower half**, and mark S1. Use S1b and the lower half only if every line was met.
2. Follow the path: F1 to F10 for first learning, or R1 to R5 for revision. Finish each question sheet before turning to the next.
3. After each marked question, note: sound, faulty or not sure.
4. Leave the sheets of the other path unread. Those questions stay unused.
5. Retest with T-F1 or T-R1, and then mark it.

### Proposed rule for this version

| Measure | Continue | Fix and repeat once | Stop and rethink |
|---|---|---|---|
| Serious errors found, in any one pack | 0 or 1 | 2 | 3 or more |
| Learning and checking one concept, by the SVD session, with its retest | 2 h or less | Over 2, up to 3 h | Over 3 h |
| Sessions B and E finished without outside help | Both | One | Neither |
| Retests done within a day of their date | Both | One | Neither |
| You would choose this over your usual method for the next topic | Yes, with a reason | Unsure | No |

**All** in the first column leads to the question of approving R1. **Any** in the third means stop. These limits are my proposals. Fix them before step B, and do not change them after seeing results.

**What to call the result:** "owner-only R0 result". Never "R0 passed", because question 4 is unanswered and no student took part.

## 4. R1 for one person (still not approved)

| Keep | Change | Drop |
|---|---|---|
| Two paths, placement, attempt, repair, retest | "Is this question sound?" after each first use | R1b with classmates |
| Nine concepts, no live AI | Draft and checked labels on every item | Consent forms and student codes |
| Small library, links made by hand | Wording written for one known person | Agreement with a second marker as a gate |
| S-1 to S-9, and B-1 to B-8 | A question you have seen in any way, even while checking, is marked as seen | |
| Export, backup, delete everything | | |

This adds one field to the design: each question's check status, with a date. It needs no new table, service or dependency.

**Not planned:** accounts, sharing, teacher views, onboarding for strangers, syncing.

## 5. Testing whether it works for you

**R1a stays the main test.** Comparing 12 concepts in one person, by coin, was already a single-person design. Two parts change:

| Part | Before | Now | Weakness |
|---|---|---|---|
| Final questions | Written by someone else, or the book's exercises | Published exercises, picked by coin and kept sealed. Check first that enough exist | They may suit one method better |
| Marking | By someone else if possible | By you, typed and shuffled, at least seven days later, with the method hidden. Use published solutions where they exist | You may recognise your own answers |

**R1c replaces R1b:** four weeks of ordinary use on a goal you really have.

| Measure | Go | Change | Stop |
|---|---|---|---|
| Sessions you started in weeks 3 and 4 | 4 or more | 2 to 3 | 0 to 1 |
| Retests done within two days of falling due | 70% | 40 to 69% | Under 40% |
| Serious errors per 100 questions used | 0 to 2 | 3 to 5 | Over 5 |
| Points marked the same way again two weeks later | 85% | 70 to 84% | Under 70% |
| Average session against its estimated time | Within 25% | Within 50% | Worse |
| "This feels manageable", 1 to 5 | 4 or more | 3 | 2 or less |

Marking again shows that you are **consistent**. It does not show that you are **right**.

**What can be claimed afterwards:** "On these concepts, it worked better, or no better, for me." Nothing about other people.

## 6. What stays as history

- The R0 checklist, consent form, facilitator guide, reviewer worksheet and student forms stay as they are. **No reviewer or student has taken part, and no pack has been checked by a person.**
- `strategy_v2/`, `LEARNER_PERSONAS.md`, `DECISIONS.md` and `ROADMAP.md` are unchanged.
- The earlier multi-person text of the edited documents is in Git commit `283dfbe`.

If SyllabusIQ is ever offered to other people, this redesign does not apply. Independent review and a trial with other people would be needed first.

## 7. Where each change was made

| Document | Change |
|---|---|
| [FINAL_PRODUCT_SPEC.md](FINAL_PRODUCT_SPEC.md) | Who it is for, stop rule, risks |
| [FINAL_IMPLEMENTATION_ROADMAP.md](FINAL_IMPLEMENTATION_ROADMAP.md) | R1b replaced by R1c, effort, gates |
| [FINAL_VALIDATION_PLAN.md](FINAL_VALIDATION_PLAN.md) | R1a questions and marking, R1c, marking checks. **The R0 section is unchanged** |
| [FINAL_DECISION_REGISTER.md](FINAL_DECISION_REGISTER.md) | SU-01 to SU-06 added at the end. F-01 to F-20 unchanged |
| [FINAL_DECISIONS_REQUIRED.md](FINAL_DECISIONS_REQUIRED.md) | Current list of decisions |
| [MULTI_BOOK_VALIDATION_PLAN.md](MULTI_BOOK_VALIDATION_PLAN.md) | The second person's step |
| [FINAL_LEARNING_MODEL.md](FINAL_LEARNING_MODEL.md), [FINAL_ARCHITECTURE.md](FINAL_ARCHITECTURE.md), [FINAL_UX_SPEC.md](FINAL_UX_SPEC.md) | One note at the top, pointing here |
