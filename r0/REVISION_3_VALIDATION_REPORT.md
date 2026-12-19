# R0 revision 3: validation report

19 December 2026. Written by Claude. **Every check here was run by program. No person has checked the packs or the sheets. The trial has not started.** What changed is in [CHANGELOG_REVISION_3.md](CHANGELOG_REVISION_3.md).

## 1. Summary

| Check | Where | Result |
|---|---|---|
| Original checker, `check_packs.py`, unchanged | Laptop | 82 `pass` lines, **0 `FAIL`**, then it **stopped with an error** at its last step, the book-overlap check, because PyMuPDF is not installed in that shell. The same happened with revision 2 this morning |
| The same checker, every step except the overlap step | Laptop | 82 pass, **0 failed** |
| The overlap rule, run with `pdftotext` | Laptop | Runs of 8 words shared with the book: **0, 0, 0**. Runs of 6: 11, 2, 1, the same as for revision 2 |
| New tests, `test_revision3.py` | Laptop | **207 pass, 0 failed, 1 not run.** The one not run is the rebuild comparison: there is no browser in that shell |
| New tests, `test_revision3.py` | Cloud workspace | **208 pass, 0 failed**, including the rebuild comparison |
| New tests run against the revision 2 materials | Laptop | **52 FAIL**, as they should: every correction is detected as missing |
| Files on the laptop match the tested copies | Both | 32 of 32 files identical by MD5 |
| Pages looked at as images | Cloud workspace | EIG-PLACE, SVD-T-R3, GUIDE-2, GUIDE-3, OBS-1 |

Nothing was installed. The two environments:

- **Laptop:** the Linux shell linked to it. Python 3.10.12, SymPy 1.14.0, NumPy 2.2.6, PyYAML 6.0.4, openpyxl 3.1.5, pdftotext 22.02.0. No PyMuPDF and no browser.
- **Cloud workspace:** Python 3.13.18, NumPy, PyYAML, openpyxl, pdftotext 24.02.0, Google Chrome for Testing 158. No SymPy.

## 2. Commands and output

All commands run from the project folder unless stated.

### 2.1 The original checker

```
$ python3 -X utf8 r0/tools/check_packs.py
pass  projection: draft, with no human check claimed
… 82 lines that begin "pass", none that begin "FAIL", including:
pass  eigen values v1: exact answer          … v2, v3, v4 the same
pass  svd left v5: exact answer
pass  svd left v5: forgetting to divide does not pass
pass  svd left v6: exact answer
pass  svd left v6: forgetting to divide does not pass
pass  projection: points hold on 197 random cases
pass  eigen: points hold on 1188 random eigenvectors and 333 symmetric pairs
pass  svd: points hold on 150 random cases
Traceback (most recent call last):
  File ".../r0/tools/check_packs.py", line 226, in <module>
    overlap(packs)
  File ".../r0/tools/check_packs.py", line 200, in overlap
    import fitz
ModuleNotFoundError: No module named 'fitz'
exit=1
```

**This is a failure of the run, not of the packs**, but it is a failure: the checker did not finish, and it did not print its total. I did not install PyMuPDF. Instead:

### 2.2 The same checker, without its overlap step

A short script in the shell's scratch folder, not in the project (code in 2.3a), imports `check_packs.py` unchanged and calls its own functions `structure`, `check_projection`, `check_eigen` and `check_svd`:

```
$ python3 -X utf8 ~/run_without_overlap.py
… 82 lines that begin "pass"
0 failed (overlap step not run)
exit=0
```

### 2.3 Overlap with the book

The same rule as `overlap()` (runs of eight lowercase words), with `pdftotext` instead of PyMuPDF. It prints counts only, never book text.

```
$ python3 -X utf8 ~/overlap.py
projection: runs of 8 words shared with the book: 0
eigenvectors: runs of 8 words shared with the book: 0
svd: runs of 8 words shared with the book: 0
projection: runs of 6 words shared with the book: 11
eigenvectors: runs of 6 words shared with the book: 2
svd: runs of 6 words shared with the book: 1
```

### 2.3a The two helper scripts

They were kept outside the project, so they are recorded here in full.

```python
# run_without_overlap.py: every check in check_packs.py except overlap(), which needs PyMuPDF
import runpy, sys
sys.argv = ["check_packs.py"]
g = runpy.run_path("r0/tools/check_packs.py", run_name="not_main")
packs = [g["load"](n) for n in ("projection", "eigenvectors", "svd")]
for p in packs: g["structure"](p)
g["check_projection"](packs[0]); g["check_eigen"](packs[1]); g["check_svd"](packs[2])
print(f"\n{len(g['fails'])} failed (overlap step not run)")
```

