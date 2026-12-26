# Architecture (approved 2026-12-18)

One React interface, one FastAPI process, one SQLite file. Ollama is the only other service.

```mermaid
flowchart LR
  UI[React + PDF.js] --> API[FastAPI on 127.0.0.1]
  API --> DB[(SQLite: text, FTS5, vectors, notes, history)]
  API --> FILES[(Local PDF folder)]
  API --> OLL[Ollama on 127.0.0.1]
  API -. approved queries only, off by default .-> WEB((Public sources))
```

## Modules
| Module | Owns | May call |
|---|---|---|
| documents | import, pages, sections, blocks, regions | none |
| annotations | highlights, notes, suggestions | documents |
| llm | Ollama adapter, CPU fallback | none |
| retrieval | keyword and vector search, citations | documents, llm |
| tutor | teaching state machine, prompts | retrieval, llm, learning |
| concepts | concepts and typed edges | documents |
| learning | attempts, mastery, FSRS reviews | concepts |
| interview | sources, evidence classes, links | concepts, retrieval, gateway |
| gateway | all external requests | isolated course fetcher (`app/courseworker/fetch_course.py`); public GitHub metadata boundary (`app/syllabusiq/public_github.py`, fixed host) |

## Contracts
- A **block** is a paragraph, equation, table, figure or code listing, with a stable ID and one or more page rectangles.
- Coordinates use unrotated PDF points with the origin at top left, as PyMuPDF reports them. The frontend converts for display.
- Highlights store file SHA-256, rectangles, quote, prefix and suffix. The original PDF is never changed.
- Citations are block IDs checked against the retrieved set before display.
- Vector search sits behind a small interface (add, delete, search) so the backend can change.
- Only the restricted course-fetcher and GitHub metadata boundaries may make external requests; every other app module stays offline.
- Imports run as jobs recorded in SQLite.
