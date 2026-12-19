# Final learning model

> **19 December 2026: for one user.** Each question is checked by you just after its first use. An attempt counts only if you judge the question sound. See [SINGLE_USER_REDESIGN.md](SINGLE_USER_REDESIGN.md). Proposed, not approved.

Each section separates **evidence** (published findings) from **design choices** (my reasoning, to be tested). Numbers in brackets refer to the sources at the end, most of which I read as abstracts.

## 1. Three entry paths

A path belongs to **a concept**, not to a student. The student states a goal, and then performance decides the path.

**By release:** first learning and revision are in release 1. Interview and exam preparation, including every mixed, timed or spoken round, is in release 2.

### Placement

Each concept in the plan gets one question. The student answers it, or presses "I don't know this yet".

| What happens | Path |
|---|---|
| "I don't know this yet", or no essential point is right | **First learning** |
| Some essential points are right | **Revision** |
| All essential points are right | One unfamiliar question. Pass: **solid**, retest in a week. Miss: revision |

Placement sorts; it does not certify. A solid result still counts as only one demonstration, and only for the skill that was asked.

**Corrections are cheap.** Every activity has "I need the basics" and "I know this already". Two misses in a row move the concept to first learning. Choosing "I know this already" opens a question, not a tick box.

### How each path opens

| | First learning | Revision | Interview or exam (release 2) |
|---|---|---|---|
| **First thing seen** | A small problem to guess at | A question from memory | A short mixed round, with no topic names |
| **Why** | Shows what the concept is for | Finds what is left | Finds gaps across the whole target |
| **Then** | Explanation, worked example, an example with a step missing, the book section | Only the missed point, with its pages | Each gap enters one of the other two paths |
| **Help** | Offered from the start | Only after an attempt | None during the round |
| **Ends with** | A new question, book closed | A different question, book closed | A timed answer: spoken for interviews, written for exams |
| **Time (assumed)** | About 50 min, plus retests | About 15 min, plus retests | About 20 min for four questions |

If a prerequisite is missing, the first-learning path starts there. It does not ask the student to guess at something they have no basis for.

**Exam** differs from **interview** in three ways: the syllabus sets the target, answers are written, and time limits follow the paper.

### Evidence and judgement

- **Evidence:** novices learn more with more help (d = 0.505). For students with strong prior knowledge it reverses (d = −0.428) [1]. Worked examples help in mathematics, g = 0.48 [2].
- **Evidence that pulls the other way:** trying a problem *before* instruction beat instruction first, g = 0.36 [3].
- **My reconciliation:** start with a brief prediction, then show the example. This is **not** the full method studied in [3], which uses carefully built problems and longer exploration. The brief version is a hypothesis.
- **Learning styles are not used.** There is no adequate evidence for matching teaching to them [4].

## 2. Skills: what should be measured?

You proposed seven dimensions. I examined each with one question: *can a student show it separately, and would that change what they do next?*

| Your dimension | Decision | Where it went |
|---|---|---|
| Intuition | Keep, in observable form | **Explain**: say it in your own words, predict, give an example |
| Formal knowledge | Keep. V2 was missing it | **State**: definitions, conditions, notation |
| Mathematical reasoning | Keep | **Reason**: derive, prove, handle edge cases |
| Computation | Keep | **Compute**: get the right result |
| Practical application | Keep | **Use**: choose it, apply it, implement it |
| Transfer | **Not a skill.** A condition | How unfamiliar the question was |
| Technical communication | **Not a skill.** A condition | How the answer was delivered |

Any of the five skills can be shown on a familiar or unfamiliar question, and written or spoken. If transfer were a sixth skill, "explain in an unfamiliar setting" would belong in two places.

V2's "compare" becomes Explain, "edge case" becomes Reason, and "apply" and "implement" become Use.

**Skills per concept.** Not every skill suits every concept. Skills outside the target show as "not a target", which is different from "not tested".

**In release 1, every concept targets exactly three skills: Compute and two written skills.** Projection uses Explain and Reason. Another concept may use State in place of either. This keeps packs comparable and the effort predictable. Later releases may use two to four.

