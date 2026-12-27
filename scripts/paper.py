"""Match the paper tables to exact calculations and reproduce the four-page PDF."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess

from dependencies import require
from witnesses import MINORS, matrix, F


def equations(source, data):
    compact = re.sub(r"\s+", "", source)
    rows = []
    for (k, s), minor in MINORS.items():
        rows.append(f"{k}&{s}&{2*s+1}&${minor}$" + r"\\")
    for d in ("8", "24"):
        (u,), (v,), x, y, p = data[d]
        require(u == "1" and x == y, "Witness normalization")
        rows.append(d + "&" + str(len(y)) + "&$" + v + "$&$(" + ",".join(y) +
                    ")$&$(" + ",".join(p) + ")$" + r"\\")
    for row in rows:
        require(compact.count(row) == 1, "Incorrect table row")
    def tex_matrix(values):
        return (r"\begin{pmatrix}" + r"\\".join("&".join(map(str, row)) for row in values)
                + r"\end{pmatrix}")
    a = matrix(12, 2)
    v = [65520 * F(x) for x in data["24"][4] + data["24"][3]]
    require(all(sum(t*x for t, x in zip(row, v, strict=True)) == 0 for row in a), "Null vector")
    pair = tex_matrix(a) + tex_matrix([[x] for x in v]) + "=0."
    require(compact.count(pair) == 1, "Matrix or vector mismatch")
    require(r"960P_1+8=0,\qquad-504P_1=0." in compact, "Contradiction changed")
    require(r"(d,\ell)=(8,1)\quad\text{or}\quad(d,\ell)=(24,2)." in compact, "Conclusion")
    require(r"\ell\le\lfloord/24\rfloor+1" in compact, "Length bound")


def tables(project):
    source = (project / "paper" / "Why824.tex").read_text()
    data = json.loads((project / "scripts" / "witnesses.json").read_bytes())
    equations(source, data)
    for old in ("10368", "-3587/910", "-196632", "-258264", "960P_1", "(24,2).", "d/24"):
        require(old in source, "No such mutation site")
        try:
            equations(source.replace(old, "0"), data)
        except RuntimeError:
            continue
        raise RuntimeError("Altered manuscript accepted")
    print("PASS exact tables, matrix, vector and statement. REJECT seven changes", flush=True)


def build(project, directory):
    directory.mkdir()
    name = "Why824"
    shutil.copyfile(project / "paper" / (name + ".tex"), directory / (name + ".tex"))
    env = dict(os.environ, SOURCE_DATE_EPOCH="1798329600", FORCE_SOURCE_DATE="1", TZ="UTC")
    cmd = ["pdflatex", "-no-shell-escape", "-interaction=nonstopmode",
           "-halt-on-error", name + ".tex"]
    for _ in range(2):
        job = subprocess.run(cmd, env=env, cwd=directory, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True)
        require(job.returncode == 0, "PDF compilation failed\n" + job.stdout[-1500:])
    log = (directory / (name + ".log")).read_text()
    require("Why824.pdf (4 pages," in log and not re.search(
        r"Overfull|undefined (?:references|citations)|LaTeX Warning|Missing character", log, re.I),
        "Typesetting failure")
    pdf = directory / (name + ".pdf")
    pages = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True)
    require("??" not in pages and pages.count("\f") == 4 and "Timothy McGirl" in pages and
            pages.count("10.5281/zenodo.25690056") == 4, "PDF text or page count")
    return pdf.read_bytes()


def verify(project, scratch):
    tables(project)
    one = build(project, scratch / "first")
    two = build(project, scratch / "second")
    require(one == two, "Nonreproducible PDF")
    print("PASS two identical PDF builds", hashlib.sha256(one).hexdigest(), flush=True)
