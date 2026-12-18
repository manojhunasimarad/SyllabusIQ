# M0 results and M1 proposal

Measured on 18 December 2026 on the project laptop: i7-10750H, 8 GB RAM, GTX 1650 4 GB, Windows 11, Ollama 0.40.23. M1 has not started.

## Recommendations

| Question | Recommendation |
|---|---|
| Default LLM | `qwen3.5:2b-q4_K_M`, with `qwen3.5:4b-q4_K_M` as a slower option for checking answers |
| Embedding model | `nomic-embed-text`, on quality equal within this test's precision, smaller size and faster CPU queries |
| PDF extraction | PyMuPDF lines regrouped by our own rules; equations and tables kept as page crops |
| Next step | M1 reader, which needs no AI model |

One item is still open: the real-book extraction needs your hand check (see "PDF extraction").

## Language models

Both models are Q4_K_M with a 4,096-token context. Each test used a 911-token prompt and 256 output tokens, four times. Ranges cover the three runs after loading.

| | 2B on GPU | 2B on CPU | 4B on GPU | 4B on CPU |
|---|---|---|---|---|
| Model size | 1.95 GB | 1.95 GB | 3.32 GB | 3.32 GB |
| Share of model on GPU | 100% | 0% | 50% | 0% |
| Added VRAM at peak | 2.2 GB | 0 | 2.5 GB | 0 |
| Ollama RAM at peak (working set) | 0.6 GB | 1.4 GB | 2.4 GB | 3.2 GB |
| Lowest free system RAM | 4 MB | 3 MB | 440 MB | 1 MB |
| Time to first token, model loaded | 2.5 s | 7.3–8.9 s | 6.7 s | 25.6–26.9 s |
| Time to first token, loading the model | 13.8 s | 28.5 s | 34.8 s | 33.4 s |
| Generation speed (tokens/s) | 72 | 8–13 | 8–9 | 3–4 |

The very first 2B run after installation took 146 s to its first token, while Windows was paging. That run's RAM working set peaked at 1.8 GB.

**Stability:** 15 answers in a row on the GPU, up to 300 tokens each. Neither model failed or fell into a detected loop.

| | 2B | 4B |
|---|---|---|
| Errors | 0 of 15 | 0 of 15 |
| Speed, first to last answer (tokens/s) | 72.8 to 70.8 | 8.5 to 6.6 |
| Total time | 1.7 min | 12.5 min |

### Explanation quality

Claude graded 40 answers by reading them: 10 tasks, two models, two prompts. All passages were invented. "Flawed" means a wrong statement, odd framing or an answer cut off at 700 tokens, with a usable core.

| Model and prompt | Correct | Flawed | Failed |
|---|---|---|---|
| 2B, passages only | 4 | 1 | 5 |
| 2B, may reason from passages | 2 | 7 | 1 |
| 4B, passages only | 7 | 2 | 1 |
| 4B, may reason from passages | 6 | 3 | 1 |

- **Refusals:** both models declined both unanswerable questions under both prompts. With the strict prompt, the 2B model also refused three questions it should have attempted.
- **Arithmetic:** the final results that were reached were right. The 4B model made one slip in an extra step (-7 instead of -8).
- **Grading students:** the 4B model was right with sound reasons in all four cases. The 2B model had sound verdicts only with the second prompt; with the first, its reasons were wrong or contradictory.
- **Hints:** three of the four attempts gave the answer, or nearly gave it, away.
- **Length:** the second prompt made answers long. Four of ten answers from each model hit the limit.

This is a small sample: one run per task and one grader. It is enough to choose a default, not to certify teaching quality.

**What this changes:** the 2B model explains and the 4B model checks, as a background step. Hints come from stored rubrics and are tested by code for leaked answers. Student overrides stay.

## Embedding models

The test used 50 fixed questions over 2,110 paragraphs of the sample book. A hit means a retrieved paragraph is in the expected section. This is easier than finding the exact paragraph.

| | nomic-embed-text | embeddinggemma-2:270m | qwen3-embedding:0.6b | Keyword only |
|---|---|---|---|---|
| Size | 0.27 GB | 0.30 GB | 0.64 GB | none |
| Right section first, vectors only | 30 | 30 | 31 | 26 |
| Right section in top 5, vectors only | 44 | 41 | 44 | 38 |
| Right section first, combined with keyword | 34 | 30 | 31 | – |
| Right section in top 5, combined | 41 | 43 | 43 | – |
| Query time on CPU (median) | 46 ms | 67 ms | 190 ms | under 1 ms |
| Paragraphs indexed per second, GPU / CPU | 9.8 / 8.4 | 18.7 / 4.8 | 11.2 / 2.5 | – |

