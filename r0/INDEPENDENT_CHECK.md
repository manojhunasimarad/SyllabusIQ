# Independent check of the R0 materials

> **Status, 19 December 2026, later the same day.** The owner approved the seven corrections in sections 2 and 3. They are applied in revision 3 of the R0 materials: see [CHANGELOG_REVISION_3.md](CHANGELOG_REVISION_3.md) and [REVISION_3_VALIDATION_REPORT.md](REVISION_3_VALIDATION_REPORT.md). The rest of this page is the check as written before the corrections, except for one row of the D3 table, which was wrong and is corrected below.

19 December 2026. Checked by Claude, in a separate session from the one that wrote `r0/`, using its own code. **This is a machine and AI check. It is not a person's check, and it does not replace steps 2 to 4 of the checklist.** No file written by the other session was changed.

## Verdict

**Ready for your step 1 (checking the projection pack). No numeric or mathematical error was found.** Three design points affect how R0 results can be read. They should be settled before the first student session, not before your pack check.

| | Count |
|---|---|
| Errors in answers, proofs or facts | 0 found |
| Design points that affect the trial | 3 |
| Small content fixes | 4 |
| Process points to note | 4 |

## 1. Mathematics

**Recomputed independently, with SymPy, on the laptop.**

| Check | Result |
|---|---|
| All 24 numeric answers | Correct |
| Every given singular pair in `svd-compute-left` (Av = σu and Aᵀu = σv, both unit) | Correct |
| Each eigenvector variant: unique up to scale, first entry 1 | Correct |
| Worked examples: eigenvalues of [[2, 3], [1, 4]]; U Σ Vᵀ = A for [[4, 0], [6, 4]] | Correct |
| Projection pack: IDs, points, questions, answers and variants unchanged from revision 2 | Confirmed |
| Every point tested by at least one question; one blank step per worked example; familiarity order same, changed, changed, unfamiliar | Confirmed |
| Packs in draft; no person named as checker | Confirmed |

**Common mistakes tried, in addition to those in `PACK_QA_REPORT.md`.** None gives an accepted answer on any variant:

- Projection: dividing by |b| instead of b.b; reporting the coordinates c instead of p = Bc.
- Eigenvalues: taking tr(A) and det(A) as the eigenvalues; solving λ² − tr λ − det = 0.
- Eigenvectors: a row of A − λI; solving (A + λI)v = 0; the eigenvector of the other eigenvalue.
- Singular values: |diagonal entries|; square roots of the diagonal of AᵀA; the eigenvalues of AᵀA with no square root; |eigenvalues of A|.
- Left singular vectors: dividing by σ² instead of σ.

**The other session's checker** (`r0/tools/check_packs.py`) was re-run here. Every mathematical check passed. Its last step, the book overlap check, could not run here because PyMuPDF is not installed in this environment.

**Copying.** A separate check found **0** runs of eight words shared with the book in each pack. Shorter runs of six words do occur (11, 2 and 1), as expected for common phrases. This is a check for copying, not a legal opinion.

**Book pages.** A program found the section headings 3.8, 4.2 and 4.5 first on printed pages **81, 105 and 119**, matching the packs. A person still has to confirm them.

## 2. Design points that affect the trial

### D1. The placement rule differs from the learning model

| | Facilitator guide | `FINAL_LEARNING_MODEL.md` |
|---|---|---|
| No line met, or "don't know" | First learning | First learning |
| Some lines met | **First learning** if any line is "no" | Revision |
| Every line met | Revision | One unfamiliar question, then "solid" or revision |

A student who knows part of the topic goes to first learning in R0, but would go to revision in R1. **Suggested fix:** use the learning model's rule, so that R0 tests what R1 would build.

### D2. "Close the book" repeats the placement question

In all three packs, sheet F6 asks `explain-1`, the same question as placement sheet S1, earlier in the same session. The learning model says a question seen before cannot count as evidence. Sheet F9 (`explain-2`) is the first unseen check.

**Suggested fix, either of:**

