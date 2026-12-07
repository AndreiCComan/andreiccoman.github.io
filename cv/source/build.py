#!/usr/bin/env python3
"""Generate the public HTML CV and the editable LaTeX export from cv.json."""
from html import escape
import json
from pathlib import Path
import subprocess
import sys
import tempfile

src = Path(__file__).resolve().parent
out = src.parent
d = json.loads((src / "cv.json").read_text(encoding="utf-8"))

def tx(s):
    conversions = {
        "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
        "{": r"\{", "}": r"\}", "\\": r"\textbackslash{}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
        "’": "'", "–": "--", "·": r"\textperiodcentered{}",
    }
    return "".join(conversions.get(ch, ch) for ch in s)

def tlinks(links):
    return r" \quad ".join(r"\href{" + tx(url) + r"}{\underline{" + tx(label) + "}}" for label,url in links)

def hlinks(links):
    return " ".join(f'<a href="{escape(url, quote=True)}">{escape(label)}</a>' for label,url in links)

def tentry(e):
    parts = [r"\CVentry{" + "}{".join(map(tx, [e["title"],e["org"]," | ".join(filter(None,[e["location"],e["dates"]]))])) + "}"]
    parts += [r"\CVdetail{" + tx(b) + "}" for b in e["bullets"]]
    if e.get("links"):
        parts.extend(r"\CVlinks{" + tlinks([link]) + "}" for link in e["links"])
    return "\n".join(parts)

def hentry(e):
    title = escape(e["title"])
    org = escape(e["org"])
    dates = escape(" | ".join(filter(None,[e["location"],e["dates"]])))
    details = "".join(f"<p>{escape(b)}</p>" for b in e["bullets"])
    l = "".join(f'<p class="sources">{hlinks([link])}</p>' for link in e.get("links", []))
    return f"<article><h3>{title}</h3><p class='meta'><strong>{org}</strong> | {dates}</p>{details}{l}</article>"

def tsection(label, content):
    return r"\section*{" + tx(label) + "}\n" + "\n".join(content) + "\n"

def hsection(label, content):
    return f"<section><h2>{escape(label)}</h2>{''.join(content)}</section>"

def tlines(pairs):
    return [r"\CVline{" + tx(label) + "}{" + tx(s) + "}" for label,s in pairs]

def hlines(pairs):
    return [f"<p><strong>{escape(label)}:</strong> {escape(s)}</p>" for label,s in pairs]

