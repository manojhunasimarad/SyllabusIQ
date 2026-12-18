# R0 checklist: the paper trial

R0 tests the idea with paper, people and a timer. **No application code, installed packages, hardware or live AI.** Nothing below has been done unless its box is ticked. The materials, in the order you need them, are in [r0/START_HERE.md](../r0/START_HERE.md).

## The five questions

| Question | Answered in |
|---|---|
| 1. Can we make reliable content at a reasonable cost? | Steps 2 to 4 |
| 2. Can students understand and use the loop? | Steps 6 and 7 |
| 3. Are three marks or seven colours easier? | Step 6 |
| 4. Can an independent reviewer verify the content? | Step 4 |
| 5. Is the approach worth testing in R1? | Step 8 |

## 1. Set up

- [x] You approve R0. (18 December 2026)
- [ ] Find one **independent reviewer** who knows linear algebra.
- [ ] Find three to five **students** who have not seen the content. At least one is new to the topic, and one has studied it before. The reviewer cannot be one of them.
- [ ] Tell each student what will be noted, that they can stop at any time, and that the method is being tested, not them.
- [ ] Use labels such as S1 and S2 in notes, not names. Keep the notes on your laptop, outside Git.

If you cannot find a reviewer, see "If something goes wrong".

## 2. Check the projection pack (you)

Use `r0/print/check_projection.pdf`. It holds the [working copy](../r0/packs/projection.yaml) of the pack. **Record your start and finish time.**

- [ ] Cover the model solutions and solve all 8 written questions.
- [ ] Solve one variant of each template by hand.
- [ ] Read each point. Is it true, and are its conditions stated?
- [ ] Read each proof. Does every line follow from the one before?
- [ ] Try to think of a valid answer that the marking list would reject.
- [ ] Check that hints help without giving the answer.
- [ ] Compare with the book, using the list under `verification: textbook` in the file.
- [ ] Write down each error, and whether it is **serious** or minor.
- [ ] After corrections, fill in `checked_by`, `checked_on` and `minutes_spent`. Only you, or another person who did the check, may do this.

**Serious** means a wrong answer, a false statement, a question with no clear answer, or a marking list that rejects a valid answer.

## 3. Prepare the other two packs

- [x] Claude drafts **eigenvalues and eigenvectors** and **SVD** in the same structure: 8 written questions and 2 templates each.
- [x] Claude checks the numbers by program. This does not count as a person's check. See [the report](../r0/PACK_QA_REPORT.md).
- [ ] Claude corrects the packs after your projection check.
- [ ] You check both, as in step 2, and record the time for each.
- [ ] If the third pack takes **more than 3 hours**, stop and tell Claude before continuing.

## 4. Independent review

The reviewer gets questions without answers.

- [ ] Choose **10 of the 30 questions**: from each pack, both unfamiliar written questions and one numeric template. Draw one more by lot.
- [ ] The reviewer solves them alone, and notes anything unclear.
- [ ] Compare with the model solutions. Where they differ, agree on who is right. Use the book if needed.
- [ ] Record serious errors, minor errors, and valid answers that the list would have rejected.
- [ ] Correct the packs. If the reviewer found 1 or 2 serious errors, review 10 different questions afterwards.

Allow about an hour. **Finding no error in 10 does not prove that the other 20 are right.**

## 5. Prepare the paper

- [x] Claude prepares printable sheets from [the UX specification](FINAL_UX_SPEC.md), one screen per page: first learning, revision, attempt, result, repair, retest, daily plan and gaps. No interview or exam screens.
- [x] Claude writes two short pages of similar difficulty for the marks comparison, in our own words.
- [ ] Have pens, highlighters in seven colours, a timer and an observation sheet.
- [ ] Try the whole session on yourself once. Fix anything that does not work.

## 6. First session with each student (about one hour)

Use only packs that a person has checked.

- [ ] **5 min.** Explain the purpose. Ask them to think aloud.
- [ ] **5 min.** Give one placement question. Use the result to choose first learning or revision. Do not ask which they prefer.
- [ ] **30 min.** Act as the app: hand over one sheet at a time, following the rules exactly. Help only if they are stuck for two minutes, and note it.
- [ ] **10 min.** Marks comparison. Three marks on one page, seven colours on the other. Alternate which comes first. Then hide the key and ask what five of their marks meant.
- [ ] **10 min.** Ask: What was confusing? What felt like a waste of time? Would you use this for your next topic, and why?

Note: where they hesitated, every time you helped, whether they marked themselves fairly, any use of "I think mine is also right", and whether the time ran over.

Do not defend the design. If a student says it is bad, ask for an example.

## 7. Retest, two or three days later (about 15 minutes)

- [ ] Invite them once. Note whether they come.
- [ ] Give a different question on the same skill, with no help.
- [ ] They mark it. You then mark it separately, without looking at theirs. Compare.
- [ ] Ask what they remember about how the method works.

Do not report retest scores as proof of learning. There is nothing to compare them with.

## 8. Decide

| Measure | Result | Continue | Improve and repeat | Stop and rethink |
|---|---|---|---|---|
| Serious errors found by the reviewer in 10 | | 0 | 1 to 2 | 3 or more |
| Checking time, third pack | | 2 h or less | Over 2, up to 3 h | Over 3 h |
| Students who finished a flow without help | | All, or all but one | About half | Most could not |
| Students who returned | | All, or all but one | About half | Fewer |
| Would use it for their next topic | | Most, with a reason | Mixed | Most say no |

- [ ] Fill in the results exactly as they happened.
- [ ] **All in "Continue":** recommend R1.
- [ ] **Any in "Improve", none in "Stop":** fix and repeat only that part.
- [ ] **Any in "Stop":** rethink before spending more.
- [ ] Record the marks result separately: three, seven, or no clear answer.
- [ ] Write one page: results, surprises, changes needed, recommendation.

**R1 does not follow automatically.** It needs your separate approval.

## Your time

About **9 to 14 hours** in all: 4.5 to 6 checking packs, 3 to 5 in first sessions, about 1 in retests, and about 1 writing up. These are estimates, and measuring them is part of R0.

## If something goes wrong

| Problem | Do this |
|---|---|
| No independent reviewer | Continue to step 7, but mark question 4 **not answered**. Do not treat R0 as passed |
| Only one or two students | Run them, then keep looking. Do not decide from fewer than three |
| You find a serious error during a session | Stop using that question, note it, and correct it before the next student |
| A student knows everything already | Use an unfamiliar question, and note that placement took one step more |
| You want to add a feature | Write it down. Do not add it during R0 |
