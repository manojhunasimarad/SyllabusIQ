# R0 materials, revision 3: change history

19 December 2026. The owner approved the seven corrections in [INDEPENDENT_CHECK.md](INDEPENDENT_CHECK.md) and asked for them to be applied as revision 3. Claude applied them in the owner's absence. **Everything here is AI-written and machine-checked. Nothing is checked by a person. All three packs are still drafts. The trial has not started, and no results exist.**

Tests and their actual output are in [REVISION_3_VALIDATION_REPORT.md](REVISION_3_VALIDATION_REPORT.md). Your review steps are in [OWNER_REVIEW_GUIDE.md](OWNER_REVIEW_GUIDE.md).

## 1. Baseline and numbering

| | Where it is |
|---|---|
| **Baseline** ("revision 2" in your instructions): the R0 materials before these corrections | Git commit `283dfbe` (unchanged, nothing was committed). The printed PDFs and `R0_print_kit.zip`, which Git ignores, were moved, not deleted, to `r0/print/revision2_baseline/` |
| **Revision 3** | The working copy of `r0/`. Not committed |

See every source change with `git diff 283dfbe -- r0/`.

**Pack numbers.** Before this work, the projection pack was already numbered `revision: 3` (counted from the sample pack's revision 2), while the eigenvector and SVD packs were `revision: 1`. The two changed packs are now `revision: 3`, skipping 2, so that their number matches the materials revision. The projection pack did not change: its file is byte-for-byte the baseline file (MD5 `bd837bde65cfe50adfd1e86db28cf42d`), so it keeps `revision: 3`.

## 2. Content changes, item by item

### Correction 4. Duplicate left-singular-vector variants (`svd-compute-left`)

| ID | Before (revision 1) | After (revision 3) | Reason |
|---|---|---|---|
| `v3` → retired, replaced by **`v5`** | A = [[19, −8], [−10, 20], [14, 2]], σ = 30, v = (4/5, −3/5), answer (2/3, −2/3, 1/3) | A = [[22, 4], [13, 16], [2, 14]], σ = 15, v = (−3/5, 4/5), answer (−2/3, 1/3, 2/3). Solution: "Av = (−10, 5, 10). Dividing by 15 gives u = (−2/3, 1/3, 2/3), which has length 1." | v3 was v2 with rows 2 and 3 swapped, the same σ and the same v, so it was not a different exercise |
| `v4` → retired, replaced by **`v6`** | A = [[30, −10], [−21, 22], [6, −17]], σ = 15, v = (3/5, 4/5), answer (2/3, 1/3, −2/3) | A = [[32, 43], [−4, 58], [−34, −14]], σ = 39, v = (12/13, −5/13), answer (1/3, −2/3, −2/3). Solution: "Av = (13, −26, −26). Dividing by 39 gives u = (1/3, −2/3, −2/3), which has length 1." | v4's answer was exactly v2's answer. v6 keeps what made v4 useful: σ is the **second** singular value (the singular values of v6's A are 78 and 39) |

`v1` and `v2` are unchanged. The retired IDs `v3` and `v4` are not reused. The replacements sit in the same list positions, so the fixed-seed choices in the builder stay put: the student sheet still uses `v1`, the content check `v2`, and the reviewer's question 7 moves from `v4` to `v6`. In the new `v5`, σ = 15 is the second singular value too (the singular values of v5's A are 30 and 15).

### Correction 5. The zero eigenvalues of AᵀA (SVD point `eigen_link`)

The point is used by `svd-explain-3`, `svd-reason-1`, `svd-reason-2`, `svd-reason-4` and `svd-compute-values`. It is printed on student sheets F5 and R3, on content-check page 2, and on retest pages.

| Before | After | Reason |
|---|---|---|
| "The eigenvalues of A^T A are never negative. Their square roots are the singular values of A, with extra zeros if A has more columns than rows. The right singular vectors are eigenvectors of A^T A." | "The eigenvalues of A^T A are never negative. A has min(m, n) singular values: the square roots of the largest min(m, n) eigenvalues of A^T A. If A has more columns than rows, the other n − m eigenvalues of A^T A are 0 and are not singular values. The right singular vectors are eigenvectors of A^T A." | "With extra zeros" could be read as saying that those zeros are singular values. The new wording counts the singular values and says which eigenvalues are left over. The pack's notation already defines A as m by n |

The hint and the misconception for this point are unchanged.

### Correction 6. Complex eigenvalues of the 90° turn (`eigenvectors-explain-4`)

| Field | Before | After | Reason |
|---|---|---|---|
| `also_valid` | "Writing down the two matrices and checking them" | The same line, plus: "Saying that the 90 degree turn has the complex eigenvalues i and -i, and therefore no real eigenvalues or eigenvectors" | The question asks "what are the eigenvalues?". A student who answers i and −i is right, and the marking list did not say so |

The question, the marking lines and the model solution are unchanged. None of them says that the 90° turn has no eigenvalues at all, only none that are real (tested).

### Correction 7. Eigenvalues in either order (`eigenvectors-compute-values`)

| Field | Before | After | Reason |
|---|---|---|---|
| `template` | "Find both eigenvalues of A = {A}. Write the smaller one first." | "Find both eigenvalues of A = {A}." | A correct pair written larger first was marked wrong |
| `check` | `numbers_equal` | `numbers_equal_any_order` | The two numbers may come in either order. The stored answers stay smaller first, and are unchanged |

`svd-compute-values` keeps the ordered check, because its question says "Write the larger one first", and the pack's notation accepts any order only when the question sets none.

### Header fields

`eigenvectors.yaml` and `svd.yaml`: `revision: 1` → `revision: 3`, and the comment at the top of each file lists the changes. `status: draft`, the empty human check and the unconfirmed book link are unchanged.

**No other field of any pack changed.** A test compares every field of every pack with the baseline and allows only the fields above.

## 3. Design changes to the sheets, guide and spreadsheet

### Correction 1. Placement follows the learning model

`FINAL_LEARNING_MODEL.md`, section Placement: no essential point right → first learning; some → revision; all → one unfamiliar question, then solid or revision.

| Where | Before | After |
|---|---|---|
| Guide, sheet GUIDE-2, "5 to 10" | "Give S1. Take it back without comment, and mark it privately against the list on sheet F7." Then: "If any line is "no": first learning. If every line is "yes" or "partly": revision. Do not ask which they would prefer." | "Give S1. Take it back without comment, and mark it privately on sheet PLACE, the first page of the student set. Only "yes" counts as met." Then: ""Don't know", or no line met: first learning. Some lines met: revision. Every line met: give S1b and mark it on PLACE. If every S1b line is met, note "solid" and use the revision sheets. Otherwise, revision. Do not ask which they would prefer." |
| Student sets, new sheet **PLACE** (first page, facilitator only, "Do not hand out") | Did not exist. The facilitator marked S1 against student sheet F7 | The `explain-1` marking lines with yes, partly or no, the three outcomes, the `explain-4` marking lines for S1b, the also-fine answers for both, and a path tick |
| Student sets, new sheet **S1b** | Did not exist | Asks `explain-4`, the pack's unfamiliar explain question, with "This one is set in a less familiar situation." |
| Observation sheet OBS-1, "Path given" | first learning, revision | first learning, revision, solid then revision |
| Spreadsheet, "4 Sessions", column E list | first learning, revision | first learning, revision, solid then revision |

Reason: in revision 2, a student who met some lines went to first learning, and one who met every line went to revision, so R0 would not have tested the placement that R1 would build. "Partly" now counts as not met, as in the learning model.

### Correction 2. A question seen before is never counted

| Where | Before | After |
|---|---|---|
| Student sheet **F6** | Title "Close the book". "Put the other sheets away. Answer from memory." Asked `explain-1`, the same question as S1 | Title "Close the book (practice)". "Put the other sheets away. Answer from memory. You answered this question at the start, so this time it is practice. Afterwards, compare your two answers." Still asks `explain-1` |
| Guide, GUIDE-2 | No rule about which answers count | New row: "Count only questions the student has not seen before: F9, or R1 and R4, and later the retest. S1 and S1b only choose the path. F6 repeats S1, so it is practice and is not counted." |
| PLACE sheet | (new) | "S1 and S1b only choose the path. Neither they nor F6, which repeats S1, count as evidence." |
| OBS-1, Counts | "First question: lines met", "New question: lines met" | "Placement S1: lines met (chooses the path only)", "S1b, if given: lines met (chooses the path only)", "Unseen questions, F9, or R1 and R4: lines met (these count)" |
| Spreadsheet, "4 Sessions", columns I to L | "First question: lines met", "First question: lines in total", "New question: lines met", "New question: lines in total" | "Placement S1: lines met", "Placement S1: lines in total", "Unseen questions (F9, or R1 and R4): lines met", "Unseen questions: lines in total". New column Q: "S1b, if given: lines met, e.g. 3 of 3". The columns kept their positions, so the Summary formulas still work |
| Results template | No session table | New table, "First session: unseen questions only" |

Reason: the learning model says a pass on a question seen before cannot raise a state. **I chose the first of the two fixes offered in the check:** keep F6 as uncounted practice and count F9. It removes no sheet. It also keeps F9's "A new question" framing correct: for projection, `explain-2` asks about an idea the session has not taught before F6, so asking it on F6 under "Answer from memory" would have been misleading. The other fix, asking `explain-2` on F6, is still possible if you prefer it.

### Correction 3. Retention retests are separated from new-problem retests

| Where | Before | After |
|---|---|---|
| Retest sheets **T-F3** and **T-R3** (facilitator) | Marking lines, then "Student's code" and "Lines where we agreed". T-R3 was headed "(revision)" | The same, then a table "Ideas this question needs", with each essential point marked "shown in the session" or "not shown in the session", and "Record this retest as: retention" or "…: new-problem application. Report retention and new-problem results separately, never added together." T-R3 is headed "(revision, or solid then revision)" |
| Guide, GUIDE-3 | "First learning gets T-F1, and revision gets T-R1." … "The retest question has not been shown before. It uses only ideas that the student has already met." | "First learning gets T-F1. Revision, and solid then revision, get T-R1." … "The retest question has not been shown before. Sheet 3 lists the ideas it needs, and says whether the session showed them. If it did, record the result as retention. If not, record it as new-problem application. Report the two separately, and never add them together." |
| OBS-3 | — | New first row: "Retest type, from sheet 3: retention / new-problem application" |
| Spreadsheet, "5 Retest" | Columns A to J | New K "Path" and L "Retest type, from sheet 3", with lists |
| Results template | One retest table | Two tables, "Retention" and "New-problem application" |

**Result** (computed by the builder and checked independently by the tests):

| Pack | First-learning retest (`explain-3`) | Revision retest (`reason-3`) |
|---|---|---|
| Projection | retention | **new-problem application** (closest point, residual not shown) |
| Eigenvectors | retention | **new-problem application** (independence not shown) |
| SVD | retention | **new-problem application** (stretch, action not shown) |

"Shown in the session" means that a sheet on that path prints the point: the idea (F2), the worked example (F3, F4), the facts (F5), the compare and fix sheets for `explain-1` and `explain-2` (F7, F8, F10), or for `reason-1` and `reason-2` (R2, R3, R5).

The projection retest sheet is labelled as well. The check's D3 table had said the projection revision retest was "partly covered". That was wrong: the revision sheets show neither of its points. `INDEPENDENT_CHECK.md` now says so.

### Correction 7, on the sheets

Wherever an answer checked in either order is printed, it now ends with "(in either order)": student sheet C2, content-check page 4, and the reviewer key. Before: "The answer is **2, 5**. Within 0.01 is fine." After: "The answer is **2, 5** (in either order). Within 0.01 is fine." This applies to `eigenvectors-compute-values` only.

### Correction 6, on the sheets

The PLACE sheet prints the also-fine answers under the marking lines. Without them, the facilitator marking S1b would not see the i and −i answer.

## 4. Pages that changed

From comparing the builder's output for the baseline and revision 3 page by page:

| File | Pages added | Pages changed | Unchanged |
|---|---|---|---|
| `check_projection` | — | — | all 5 |
| `check_eigenvectors` | — | check 1 (template), check 4 (template, order note, i and −i) | 3 |
| `check_svd` | — | check 2 (`eigen_link`), check 4 (v5, v6) | 3 |
| `student_projection` | PLACE, S1b | F6 | the rest |
| `student_eigenvectors` | PLACE, S1b | F6, C1 (template), C2 (order note) | the rest |
| `student_svd` | PLACE, S1b | F5 and R3 (`eigen_link`), F6 | the rest |
| `retest_…` (all three) | — | T-F3, T-R3 (heading and new table) | T-F1, T-F2, T-R1, T-R2 |
| `1_facilitator_guide` | — | GUIDE-2, GUIDE-3 | GUIDE-1 |
| `3_session_observation` | — | OBS-1, OBS-3 | OBS-2 |
| `reviewer_worksheet` | — | REV-7 (v6) | 9 |
| `reviewer_answers_FACILITATOR_ONLY` | — | KEY-3 (i and −i), KEY-7 (v6) | 8 |
| consent, marks, what happens next | — | — | all |

## 5. Tools

| File | Change | Reason |
|---|---|---|
| `tools/build_kit.py` | New `placement()`, `session_points()`, `retest_kind()`, `order_note()`; S1b, F6 practice, T-x3 table; browser path can be set with the environment variable `R0_BROWSER` | Corrections 1, 2, 3 and 7. `R0_BROWSER` let the sheets be rebuilt in the cloud workspace with an installed Chrome. **The default is unchanged:** Microsoft Edge at the same Windows path |
| `tools/kit_text.py` | GUIDE-2, GUIDE-3, OBS-1, OBS-3 text, as above | Corrections 1, 2, 3 |
| `tools/make_spreadsheet.py` | Headers, lists and notes, as above | Corrections 1, 2, 3 |
| `tools/test_revision3.py` | **New.** Tests for the seven corrections, IDs, unintended changes, sheets and links | Your validation request. A document test, not application code. Uses only packages already present |
| `tools/check_packs.py` | Unchanged | — |

## 6. Files

| | Files |
|---|---|
| **Changed** | `packs/eigenvectors.yaml`, `packs/svd.yaml`, `tools/build_kit.py`, `tools/kit_text.py`, `tools/make_spreadsheet.py`, `R0_RESULTS_TEMPLATE.md`, `R0_recording_sheet.xlsx` (regenerated, empty), `INDEPENDENT_CHECK.md` (status note, one table row), `START_HERE.md` (status line, step 1, four file rows, one line on the browser), `../DEVELOPMENT_LOG.md` (one entry appended) |
| **New** | `tools/test_revision3.py`, `CHANGELOG_REVISION_3.md`, `REVISION_3_VALIDATION_REPORT.md`, `OWNER_REVIEW_GUIDE.md` |
| **Regenerated** (ignored by Git) | the 16 PDFs in `print/` |
| **Moved** (ignored by Git) | the 16 revision 2 PDFs and `R0_print_kit.zip` → `print/revision2_baseline/` |
| **Not changed** | `packs/projection.yaml`, `tools/check_packs.py`, `PACK_QA_REPORT.md` (kept as the record of the revision 1 check), every file outside `r0/` except the log entry: the eight `FINAL_` documents, the multi-book documents, `DECISIONS.md`, `ROADMAP.md`, `CLAUDE.md` |

There is no new `R0_print_kit.zip`. The old one holds revision 2 and is kept with the baseline. The printable kit is the `print/` folder.

## 7. Choices I made while implementing

These are reversible. Each is listed again under decisions in the validation report.

1. **Correction 2:** F6 kept as practice; F9 counted (section 3).
2. **Solid students take the revision sheets** in the same session, then the revision retest. The learning model sends a solid result to a retest in a week, but R0 has one session and one retest two or three days later.
3. **Both** svd-compute-left variants v3 and v4 replaced. The check proposed replacing v3 and noted v4's repeated answer.
4. **The check value `numbers_equal_any_order`** was added in place of a new field. No `FINAL_` document defines the check values; see the format note in the validation report.
5. **"Shown in the session"** is defined by the sheets that print a point (section 3).