- keep F6 as practice, which also lets the student compare their two answers, and **count only F9** in the results; or
- ask `explain-2` on F6.

### D3. The revision retest asks about ideas the session did not cover

| Pack | Revision path covers | Revision retest (`reason-3`) needs |
|---|---|---|
| Projection | Line and matrix derivations | **Closest point and residual**. Not covered. *(Corrected during revision 3: this row first said "partly covered", but the revision sheets show none of these points.)* |
| Eigenvectors | Determinant condition, powers | **Independence of eigenvectors**. Not covered |
| SVD | AᵀA link, AᵀA eigenvalues not negative | **The stretch bound \|Ax\| ≤ σ₁\|x\|**. Not covered |

So for revision students, the second visit measures something closer to transfer than retention. Each written question in a pack targets different points, so no unused question avoids this entirely. **Suggested fix:** record which points the retest shared with the session, and report revision retests separately.

## 3. Small content fixes

| Item | Problem | Suggested fix |
|---|---|---|
| `svd-compute-left` | v3 is v2 with rows 2 and 3 swapped, with the same σ and v. v4 has the same answer as v2 | Replace v3 with a different matrix |
| `svd`, point `eigen_link` | "with extra zeros if A has more columns than rows" can be read as saying those zeros are singular values | "AᵀA has n eigenvalues. The square roots of the largest min(m, n) are the singular values" |
| `eigenvectors-explain-4` | A student who says the 90° turn has eigenvalues i and −i is right, but the list does not mention it | Add to `also_valid` |
| `eigenvectors-compute-values` | "Write the smaller one first" with an ordered check marks a correct pair in the other order as wrong | Accept either order |

## 4. Process points

1. **Overlap with R1a.** The SVD point `stretch` and `svd-reason-3` use the spectral norm. A program found that the book defines it in section 4.6 (Definition 4.23, printed page 131), which is side B of R1a pair 3. You will study it while checking. The marks pages on averages and spread touch covariance (6.4, pair 5) only lightly.
2. **The YAML schema was extended, not preserved.** There are four new top-level keys (`objectives`, `prerequisite_checks`, `intuition`, `marking`), `must_establish` on explain items, and `solution` on variants. Nothing was renamed or removed. Condition S-5 in the architecture refuses unknown keys, so an R1 loader would have to list these. This needs a recorded decision.
3. **New code in the project.** `r0/tools/` holds four Python files of about 730 lines that check packs and build the printed sheets. They are document tools, not application code. The log says nothing was installed. That could not be confirmed from here.
4. **The same commit also changed eight `FINAL_` documents and added three multi-book design documents.** The changes to the R0 checklist are only ticks and links. `ROADMAP.md` and `DECISIONS.md` are unchanged, and Git keeps the earlier versions. If you did not ask for the multi-book design, it is outside R0.

## 5. Coverage of the R0 request

| Asked for | Present |
|---|---|
| Three packs with objectives, prerequisites, three skills, facts, intuition, worked example, 4 + 4 written questions, 2 templates of 4 variants, hints, misconceptions, solutions, marking lists, page references | Yes, all three |
| Quality assurance report | `r0/PACK_QA_REPORT.md`, and this file |
| First learning, revision, placement, attempt, repair, retest, delayed retest, prerequisites, plan and gaps, marks comparison | Yes, in `r0/print/` |
| Facilitator guide, information and consent, observation sheet, content checklist, reviewer worksheet, retest sheets, recording sheet, results template | Yes |
| Anonymous codes, no unnecessary personal data, results kept out of Git | Yes. Codes S1 to S5, an optional box for sharing with AI, `private/` ignored by Git |
| Book pages not reproduced | Yes. The sheets say to show the book on your laptop |
| Nothing claimed as done | Yes. No results exist, and the three results files have not been written |

## 6. Not checked

- Whether the explanations teach well, and whether the packs are equally hard.
- Every PDF page by eye. Text was read from the SVD sheets, the guide, consent, observation, marks and retest sheets.
- The multi-book design documents.
