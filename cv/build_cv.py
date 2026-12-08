#!/usr/bin/env python3
"""Genera los CV completos (ES y EN) en LaTeX y los compila a PDF.

Uso:  python cv/build_cv.py
Escribe cv/CV_Mario_Marroquin_{ES,EN}.tex y copia los PDF a assets/cv/.
Requiere pdflatex (MiKTeX o TeX Live). El contenido está en cv/content.py.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from content import CV  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
LINK = re.compile(r"(github\.com/[\w\-./]+|CUBO-IA/[\w\-]+|[\w\-]+\.vercel\.app|ssrn\.com/abstract=7762480)")


def esc(s):
    for a, b in (("\\", "\\textbackslash{}"), ("&", "\\&"), ("%", "\\%"), ("#", "\\#"),
                 ("_", "\\_"), ("$", "\\$"), ("~", "\\textasciitilde{}")):
        s = s.replace(a, b)
    return s


def txt(s):
    """Escapa y convierte enlaces conocidos en hipervínculos."""
    parts = LINK.split(s)
    out = []
    for i, p in enumerate(parts):
        if i % 2 == 1:
            url = p if not p.startswith("CUBO-IA/") else "github.com/" + p
            if p.startswith("ssrn.com/"):
                url = "papers.ssrn.com/sol3/papers.cfm?abstract_id=7762480"
            out.append("\\href{https://%s}{%s}" % (url.replace("%", "\\%"), esc(p)))
        else:
            out.append(esc(p))
    return "".join(out)


HEAD = r"""\documentclass[10pt,letterpaper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{tgtermes}
\usepackage[top=1.3cm,bottom=1.2cm,left=1.6cm,right=1.6cm]{geometry}
\usepackage{enumitem}
\usepackage[hidelinks,pdftitle={%(title)s},pdfauthor={Mario Alejandro Marroquín}]{hyperref}
\usepackage{microtype}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}
\setlist[itemize]{leftmargin=1.1em,itemsep=1pt,topsep=2pt,parsep=0pt,label=\textbullet}
\newcommand{\cvsec}[1]{\vspace{7pt}{\large\bfseries\MakeUppercase{#1}}\par\vspace{1pt}\hrule\vspace{4pt}}
\newcommand{\ent}[2]{\vspace{3pt}\textbf{#1}\hfill #2\par}
\newcommand{\sub}[2]{\textit{#1}\hfill\textit{#2}\par}
\begin{document}
"""


def build(lang):
    c = CV[lang]
    L = [HEAD % {"title": c["title"]}]
    L.append("\\begin{center}\n{\\Large\\bfseries MARIO ALEJANDRO MARROQUÍN}\\\\[3pt]\n")
    L.append("{\\small %s}\\\\\n{\\small %s}\n\\end{center}\n" % (
        "El Salvador \\,·\\, mario.marroquin.2007@gmail.com \\,·\\, "
        "linkedin.com/in/mario-alejandro-marroquín-305a843a0",
        "\\href{https://github.com/mariomarroquin3}{github.com/mariomarroquin3} \\,·\\, "
        "orcid.org/0009-0000-7244-1997 \\,·\\, %s: "
        "\\href{https://mariomarroquin3.github.io}{mariomarroquin3.github.io}" % c["portfolio"]))
    L.append(txt(c["summary"]) + "\n\n")
    for sec in c["sections"]:
        L.append("\\cvsec{%s}\n" % esc(sec["title"]))
        kind = sec["kind"]
        if kind == "entries":
            for e in sec["items"]:
                L.append("\\ent{%s}{%s}\n" % (txt(e["t"]), txt(e.get("m", ""))))
                if e.get("s"):
                    L.append("\\sub{%s}{%s}\n" % (txt(e["s"][0]), txt(e["s"][1])))
                if e.get("b"):
                    L.append("\\begin{itemize}\n" + "".join("\\item %s\n" % txt(b) for b in e["b"]) + "\\end{itemize}\n")
        elif kind == "bullets":
            L.append("\\begin{itemize}\n" + "".join("\\item %s\n" % txt(b) for b in sec["items"]) + "\\end{itemize}\n")
        elif kind == "lines":
            for k, v in sec["items"]:
                L.append("\\textbf{%s:} %s\\\\\n" % (esc(k), txt(v)))
    L.append("\\end{document}\n")
    return "".join(L)


def main():
    for lang in ("ES", "EN"):
        name = "CV_Mario_Marroquin_%s" % lang
        tex = OUT / (name + ".tex")
        tex.write_text(build(lang), encoding="utf-8")
        for _ in range(2):
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex.name],
                               cwd=OUT, capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout[-1500:])
                sys.exit("Falló pdflatex en " + name)
        for ext in ("aux", "log", "out"):
            (OUT / (name + "." + ext)).unlink(missing_ok=True)
        shutil.copy(OUT / (name + ".pdf"), ROOT / "assets" / "cv" / (name + ".pdf"))
        (OUT / (name + ".pdf")).unlink()
        print("OK", name)


if __name__ == "__main__":
    main()