| | Per pack | Three R0 packs | Nine packs |
|---|---|---|---|
| Written questions (2 skills × 4) | 8 | 24 | 72 |
| Numeric templates | 2 | 6 | 18 |
| **Questions to check** | **10** | **30** | **90** |
| Numeric variants (4 per template) | 8 | 24 | 72 |

Each pack also has one prediction and one worked example, which are never scored. The final test questions for the R1a trial are separate and belong to no pack.

- **Evidence:** a major US report describes mathematical proficiency as five interwoven strands [5]. Conceptual and procedural knowledge support each other in both directions [6].
- **Limit:** neither shows that *my* five skills are separate abilities. They are useful labels for planning, not a psychological measurement.

## 3. Evidence model

### What is recorded

Every attempt stores five plain facts:

1. Was it unaided? (No hint, no book.)
2. Had this question been seen before?
3. How unfamiliar was it: **same** form, **changed**, or **unfamiliar**?
4. Who or what checked it: code, test file, self, or another person?
5. How was it delivered? In release 1, always written and untimed.

A pass means **all essential points** were met, by valid reasoning. Minor omissions do not matter. Section 4 explains how answers are judged.

### What the student sees

| State | Rule |
|---|---|
| **Not tested** | No unaided attempt |
| **Learning** | The last unaided attempt missed, and the skill was not Holding |
| **Shown once** | Passed unaided, but not yet again a week or more later |
| **Holding** | Passed unaided again, on a different question, at least seven days after the first pass |
| **Slipped** | Was Holding, then missed |

After a miss, the seven days start again from the next pass. "Retest due" is a date beside the state, not a state, so nothing turns red because time has passed.

A badge, **unfamiliar**, appears if the skill was shown on an unfamiliar question. Release 2 adds **spoken**.

### Example

```
Orthogonal projection
  Explain    Holding       unfamiliar             self-marked
  Compute    Shown once                           checked by code
  Reason     Not tested
  State, Use: not targets for this goal
```

In words: "You have explained this twice, nine days apart, once on an unfamiliar question. You have computed it once. **You have never been tested on deriving it.**"

### Rules that keep it honest

- **Nothing is inferred.** Passing Compute says nothing about Reason. Passing PCA does not mark SVD as shown.
- **Untested is always listed**, by name, in every summary.
- **No percentage and no overall score.** Counts only.
- **Help is recorded as practice.** It is useful, but it is never evidence.
- **The student may disagree.** "Count this" and "do not count this" are stored beside the original.
- **Holding is not understanding.** It means success on those questions, on those days.

### Retests

Two days after the first pass, then at least seven days after that pass, then once more before the goal date if time allows. A miss brings repair, and a different question the next day.

Four questions cover placement, the first check, and the first two retests. Any further retest reuses the oldest question, at least 14 days after it was last seen, or a new numeric variant. A pass on a question seen before cannot raise a state. A miss still counts, because it shows something was lost.

- **Evidence:** spaced practice helps in mathematics, g = 0.28 [7]. Retrieval against restudy in mathematics is less certain: g = 0.18, with a range that includes zero, from seven studies [7]. In one study, recalling items once in each of three spaced sessions beat three times in one session, 68% against 26% a week later [8]. That is about recall, not mathematical skill.
- **Design choice:** the exact gaps, which I chose for simplicity.

## 4. Judging answers

### Three separate facts

Each attempt records these separately. They are never combined into one score.

| Fact | Values |
|---|---|
| **Answer** | Correct, close, incorrect, or not applicable |
| **Reasoning** | Valid, partly valid, invalid, or not shown |
| **Independence** | Unaided, or with help |

Only an unaided attempt can be evidence. What else is needed depends on the skill being tested:

| Skill | Needed for a pass |
|---|---|
| **Compute** | Correct answer, and no invalid method reported |
| **Reason** | Every essential step of the argument is valid |
| **State, Explain, Use** | All essential points, in any wording |

A question tests one skill. A sound method on a Compute question is recorded, but does not count as Reason.

### Difficult cases

