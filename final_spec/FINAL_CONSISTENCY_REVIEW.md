# Consistency review before R0

18 December 2026. I reviewed all seven `FINAL_` documents, the sample pack and `M1_PLAN.md`.

**No person has checked the sample pack. No student has tried any of this. No application code exists.**

## Result

**Ready to start R0, once you approve it.** Students should not see a pack until a person has checked it, which is step 2 of [the checklist](FINAL_R0_CHECKLIST.md).

## Inconsistencies found and fixed

| # | Problem | Fix | Files |
|---|---|---|---|
| 1 | The nine packs were never mapped to the 12 compared concepts | Packs 1 to 3 come from R0 and are **outside** the comparison. Packs 4 to 9 are one from each of six pairs, by coin | Validation, Product, Roadmap, Register |
| 2 | R1b said "the same nine concepts" without naming them | The same nine packs, with revisions fixed before the pilot | Validation, Roadmap |
| 3 | R1 promised a mixed interview round, timers, spoken answers, and a third entry path | All moved to R2. **R1 has two paths: first learning and revision** | UX, Product, Learning, Roadmap, Register |
| 4 | "Two to four skills" did not fit the question totals | Every R1 pack has exactly three skills: Compute and two written ones | Learning, Product, Architecture |
| 5 | Rank was said to need only two skills | Removed, since it broke the rule above | Learning |
| 6 | The third retest needed a fifth question that did not exist | It reuses an old question or a new numeric variant. A pass on a seen question cannot raise a state | Learning, Architecture |
| 7 | Checking was given as 70 to 95 minutes in one place and 1.5 to 2 hours in another | 1.5 to 2 hours everywhere. The lower figure left too little time for the book comparison | Architecture |
| 8 | Your R0 time was given as 8 to 13 hours | Itemised: 9 to 14 | Roadmap |
| 9 | The second person's R1 time was given as 4 hours | 5 to 6, since 48 questions must be written or chosen, then marked | Roadmap, Decisions |
| 10 | One document stopped the project after one failed improvement, another at the first bad result | Pause at the first. One improved repeat is allowed. Stop if that also fails | Validation, Product |
| 11 | The hint experiment led to R2 in one place and R4 in another | R4, unless you approve it earlier | Roadmap |
| 12 | Coordinates from `M1_PLAN.md` were not tied to a release | R2, with marks. R1 stores no positions | Architecture, Roadmap |
| 13 | V2 dropped the separate process for opening PDFs, which weakened safety | Proposed again for R1 | Architecture, Register |

Items 3 and 13 change what R1 contains. The R1a and R1b designs are the same as before, now written out in full.

### The question count

| | Per pack | R0: 3 packs | R1: 6 packs | Total: 9 packs |
|---|---|---|---|---|
| Written questions (2 skills × 4) | 8 | 24 | 48 | **72** |
| Numeric templates | 2 | 6 | 12 | **18** |
| Questions to check | 10 | 30 | 60 | **90** |
| Numeric variants (4 per template) | 8 | 24 | 48 | 72 |
| Checking, at 1.5 to 2 h | 1.5 to 2 h | 4.5 to 6 h | 9 to 12 h | **13.5 to 18 h** |

The 48 final test questions in R1a (12 concepts × 4) are separate.

## Mathematical review of the projection pack

"Verified" here means **by me and a program**. It does not mean by a person.

| Statement | Result | Change |
|---|---|---|
| Projection onto a line | Correct | Added why dividing is allowed: b is nonzero, so b.b > 0 |
| Projection onto a subspace | Correct | Stated that the columns must be a basis |
| Projection matrix derivation | Correct | Added the proof that BᵀB is invertible |
| Projecting twice, PP = P | Correct | Clearer wording |
| Orthonormal columns, P = BBᵀ | Correct, but **the question omitted an assumption** | The question now says the columns are a basis. Without that, "right exactly when orthonormal" is false |
| Independence and BᵀB | Correct | Better hint |
| Least squares | Correct | Reworded the misconception, which was confusing. Named the spaces involved |
| Worked example and prediction | Correct | Added the missing working |
| Closest-point proof | Correct | Now shows that the closest point is also the only one |
| Non-symmetric PP = P | Conclusion correct, but **the proof skipped steps** | Now nine short steps, including why "for all x and y" makes the matrix zero. Added a worked example, and a note that an example alone is not a proof |
| Numeric answers | All 7 original answers correct | Now 8, stored as exact fractions |

