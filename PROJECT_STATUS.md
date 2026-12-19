# Project status

Updated: 2026-12-18

- **Phase:** M0 reviewed by the owner, who agreed with the technology stack and M1 scope; M1 is planned in `M1_PLAN.md`
- **Code:** benchmark scripts only, no application code
- **Next if approved:** M1 reader, as proposed in `M0_RESULTS.md`
- **Blocked on:** the owner's real-book totals and explicit approval of M1. Do not start it before both.

## Open items
1. Owner: hand-check the real-book sample in `benchmarks/local/mml_review/review.html`.
2. Owner: approve M1 and D-017 to D-022, as proposed in `M1_PLAN.md`.

## Known issues
- Free RAM falls to a few megabytes while models run.
- Two-column pages: only 8 of 16 paragraphs that cross a column or page were joined.
- `mml-book.pdf` is in the project root. Git ignores it.
- `mml-book.pdf` is also in the Claude project's file library, which is outside this machine.

## Update, 18 December 2026 (evening)

- **M1 is no longer the next step.** The owner approved **R0 only**, a paper trial. R1 needs separate approval.
- R0 materials are prepared in `r0/`. Start with `r0/START_HERE.md`.
- **Not done yet:** no person has checked a pack, and no reviewer or student has taken part.
- The current proposal is in `final_spec/`, including the multi-book design.
- Next: the owner checks the three packs.

## Update, 19 December 2026 (evening)

- **SyllabusIQ is for the owner alone.** The proposal that follows from this is `final_spec/SINGLE_USER_REDESIGN.md`. It is not approved.
- **R0 revision 3** is done, and committed locally with the owner's approval. Nothing was pushed. A backup is in `private/`.
- **Open:** the Edge rebuild differs in text order and in SVD page count. The count of failures against revision 2 is 48 on Windows and 52 in the Linux shell.
- **Not done:** no person has checked a pack. R0 has not started. R1 is not approved.
- **Next:** the owner checks the projection pack with `r0/OWNER_REVIEW_GUIDE.md`.

## Update, 19 December 2026 (night)

- **The owner changed direction: build the app now, and improve it through real use.** Application development is approved. This replaces "R1 is not approved" above.
- **R0's manual review is paused.** Part A was opened and stopped a minute later. Nothing was recorded, and no person has checked a pack. All R0 files are unchanged.
- **Version 0.1.0 is in `app/`.** Start it with `SyllabusIQ.bat`. Instructions: `app/README.md`. Decisions and conflicts with earlier plans: `BUILD_DECISIONS.md`.
- **Not done:** the app has not yet run under Windows Python. It was tested in two Linux environments and in Chrome.
- **Next:** the owner uses it on a real subject and leaves notes in the app.
