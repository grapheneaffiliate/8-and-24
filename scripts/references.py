"""Validate the version-specific citation, cross-reference and scope."""
from copy import deepcopy
import json
from pathlib import Path
import re

from dependencies import require

DOI = "10.5281/zenodo.25690056"
RELATED = "10.5281/zenodo.25682963"
TITLE = "Why eight and twenty-four?"


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), "Repeated citation key")
    return dict(pairs)


def validate(c, z):
    p = c["preferred-citation"]
    require(c["cff-version"] == "1.2.0" and c["type"] == "software"
            and p["type"] == "unpublished" and p["year"] == 2026, "Citation format")
    require(c["authors"] == p["authors"] == [{"family-names": "McGirl", "given-names": "Timothy"}]
            and z["creators"] == [{"name": "McGirl, Timothy"}], "Attribution")
    require(c["title"] == p["title"] == z["title"] == TITLE, "Title")
    require(c["date-released"] == p["date-released"] == z["publication_date"] == "2026-12-27",
            "Edition date")
    require(c["version"] == p["version"] == z["version"] == "1.0.0", "Version")
    require(c["url"] == p["url"] == "https://doi.org/" + DOI
            and p["doi"] == c["doi"] == z["doi"] == DOI, "Edition DOI")
    require(z["upload_type"] == "publication" and z["publication_type"] == "preprint"
            and z["access_right"] == "open" and z["license"] == "other-closed"
            and "All rights reserved" in z["notes"] and "AI-assisted" in z["notes"], "Status")
    require(c["keywords"] == z["keywords"] and c["abstract"] in z["description"], "Abstract")
    require(z["related_identifiers"] == [{"identifier": RELATED, "relation": "isDerivedFrom"}]
            and DOI != RELATED, "Related record")


def verify(root):
    c, z = [json.loads((root / n).read_bytes(), object_pairs_hook=unique)
            for n in ("CITATION.cff", ".zenodo.json")]
    validate(c, z)
    for field, replacement in (("doi", RELATED), ("license", "mit"), ("creators", []),
                               ("related_identifiers", []), ("publication_type", "article")):
        changed = deepcopy(z)
        changed[field] = replacement
        try:
            validate(c, changed)
        except RuntimeError:
            continue
        raise RuntimeError("Metadata mutation accepted")
    for filename in ("README.md", "THEOREMS.md", "paper/Why824.tex"):
        body = (root / filename).read_text()
        require(all(s in body for s in (DOI, RELATED, TITLE, "Timothy McGirl", "27 December 2026")),
                "Edition references in " + filename)
        if filename.endswith(".md"):
            for url in re.findall(r"\]\(([^)\s]+)\)", body):
                if url.startswith("https://"):
                    require(url.startswith(("https://doi.org/" + DOI, "https://doi.org/" + RELATED,
                                            "https://zenodo.org/records/25690056/files/")),
                            "Unexpected link")
                    continue
                path, _, anchor = url.partition("#")
                f = root / path
                require(f.is_file() and f.resolve().is_relative_to(root.resolve()), "Broken link")
                if anchor:
                    require(re.fullmatch(r"L\d+", anchor) and
                            1 <= int(anchor[1:]) <= len(f.read_text().splitlines()), "Line reference")
    require("All rights reserved" in (root / "LICENSE").read_text() and
            "AI-assisted" in (root / "NOTICE").read_text(), "Rights and disclosure")
    print("PASS citation, links, DOI and license. REJECT five metadata mutations", flush=True)
