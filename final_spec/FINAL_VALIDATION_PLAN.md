# Final validation plan

## What was wrong with the V2 plan

1. **It mixed different questions.** One trial was expected to show usability, learning and engagement.
2. **Its success rule was too easy.** If the app made no difference, you would still win 4 or more of 6 pairs about **34%** of the time by luck. The 10-point margin helped, but not enough.
3. **You were author, checker, student and marker.** You cannot be tested fairly on questions you have already checked.
4. **It tested concepts you would already have studied** in the paper trial.

## Seven questions, measured separately

| Question | Measure | Does **not** show |
|---|---|---|
| **Usability** | Can a student finish each flow without help? Where do they hesitate? | That they learn |
| **Engagement** | Sessions started without a reminder in week 3 and later | That the sessions are useful |
| **Delayed retention** | Same kind of question, unaided, after 7 and 21 days | Use in new situations |
| **Problem-solving** | Multi-step problems, with the method not named | Memory of definitions |
| **Transfer** | Questions in a setting never seen in the app | Wider ability beyond those questions |
| **Content correctness** | Errors found by an independent checker, and during study | That the content teaches well |
| **Assessment reliability** | Do two markers agree? Does the student agree with them? | That the question measures the right thing |

A good result on one never stands in for another. In particular, time in the app is not learning.

## Which concepts are used where

The collection reaches nine packs in two steps:

| Packs | Concepts | Written for | Used in |
|---|---|---|---|
| 1 to 3 | Orthogonal projection; eigenvalues and eigenvectors; singular value decomposition | R0 | R0 and R1b |
| 4 to 9 | One from each of the six pairs below, chosen by coin | R1 | R1a and R1b |

**The three R0 concepts are not part of the R1a comparison**, because you will already have studied them while checking. R1a compares 12 *other* concepts:

| Pair | A | B | Gets a pack | Usual method |
|---|---|---|---|---|
| 1 | Rank and null space (2.6, 2.7) | Angles and orthonormal bases (3.4, 3.5) | Coin decides: pack 4 | The other one |
| 2 | Determinant and trace (4.1) | Positive definite matrices and Cholesky (3.2, 4.3) | Coin decides: pack 5 | The other one |
| 3 | Eigendecomposition (4.4) | Low-rank approximation (4.6) | Coin decides: pack 6 | The other one |
| 4 | Gradients of vector functions (5.3) | Multivariate Taylor series (5.8) | Coin decides: pack 7 | The other one |
| 5 | Covariance (6.4) | Bayes' theorem (6.3) | Coin decides: pack 8 | The other one |
| 6 | Gradient descent (7.1) | Lagrange multipliers (7.2) | Coin decides: pack 9 | The other one |

Numbers in brackets are sections of *Mathematics for Machine Learning*. So 3 + 6 = 9 packs, and 3 + 12 = 15 concepts appear somewhere in the programme.

**Order matters:** pre-test, replace any pair you already know, toss the coins, record the result, and only then write packs 4 to 9. The coins have not been tossed.

## Stage R0: paper trial

R0 uses paper and existing tools only. [FINAL_R0_CHECKLIST.md](FINAL_R0_CHECKLIST.md) gives the steps.

| R0 question | How it is answered |
|---|---|
| 1. Can we make reliable content at a reasonable cost? | Minutes per pack, and errors found |
| 2. Can students understand and use the loop? | Three to five students on paper, returning for a retest |
| 3. Are three marks or seven colours easier? | The same students try both |
| 4. Can an independent reviewer verify the questions and answers? | A second person solves 10 of the 30 without seeing the answers |
| 5. Is the approach worth testing in R1? | The decision rule below |

**People:** the reviewer and the test students must be different people. Students have not seen the content, and include at least one new learner and one reviser.

| Measure | Continue | Improve and repeat | Stop and rethink |
|---|---|---|---|
| Serious errors the reviewer finds in 10 questions | 0 | 1 to 2 | 3 or more |
| Checking time, by the third pack | 2 h or less | Over 2, up to 3 h | Over 3 h |
| Students who finish a flow without help | All, or all but one | About half | Most cannot |
| Students who return for the retest | All, or all but one | About half | Fewer |
| "Would you use this for your next topic?" | Most, with a specific reason | Mixed | Most say no |

A **serious error** is a wrong answer, a false statement, a question with no clear answer, or a marking list that rejects a valid answer.

**Decision rule:**

- **Go to the R1 approval question** if every row is in the first column.
- **Repeat only the weak part** if any row is in the second and none in the third.
- **Stop and rethink** if any row is in the third.

The marks comparison does not affect this decision. It settles the design of R2.

**What R0 cannot show:** that students learn more. With three to five people, these are **warnings, not statistics**. Finding no error in 10 questions still allows a true error rate of about 25%.

### Comparing the marks

Each student marks two short pages of similar difficulty, written by us. They use three marks on one and seven colours on the other. Half start with each. Afterwards, with the key hidden, they say what five of their own marks meant.

| Outcome | Decision |
|---|---|
| Most prefer three marks, and recall their meaning at least as well | Use three |
| Most prefer seven, and recall their meaning at least as well | Keep seven |
| Anything else | No clear answer. Your preference decides |

## Stage R1a: your own trial

**Purpose:** find out whether the method is promising enough to continue. It cannot prove that it works.

