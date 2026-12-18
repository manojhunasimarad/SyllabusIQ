# Decisions

All entries are **proposed** until the owner approves the discovery report.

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