```python
# overlap.py: the overlap() rule with pdftotext instead of PyMuPDF. Prints counts only.
import re, subprocess, yaml
words = lambda t: re.findall(r"[a-z]+", t.lower())
b = words(subprocess.run(["pdftotext", "-enc", "UTF-8", "mml-book.pdf", "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace"))
def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)
for k in (8, 6):
    grams = {tuple(b[i:i + k]) for i in range(len(b) - k + 1)}
    for n in ("projection", "eigenvectors", "svd"):
        p = yaml.safe_load(open(f"r0/packs/{n}.yaml", encoding="utf-8"))
        c = sum(tuple(w[i:i + k]) in grams for t in strings(p) for w in [words(t)] for i in range(len(w) - k + 1))
        print(f"{n}: runs of {k} words shared with the book: {c}")
```

### 2.4 The new tests, on the laptop

```
$ python3 -X utf8 r0/tools/test_revision3.py
… 207 lines that begin "pass"
NOT RUN  rebuild comparison: no browser here. Set R0_BROWSER to an installed Chromium-based browser to run it.
0 failed
exit=0
```

### 2.5 The new tests, in the cloud workspace

Run on a copy of `r0/` that is byte-identical to the laptop's (section 2.8), with the baseline packs read from a copy of commit `283dfbe`, because the workspace has no Git history:

```
$ R0_BASELINE=<copy of 283dfbe r0/> R0_BROWSER=/usr/bin/google-chrome python3 -X utf8 r0/tools/test_revision3.py
… 208 lines that begin "pass", including:
pass  rebuilding from the sources gives the same text in all 16 PDFs
0 failed
exit=0
```

Checks per section, from the two final logs:

| Section | Checks |
|---|---|
| Files and IDs | 19 |
| No unintended changes to the packs | 3 |
| Correction 1, placement | 18 |
| Correction 2, repeated questions | 22 |
| Correction 3, retests | 19 |
| Correction 4, left-vector variants | 13 |
| Correction 5, `eigen_link` | 4 |
| Correction 6, i and −i | 7 |
| Correction 7, either order | 24 |
| Every numeric answer recomputed | 17 |
| Builder output matches the packs | 25 |
| PDFs match the builder | 35: all pass in the cloud; on the laptop 34 pass and the rebuild comparison is not run |
| Links, with a negative control | 2 |
| **Total** | **208** |

### 2.6 The new tests against revision 2

To show that the tests can fail, the same test file was run on a copy of the revision 2 materials: the packs, tools and documents from commit `283dfbe`, and the revision 2 PDFs.

```
$ cd ~/base && R0_BASELINE=~/base/r0 python3 -X utf8 r0/tools/test_revision3.py
114 pass, 52 FAIL
exit=1
```

The failures cover every correction:

| Correction | Examples of what failed |
|---|---|
| 1 | "guide: old rule removed"; "PLACE comes first and S1b follows S1", three packs |
| 2, 3 | Both test groups stopped with an error, because the revision 2 guide has no counting rule or retest rule. A stopped test is counted as a failure, never skipped |
| 4 | "IDs are v1, v2, v5, v6"; "no two variants share a matrix"; "no two variants share an answer" |
| 5 | "old wording 'with extra zeros' removed"; "check_svd.pdf prints the new wording" |
| 6 | "explain-4 also accepts the complex eigenvalues i and -i" |
| 7 | "check is numbers_equal_any_order"; for each variant, "stored order and reversed order both accepted" |
| Sheets | Old wording found in `check_svd`, `student_svd`, `check_eigenvectors`, `student_eigenvectors` |

**Three of the 52 failures are artefacts of the method, not differences in content.** They are the letters-only point checks for the revision 2 PDFs, including projection, whose content did not change. The revision 2 PDFs were printed by Edge, which places superscripts such as the T in Bᵀ elsewhere in the text layer. Section 5 has more on this.

### 2.7 Building the sheets and the spreadsheet

```
$ R0_BROWSER=/usr/bin/google-chrome python3 -X utf8 r0/tools/build_kit.py
['1_facilitator_guide.pdf', … 16 files … 'student_svd.pdf']
exit=0   (about 8 seconds)

$ python3 -X utf8 r0/tools/make_spreadsheet.py
created R0_recording_sheet.xlsx
```

`make_spreadsheet.py` refuses to overwrite, so the old empty copy was deleted first, in the workspace only. During each build, Chrome tried to reach its update server and the network refused it. This does not affect the output.

### 2.8 The files on the laptop are the files that were tested

