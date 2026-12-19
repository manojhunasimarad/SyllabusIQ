# Your review of the projection pack, revision 3

This is step 1 of [START_HERE.md](START_HERE.md), written out in full. Allow **1.5 to 2 hours** for parts A to E, without breaks, and about **15 minutes** for part F, which is timed separately.

## What you are checking

**The projection content did not change in revision 3.** `packs/projection.yaml` is byte-for-byte the file you had before, and the five content-check pages are the same page for page. Revision 3 changed only how the projection *sheets* are used: placement, the practice sheet and the retest labels. Part F covers those.

So your check is of content that **no person has checked yet**. It was written by AI from the sample pack, and checked only by program. The pack's own record says so: `status: draft`, `checked_by: null`, `textbook: not verified`, `confirmed_by_person: false`.

## Before you start (5 minutes, not timed)

1. Create a folder called `private` in the project folder if it is not there. Copy `r0/R0_recording_sheet.xlsx` into it. **Enter everything in the copy.** Git ignores `private/`.
2. Print `r0/print/check_projection.pdf` (10 pages), or open it on screen. Do **not** print anything from `print/revision2_baseline/`.
3. Open `mml-book.pdf` on the laptop at **section 3.8, printed page 81** (PDF page 87). Do not print book pages.
4. Have blank paper and a clock.

## A. Solve first (check page 1)

1. Write the start time on page 1.
2. Solve all ten questions on your own paper: eight written questions and two numeric ones. **Do not look at pages 5 to 9 yet.**
3. Where a question is unclear to you, write down why. An unclear question counts as an error.

## B. Facts, hints and misconceptions (check pages 2 and 3)

For each of the 9 points, tick **right**, **unclear** or **wrong**. Ask three things:

- Is the fact true, with every condition stated? For example, independence of the columns of B.
- Does the hint help without giving the answer away?
- Is the misconception one that students really hold?

## C. Lesson content (check page 4)

Read the guess question, the explanation, the two intuitive statements, the worked example and the two questions about earlier ideas. Check each step of the worked example, and ask whether it teaches.

## D. Compare answers (check pages 5 to 9)

For each written question:

- Does your answer meet the "Must show" lines? If it doesn't, and your answer is still right, tick **list rejects a valid answer**. That is a serious error in the pack.
- Does every line of the model proof follow from the one before?
- Should something be added under "Also valid"?

For each numeric template, check the four variants and their worked solutions. Your own variant is marked "yours".

## E. The book, and your result (check page 10)

1. Confirm each of the six statements against section 3.8, ticking **agrees**, **differs** or **not in the book**. One of them asks you to find where the book treats least squares; write down the section you find.
2. Confirm that section 3.8 starts on printed page 81. If it doesn't, write the right page.
3. List every error in the table. **Serious** means a wrong answer, a false statement, a question with no clear answer, or a marking list that rejects a valid answer. Everything else is minor.
4. Write the finish time and the minutes without breaks.

## F. The sheets that revision 3 changed (about 15 minutes, timed separately)

Keep these minutes out of parts A to E, so that the stop rule measures content checking only.

| Sheet | File and page | Ask |
|---|---|---|
| PRJ-PLACE | `student_projection.pdf`, page 1 | Does the rule match `FINAL_LEARNING_MODEL.md`, section Placement? Could you use it during a session? |
| PRJ-S1b | `student_projection.pdf`, page 3 | Is `projection-explain-4`, the least-squares question, a fair unfamiliar question for placement? |
| PRJ-F6 | `student_projection.pdf`, page 9 | Is it clear that this is practice, and that the student should compare it with S1? |
| PRJ-T-F3 | `retest_projection.pdf`, page 3 | It says **retention**. Were both ideas really shown in the first-learning session? |
| PRJ-T-R3 | `retest_projection.pdf`, page 6 | It says **new-problem application**, because the revision sheets show neither idea. Do you agree? |

Also read sheets GUIDE-2 and GUIDE-3 in `1_facilitator_guide.pdf`, and OBS-1 and OBS-3 in `3_session_observation.pdf`.

## Recording

In your copy of the spreadsheet:

- **"1 Checking", row projection:** your name, the date, and minutes in four parts. Use "Minutes: solving" for parts A and D, "Minutes: facts, hints, lesson" for parts B and C, "Minutes: book" for part E, and leave "Minutes: corrections" empty for now. The total fills itself in. If you split the time differently, say so when you send it; only the total is used by the stop rule.
- **"2 Errors":** one row for each error, with the question or fact ID. Each item's ID is in `packs/projection.yaml`, for example `projection-reason-3` or point `closest`. Set "Found by" to yourself, and give the severity.

**Do not edit `packs/projection.yaml` yourself, and do not fill in `checked_by` yet.** As `START_HERE.md` says, I correct the packs after step 2, you confirm the corrections, and then your name goes in.

## What to send me

- Each error: its ID, what is wrong, and serious or minor.
- Minutes for each part, and the total.
- Anything from part F.
- Your answers to the open decisions in [REVISION_3_VALIDATION_REPORT.md](REVISION_3_VALIDATION_REPORT.md), section 6, when you have time. Part F touches decisions 2 and 3.

**Do not send** photos, scans, your full written answers, or text from the book. Describe problems in your own words.

## After your review

If you found no serious error, go on to step 2: the eigenvector pack, then SVD, using `check_eigenvectors.pdf` and `check_svd.pdf` in the same way. **Stop after step 2 if the third pack took more than three hours.**

If you want to see exactly what revision 3 changed first, read [CHANGELOG_REVISION_3.md](CHANGELOG_REVISION_3.md).
