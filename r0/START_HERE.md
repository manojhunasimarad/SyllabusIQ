# Running R0

**Status, 19 December 2026: revision 3 prepared, not started.** No person has checked a pack. No reviewer or student has taken part. There are no results. Revision 3 applies the seven corrections you approved: see [CHANGELOG_REVISION_3.md](CHANGELOG_REVISION_3.md).

The rules are in [the checklist](../final_spec/FINAL_R0_CHECKLIST.md). This page gives the order, and which file to use.

## What you do, in order

| Step | Do this | Use | Time | Tell Claude |
|---|---|---|---|---|
| **1** | Check the projection pack | `print/check_projection.pdf`, following [OWNER_REVIEW_GUIDE.md](OWNER_REVIEW_GUIDE.md) | 1.5 to 2 h | Errors, and minutes spent |
| **2** | Check the other two, eigenvectors first | `print/check_eigenvectors.pdf`, `print/check_svd.pdf` | 3 to 4 h | Errors, and minutes spent |
| | *Claude corrects the packs. You confirm the corrections, and your name goes in each pack* | | | |
| **3** | Give the reviewer the worksheet, without answers | `print/reviewer_worksheet.pdf` | Their hour | Nothing yet |
| **4** | Compare the answers together | `print/reviewer_answers_FACILITATOR_ONLY.pdf` | 30 min | Errors found |
| | *Claude corrects the packs and prepares the sheets again. The word DRAFT disappears* | | | |
| **5** | Try one whole session on yourself | All student files | 1 h | Anything that did not work |
| **6** | Run three to five sessions | Files 1 to 5, and `student_…pdf` | 1 h each | Nothing until all are done |
| **7** | Run the short second visits, 2 or 3 days later | `retest_…pdf` | 15 min each | |
| **8** | Share the results | Spreadsheet | 30 min | Numbers and short notes |

Steps 1 and 3 can overlap only if the reviewer's questions come from packs you have finished checking.

**Stop after step 2 if the third pack took more than three hours.** That is one of the stop rules.

## Files

| In `r0/` | For |
|---|---|
| `packs/` | The three packs, as data |
| `print/1_facilitator_guide.pdf` | You: how to run a session |
| `print/2_student_information_and_consent.pdf` | Instructions, privacy and consent |
| `print/3_session_observation.pdf` | Your notes during each session |
| `print/4_marks_comparison.pdf` | Three marks against seven colours |
| `print/5_what_happens_next.pdf` | Example plan and gap screen |
| `print/student_…pdf` | First learning, revision and one step back. One sheet per page |
| `print/retest_…pdf` | The second visit, with your own marking sheet |
| `R0_recording_sheet.xlsx` | Times, errors and results |
| [PACK_QA_REPORT.md](PACK_QA_REPORT.md) | What was checked by program, and what was not |
| [R0_RESULTS_TEMPLATE.md](R0_RESULTS_TEMPLATE.md) | The empty report |
| [OWNER_REVIEW_GUIDE.md](OWNER_REVIEW_GUIDE.md) | Step 1, the projection check, in detail |
| [CHANGELOG_REVISION_3.md](CHANGELOG_REVISION_3.md) | What revision 3 changed, and why |
| [REVISION_3_VALIDATION_REPORT.md](REVISION_3_VALIDATION_REPORT.md) | The tests of revision 3, with their output |
| `print/revision2_baseline/` | The sheets before revision 3, kept for comparison. Do not print these |

PDFs are not stored in Git. `tools/build_kit.py` makes them again. On Windows it prints with Edge; elsewhere, set `R0_BROWSER` to an installed Chromium-based browser.

## Privacy

- **Copy the spreadsheet into `private/` before you enter anything.** Git ignores that folder, so results cannot be committed by accident.
- Use codes, never names. Keep the note that links them apart, and destroy it after the second visit.
- **Anything you send me goes to an online service.** Send scores, times and short notes in your own words, and only for students who ticked the optional box. Do not send scans, photos or full answers.
- Do not print or copy pages from the book. Its notice allows personal use and forbids redistribution. Show the section on your laptop.

**If these results may be used in coursework, a thesis or a publication, ask your supervisor first whether ethics approval is needed.** I have not checked NITK's rules. As designed, this is an informal test of your own project.

## What I will do with your results

I will write `R0_RESULTS.md`, `R0_RECOMMENDATION.md` and `R1_GO_NO_GO.md` **only from what you send**. They do not exist yet, because there is nothing to report. Missing results will be listed as missing.