Differences of two or three questions out of 50 are within chance, so size and CPU speed decide. `nomic-embed-text` indexes this book in about four minutes on either processor.

Vectors beat keyword search alone. Combining them did not clearly help: it gained two for one model and lost three for another. M2 should tune the combination on a separate question set with exact-paragraph answers.

Claude wrote the questions and expected sections from the book's outline. Please skim `benchmarks/questions_mml.json` for any you disagree with.

## PDF extraction

Scores come from synthetic LaTeX documents whose true positions were recorded during typesetting. The held-out set was scored once, after the rules were fixed.

| Held-out documents (189 paragraphs) | PyMuPDF blocks as they come | Regrouped by our rules |
|---|---|---|
| Paragraphs with correct text and boundaries | 83 (44%) | 179 (95%) |
| Paragraphs crossing a page or column | 0 of 36 | 27 of 36 |
| Display equations captured whole | 0 of 93 | 93 of 93 |
| Tables located | 0 of 9 | 9 of 9 |
| Correct start and end position, of matched paragraphs | 83 of 83 | 179 start, 178 end, of 179 |
| Reading order, of matched neighbours | 80 of 80 | 176 of 176 |

By layout, the rules got 62 of 63 for an indented book, 63 of 63 for spaced paragraphs and 54 of 63 for two columns. Two-column pages are the weak case: only 8 of 16 crossing paragraphs were joined.

**Manual check, synthetic:** Claude viewed all 93 equation crops and 9 table crops, plus two full pages. Every crop was complete. Some included slivers of neighbouring text, so the vertical margin should be smaller.

**Manual check, real book: not done.** The sample book yielded 2,094 paragraphs, 1,583 equations and 77 tables, but 878 paragraphs end without closing punctuation. Many will be lead-ins to equations; some may be errors. To keep book text on this machine, Claude did not read it.

Open `benchmarks/local/mml_review/review.html` in your browser. It shows 70 paragraphs and 50 equations to mark, then totals them. It works offline.

**Reading equations:** both models converted all 7 equation types from images to correct LaTeX. The 2B model started answering in 0.5 to 1.3 s. These were clean, computer-typeset images. LaTeX stays a labelled interpretation beside the crop.

## Remaining hardware limits

- **RAM is the bottleneck.** Free memory fell to a few megabytes, and the first model load took over two minutes while Windows paged.
- **The 4B model only half fits the GPU**, making it about eight times slower than the 2B model.
- **Switching models costs about 10 to 35 s**, because only one stays loaded.
- **Desktop apps use 1.3 to 1.6 GB of VRAM** before any model loads.

More RAM would reduce paging, but would not move more of the 4B model onto the GPU. A compatibility and cost assessment comes before any purchase.

## Response targets for later milestones

| | GPU | CPU fallback |
|---|---|---|
| First words of an explanation, model loaded | 3 s | 10 s |
| Generation speed (tokens/s) | 50 | 8 |
| Book search, including embedding the query | 150 ms | 150 ms |

## M1 proposal: the reader

M1 delivers a useful reader with permanent highlights and no AI.

1. **Import:** SQLite schema, migrations, duplicate detection and background jobs.
2. **Extraction:** a tested version of the M0 rules, with better two-column joining and equation crops.
3. **API:** documents, contents, paragraph regions, crops and highlights on `127.0.0.1`.
4. **Reader:** library, contents panel, PDF page, clickable paragraphs and saved position.
5. **Highlights:** seven named colours, notes, edit, delete, restart and re-import recovery.
6. **Correction:** merge or split a paragraph by hand, because extraction will not be perfect.

Import and the API contract come first. The reader can then proceed in parallel with extraction improvements.

**Gate:** 95% of 200 hand-checked paragraphs across three real books are correct. Highlights survive restart, zoom and re-import within 2 pixels. No external connection occurs during a session.

**New installs needed:** FastAPI, Pydantic and Uvicorn; React, TypeScript, Vite, Tailwind and PDF.js; Vitest and Playwright. All are free.

**Not in M1:** model calls, embeddings, search by meaning, quizzes and interview features.

## Reproduce

```
cd benchmarks
python make_synthetic.py
python bench_extraction.py
bash run_all.sh <book.pdf>
python make_review_sheet.py <book.pdf> local/review
```

Needs Python 3.11 with PyMuPDF and NumPy, `pdflatex`, and Ollama. Raw measurements are in `benchmarks/results/`.
