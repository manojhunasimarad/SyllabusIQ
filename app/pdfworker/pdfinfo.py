"""Reads a PDF's outline, page count and page labels. Runs as its own process, so a bad file cannot stop the app.

Prints one line of JSON. Uses PyMuPDF or pypdf if this Python has one. Without them, the book still imports,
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


def main():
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
