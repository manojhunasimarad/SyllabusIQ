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
