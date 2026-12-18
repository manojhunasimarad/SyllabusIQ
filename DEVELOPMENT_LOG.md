# Development log

## 2026-12-18: technical discovery
- Inspected Windows and WSL2 with read-only commands. Nothing was installed.
- Ran throwaway extraction probes on `mml-book.pdf` outside this folder, using the installed PyMuPDF. Output was counts only, except 12 contents headings.
- Results: 417 pages, 104 contents entries, about 2,100 body paragraphs, 7,338 of 12,198 blocks dominated by mathematics, 223 of 300 sampled rectangles recovered at least 98% of their text.
- Keyword search under 0.3 ms per query; exact search of 5,000 random 768-dimension vectors about 1 ms.
- Not measured: model speed, embedding quality, equation grouping, table accuracy.
- Created these six documents as proposals. No application code, tests or Git repository yet.

## 2026-12-18: M0 benchmarks
- Owner approved M0 and SQLite with NumPy vectors.
- Created the repository; `.gitignore` was the first commit.
- Installed Ollama 0.40.23 for the current user. Set `OLLAMA_NO_CLOUD=1` and `OLLAMA_MAX_LOADED_MODELS=1`; the server log confirms that cloud is disabled. It listens on 127.0.0.1 only.
- Downloaded five models, about 6.5 GB.
- Ran speed, stability, teaching, equation, embedding and extraction tests. Results: `M0_RESULTS.md`; raw data: `benchmarks/results/`.
- Book text was processed locally and only counts were printed.
- Fixed during the work: position markers recorded before paragraphs began; tall brackets dropped as control characters.
- Not done: hand check of the real-book sample.

## 2026-12-18: M1 planning
- Wrote `M1_PLAN.md`. No application code was written and nothing was installed.
- Ran the plan's migration SQL on a throwaway database: reached version 4, rolled back a failing migration, rejected 8 of 8 invalid rows, left no rows after deleting a book.
- Checked coordinates on a synthetic cropped page at four rotations. PyMuPDF text coordinates were constant; its transformation matrix lost the crop offset when the page was rotated.

## 2026-12-18: R0 preparation and multi-book design

- Wrote the eigenvector and SVD packs, and extended the projection pack. All three are drafts.
- Added a checker for the packs, and a builder for printable sheets. Both are document tools, not application code. Nothing was installed.
- The checks passed. A fault in the sheet builder had let old PDFs pass for new ones. It was found by looking at the pages, and fixed.
- Designed the library so that progress belongs to concepts, and not to books.