MD5 of all 32 files in `r0/` outside the baseline folder (packs, tools, spreadsheet, documents and the 16 PDFs), on the laptop and in the workspace, after the final runs: **all 32 identical.** For example:

```
d9b799e0999da99cc6fa85bae4cdfd97  r0/packs/eigenvectors.yaml
bd837bde65cfe50adfd1e86db28cf42d  r0/packs/projection.yaml   (= baseline)
ef847b60a05d15ae2c87ea6869877936  r0/packs/svd.yaml
42220e04cd8efebff77c214e88089e6e  r0/tools/check_packs.py    (= baseline)
```

### 2.9 Repository state

```
$ git status --short
 M DEVELOPMENT_LOG.md
 M r0/R0_RESULTS_TEMPLATE.md
 M r0/R0_recording_sheet.xlsx
 M r0/START_HERE.md
 M r0/packs/eigenvectors.yaml
 M r0/packs/svd.yaml
 M r0/tools/build_kit.py
 M r0/tools/kit_text.py
 M r0/tools/make_spreadsheet.py
?? r0/CHANGELOG_REVISION_3.md
?? r0/INDEPENDENT_CHECK.md
?? r0/OWNER_REVIEW_GUIDE.md
?? r0/REVISION_3_VALIDATION_REPORT.md
?? r0/tools/test_revision3.py
?? temp/
```

Nothing was committed or pushed. `temp/` was there before and was not touched. Git warns that LF will become CRLF in the changed text files; `git diff` shows only the intended lines.

## 3. What was asked, and how it was checked

| You asked | How |
|---|---|
| Run the original R0 checker | Section 2.1. It stopped at the overlap step; 2.2 and 2.3 cover the rest |
| Run the independent checker | `test_revision3.py`. It recomputes with exact fractions and NumPy, not SymPy, so it does not repeat the original's method. The original independent check script was deleted after the review this morning; its checks are folded into the new file |
| Tests for all seven corrections | Sections "correction 1" to "correction 7" in the test file |
| Recompute numerical answers independently | **24 of 24** variant answers recomputed with exact fractions: projection by the normal equations, eigenvalues from the characteristic polynomial, eigenvectors by row reduction, singular values from AᵀA, left vectors by Av = σu and Aᵀu = σv. SymPy recomputed them again in 2.1. v5 and v6 were also checked with NumPy (singular values 30, 15 and 78, 39) |
| Accepted answers, including reordered pairs and complex eigenvalues | For each of the four eigenvalue variants: stored order and reversed order accepted; within 0.01 accepted; reversed signs, the diagonal, trace and determinant, one value twice, one value off by 1, and one off by 0.05 all rejected. Negative control: the old ordered check rejects the reversed pair. Complex: the also-valid line exists, i and −i satisfy t² + 1 = 0, (1, −i) is an eigenvector for i, no marking line says "no eigenvalues" without "real", and the line is printed in three PDFs |
| Repeated questions cannot count twice | The test reads the path order and the counted sheets **from the guide's own text**, maps each sheet to its question from the builder's output, and checks every path of every pack. Negative controls: counting F6 is caught, and a retest that repeats S1 is caught |
| Generated sheets match the revised packs | Every question, point, hint, misconception, marking line, also-valid answer, variant answer and worked solution is found in the builder's output. Retired matrices and old wording are absent from it. In the cloud, all 16 PDFs were rebuilt from the sources into a temporary folder and gave **identical text** to the delivered PDFs. Sheet codes appear in builder order in every PDF |
| Broken links, missing files, inconsistent IDs, unintended changes | All relative links in `r0/*.md` resolve; 26 expected files exist; item and point IDs equal the baseline; variant IDs unique; reviewer-key IDs all exist; **every field of every pack is compared with the baseline, and only the approved fields differ** |

## 4. Failures during the work, and what I did

The first full runs of the new tests failed 16 and then 18 times. Every failure was investigated. None was a fault in the revision 3 materials, and none was fixed by weakening or removing a check.

