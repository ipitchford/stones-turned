"""Lay out drafts/tests_in_full.md as a PDF in the report's house style.

Usage: python3.14 -I tools/build_tests_pdf.py OUTDIR [--proof "Proof for review, 23 December 2026"]
"""
import pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from house import curly
OUT = pathlib.Path(sys.argv[1]).resolve()
PROOF = sys.argv[sys.argv.index("--proof") + 1] if "--proof" in sys.argv else ""
DOI = sys.argv[sys.argv.index("--doi") + 1] if "--doi" in sys.argv else ""
OUT.mkdir(parents=True, exist_ok=True)
title, body = (ROOT / "drafts/tests_in_full.md").read_text().split("\n", 1)
assert title == "# Stones Turned: the tests in full", title
r = subprocess.run(["pandoc", "-f", "markdown-implicit_figures-smart", "-t", "html5", "--wrap=none", "--section-divs"],
                   input=curly(body), capture_output=True, text=True)
if r.returncode:
    sys.exit(r.stderr)
toc = "".join(f'<li><a href="#{i}">{h}</a></li>' for i, h in re.findall(r'<section id="([^"]+)" class="level1[^"]*">\s*<h1>(.*?)</h1>', r.stdout))
css = (ROOT / "tools/book_print.css").read_text() + "\n.intro { page-break-before: always; } .intro > section > h2:first-child { margin-top: 4mm; }\n"
# everything before the first chapter heading is the introduction
m = re.search(r'<section id="[^"]+" class="level1', r.stdout)
intro, rest = r.stdout[:m.start()], r.stdout[m.start():]
(OUT / "tests.html").write_text(f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>Stones Turned: the tests in full</title>
<meta name="author" content="Anonymous"><style>{css}</style></head><body>
<section class="cover"><p class="press">Evidence Press</p><p class="series">Policy Identification Observatory</p><h1 class="book-title" style="font-size:36pt">Stones Turned</h1>
<p class="book-sub">The tests in full: how to tell whether each of the report’s 35 recommendations was carried out, and whether it worked</p><p class="book-date">December 2026</p></section>
<section class="colophon"><p>Published by Evidence Press, December 2026, as part of its Policy Identification Observatory, with the report <em>Stones Turned: England’s growth policy since No Stone Unturned, and a strategy that can be tested</em>. Author: Anonymous. Dedicated to the public domain under CC0 1.0 Universal.{f' <a href="https://doi.org/{DOI}">https://doi.org/{DOI}</a>' if DOI else ""}</p>
<p>Written with artificial intelligence. No outside expert has reviewed it.</p>{f"<p><strong>{PROOF}.</strong></p>" if PROOF else ""}</section>
<nav class="toc"><h2>Contents</h2><ol>{toc}</ol></nav>
<section class="intro">{intro}</section>
{rest}</body></html>""")
shutil.copytree(ROOT / "tools/fonts", OUT / "fonts", dirs_exist_ok=True)
print(OUT / "tests.html", len(re.findall(r"<h2>Recommendation", rest)), "recommendations")
