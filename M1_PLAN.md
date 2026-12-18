# M1 implementation plan: the reader

Status: **plan only.** Implementation starts after the owner sends the real-book totals and explicitly approves M1.

M1 delivers a local library, a PDF reader, seven-colour highlights and manual paragraph correction. It makes no model calls and needs no Ollama.

## Three rules that shape everything

1. **Highlights belong to the page, not to a paragraph.** They store positions and quoted text, so re-extracting or correcting paragraphs cannot lose them.
2. **Printed lines are the unit of text.** A paragraph is a group of lines. Merging and splitting only regroup lines, and never edit the book's words.
3. **Nothing automatic is overwritten.** Extractions are versioned, and corrections are a journal that can be undone.

## How the real-book totals change this plan

The review has 70 paragraphs and 50 equations.

| Result | What happens |
|---|---|
| At least 67 paragraphs correct and 45 equations complete | Plan stands |
| Either count lower, but at least 60 paragraphs and 38 equations | Fix the most common failure first, then build the reader |
| Fewer than 60 paragraphs or 38 equations | Stop and rethink extraction before any interface work |

A sample of 70 is small: 67 correct is consistent with a true rate of roughly 88% to 99%. The M1 gate therefore uses 200 paragraphs from three books.

If many items are "not an equation", a third correction, changing a block's type, should join merge and split. It is not in this plan yet.

## Structure

```
backend/syllabusiq/
  api/            routes, error format, local-only guard
  db/             connection, migration runner, migrations/*.sql
  library/        import, files, jobs
  extraction/     lines, grouping rules, worker process
  blocks/         paragraph reads, merge, split, undo
  annotations/    highlights, quotes, re-attachment
backend/tests/
frontend/src/
  api/  library/  reader/  annotations/  corrections/
e2e/              Playwright tests
benchmarks/       M0, frozen
```

- **Books and database** live outside the repository, in `%USERPROFILE%\SyllabusIQ` by default. `SYLLABUSIQ_DATA_DIR` changes it.
- **Import** runs in a separate process, one at a time. A malformed PDF can crash that process without taking down the app.
- **Frontend state** is server data in TanStack Query plus a small React context for the reader. No Redux.

## 1. Database migrations

Four numbered SQL files, applied in order. The runner follows these rules:

- Check `PRAGMA user_version`, then compare each applied file's SHA-256 with `schema_migrations`. A changed file stops startup.
- Copy the database with SQLite's backup API before applying anything to an existing one.
- Run each file inside its own `BEGIN IMMEDIATE … COMMIT`, with the version update inside the same transaction. On error, roll back and refuse to start.
- Set these on every connection, outside a transaction, because [SQLite ignores `foreign_keys` inside one](https://www.sqlite.org/pragma.html): `foreign_keys=ON`, `journal_mode=WAL`, `synchronous=FULL`, `busy_timeout=5000`.

`synchronous=FULL` is slower than the usual WAL setting, but a saved highlight then survives a power cut.

The runner creates this table itself:

```sql
-- bootstrap
CREATE TABLE IF NOT EXISTS schema_migrations (
  version    INTEGER PRIMARY KEY,
  name       TEXT NOT NULL,
  sha256     TEXT NOT NULL,
  applied_at TEXT NOT NULL
) STRICT;
```

```sql
-- 0001_library.sql
CREATE TABLE documents (
  id            INTEGER PRIMARY KEY,
  sha256        TEXT NOT NULL UNIQUE CHECK (length(sha256) = 64),
  title         TEXT NOT NULL,
  authors       TEXT NOT NULL DEFAULT '',
  original_name TEXT NOT NULL,
  byte_size     INTEGER NOT NULL CHECK (byte_size > 0),
  page_count    INTEGER CHECK (page_count > 0),
  status        TEXT NOT NULL DEFAULT 'importing'
                CHECK (status IN ('importing', 'ready', 'failed')),
  text_quality  TEXT CHECK (text_quality IN ('good', 'partial', 'none')),
  created_at    TEXT NOT NULL,
  updated_at    TEXT NOT NULL
) STRICT;

CREATE TABLE pages (
  document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  page_index  INTEGER NOT NULL CHECK (page_index >= 0),
  label       TEXT,
  width       REAL NOT NULL CHECK (width > 0),
  height      REAL NOT NULL CHECK (height > 0),
  rotation    INTEGER NOT NULL DEFAULT 0 CHECK (rotation IN (0, 90, 180, 270)),
  PRIMARY KEY (document_id, page_index)
) STRICT, WITHOUT ROWID;

CREATE TABLE sections (
  id          INTEGER PRIMARY KEY,
  document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  parent_id   INTEGER REFERENCES sections(id) ON DELETE CASCADE,
  ord         INTEGER NOT NULL,
  level       INTEGER NOT NULL CHECK (level >= 1),
  title       TEXT NOT NULL,
  page_index  INTEGER NOT NULL CHECK (page_index >= 0),
  y           REAL NOT NULL DEFAULT 0,
  UNIQUE (document_id, ord)
) STRICT;
CREATE INDEX sections_parent ON sections(parent_id);

CREATE TABLE reading_state (
  document_id INTEGER PRIMARY KEY REFERENCES documents(id) ON DELETE CASCADE,
  page_index  INTEGER NOT NULL CHECK (page_index >= 0),
  y           REAL NOT NULL DEFAULT 0,
  zoom        REAL NOT NULL DEFAULT 1.0 CHECK (zoom BETWEEN 0.25 AND 5.0),
  updated_at  TEXT NOT NULL
) STRICT;

CREATE TABLE jobs (
  id          INTEGER PRIMARY KEY,
  document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
  kind        TEXT NOT NULL CHECK (kind IN ('import', 'reextract', 'copy_annotations')),
  status      TEXT NOT NULL DEFAULT 'queued'
              CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),
  done        INTEGER NOT NULL DEFAULT 0 CHECK (done >= 0),
  total       INTEGER NOT NULL DEFAULT 0 CHECK (total >= 0),
  error_code  TEXT,
  created_at  TEXT NOT NULL,
  finished_at TEXT
) STRICT;
CREATE UNIQUE INDEX jobs_one_active ON jobs(document_id) WHERE status IN ('queued', 'running');
```

```sql
-- 0002_extraction.sql
CREATE TABLE extractions (
  id             INTEGER PRIMARY KEY,
  document_id    INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  parser         TEXT NOT NULL,
  parser_version TEXT NOT NULL,
  rules_version  INTEGER NOT NULL,
  is_active      INTEGER NOT NULL DEFAULT 0 CHECK (is_active IN (0, 1)),
  created_at     TEXT NOT NULL
) STRICT;
CREATE INDEX extractions_document ON extractions(document_id);
CREATE UNIQUE INDEX extractions_one_active ON extractions(document_id) WHERE is_active = 1;

-- Printed lines never change after an extraction is written.
CREATE TABLE lines (
  id            INTEGER PRIMARY KEY,
  extraction_id INTEGER NOT NULL REFERENCES extractions(id) ON DELETE CASCADE,
  ord           INTEGER NOT NULL,
  page_index    INTEGER NOT NULL CHECK (page_index >= 0),
  x0 REAL NOT NULL, y0 REAL NOT NULL, x1 REAL NOT NULL, y1 REAL NOT NULL,
  text          TEXT NOT NULL,
  words         TEXT NOT NULL CHECK (json_valid(words)), -- [[x0, x1, start, end], ...] offsets into text
  text_hash     TEXT NOT NULL,
  UNIQUE (extraction_id, ord),
  CHECK (x1 >= x0 AND y1 >= y0)
) STRICT;
CREATE INDEX lines_page ON lines(extraction_id, page_index);

CREATE TABLE blocks (
  id            INTEGER PRIMARY KEY,
  extraction_id INTEGER NOT NULL REFERENCES extractions(id) ON DELETE CASCADE,
  section_id    INTEGER REFERENCES sections(id) ON DELETE SET NULL,
  kind          TEXT NOT NULL CHECK (kind IN ('paragraph', 'heading', 'equation', 'table', 'note')),
  origin        TEXT NOT NULL DEFAULT 'auto' CHECK (origin IN ('auto', 'manual')),
  is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
  first_ord     INTEGER NOT NULL,
  text          TEXT NOT NULL,
  text_hash     TEXT NOT NULL
) STRICT;
CREATE INDEX blocks_reading_order ON blocks(extraction_id, first_ord);
CREATE INDEX blocks_section ON blocks(section_id);

CREATE TABLE block_lines (
  block_id INTEGER NOT NULL REFERENCES blocks(id) ON DELETE CASCADE,
  ord      INTEGER NOT NULL,
  line_id  INTEGER NOT NULL REFERENCES lines(id) ON DELETE CASCADE,
  PRIMARY KEY (block_id, ord),
  UNIQUE (block_id, line_id)
) STRICT, WITHOUT ROWID;
CREATE INDEX block_lines_line ON block_lines(line_id);

-- One rectangle per page or column for a paragraph; the full crop for an equation or table.
CREATE TABLE block_regions (
  block_id   INTEGER NOT NULL REFERENCES blocks(id) ON DELETE CASCADE,
  ord        INTEGER NOT NULL,
  page_index INTEGER NOT NULL CHECK (page_index >= 0),
  x0 REAL NOT NULL, y0 REAL NOT NULL, x1 REAL NOT NULL, y1 REAL NOT NULL,
  PRIMARY KEY (block_id, ord),
  CHECK (x1 > x0 AND y1 > y0)
) STRICT, WITHOUT ROWID;
```

```sql
-- 0003_annotations.sql
CREATE TABLE annotations (
  id          TEXT PRIMARY KEY CHECK (length(id) = 36), -- UUID made by the client, so a retry is safe
  document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  kind        TEXT NOT NULL CHECK (kind IN ('text', 'area')),
  colour      TEXT NOT NULL CHECK (colour IN
              ('green', 'blue', 'yellow', 'purple', 'orange', 'grey', 'red')),
  note        TEXT NOT NULL DEFAULT '',
  quote       TEXT NOT NULL DEFAULT '',
  prefix      TEXT NOT NULL DEFAULT '',
  suffix      TEXT NOT NULL DEFAULT '',
  anchor      TEXT NOT NULL DEFAULT 'exact' CHECK (anchor IN ('exact', 'moved', 'needs_review')),
  copied_from TEXT REFERENCES annotations(id) ON DELETE SET NULL,
  revision    INTEGER NOT NULL DEFAULT 1 CHECK (revision >= 1),
  created_at  TEXT NOT NULL,
  updated_at  TEXT NOT NULL,
  deleted_at  TEXT,
  CHECK (kind = 'area' OR quote <> '')
) STRICT;
CREATE INDEX annotations_document ON annotations(document_id);
CREATE INDEX annotations_source ON annotations(copied_from);
CREATE UNIQUE INDEX annotations_copy_once ON annotations(document_id, copied_from)
  WHERE copied_from IS NOT NULL;

CREATE TABLE annotation_regions (
  annotation_id TEXT NOT NULL REFERENCES annotations(id) ON DELETE CASCADE,
  ord           INTEGER NOT NULL,
  page_index    INTEGER NOT NULL CHECK (page_index >= 0),
  x0 REAL NOT NULL, y0 REAL NOT NULL, x1 REAL NOT NULL, y1 REAL NOT NULL,
  PRIMARY KEY (annotation_id, ord),
  CHECK (x1 > x0 AND y1 > y0)
) STRICT, WITHOUT ROWID;
```

```sql
-- 0004_corrections.sql
CREATE TABLE corrections (
  id            INTEGER PRIMARY KEY,
  document_id   INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  extraction_id INTEGER NOT NULL REFERENCES extractions(id) ON DELETE CASCADE,
  replayed_from INTEGER REFERENCES corrections(id) ON DELETE SET NULL,
  op            TEXT NOT NULL CHECK (op IN ('merge', 'split')),
  anchors       TEXT NOT NULL CHECK (json_valid(anchors)), -- first line of each part: page, x0, y0, text hash
  status        TEXT NOT NULL DEFAULT 'applied' CHECK (status IN ('applied', 'undone', 'unresolved')),
  created_at    TEXT NOT NULL
) STRICT;
CREATE INDEX corrections_document ON corrections(document_id);
CREATE INDEX corrections_extraction ON corrections(extraction_id, id);

CREATE TABLE correction_blocks (
  correction_id INTEGER NOT NULL REFERENCES corrections(id) ON DELETE CASCADE,
  block_id      INTEGER NOT NULL REFERENCES blocks(id) ON DELETE CASCADE,
  role          TEXT NOT NULL CHECK (role IN ('input', 'output')),
  PRIMARY KEY (correction_id, block_id)
) STRICT, WITHOUT ROWID;
CREATE INDEX correction_blocks_block ON correction_blocks(block_id);
```

Two items differ from the discovery sketch. Keyword search (`blocks_fts`) and the AI-suggestion fields (origin, reason and the two importance ratings) arrive with M2, where they are first used.

## 2. PDF reader components

Use PDF.js's display layer directly, with our own page component. The ready-made viewer brings its own interface, which would compete with ours for control of selection and highlights.

```mermaid
flowchart TB
  App --> LibraryScreen
  App --> ReaderScreen
  ReaderScreen --> ContentsPanel
  ReaderScreen --> PageScroller
  ReaderScreen --> SidePanel
  ReaderScreen --> ColourBar
  SidePanel --> HighlightList
  SidePanel --> ParagraphPanel
  PageScroller --> PageView
  PageView --> CanvasLayer["Canvas: PDF.js drawing"]
  PageView --> HighlightLayer["Highlights: SVG"]
  PageView --> TextLayer["Text: PDF.js selectable text"]
  PageView --> BlockLayer["Paragraph outlines: hover and focus"]
```

| Component | Responsibility |
|---|---|
| `usePdfDocument` | Opens the file once and closes it on exit |
| `PageScroller` | Lays out all pages from stored sizes; mounts only the visible page and two either side |
| `PageView` | Owns one viewport and passes it to all four layers |
| `HighlightLayer` | Draws saved and unsaved highlights; finds the one under the pointer |
| `BlockLayer` | Paragraph selection by click or keyboard |
| `ColourBar` | Seven named colours, keys 1 to 7 |
| `ParagraphPanel` | Merge, split and undo |

- **Memory:** about five page canvases exist at once, and a page that scrolls away cancels its drawing. This matters with 8 GB of RAM.
- **Zoom:** layers resize at once, and the canvas redraws 150 ms after zooming stops.
- **Side panel:** it holds highlights and paragraph tools in M1. The AI teacher joins it in M2, with no empty placeholder before then.
- **PDF.js assets:** the worker, fonts, character maps and WebAssembly files are served by our own app. PDF forms, embedded scripts and link annotations are not activated.

## 3. Paragraph-to-PDF coordinates

Store one coordinate system: **PDF points, measured from the top left of the unrotated, cropped page.** This is what PyMuPDF's text functions return.

PDF.js works in the PDF's own space, measured from the bottom left and including the crop offset. The frontend converts in one module and nowhere else:

```
view = page.view                      // [left, bottom, right, top] of the cropped page
pdfX = view[0] + x
pdfY = view[3] - y
[screenX, screenY] = viewport.convertToViewportPoint(pdfX, pdfY)
```

Convert two opposite corners, then take the minimum and maximum, because rotation swaps them. The reverse uses `convertToPdfPoint`. The [PDF.js viewport](https://raw.githubusercontent.com/mozilla/pdf.js/master/src/display/page_viewport.js) already accounts for zoom, rotation and display units.

**Tested while planning:** on a synthetic page with an offset crop box, PyMuPDF returned the same text coordinates at all four rotations. The two offset formulas above match the true PDF position. PyMuPDF's built-in transformation matrix was right at 0 degrees but lost the crop offset at 90, 180 and 270, so the backend must not use it here.

The PDF.js half is taken from its source code and has not been run. Its test (CO-1) is the first one written in M1.

**Finding a paragraph from a click:**

1. Convert the click to stored coordinates.
2. Choose the line whose rectangle contains it, or the nearest within 4 points.
3. Select the active block that owns that line, and outline every region, including parts on another page.

Page labels show both numbers, for example "page 95 (PDF page 101)".

## 4. Seven-colour highlights

| Key | Colour | Label shown | Screen colour | Icon |
|---|---|---|---|---|
| 1 | Green | Core concept | `#7BC47F` | Circle |
| 2 | Blue | Mathematics | `#7FB2F0` | Sigma |
| 3 | Yellow | Interview-relevant | `#F7DC5B` | Speech bubble |
| 4 | Purple | Advanced or edge case | `#B99AE8` | Diamond |
| 5 | Orange | Application | `#F5A65B` | Gear |
| 6 | Grey | Supplementary | `#B8BDC4` | Dots |
| 7 | Red | Knowledge gap | `#F08A8A` | Exclamation mark |

The database stores the colour's name, never its hex value, so the appearance can change safely.

**Creating one:**

1. The student selects text, clicks a paragraph, or draws a box around an equation or figure.
2. They choose a colour or press its key. The highlight appears at once, marked as saving.
3. The browser sends rectangles only. The server snaps them to whole words, then takes the quote and 64 characters either side from the stored lines.
4. The server's version replaces the temporary one. If saving fails, the highlight stays visible with "Not saved" and a retry.

The quote comes from the server because text copied from a browser differs in spacing, hyphens and ligatures.

- **Drawing:** SVG rectangles at 40% opacity, multiplied onto the page, so dark text stays readable.
- **Overlaps:** allowed. A click chooses the smallest highlight.
- **Colour vision:** the icon appears in the margin, and the label in the list and tooltip.
- **Deleting:** hides the highlight and offers undo. The row is removed for good when its book is deleted.
- **Two tabs:** each edit sends the revision it was based on. A stale edit is refused and shows both versions.

## 5. Merge and split

A correction creates new blocks and retires the old ones. The lines underneath stay untouched.

**Merge:** allowed for two or more paragraphs that are neighbours in reading order. Equations, tables and notes between them are skipped, because a paragraph often continues after an equation.

**Split:** the student chooses the line that starts the new paragraph. Splits happen only between printed lines, which is where real paragraphs begin.

For each correction, in one transaction:

1. Check that every input block is still active. If not, refuse and reload.
2. Create the output blocks from the lines, rebuilding text, hyphenation and regions.
3. Retire the inputs and record the correction with its inputs, outputs and line anchors.

**Undo** retires the outputs and restores the inputs. If a later correction used those outputs, that one must be undone first.

**After re-extraction,** corrections replay in order. Each anchor must match a line on the same page with the same text, within 3 points. A correction that cannot be placed becomes "unresolved" and is listed for the student, never guessed.

One rule is checked after every change: each line belongs to at most one active block, and no line from the inputs is lost.

## 6. Persistence and re-import

| Situation | What happens |
|---|---|
| Same file imported again | Recognised by SHA-256; opens the existing book. A missing stored file is restored |
| New extraction rules | A new extraction is built beside the old one, corrections are replayed, then it becomes active in one step. Highlights do not move |
| App closed during import | At startup the job is marked failed, partial rows are removed and the student can retry |
| Different file of the same book | A separate book. The student may choose "Copy highlights from…" |
| Book deleted | File, text, highlights and notes are removed after a confirmation that counts them |

**Copying highlights to a different file:**

1. Find the quote in the new book, ignoring spacing, hyphenation and ligatures.
2. If it occurs once, attach it there.
3. If it occurs several times, use the surrounding 64 characters to choose. Accept only a clear winner.
4. Otherwise try approximate matching of at least 90% on nearby pages, and label the result "moved".
5. Anything else, including every drawn box, goes to a "Needs review" list with its note intact.

The original book and its highlights are never changed. Repeating the copy does not create duplicates.

**Backups:** one copy of the database before every migration and one per day of use, keeping the last seven. They stay in the data folder. A deleted book remains in these backups until they expire, and the confirmation says so.

## 7. API contracts

All routes start with `/api/v1` and use JSON unless stated. Pages are zero-based `page_index`. Every rectangle is `[x0, y0, x1, y1]` in stored coordinates.

| Method and route | Request | Success | Errors |
|---|---|---|---|
| `GET /health` | – | 200 version, schema version | – |
| `POST /documents` | PDF bytes, `X-File-Name` header | 202 new job, or 200 existing book | 413 `too_large`, 415 `not_pdf`, 422 `encrypted` |
| `GET /documents` | – | 200 list | – |
| `GET /documents/{id}` | – | 200 details, pages, contents tree, reading state | 404 |
| `PATCH /documents/{id}` | title, authors | 200 | 404, 422 |
| `DELETE /documents/{id}` | – | 204 | 404, 409 `job_running` |
| `GET /documents/{id}/file` | `Range` supported | 200 or 206 PDF | 404, 416 |
| `POST /documents/{id}/reextract` | – | 202 job | 404, 409 `job_running` |
| `PUT /documents/{id}/reading-state` | page_index, y, zoom | 204 | 404, 422 |
| `GET /jobs/{id}` | – | 200 status, done, total, error_code | 404 |
| `GET /documents/{id}/blocks?from=&to=` | at most 20 pages | 200 blocks | 404, 422 |
| `GET /blocks/{id}/image?scale=` | scale 1 to 4 | 200 PNG | 404, 422 |
| `GET /documents/{id}/corrections?status=` | – | 200 list | 404 |
| `POST /documents/{id}/corrections` | merge or split | 201 correction, retired IDs, new blocks | 404, 409 `stale_blocks`, 422 `not_adjacent` |
| `DELETE /corrections/{id}` | – | 200 restored blocks | 404, 409 `undo_later_first` |
| `GET /documents/{id}/annotations` | – | 200 list | 404 |
| `PUT /annotations/{uuid}` | new highlight | 201, or 200 if the same one is resent | 404, 409 `id_conflict`, 422 `no_text` |
| `PATCH /annotations/{uuid}` | revision plus colour or note | 200 | 404, 409 `stale_revision` |
| `DELETE /annotations/{uuid}` | – | 204 | 404 |
| `POST /annotations/{uuid}/restore` | – | 200 | 404 |
| `POST /documents/{id}/copy-annotations` | from_document_id | 202 job | 404, 409 `job_running` |

`PUT` with a client-made ID replaces the `POST` in the discovery sketch, so a retry after a lost response cannot create a second highlight.

```
GET /documents/7/blocks?from=12&to=12
{"extraction_id": 3,
 "blocks": [{"id": 812, "kind": "paragraph", "origin": "auto", "section_id": 41,
   "text": "…",
   "regions": [{"page_index": 12, "rect": [101.2, 140.0, 460.3, 182.5]}],
   "lines": [{"id": 9931, "page_index": 12, "rect": [101.2, 140.0, 460.3, 152.1]}]}]}

PUT /annotations/{uuid}     (the server adds quote, prefix, suffix and snapped rectangles)
{"document_id": 7, "kind": "text", "colour": "green", "note": "",
 "regions": [{"page_index": 12, "rect": [120.0, 141.0, 300.0, 151.0]}]}

POST /documents/7/corrections
{"op": "merge", "block_ids": [812, 814]}
{"op": "split", "block_id": 812, "at_line_id": 9933}

Every error, as application/problem+json
{"type": "about:blank", "title": "Blocks changed", "status": 409, "code": "stale_blocks"}
```

Errors and logs never contain book text, notes or file names.

## 8. Automated tests

Tests use synthetic PDFs only. The M0 generator supplies documents with known positions; M1 adds a cropped and rotated set.

| ID | Level | Test |
|---|---|---|
| DB-1 | Unit | A new database reaches version 4; a second start changes nothing |
| DB-2 | Unit | A failing migration leaves the old schema and data intact |
| DB-3 | Unit | An edited migration file stops startup |
| DB-4 | Unit | Each constraint rejects its bad value; deleting a book leaves no orphan rows |
| CO-1 | Browser | The marker word is under the converted rectangle within 1 pixel, for 4 rotations × 2 crop boxes × 3 zooms. **Written first** |
| CO-2 | Unit | Converting to screen and back moves a point by less than 0.01 points |
| EX-1 | Unit | New synthetic seeds: at least 95% of paragraphs, 100% of equations and tables |
| EX-2 | Unit | Two-column paragraphs that cross a break: at least 90%, against 50% in M0 |
| EX-3 | Unit | Never worse than the frozen M0 prototype on the M0 documents |
| EX-4 | Unit | Encrypted, truncated, empty, image-only and 2,000-page files give a clear status |
| IM-1 | Integration | Importing twice gives one book; killing the import leaves no partial book |
| AN-1 | Unit | Quotes handle hyphens, ligatures, mathematics, two lines and two pages |
| AN-2 | Integration | Resending a highlight creates one; a stale edit is refused |
| AN-3 | Browser | All seven colours can be made by mouse and by keyboard, and show a label |
| AN-4 | Browser | Highlights stay within 2 pixels after restart, zoom, re-import and re-extraction |
| AN-5 | Browser | A failed save shows "Not saved", and retry works |
| RE-1 | Integration | Copying to a reflowed edition: every attached highlight has the right text; the rest are in review |
| RE-2 | Integration | A quote that occurs twice without clear context goes to review |
| BL-1 | Property | Random merges, splits and undos never lose or duplicate a line |
| BL-2 | Integration | Merge works across an equation and a page; non-neighbours are refused |
| BL-3 | Integration | Corrections replay after re-extraction; a missing line gives "unresolved" |
| BL-4 | Browser | A highlight is unchanged when its paragraph is merged or split |
| API-1 | Contract | Responses match the OpenAPI schema, and the TypeScript types are generated from it |
| E2E-1 | Browser | Import, read, highlight, correct, restart and find everything as it was |
| PF-1 | Performance | A 400-page synthetic book: record import time, page display time and peak memory |

Property tests use Hypothesis. PF-1 records a baseline first, and targets are set from it.

**Manual gate:** 200 paragraphs from three real books, checked by the owner on a local review sheet. The books should differ in layout, with at least one in two columns.

## 9. Privacy and network isolation

Each layer is tested separately, because no single test can prove that nothing leaves the laptop.

| ID | Test | Passes when |
|---|---|---|
| PR-1 | Python tests run with a guard on sockets and name lookup | Any address other than loopback fails the test |
| PR-2 | Browser tests record every request and block other hosts | No request leaves the app's own address |
| PR-3 | Search the built frontend for web addresses | Only listed, harmless ones, such as licence text |
| PR-4 | Connection check on the backend and its import process during E2E-1 | Only `127.0.0.1` appears |
| PR-5 | Full E2E-1 with networking switched off | Everything works |
| PR-6 | Hostile synthetic PDF: scripts, external links, remote file references, form submission | No request, no script, no file opened |
| PR-7 | A unique phrase in the PDF, a note and the file name | Absent from logs, errors, request addresses and the repository |
| PR-8 | Requests with a foreign `Host` or `Origin`, or changes without our header | Refused, so another website cannot use the API |
| PR-9 | Listening address | Only `127.0.0.1`; refused on the laptop's network address |
| PR-10 | Git check before each commit | PDFs, databases and the data folder are refused |

PR-4 samples connections, so it could miss a very short one. PR-5 is run by hand and proves that nothing needs the network, not that nothing tries to use it.

**Protections being tested:**

- The content security policy allows connections, scripts, fonts and workers only from the app itself.
- Requests that change data must carry a custom header, which other websites cannot add without permission.
- Uploads are limited to 500 MB and checked for a PDF signature. Stored files are named by hash, never by the supplied name.

**The browser itself is a risk.** Built-in page translation or online spell checking can send page text or typed notes to the browser's maker. The app will mark pages as not for translation and turn off spell check in note fields. Extensions with access to all sites can still read the page, so a separate browser profile without extensions is safest.

## Build order

Each step ends with its tests passing and a commit.

| Step | Delivers | Proven by |
|---|---|---|
| 0 | Tag `m0-baseline`; record M0 package versions and model digests | M0 synthetic extraction scores reproduce |
| 1 | Coordinate proof, in a minimal page | CO-1, CO-2 |
| 2 | Migrations, import and extraction | DB, EX and IM tests, PR-1, PR-10 |
| 3 | API and generated types | API-1, PR-8, PR-9 |
| 4 | Library and reader | PR-2, PR-3, PR-6, PF-1 |
| 5 | Highlights | AN-1 to AN-5 |
| 6 | Merge, split and undo | BL-1 to BL-4 |
| 7 | Re-import and copying | RE-1, RE-2 |
| 8 | Gate: complete run, hand check, report | E2E-1, PR-4, PR-5, PR-7 |

Step 1 comes first because an error in coordinates would damage every later feature.

After step 3, extraction improvements and the reader could proceed in parallel. I recommend one at a time.

## Versions and M0 reproducibility

Current releases on 18 December 2026, to be pinned in lock files:

| Package | Version | Licence |
|---|---|---|
| FastAPI, Pydantic, Uvicorn | 0.168.3, 2.14.4, 0.58.0 | MIT, MIT, BSD-3-Clause |
| PyMuPDF | **1.28.0**, as in M0 | AGPL or commercial |
| pytest, Hypothesis | 9.2.0, 6.177.1 | MIT, MPL-2.0 |
| React, Vite, Tailwind | 19.3.1, 8.4.4, 4.3.5 | MIT |
| TypeScript, pdfjs-dist | 7.1.2, 6.5.438 | Apache-2.0 |
| TanStack Query, Vitest | 5.108.8, 5.1.2 | MIT |
| Playwright | 1.66.1 | Apache-2.0 |

PyMuPDF 2.3 is available, but M1 stays on 1.28.0 so that M0 scores remain comparable. Upgrading is a separate change, judged by EX-3.

`benchmarks/` is frozen. M1 uses its own virtual environment and copies the extraction rules into the app instead of changing the prototype. Model tags can be updated by their publisher, so step 0 records the exact digests.

## Decisions this plan proposes

Existing entries in `DECISIONS.md` stay as they are. These would be added when M1 is approved.

| ID | Decision |
|---|---|
| D-017 | Highlights are tied to page positions and quotes, not to paragraphs |
| D-018 | Lines never change; paragraphs are groups of lines; corrections are an undoable journal |
| D-019 | PDF.js display layer with our own page component |
| D-020 | Plain SQL migrations with a small runner; no ORM |
| D-021 | The server, not the browser, determines a highlight's quoted text |
| D-022 | Import runs in a separate process |

## Not in M1

AI features, keyword or meaning-based search, scanned books, changing a block's type, writing highlights into the PDF, and packaging as a desktop app.
