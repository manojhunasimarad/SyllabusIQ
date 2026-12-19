# SyllabusIQ run guide (version 0.5.0)

**Start:** double-click `SyllabusIQ.bat` in the SyllabusIQ folder. A browser tab opens at http://127.0.0.1:8765. Close the black window to stop it.
Python 3.10 or newer is needed. If PyMuPDF is installed (`pip install pymupdf`) books are read about ten times faster and their
contents lists are found; without it everything still works.

**Everything except the AI works without Ollama:** library, reader, search, notes, study, progress, backups.

**The AI tutor** needs Ollama running on this laptop with a model. The app chooses `qwen3.5:2b-q4_K_M` when present (about 2 GB). It never
downloads a model for you and never offers cloud models. With little free memory the first answer can take over two minutes while the model
loads; after that the first word comes in about a second. Settings > Local AI shows the model, memory and where it runs, and can run it on the
processor instead.

**First time:** Library > add a PDF > open it > select text > Explain. Use Settings > "Check how well it teaches" once (a few minutes, invented book)
to see how your model behaves. Read the answers it lists: the checks are rules and catch only some mistakes.

**Teaching examples (optional):** Settings > turn on "Keep teaching examples". Answers then show "Offer as a teaching example". Review and approve in
Settings. Nothing is used for training without your approval, and nothing leaves this laptop. See `LOCAL_KNOWLEDGE_AND_TUNING.md`.

**Your data:** the `data` folder (shown in Settings). Back up with Settings > "Export everything". Original PDFs are never changed.

**Tests (developers):** `cd app` then `python -m unittest discover -s tests -t .`. Model check: `python -m syllabusiq.aicheck`.
Model comparison: `python -m syllabusiq.modelcompare BASE TUNED --heldout FILE`.

**Check it on this laptop:** double-click `WindowsCheck.bat`. About 15 minutes. It copies your data, never changes it, and writes a report to `private/checks`.
Do not use the AI while it runs.

**Your course:** Library > "Add this course". It needs the internet once. After that, lessons can be read offline. Exercises run on your website, so "Copy and run it on the website" needs a connection or the site's own offline copy.
The course's own local server also uses port 8765. Do not run both at once, or start SyllabusIQ with `--port 8777`.

**Research:** Research > start a project. The first box is yours to fill. Nothing can be called "Verified" without a link, a place in the original, and your word that you opened it.