tex = r"""% Generated from cv.json. Run python3 build.py --pdf to regenerate.
\pdfoutput=1
\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage{lmodern,graphicx}
\renewcommand{\familydefault}{\sfdefault}
\linespread{1.04}
\usepackage[a4paper,top=15mm,bottom=15mm,left=20mm,right=20mm]{geometry}
\usepackage{xcolor}
\usepackage{titlesec}
\usepackage[colorlinks=true,linkcolor=linkink,urlcolor=linkink,
  pdftitle={Andrei C. Coman - Curriculum Vitae},pdfauthor={Andrei C. Coman},
  pdfsubject={Applied Scientist - LLM and AI Agent Evaluation}]{hyperref}
\input{glyphtounicode}
\pdfgentounicode=1
\pdfmapfile{+lm.map}
\definecolor{ink}{HTML}{242424}
\definecolor{muted}{HTML}{535353}
\definecolor{accent}{HTML}{333331}
\definecolor{linkink}{HTML}{344F70}
\definecolor{brandrule}{HTML}{A39D94}
\pagestyle{plain}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}
\titleformat{\section}{\large\bfseries\color{accent}}{}{0pt}{}[\vspace{2pt}{\color{brandrule}\titlerule[0.65pt]}]
\titlespacing*{\section}{0pt}{11pt}{5pt}
\newcommand{\CVentry}[3]{\par\addvspace{9pt}\textbf{#1}\par\nopagebreak
  {\small\color{muted}\textbf{#2}\enspace\textbar\enspace #3\par}\nopagebreak}
\newcommand{\CVdetail}[1]{\par\addvspace{2pt}#1\par}
\newcommand{\CVlinks}[1]{\par\addvspace{2pt}{\small #1\par}}
\newcommand{\CVline}[2]{\par\addvspace{3pt}\textbf{#1:} #2\par}
\newcommand{\CVskill}[2]{\par\addvspace{3pt}\noindent
  \begin{minipage}[t]{37mm}\raggedright\textbf{#1}\end{minipage}%
  \begin{minipage}[t]{\dimexpr\linewidth-37mm\relax}\raggedright #2\end{minipage}\par}
\begin{document}
\color{ink}

\setlength{\emergencystretch}{1.6em}
"""
tex += r"\noindent\begin{minipage}[t]{\dimexpr\linewidth-39mm\relax}\vspace{0pt}" + "\n"
tex += r"{\fontsize{29}{32}\selectfont\bfseries " + tx(d["name"]) + r"\par}" + "\n"
tex += r"\vspace{4pt}{\large\color{accent}" + tx(d["headline"]) + r"\par}" + "\n"
tex += r"\vspace{5pt}{\small " + tx(d["location"]) + r"\par " + tx(d["authorisation"]) + r"\par}" + "\n"
tex += r"\vspace{4pt}{\small " + tlinks(d["profiles"]) + r"\par}" + "\n"
tex += r"\end{minipage}\hfill\begin{minipage}[t]{33mm}\vspace{0pt}\includegraphics[width=33mm]{../../img/andrei.jpg}\end{minipage}" + "\n"
tex += r"\par\vspace{8pt}" + (r"\par\vspace{4pt}" + "\n").join(map(tx,d["bio"])) + r"\par" + "\n"
tex += tsection("Professional Experience", map(tentry,d["experience"]))
tex += r"\newpage" + "\n"
tex += r"{\Large\bfseries " + tx(d["name"]) + r"\par}" + "\n"
tex += tsection("Professional Experience (continued)", map(tentry, [*d["continued"],*d["earlier"]]))
tex += r"\newpage" + "\n"
tex += r"{\Large\bfseries " + tx(d["name"]) + r"\par}" + "\n"
tex += tsection("Education", map(tentry,d["education"]))
tex += tsection("Teaching", map(tentry,d["teaching"]))
tex += tsection("Research Service", tlines(d["service"]))
tex += tsection("Technical Skills", ["{"+r"\small\raggedright" + "\n" + "\n".join(r"\CVskill{" + tx(label) + "}{" + tx(value).replace("Agent2Agent (A2A)", "Agent2Agent~(A2A)") + "}" for label,value in d["skills"]) + "\n}"])
tex += tsection("Languages", [tx(d["languages"]) + r"\par"])
tex += r"\end{document}" + "\n"
(src / "andrei-c-coman-cv.tex").write_text(tex, encoding="utf-8")

