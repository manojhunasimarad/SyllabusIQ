# Decisions

The owner approved the architecture on 2026-12-18, naming D-003 explicitly. D-001 to D-010 stand as written below; later evidence is added as new entries, not edits.

| ID | Decision | Reason | Revisit when |
|---|---|---|---|
| D-001 | Modular monolith, no agent framework | One user, one laptop; the teaching flow is a small state machine | A module needs its own process |
| D-002 | Run natively on Windows | WSL2 may claim 5 GB of 8 GB RAM | RAM reaches 16 GB or a Linux-only need appears |
| D-003 | Vectors in SQLite with exact NumPy search, instead of ChromaDB | About 1 ms over 5,000 random vectors; one store to back up | Over 50,000 blocks or search over 100 ms |
| D-004 | `qwen3.5:2b-q4_K_M` as first candidate | 1.9 GB; Apache 2.0; 4B is 3.3 GB and would spill | M0 benchmark results |
| D-005 | `embeddinggemma-2:270m` as first candidate, on CPU while reading | Small, 768 dimensions, Apache 2.0 | It loses the 50-question comparison |
| D-006 | PyMuPDF behind an adapter | Tested: 417 pages in 5.5 s with coordinates | Any distribution (AGPL or commercial licence) |
| D-007 | Equation crops are authoritative | Extracted equations are fragmented and contain unmapped symbols | Never for display; LaTeX stays secondary |
| D-008 | Highlights kept in SQLite, not in the PDF | Original stays unchanged; re-anchoring is possible | Export is requested |
| D-009 | Interview items need an evidence class and source | Prevents invented statistics | Never |
| D-010 | FSRS through py-fsrs | Maintained, MIT | Reviews show poor calibration |

## Added after M0 (proposed, awaiting owner approval)

Evidence for each entry is in `M0_RESULTS.md`.

| ID | Decision | Reason | Revisit when |
|---|---|---|---|
| D-011 | Confirms D-004: `qwen3.5:2b-q4_K_M` is the default LLM | 72 tokens/s, fully on GPU, stable over 15 answers | A better model fits in about 2.5 GB of VRAM |
| D-012 | `qwen3.5:4b-q4_K_M` checks answers as a background step | Sound on all four grading cases; the 2B model was not; 8 tokens/s is too slow for chat | Larger grading test in M3 |
| D-013 | Supersedes D-005: `nomic-embed-text` is the default embedding model | Quality equal within a 50-question test; smallest; fastest query on CPU | Exact-paragraph test in M2 |
| D-014 | Extraction uses PyMuPDF lines with our own grouping rules, plus a manual correction tool | 95% of held-out synthetic paragraphs, against 44% for raw blocks | Real-book check falls short of 95% |
| D-015 | Hints come from stored rubrics and are checked by code for leaked answers | Three of four model-written hints gave the answer away | A model passes a larger hint test |
| D-016 | Vector storage sits behind a small interface (add, delete, search) | Owner requirement; allows another backend later | Never |

On 2026-12-18 the owner reviewed M0 and agreed with the selected technology stack and M1 scope. `M1_PLAN.md` proposes D-017 to D-022, to be added here when M1 is approved.