| Case | What happens |
|---|---|
| **Equivalent expressions** | Accepted if equal for every allowed input. In release 1 the student decides, helped by the item's list of accepted forms. Trying two or three values can disprove equality, but cannot prove it |
| **Alternative valid derivation** | Accepted. The marking list says what an argument must **establish**, not which steps to use. The model solution is shown as "one way" |
| **Different notation** | Accepted if it is consistent and clear. Each pack lists its symbols and common alternatives |
| **Partly correct reasoning** | Recorded point by point. Not a pass. Only the missing point is repaired |
| **Right answer, invalid reasoning** | Not a pass. After a correct number, the app shows the method and asks, "Did you use a valid method?" |
| **Wrong answer, mostly sound reasoning** | Compute: not a pass, recorded as "method sound, slip", and another variant is offered. Reason: passes if the slip does not affect any essential step |
| **Rounding** | See below |
| **The student is unsure** | "I think mine is also right" marks the attempt **needs review**. It counts neither for nor against until it is settled |

**Settling a "needs review" answer:** compare it again with what must be established, then ask another person or check the book. If the answer is valid, it passes, and the route is added to the pack's accepted list in its next revision.

### Numbers

- Packs store exact answers, such as 20/9.
- Students may enter decimals or simple fractions. The question says "to two decimal places, or as a fraction".
- Each part must be within **0.01** of the exact value.
- Within 0.05, the app says "Close. Check your rounding", and allows one correction. This is not a miss.
- Before use, a program checks that common mistakes do **not** pass. This removed two variants from the sample: in one, forgetting to divide still gave the right answer.

The two limits suit answers of ordinary size. An item with very large or small answers sets its own.

### What this cannot do

Students judge their own reasoning in release 1, so an invalid argument can be passed by mistake. The app labels such evidence "self-marked". With one user and no second marker, this error rate cannot be measured. Marking a sample again only shows consistency. The rules above are design choices and have not been tested.

## 5. Where AI belongs

### The question

Can AI help earlier without damaging learning? The evidence is mixed:

| Study | Result | What it means here |
|---|---|---|
| Plain chatbot in maths classes [9] | Later unaided scores 17% worse. Safeguards largely removed the harm | Restrict it, and expect no automatic benefit |
| ChatGPT-written worked solutions, 274 online participants [10] | Gains similar to human-written help, on an **immediate** test | Good written help is possible |
| The same study | **32%** of the AI's help failed checks. Asking ten times and keeping the commonest answer cut this to near 0% for algebra and 13% for statistics | Check it before use |
| AI hints shown after students wrote their own, 97 students [11] | Better hints than with no AI, but no significant difference in learning | Good timing alone may not be enough |
| M0 on this laptop | 3 of 4 hints gave away the answer | Not ready to run live |

### The answer

**Yes, but as a writer and not as a live tutor.** Hints and explanations written in advance can be checked once and reused. They appear instantly, work offline and need no model in memory. I expect that to give most of the value on your hardware.

A live model is only needed to respond to **the student's own words**. In one study with simulated students, 7B to 14B models made little use of the diagnosis they were given [12]. Yours are smaller.

| Content | Who makes it | Shown as | Must pass before use | Can count as evidence? |
|---|---|---|---|---|
| **Trusted explanation** | AI or person drafts; a person checks | "Checked by [name], [date]", with a source | Correct, complete, source confirmed | Not applicable |
| **Worked example** | Same | Same | Every step recomputed by code where possible. A person judges whether it teaches | Not applicable |
| **Prepared hint** | AI drafts several; a person picks | "Checked by [name]" | Correct, and does not give the answer | No. An attempt using it is practice |
| **Live hint** | Local model, optional | "AI, may be wrong" | Safety test below | No |
| **Prepared question** | AI drafts; a person checks | "Practice question, checked by [name]" | Solvable, clear, answer confirmed, points complete | Yes |
| **Live question** | Local model | "AI, unchecked" | Not planned | No |
| **Marking** | Code, test file, student or another person | Who or what checked it | Fixed rules | Yes, with the checker shown |
| **AI marking suggestion** | Local model | "AI suggests you missed…" | Marking test in [the validation plan](FINAL_VALIDATION_PLAN.md) | Not by itself |