css = """
:root { color-scheme:light dark; --bg:#fff; --ink:#252423; --muted:#56534e; --accent:#333331; --link:#344f70; --rule:#a39d94; }
@media(prefers-color-scheme:dark){:root{--bg:#22211f;--ink:#f5f2ed;--muted:#cbc5bc;--accent:#f2eee8;--link:#c3d5ed;--rule:#827c73;}}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:1rem/1.55 var(--cv-sans, system-ui, sans-serif)}
main{width:min(46rem,calc(100% - 2.5rem));margin:auto;padding:2.25rem 0 4rem}
h1,h2{letter-spacing:-.022em}h1{font-size:clamp(2.2rem,7vw,3.4rem);line-height:1.1;margin:.8rem 0 .5rem}
h2{font-size:1.55rem;color:var(--accent);line-height:1.18;border-bottom:1px solid var(--rule);padding-bottom:.35rem;margin:1.75rem 0 .65rem}
h3{font-size:1.08rem;margin:0}p{margin:.35rem 0}.intro{display:grid;grid-template-columns:minmax(0,1fr) 6.5rem;gap:1rem;align-items:start;margin-top:1.15rem}.portrait{width:100%;height:auto;display:block;border-radius:.35rem}.authorisation{font-size:.91rem;color:var(--muted)}@media(max-width:420px){.intro{grid-template-columns:minmax(0,1fr) 4.4rem;gap:.7rem}.intro h1{font-size:1.8rem}}
article{margin:.8rem 0 1.1rem}article ul{padding-inline-start:1.2rem;margin:.33rem 0}li+li{margin-top:.25rem}
.meta,.sources{font-size:.9rem}.meta{color:var(--muted)}
.headline{color:var(--accent);font-weight:650}header .summary{margin:1.05rem 0;max-width:68ch}header .summary p+p{margin-top:.65rem}.intro h1{margin:0 0 .35rem}.sources a+a{margin-inline-start:.9rem}
nav[aria-label="Profiles"]{display:flex;gap:.3rem .9rem;flex-wrap:wrap;margin:.5rem 0}
article p:not(.meta):not(.sources), header .summary p{text-align:justify;hyphens:auto}
.skills{margin:.6rem 0}.skills div{display:grid;grid-template-columns:10.25rem minmax(0,1fr);gap:0 .85rem;margin:.55rem 0}.skills dt{font-weight:650}.skills dd{margin:0}
@media(max-width:540px){.skills div{grid-template-columns:minmax(0,1fr);margin:.75rem 0}}
a{color:var(--link);text-decoration:underline;text-decoration-thickness:.07em;text-underline-offset:.17em}a:focus-visible{outline:2px solid currentColor;outline-offset:3px}
"""
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CV | {escape(d["name"])}</title>
<meta name="description" content="{escape(" ".join(d["bio"]),quote=True)}">
<link rel="canonical" href="https://andreiccoman.github.io/cv/">
<link rel="stylesheet" href="../fonts/latin-modern.css?v=2">
<style>{css}</style>
</head><body><main>
<header><a href="../">← Home</a><div class="intro"><div><h1>{escape(d["name"])}</h1>
<p class="headline">{escape(d["headline"])}</p>
<p>{escape(d["location"])}</p><p class="authorisation">{escape(d["authorisation"])}</p></div>
<img class="portrait" src="../img/andrei.jpg" width="3777" height="3777" alt="Portrait of {escape(d["name"], quote=True)}"></div>
<nav aria-label="Profiles"><a href="andrei-c-coman-cv.pdf" download>Download CV (PDF)</a>
{"".join(f'<a href="{escape(u,quote=True)}" target="_blank" rel="noopener">{escape(n)}</a>' for n,u in d["profiles"] if n != "Website")}</nav>
<div class="summary">{"".join(f"<p>{escape(p)}</p>" for p in d["bio"])}</div></header>
{hsection("Professional Experience", map(hentry,[*d["experience"],*d["continued"],*d["earlier"]]))}
{hsection("Education", map(hentry,d["education"]))}
{hsection("Teaching", map(hentry,d["teaching"]))}
{hsection("Research Service", hlines(d["service"]))}
{hsection("Technical Skills", ['<dl class="skills">' + ''.join(f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>' for label,value in d["skills"]) + '</dl>'])}
{hsection("Languages", [f'<p>{escape(d["languages"])}</p>'])}
</main></body></html>
"""
(out / "index.html").write_text(page, encoding="utf-8")

if "--pdf" in sys.argv:
    with tempfile.TemporaryDirectory() as tmp:
        filename = "andrei-c-coman-cv"
        for _ in range(2):
            subprocess.run(
                ["pdflatex", "-no-shell-escape", "-interaction=nonstopmode",
                 "-halt-on-error", "-output-directory", tmp, src / (filename + ".tex")],
                cwd=src, check=True,
            )
        (out / (filename + ".pdf")).write_bytes((Path(tmp) / (filename + ".pdf")).read_bytes())