| Failure | Cause | Fix |
|---|---|---|
| A replaced variant was reported as 28 changed fields | The test compared the old and new variant field by field | Report a replaced list entry as one change |
| PLACE lines "not printed" | The test read the text before the PLACE heading instead of after it | Read between PLACE and S1 |
| "revision order is R1 to R5" read as R1, R2 | The pattern stopped at a quotation mark in the guide | Stop at the end of the table cell |
| The `eigen_link` statement failed on random matrices | Tolerance too tight for square roots of eigenvalues near zero | Absolute tolerance 1e-6 on singular values, 1e-9 on the zero eigenvalues |
| "No person named as checker" failed | The test matched the blank "Checked by: ____" on check page 5 | Match "Checked by" followed by a name |
| Variant answers "not printed" in the check PDFs | `pdftotext` reads table columns and matrices out of order. For example, a matrix followed by a full stop came out as "41.23" | **Replaced with two stronger checks:** exact search in the builder's HTML, which has no layout, and a rebuild comparison of all 16 PDFs. The PDF checks that do not depend on layout were kept |
| START_HERE link to `../final_spec/` failed in the cloud | The workspace copy lacked that file | Copied the real file; on the laptop the link resolves |
| Five "broken links" in this report | After the helper scripts were added (section 2.3a), the link check read Python code such as `g["f"](p)` as Markdown links | The check now ignores code blocks and inline code, as Markdown does. A new negative control proves that a real broken link is still caught |

Not fixed, because the cause is the environment: the original checker needs PyMuPDF (section 2.1).

## 5. Limits: what was not checked

- **No person has checked anything.** All three packs are drafts with no human check.
- **The delivered PDFs were printed by Chrome on Linux, not by Edge on Windows.** The default in `build_kit.py` is still Edge. If you rebuild on Windows, the layout may differ slightly. The letters-only checks in "PDFs match the builder" may then fail because of how Edge places superscripts (seen with the revision 2 PDFs). That would be a limit of the text check, not a change in content; the HTML checks would still apply.
- The tests need `pdftotext`. It is present in the laptop's Linux shell. Whether it is installed on Windows was not checked.
- **Only five pages were looked at as images**, out of about 150. The rest were checked as text.
- The meaning given to each answer check (`numbers_equal`, `numbers_equal_any_order`, `vector_equal`) is defined in the test file. No application implements them yet.
- Whether the sheets teach well, and whether the three packs are equally hard.
- The book pages still need a person to confirm them.

## 6. Decisions that need your approval

1. **Commit revision 3 to Git.** Not done, as you instructed. The files are listed in section 2.9. `INDEPENDENT_CHECK.md`, which predates this work, is also uncommitted.
2. **Correction 2, the repeated question.** I kept F6 as uncounted practice and count F9, which was the check's first option. The alternative is to ask `explain-2` on F6 and drop F9 and F10.
3. **Solid students.** I send them to the revision sheets in the same session, then to the revision retest. The learning model's "retest in a week" does not fit R0's single session.
4. **svd-compute-left v4.** Replaced as well as v3, because its answer was the same as v2's. Confirm, or ask for v4 back.
5. **The extended pack format** (section 7.2). Still not approved, and not recorded as a decision. The only format-related change in revision 3 is one new value, `numbers_equal_any_order`, for the existing key `check`.
6. **SVD and R1a overlap** (section 7.1). I recommend keeping the content.
7. **Placement counts marking lines, not essential points** (section 7.3). This was already the case in revision 2.
8. **The old `R0_print_kit.zip`** is kept with the baseline. Delete it, or ask for a new zip of revision 3.

## 7. Issues documented, not fixed

### 7.1 SVD content overlaps R1a pair 3

| | |
|---|---|
| Affected | Point `stretch` ("The largest singular value is the most that A can stretch any vector, so \|Ax\| is at most σ₁\|x\|"), and question `svd-reason-3`, which is also the SVD revision retest (T-R1). It appears in sections 1, 2 and 4 of `check_svd.pdf`, and on pages 4 to 6 of `retest_svd.pdf` |
| Book | Section 4.6, Definition 4.23 (spectral norm), printed page 131, located by program. Section 4.6 is side B of R1a pair 3 |
| Possibly also | `svd-explain-4` compares singular values 0 and 0.01, which may touch low-rank approximation. Not confirmed against the book |
| Who is exposed | You and the reviewer, while checking the SVD pack. Students only if they take the revision path and its retest |

**Recommendation: keep it for R0.** Removing `stretch` would leave `svd-reason-3` without its point and change the SVD revision retest, which is approved R0 content. R0 tests the loop and the cost of content; R1a comes later. Instead, record in the R1a plan that you studied the spectral norm and this bound during R0, and decide then whether pair 3 needs a different side B. Since revision 3, this retest is labelled new-problem application, which already reflects that the revision session does not teach the bound.

If you prefer to keep R1a pair 3 untouched: replace `svd-reason-3` with a reasoning question whose points all come from section 4.5, under a new ID such as `svd-reason-5`, and remove point `stretch`. That changes the SVD pack, its retest and the reviewer's possible questions, and the SVD check would have to be repeated.

### 7.2 The extended pack format