**Confidence is a label we earn, not a number the model gives.** There are three: *checked by a person*, *checked by code only*, and *unchecked AI*. A model's own statement of confidence is never shown.

### The earlier experiment

Alongside release 1, I would test one live feature outside the app: **rewording a checked hint on request**. The model gets the checked hint and the student's answer. It never decides what is correct.

It may enter the app, in release 4 unless you approve it earlier, only if in 100 trial outputs:

- at most **1** contains a serious error. Even then the true rate could be about 5%;
- at most **5** reveal the answer;
- a 60-word reply finishes within 20 seconds.

It would be available after an attempt only, off by default, and would turn the next try at that question into practice. If it fails, nothing else in the product is affected.

## 6. Motivation and load

- One question on screen at a time, and one layer of help.
- The first session ends with something the student can now do.
- A miss says which point, and never just "wrong".
- Two misses in a row make the next step easier.
- Missed days cause a new plan. There is no overdue pile and no streak.
- Warn early that this will feel harder than reading. In one study, students who learned more **felt** they had learned less [13].

These are design choices, informed by the research but not proven by it.

## What would change this model

| If we see | Then |
|---|---|
| Placement sends more than 1 in 5 concepts to the wrong path | Use two placement questions |
| New learners skip the prediction, or dislike it | Start with the example |
| More than 20% of Holding skills fail a later test | Require a third pass |
| Students cannot tell the five skills apart | Merge State into Explain |
| Students mark generously even with points | Show self-marked passes as weaker, or use a second marker |
| "Needs review" is used on more than 1 in 5 written answers | The marking lists are too narrow. Rewrite them |

## Sources

1. Tetzlaff et al. (2025). [Expertise reversal meta-analysis](https://doi.org/10.1016/j.learninstruc.2025.102142). Abstract.
2. Barbieri et al. (2023). [Worked examples in mathematics](https://link.springer.com/content/pdf/10.1007/s10648-023-09745-1.pdf). Summary.
3. Sinha and Kapur (2021). [Problem solving followed by instruction](https://doi.org/10.3102/00346543211019105). 53 studies; 95% interval 0.20 to 0.51. The trend reversed for grades 2 to 5. Abstract.
4. Pashler et al. (2008). [Learning styles](https://pubmed.ncbi.nlm.nih.gov/26162104/). Summary.
5. National Research Council (2001). [Adding It Up](https://www.nationalacademies.org/read/9822/chapter/6). Written about school pupils. Summary.
6. Rittle-Johnson, Schneider and Star (2015). [Not a one-way street](https://link.springer.com/doi/10.1007/s10648-015-9302-x). Summary.
7. Murray, Horner and Göbel (2025). [Spacing and retrieval practice for mathematics](https://eric.ed.gov/?id=EJ1478558). Abstract.
8. Rawson et al. (2018), as reported in an article on [successive relearning](https://journals.sagepub.com/doi/full/10.1177/09637214221100484). Search summary only.
9. Bastani et al. (2025). [Generative AI without guardrails can harm learning](https://ideas.repec.org/a/nas/journl/v122y2025pe2422633122.html). Abstract.
10. Pardos and Bhandari (2024). [ChatGPT-generated help](https://pmc.ncbi.nlm.nih.gov/articles/PMC11125466/). Used GPT-3.5. Help that failed the checks was excluded before learners saw it. Article, partly read.
11. [Deferred and on-demand AI hints](https://arxiv.org/html/2604.19931v1) (2026 preprint). The learning comparison used about 55 matched students. Article.
12. [MisconceptDialogue](https://aclanthology.org/2026.aacl-long.112.pdf) (2026). Abstract.
13. Deslauriers et al. (2019). [Actual learning versus feeling of learning](https://pubmed.ncbi.nlm.nih.gov/31484770/). Summary.

The wider review, with its limits, is in [strategy_v2/LEARNING_SCIENCE_REVIEW.md](../strategy_v2/LEARNING_SCIENCE_REVIEW.md).
