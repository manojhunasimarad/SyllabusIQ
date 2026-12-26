# SyllabusIQ, the app

A private study coach that runs on this laptop. It picks the next step, makes you answer without help, repairs what was missing, and asks again later.

## Start it

Double-click **`SyllabusIQ.bat`** in the project folder. Your browser opens at `http://127.0.0.1:8765/`. Keep the black window open while you study, and close it to stop.

Or, from a terminal:

```
cd D:\sem3_4\SyllabusIQ\app
python -m syllabusiq
```

It needs Python 3.10 or newer, and nothing else. If that Python has PyMuPDF or pypdf, the app reads a book's contents page by itself. Without them, you type the sections you need.

| Option | Does |
|---|---|
| `--port 8777` | Uses another port |
| `--data FOLDER` | Keeps books and answers somewhere else |
| `--no-browser` | Does not open the browser |

## Your data

Everything is in `data\` in the project folder. Git ignores it.

| Path | Holds |
|---|---|
| `data\syllabusiq.db` | Concepts, answers, notes |
| `data\library\` | Copies of your PDFs |
| `data\backups\` | The last seven backups. They do not include the PDFs |

**All of this is on one disk.** Use Settings, "Export everything as a file", and copy the file somewhere else now and then.

### Optional public-source searches

Research catalogues and social/community searches open in your browser. The opt-in GitHub repository search sends only the words you enter to `api.github.com` and stores returned public metadata and star snapshots in this app's local database. It does not send project notes, book text or GitHub credentials. Social sites are not scraped, and their results are discovery leads, not verified evidence.

## How progress works

| State | Means |
|---|---|
| Not tested | No answer without help yet |
| Learning | The last one was missed |
| Shown once | One pass without help |
| Holding | Passed again on a different question, at least seven days later |
| Slipped | Was holding, then missed |

Reading, time, hints and open-book answers never change a state. You can overrule any result, and the original is kept.

## Tests

```
cd D:\sem3_4\SyllabusIQ\app
python -m unittest
```

They use temporary folders and made-up PDFs, and never touch `data\`.

## For whoever changes the code

| File | Job |
|---|---|
| `syllabusiq/engine.py` | Study rules. Plain functions that cannot see books or storage |
| `syllabusiq/answers.py` | Checks numeric answers without evaluating anything typed |
| `syllabusiq/content.py` | Packs, general prompts, pasted question sets |
| `syllabusiq/service.py` | Joins rules, content and storage. One method for each thing a screen asks |
| `syllabusiq/store.py` | SQLite, migrations, backups, deletion |
| `syllabusiq/library.py`, `pdfworker/` | Books. PDFs are read in a separate process |
| `syllabusiq/server.py` | The local server and its access rules |
| `syllabusiq/web/` | The screens |
| `tools/build_content.py` | Makes `syllabusiq/content/*.json` from `r0/packs/*.yaml` |

- **Never edit a migration that has been used.** Add `0002_….sql`.
- Attempts are never edited. Marks and decisions are added beside them, and states are worked out from them.
- Text from books, packs and answers goes on the page as text, never as HTML.
- Decisions and departures from the earlier design are in `../BUILD_DECISIONS.md`.