Compared with the sample pack, `final_spec/sample_pack/projection.yaml` revision 2, the R0 packs add:

| Field | Where | Used by the sheet builder? |
|---|---|---|
| `objectives` | top level | No |
| `prerequisite_checks` | top level | Yes: sheets P1, P2, and check page 3 |
| `intuition` | top level | Yes: sheet F2, and check page 3 |
| `marking` | top level | No |
| `must_establish` on explain items | each explain item (none had it in the sample; all 4 have it now) | Yes: PLACE, compare sheets, retest marks, check page 4 |
| `solution` | each numeric variant | Yes: C2, check page 4, reviewer key |
| Values of `check` | numeric items | The sample uses only `vector_equal`. R0 adds `numbers_equal` (before revision 3) and `numbers_equal_any_order` (revision 3). **No `FINAL_` document lists the allowed values** |

Compatibility: condition S-5 in `FINAL_ARCHITECTURE.md` says the loader refuses unknown keys. As written, an R1 loader built from the sample pack would refuse all three R0 packs. Either the schema lists these fields and check values, or they are removed and the builder changed. The sample pack cannot be built into sheets as it stands, because it lacks `prerequisite_checks`, `intuition` and `solution`. This needs a decision recorded by you. I did not record one, and changed the format no further.

### 7.3 Other findings

1. **Placement counts marking lines, not essential points.** The learning model speaks of essential points, while the facilitator marks `must_establish` lines, and the counts differ: `eigenvectors-explain-1` has 3 lines and 1 essential point. A student who meets 1 of 3 lines goes to revision, even if they missed the point itself. Revision 2 worked the same way.
2. On the PLACE sheet and in the check pages, "i and -i" prints with a hyphen, not a minus sign. The sheet builder's minus rule does not cover letters. Cosmetic.
3. `PACK_QA_REPORT.md` still describes eigenvectors and SVD at revision 1. It was left as the historical record; the changelog supersedes it for those two packs.
4. `check_packs.py` needs PyMuPDF. It is missing in the laptop's Linux shell; whether your Windows Python has it was not checked.
5. The projection revision retest is also new-problem application. My earlier check said "partly covered", and that row is now corrected.

## 8. Addendum, 19 December 2026, evening

Sections 1 to 7 record the first validation, and are unchanged. **Where they differ from the Windows column below, the Windows figures are the latest.**

| Check | Windows, reported by the owner | Linux shell on the laptop, run again |
|---|---|---|
| Original checker | 85 passed, 0 failed, completed | 82 passed, 0 failed, then stopped at the overlap step (no PyMuPDF) |
| Revision 3 tests | 207 passed, 0 failed, 1 skipped | 207 passed, 0 failed, 1 not run |
| Rebuild with Edge | 1 failure: text order, and 11 pages against 12 for SVD | Not run: no browser |
| Against revision 2 | 48 failures | 52 failures |

The Windows output is not in the repository, so it could not be compared line by line. The checker's three extra passes on Windows fit the overlap step, which makes one check for each of the three packs.

### 8.1 The Edge rebuild: open

| Sheets | Printed by | Font | Pages in `check_svd.pdf` |
|---|---|---|---|
| Revision 2 | Edge on Windows | Segoe UI | 11 |
| Revision 3, current | Chrome on Linux | Segoe UI is not among the named fonts | 12 |
| Revision 3, rebuilt on Windows | Edge | Not checked | 11, as reported |

Edge gave 11 pages for revision 2 as well, so the **likely** cause is the browser and font, and not the content. This is not proven. The rebuild test compares exact text, so it can only pass when both sets come from the same kind of browser.

**Suggested fix, not applied:** print all 16 sheets with Edge, look at each page, and keep that set as the delivered one. The test then compares like with like. The test itself should not be loosened. The projection check can go ahead on the current PDF.

### 8.2 48 or 52 failures: open

Six setups were run in the Linux shell, always with the baseline packs from `283dfbe`:

| Setup | Failures |
|---|---|
| Revision 2 packs, tools, documents and PDFs | 52 |
| The same, with revision 3 documents | 52 |
| The same, with revision 3 PDFs | 49 |
| The same, with no PDFs | 71 |
| Revision 2 packs, with revision 3 tools | 59 |
| Revision 2 packs, with revision 3 tools and PDFs | 35 |

None gives 48. Three of the 52 are the letters-only checks that depend on how `pdftotext` orders superscripts (section 2.6), so a different version on Windows could account for those three. At least one more is unexplained. **To settle it:** run the same command on Windows, save the lines that begin `FAIL`, and compare them with the list from Linux.

This does not affect revision 3's own result, which is 0 failures in both places.
