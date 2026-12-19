# Test report, version 0.3.0 (2026-12-19)

Linux results are not Windows verification. Each line says where it ran.

| Area | Result | Where |
|---|---|---|
| Unit and integration suite (engine, content, service, server, reading, tutor, teaching data, model comparison) | **152 tests pass** | Cloud Linux, Python 3.13, ResourceWarning as error |
| Same suite | 128 passed before the teaching-data layer (the 24 new tests were added after) | Laptop's Linux shell, Python 3.10, PyMuPDF 1.28 |
| PDF text extraction | 417-page real book: 402 good, 9 garbled, 6 empty pages; 1.7-1.9 s (PyMuPDF), 17.6 s (pypdf) | Linux |
| Retrieval accuracy (50 questions, real book, counts only) | Right section first 28/50, top 3: 41, top 5: 43, top 10: 46; slowest search about 6 ms | Linux |
| Browser (Chrome via Playwright, stand-in model) | Study loop, reader, selection, formulas, citations, stop, picture snip, notes, history, code tutor, teaching-example flow, phone width, no outside requests, hostile PDF (no script, link or launch triggered) | Linux |
| Restart persistence | Drafts, position, bookmarks, conversations survive a server restart | Linux |
| Load (4,000 attempts, 150 concepts) | Slowest screen 0.17 s, server about 27 MB | Linux |
| **Windows** | App runs; daily backup made; Ollama 0.40 detected with `qwen3.5:2b` and `4b` | **Real Windows run by the owner** |
| **Real model self-exam (invented book)** | 8 of 11 passed with the first prompts; failures were prompt injection and two false-quote flags. Prompts and checks were then changed (BD-15, BD-16) | **Real Windows, real 2B model** |
| Self-exam after the prompt changes | **Not run yet** (needs the new code on the laptop) | Pending |
| Offline with networking off; low-memory CPU fallback; the owner's own PDFs in the live app; teaching export on Windows | **Not tested** | Pending |
| Tuned model comparison | Harness tested with a stand-in model only. No tuned model exists | Linux, stand-in |

Known limits: the 2B model's answer quality is judged only by rules and by reading; the stand-in model proves plumbing, not quality.