**Other corrections**

- **The lamp analogy was wrong.** A lamp above a table does not generally cast a shadow straight down. It is now light shining straight down.
- **A fact was tested but never taught.** Symmetry is now its own point, so a student who misses it has something to repair.
- **Two numeric variants were replaced**, because a common mistake gave the right answer. For x = (4, −2) and b = (1, 2), b.x is 0, so forgetting to divide did not matter. In the other, the two vectors were already orthogonal, so adding separate projections worked.
- **I made two mistakes** while writing new variants. The program caught both, and the saved answers are correct.
- **Fields were renamed** so that a list of steps is no longer mistaken for the only valid route. "Distance" became "familiarity", since distance means something else in this topic.

The program recomputed every number exactly, and tested the general statements on about 200 random cases. Random cases support a statement but do not prove it.

## Assessment

Section 4 of [the learning model](FINAL_LEARNING_MODEL.md) is new. It records the answer, the reasoning and independence separately, and sets out what happens in each case you listed. An answer the student believes is valid can wait as "needs review". It is not forced into a pass or a miss.

## Sources and integrity

- The pack is still marked **draft**, with no human checker.
- The book link comes from the PDF's own outline. It is marked **not confirmed**.
- The file lists six things to confirm against the book.
- I compared the pack with the book on this laptop and found no shared run of eight or more words. That is a check for copying, and not a legal opinion.

## Security and privacy

`M1_PLAN.md` was available, and I reread it. [The architecture](FINAL_ARCHITECTURE.md) maps each reused requirement to its section and release, and lists nine conditions for accepting R1.

These gaps in `M1_PLAN.md` are now covered: safe YAML loading, a tested restore, deleting backups too, and keeping student answers out of logs. **None of these tests has been written or run.**

## Files changed

| File | Why |
|---|---|
| `sample_pack/projection.yaml` | Mathematical corrections, notation, marking rules, provenance. Still a draft |
| `FINAL_PRODUCT_SPEC.md` | Release boundaries, counts, stop rule |
| `FINAL_LEARNING_MODEL.md` | Skill and question counts, new section on judging answers |
| `FINAL_UX_SPEC.md` | Interview and exam flow moved to R2, valid-alternative and method checks |
| `FINAL_ARCHITECTURE.md` | Counts, `M1_PLAN.md` map, nine acceptance conditions |
| `FINAL_VALIDATION_PLAN.md` | Pack mapping, R0 questions and decision rule, marks comparison |
| `FINAL_IMPLEMENTATION_ROADMAP.md` | R1, R1a and R1b separated; time itemised; security gates |
| `FINAL_DECISION_REGISTER.md` | F-02, F-03 and F-07 clarified; F-17 and F-18 added |
| `FINAL_CONSISTENCY_REVIEW.md`, `FINAL_R0_CHECKLIST.md`, `FINAL_DECISIONS_REQUIRED.md` | New |

V1 documents and `strategy_v2/` were not touched. The earlier version of each changed file is in Git, in commit `e375dc4`.

## Remaining limitations

1. **No human check yet.** My review of my own pack can miss my own blind spots.
2. **Two of the three R0 packs are not written.**
3. **No reviewer or students have been found.**
4. **The checking time is a guess** until you time it.
5. **Ten reviewed questions are a small sample.** Finding no errors still allows a true error rate of about 25%.
6. **Students mark their own reasoning** in R1, so some invalid arguments will pass.
7. **Pair 3 in R1a builds on the R0 packs.** The result will be reported with and without it.
8. **R1a cannot prove that the method works**, and R0 cannot show learning at all.
9. **All thresholds are my proposals**, not published standards.
10. `PROJECT_STATUS.md` still names M1 as the next step. I left it alone, and would update it when you approve R0.
