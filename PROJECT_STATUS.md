# Project status

Updated: 2026-12-18

- **Phase:** M0 measurements complete; waiting for the owner's review
- **Code:** benchmark scripts only, no application code
- **Next if approved:** M1 reader, as proposed in `M0_RESULTS.md`
- **Blocked on:** owner approval of M1. Do not start it automatically.

## Open items
1. Owner: hand-check the real-book sample in `benchmarks/local/mml_review/review.html`.
2. Owner: approve D-011 to D-016 and the M1 scope.

## Known issues
- Free RAM falls to a few megabytes while models run.
- Two-column pages: only 8 of 16 paragraphs that cross a column or page were joined.
- `mml-book.pdf` is in the project root. Git ignores it.
- `mml-book.pdf` is also in the Claude project's file library, which is outside this machine.
