# Development log

## 2026-12-18: technical discovery
- Inspected Windows and WSL2 with read-only commands. Nothing was installed.
- Ran throwaway extraction probes on `mml-book.pdf` outside this folder, using the installed PyMuPDF. Output was counts only, except 12 contents headings.
- Results: 417 pages, 104 contents entries, about 2,100 body paragraphs, 7,338 of 12,198 blocks dominated by mathematics, 223 of 300 sampled rectangles recovered at least 98% of their text.
- Keyword search under 0.3 ms per query; exact search of 5,000 random 768-dimension vectors about 1 ms.
- Not measured: model speed, embedding quality, equation grouping, table accuracy.
- Created these six documents as proposals. No application code, tests or Git repository yet.
