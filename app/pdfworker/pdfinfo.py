"""Reads a PDF. Runs as its own process, so a bad file cannot stop the app.

    pdfinfo.py FILE         one line of JSON: outline, page count and page labels
    pdfinfo.py FILE text    one line of JSON for each page: its text, and how many pictures it has

Uses PyMuPDF or pypdf if this Python has one. Without them, the book still imports,
and sections are typed by hand.
"""
import json
import sys

MAX_SECTIONS = 3000


def clean(text):
    return " ".join(str(text or "").split())[:300]


def with_pymupdf(path):
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False)
    with pymupdf.open(path) as doc:
        if doc.needs_pass:
            return {"error": "locked"}
        toc = [[level, clean(title), page] for level, title, page in doc.get_toc() if page >= 1][:MAX_SECTIONS]
        labels = [doc[i].get_label() for i in range(doc.page_count)] if doc.get_page_labels() else None
        picks = range(0, doc.page_count, max(1, doc.page_count // 12))
        text = sum(len(doc[i].get_text().strip()) > 40 for i in picks) >= len(picks) / 2
        return {"pages": doc.page_count, "title": clean((doc.metadata or {}).get("title")), "toc": toc, "labels": labels, "text": text}


def with_pypdf(path):
    import logging

    import pypdf
    logging.disable(logging.CRITICAL)
    doc = pypdf.PdfReader(path)
    if doc.is_encrypted and not doc.decrypt(""):
        return {"error": "locked"}
    toc = []

    def walk(entries, level):
        for e in entries:
            if isinstance(e, list):
                walk(e, level + 1)
            elif len(toc) < MAX_SECTIONS:
                page = doc.get_destination_page_number(e)
                if page is not None and page >= 0:
                    toc.append([level, clean(e.title), page + 1])

    try:
        walk(doc.outline, 1)
    except Exception:
        toc = []
    pages = len(doc.pages)
    labels = list(doc.page_labels) if "/PageLabels" in doc.trailer["/Root"] else None
    picks = range(0, pages, max(1, pages // 12))
    text = sum(len((doc.pages[i].extract_text() or "").strip()) > 40 for i in picks) >= len(picks) / 2
    return {"pages": pages, "title": clean(doc.metadata.title if doc.metadata else ""), "toc": toc, "labels": labels, "text": text}


def pages_pymupdf(path):
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False)
    with pymupdf.open(path) as doc:
        for page in doc:
            try:
                blocks = page.get_text("blocks")
                yield "\n\n".join(b[4].strip() for b in blocks if b[6] == 0 and b[4].strip()), len(page.get_images())
            except Exception:
                yield "", 0


def pages_pypdf(path):
    import logging

    import pypdf
    logging.disable(logging.CRITICAL)
    doc = pypdf.PdfReader(path)
    if doc.is_encrypted:
        doc.decrypt("")
    for page in doc.pages:
        try:
            text = page.extract_text() or ""
            pictures = sum(1 for x in (page.get("/Resources", {}).get_object().get("/XObject") or {}).values() if x.get_object().get("/Subtype") == "/Image")
            yield text, pictures
        except Exception:
            yield "", 0


def print_text(path):
    for reader in (pages_pymupdf, pages_pypdf):
        try:
            for n, (text, pictures) in enumerate(reader(path), 1):
                sys.stdout.write(json.dumps({"page": n, "text": text[:60000], "pictures": pictures}) + "\n")
                sys.stdout.flush()
            sys.stdout.write(json.dumps({"done": True}) + "\n")
            return
        except ImportError:
            continue
    sys.stdout.write(json.dumps({"error": "no_reader"}) + "\n")


def main():
    if sys.argv[2:] == ["text"]:
        return print_text(sys.argv[1])
    for reader in (with_pymupdf, with_pypdf):
        try:
            result = reader(sys.argv[1])
        except ImportError:
            continue
        except Exception:
            result = {"error": "unreadable"}
        break
    else:
        result = {"error": "no_reader"}
    sys.stdout.write(json.dumps(result))


if __name__ == "__main__":
    main()
