"""Turn the R0 packs (YAML) into the JSON files the app reads. The R0 packs are only read.

    python app/tools/build_content.py

Needs PyYAML. The app itself does not: it reads the JSON.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "app" / "syllabusiq" / "content"
sys.path.insert(0, str(ROOT / "app"))
from syllabusiq.content import check_pack  # noqa: E402

# The exact file each book label means, so a page is suggested only for that file.
BOOKS = {"mml-2024-01-15": "3f87b70c64a35d30ec4e565b4d5cfd18fe913002d3b3bed44691c7d0838911bc"}
NAMES = {"inner-product": "inner products", "linear-independence": "linear independence", "matrix-transpose": "the transpose",
         "matrix-vector-product": "matrix times vector", "determinant": "determinants", "orthonormal-vectors": "orthonormal vectors"}
ALIASES = {"projection": ["projection onto a subspace", "least-squares projection"],
           "eigenvectors": ["eigenvalues", "eigendecomposition"], "svd": ["singular value decomposition"]}


def clean(value):
    if isinstance(value, str):
        return " ".join(value.split())
    if isinstance(value, list):
        return [clean(v) for v in value]
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    return value


def main():
    packs = {p.stem: yaml.safe_load(p.read_text("utf-8")) for p in sorted((ROOT / "r0" / "packs").glob("*.yaml"))}
    OUT.mkdir(exist_ok=True)
    for pack_id, d in packs.items():
        d = clean(d)
        pack = {k: d[k] for k in ("id", "revision", "title", "status", "notation", "objectives", "prerequisite_checks", "skills",
                                  "points", "explanation", "intuition", "prediction", "worked_example", "items")}
        pack["written_by"] = "AI (Claude). Checked by a program, not by a person."
        pack["aliases"] = ALIASES.get(pack_id, [])
        pack["needs"] = [n for n in d["needs"] if n in packs]
        pack["needs_text"] = [NAMES.get(n, n.replace("-", " ")) for n in d["needs"] if n not in packs]
        pack["book_links"] = [{"file_sha256": BOOKS[b["book"]], "section": b["section"]} for b in d["book_links"]]
        check_pack(pack)
        text = json.dumps(pack, ensure_ascii=False, indent=1) + "\n"
        (OUT / f"{pack_id}.json").write_text(text, "utf-8", newline="\n")
        print(pack_id, "ok:", len(pack["items"]), "questions")


if __name__ == "__main__":
    main()