1. **Use the 12 paired concepts above.** A short pre-test finds pairs you already know, and those are replaced. All come from chapters 2 to 7 of *Mathematics for Machine Learning*, because only those chapters have exercises.
2. **A coin picks** which of each pair uses SyllabusIQ. Only those six need packs.
3. **Equal total time**, including retests. The other six use your normal method, and you may review them whenever you like within that time.
4. **Final questions are unseen.** There are two per concept at 7 days and two different ones at 21 days. Each time, one has a familiar form and one is unfamiliar.
5. **They come from someone else**: a classmate or instructor. If nobody is available, they are picked by coin from the book's exercises and stay unseen until test day. Where no suitable exercise exists, replace the pair.
6. **Marked blind.** Answers are typed and shuffled, with the method hidden. Someone else marks them if possible. The 48 final questions are separate from the 90 pack questions.
7. **Written down first:** pairs, questions, marking points, times and the rule below.

**Who checks the six packs?** You can, because the final questions are separate. But solving questions while checking is also study. Count that time in SyllabusIQ's share, or have the other person check the packs.

**Main result:** average difference at 21 days, shown pair by pair.

| Result | Decision |
|---|---|
| At least 10 points out of 100 better on average, and ahead in 5 or 6 pairs | Promising. Continue to the pilot |
| Anything between | Unclear. Improve the weakest part once, and repeat with new concepts |
| No better, or worse | Not promising. Pause building and find out why |

Only **one** improved repeat is allowed, with new concepts. If it also shows no advantage, stop the project.

**How to describe a good result:** "In one student, on 12 concepts, with the builder as the student, SyllabusIQ scored higher on average." Even 6 wins out of 6 would say nothing certain about other students.

### Known weaknesses

- You will know which method you are using, and you want it to succeed.
- Pairs are never perfectly equal, and some concepts help with others.
- Pair 3 builds directly on the eigenvector and SVD packs from R0. Both sides benefit, but perhaps not equally. Report the result with and without it.
- The app schedules retests, and your usual method may not. The trial compares the whole package, so it cannot say *which* part helped.

**Several books:** R0, R1a and R1b all use one book. Whether the design holds for two or more is tested separately, in [MULTI_BOOK_VALIDATION_PLAN.md](MULTI_BOOK_VALIDATION_PLAN.md).

## Stage R1b: small pilot

Six to eight classmates for three weeks, after R1a looks promising.

**All of them use the same nine packs:** the three from R0 and the six chosen by coin. The list and revisions are fixed before the first student starts. Only serious errors are corrected during the pilot, and every correction is recorded.

Choose students who were not in R0. They can have an exam or interview date, but the app offers no interview or exam mode in this release.

**It answers:** is it usable, do people return, is the content right, and could we run a proper study? **It does not answer:** does it work better than something else? There is no comparison group.

[Guidance for pilot trials](https://doi.org/10.1186/s40814-016-0105-8) notes that their aims differ from trials of effectiveness. So the criteria are about feasibility. They are written for eight students:

| Measure | Go | Change | Stop |
|---|---|---|---|
| Finish the three weeks | 6 or more | 4 to 5 | 3 or fewer |
| Start two or more sessions unprompted in week 3 | 5 or more | 3 to 4 | 2 or fewer |
| Retests done within two days of falling due | 70% | 40 to 69% | Under 40% |
| Serious content errors found | 0 to 1 | 2 to 4 | 5 or more |
| Student and second marker agree on points | 85% | 70 to 84% | Under 70% |
| Average session against its estimated time | Within 25% | Within 50% | Worse |
| "This feels manageable", 1 to 5 | Median 4 or more | 3 | 2 or less |

Small numbers are uncertain. If 6 of 8 finish, the true rate could plausibly be anywhere from **35% to 97%**.

Scores at 7 and 21 days are reported student by student, and are not averaged into a claim.

**Before starting:** each student agrees to what is recorded, keeps their data on their own computer, and shares only what they choose. Ask NITK whether ethics approval is needed, especially if results may be published.

## A real comparison, if ever

Each student would study matched concepts both ways. To have an 80% chance of detecting an effect:

| True effect (standardised difference) | Students needed |
|---|---|
| Large, 0.8 | 15 |
| Medium, 0.5 | 34 |
| Small, 0.3 | 90 |

I calculated these for a simple two-sided paired test at the 5% level. Allow extra for dropouts. Packs would be needed for both sides, so that half the students could study each set with the app. I do not recommend planning this until the pilot succeeds.

## Ongoing checks

### Content

- Code rechecks every numeric answer whenever a pack changes.
- Each question has a "Something's wrong" button.
- More than 2 serious errors in 100 questions withdraws the affected packs until they are rechecked.

### Marking

- Mark 30 answers again after two weeks, without seeing the first marks. A second person marks the same 30.
- If students mark themselves more than 10 points higher, show self-marked evidence as weaker.
- Report agreement separately for "met" and "missed". A high overall figure can hide the misses.
- Report answers, reasoning and independence separately, as [the learning model](FINAL_LEARNING_MODEL.md) defines them.
- Count "needs review" answers. Any valid route that the list would have rejected is a fault in the pack, not in the student.

### The evidence model

Retest a sample of Holding skills three weeks later with new questions. If fewer than 80% pass, the rule is too generous.

### AI, before any live use

| Use | Test | Pass |
|---|---|---|
| Reword a checked hint | 100 outputs judged by a person | At most 1 serious error and 5 giveaways |
| Suggest a missed point | 100 real answers marked by a person first | 90% agreement on points, and at most 5% of missed points called met |

One error in 100 still allows a true rate of about 5%. That is why neither can affect evidence.

### PDF extraction

Not needed in R1 or R2. The [V2 plan for seven separate measures](../strategy_v2/VALIDATION_STRATEGY.md) stands for when it is.

### Security and privacy

R1a does not start with real answers until conditions S-1 to S-9 in [the architecture](FINAL_ARCHITECTURE.md) pass.

**All thresholds here are my proposals.** Fix them before each stage, and do not adjust them after seeing results.
