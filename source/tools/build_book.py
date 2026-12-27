"""Assemble the strict-rendered drafts into the Evidence Press book: print HTML (WeasyPrint PDF) and EPUB.

Usage: python3.14 -I tools/build_book.py OUTDIR [--proof "Proof for review, 22 December 2026"] [--doi 10.5281/zenodo.N]

Inputs are the strict renders in drafts/ (every sentence through gate G1-G6) and corpus/registry.json.
The index comes from prose/index.txt (see tools/book_index.py); its page numbers are read off the laid-out book.
Nothing in the text is changed: footnote locators for one source are only merged ("PDF pp. 19, 20"),
straight quotation marks in notes, front matter and the source list are printed curly, and a source list
is generated from the registry for every work the footnotes cite.
"""
import json, pathlib, re, subprocess, sys, html, shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from house import curly
from book_index import Index, STEM
OUT = pathlib.Path(sys.argv[1]).resolve()
PROOF = sys.argv[sys.argv.index("--proof") + 1] if "--proof" in sys.argv else ""
DOI = sys.argv[sys.argv.index("--doi") + 1] if "--doi" in sys.argv else ""
REPO = "https://github.com/ipitchford/stones-turned"
PENDING_OK, PENDING = "--pending-ok" in sys.argv, {}
if PENDING_OK and "second" not in PROOF:
    sys.exit("--pending-ok needs a --proof line saying that a second check is still to come")
TITLE = "Stones Turned"
SUBTITLE = "England’s growth policy since <em>No Stone Unturned</em>, and a strategy that can be tested"
SUBTITLE_TXT = "England's growth policy since No Stone Unturned, and a strategy that can be tested"
DATE = "December 2026"

PARTS = [
    ("", "", ["summary"]),
    ("Part I", "The record since 2012", ["ch1_question", "ch2_money", "ch3_places", "ch4_centre", "ch5_firms",
                                          "ch6_big_decisions", "ch7_skills", "synth_part1"]),
    ("Part II", "A strategy for growth", ["ch8_what_to_do", "ch9_places_finance", "ch10_firms", "ch11_infrastructure",
                                          "ch12_skills", "ch13_innovation", "ch14_centre"]),
    ("Annexes", "", ["annexA_scorecard", "annexB_methods", "annexC_models", "abbreviations"]),
]

reg = json.loads((ROOT / "corpus/registry.json").read_text())["sources"]
by_cite = {f"{s['title']} ({s.get('year')})": s for s in reg}
CITE = re.compile("|".join(re.escape(t) for t in sorted(by_cite, key=len, reverse=True)))


def linked(note):
    """Each work named in a note links to its entry in the source list."""
    return CITE.sub(lambda m: f"[{m.group(0)}](#source-{by_cite[m.group(0)]['id']})", note)


def merge_locators(note):
    """'T, PDF p. 20; T, PDF p. 19' -> 'T, PDF pp. 19, 20' (order of first mention kept, pages sorted)."""
    groups, order, other = {}, [], []
    for item in [x.strip() for x in note.rstrip(".").split("; ")]:
        m = re.fullmatch(r"(.*), PDF p\. (\d+)", item)
        if m:
            k = m.group(1)
            if k not in groups:
                groups[k] = []; order.append(("pdf", k))
            groups[k].append(int(m.group(2)))
        elif ("o", item) not in order:
            order.append(("o", item))
    out = []
    for kind, k in order:
        if kind == "o":
            out.append(k)
        else:
            ps = sorted(set(groups[k]))
            out.append(f"{k}, PDF p. {ps[0]}" if len(ps) == 1 else f"{k}, PDF pp. {', '.join(map(str, ps))}")
    return "; ".join(out) + "."


def load(name):
    text = (ROOT / "drafts" / f"{name}.md").read_text()
    if PENDING_OK:  # an interim proof: --pending-ok takes the marks out of the text and counts them; the proof line must say so
        PENDING.setdefault(name, len(re.findall(r" ⟨[^⟩]*check pending⟩", text)))
        text = re.sub(r" ⟨[^⟩]*check pending⟩", "", text)
    if re.search(r"check pending|\{[A-Z][A-Z0-9]*-[0-9]|\[\[A", text):
        sys.exit(f"{name}: unrendered or pending marker; rebuild the strict render first")
    body, notes = [], {}
    for line in text.splitlines():
        m = re.match(r"\[\^(\d+)\]: (.*)$", line)
        if m:
            notes[m.group(1)] = merge_locators(m.group(2))
        else:
            body.append(line)
    body = "\n".join(body).rstrip()
    body = re.sub(r"\n---\s*$", "", body)  # the separator render.py puts before the notes
    lines = body.split("\n")
    for i, line in enumerate(lines):  # a run of identical notes to one of the report's own analyses in a paragraph: keep the last
        ks = re.findall(r"\[\^(\d+)\]", line)
        for x, y in zip(ks, ks[1:]):
            if notes[x] == notes[y] and re.match(r"This report.s analysis", notes[x]):
                line = line.replace(f"[^{x}]", ""); notes.pop(x)
        lines[i] = line
    return "\n".join(lines), notes


def check_abbreviations():
    """Stop the build if the text uses an abbreviation the list does not define, or the list defines one not used."""
    listed = set(re.findall(r"^\| ([^|]+?) \|", (ROOT / "drafts/abbreviations.md").read_text(), re.M)) - {"Abbreviation"}
    # names that are not abbreviations of anything the reader needs, or are universally known
    known = {"UK", "US", "HM", "KC", "No.10", "COVID", "SQW", "ENABLE", "ID", "II", "GOV", "GPT", "PDF", "ISBN", "DOI"}
    used = {}
    for _, _, names in PARTS:
        for n in names:
            if n == "abbreviations":
                continue
            body = re.sub(r"\[\^\d+\]|`[^`]*`|https?://\S+", "", load(n)[0])
            for m in re.finditer(r"\bSI Funds\b|\be-PIMS\b|\b(?:[A-Z]{2,}s?|[A-Z]&[A-Z]|[A-Z][a-z]?[A-Z]{2,}|DfE|DfT|IfG|Defra|Ofgem|Ofsted)\b", body):
                w = m.group(0)
                used.setdefault(w[:-1] if w.endswith("s") and w[:-1].isupper() else w, n)
    undefined = {w: n for w, n in used.items() if w not in listed | known}
    unused = listed - set(used)
    if undefined or unused:
        sys.exit(f"abbreviations: undefined {undefined}; listed but unused {sorted(unused)}")


cited = set()
INDEX, PAGE = None, {}  # the index, and the page on which each of its marks falls

# {figure:NAME | caption | description for readers who cannot see it} on a line of its own; {figref:NAME} in running text
FIGURE = re.compile(r"^\{figure:(\w+) \| ([^|}]+) \| ([^|}]+)\}\s*$", re.M)


def figure_numbers():
    order = [m.group(1) for _, _, names in PARTS for n in names if n != "abbreviations" for m in FIGURE.finditer((ROOT / "drafts" / f"{n}.md").read_text())]
    if len(order) != len(set(order)):
        sys.exit(f"a figure is used twice: {order}")
    return {n: i for i, n in enumerate(order, 1)}


def place_figures(body, mode):
    num = figure_numbers()

    def fig(m):
        n, cap, alt = m.groups()
        src = f"figures/{n}.svg" if mode == "print" else str(ROOT / "figures" / f"{n}.png")
        alt = alt.strip().replace("[", "(").replace("]", ")")
        return f"::: {{.figure #fig-{n}}}\n**Figure {num[n]}.** {cap.strip()}\n\n![{alt}]({src})\n:::"
    body = FIGURE.sub(fig, body)
    body = re.sub(r"\{figref:(\w+)\}", lambda m: f"Figure {num[m.group(1)]}", body)
    if left := re.findall(r"\{fig[^}]*\}?", body):
        sys.exit(f"figure marker not understood: {left[:2]}")
    return body



def chapter_md(name, mode):
    """mode 'print': notes become inline spans (CSS float: footnote); 'epub': pandoc notes with unique labels."""
    body, notes = load(name)
    if name in INDEX.bodies:
        body = INDEX.marked(name)
    for n in notes.values():
        for t in by_cite:
            if t in n:
                cited.add(t)

    def ref(m):
        n = m.group(1)
        if mode == "print":
            return f'<span class="fn">{curly(linked(notes[n]))}</span>'
        return f"[^{name}-{n}]"
    body = re.sub(r"\[\^(\d+)\]", ref, place_figures(body, mode))
    if mode == "epub" and notes:
        body += "\n\n" + "\n".join(f"[^{name}-{n}]: {curly(linked(t))}" for n, t in notes.items())
    return body


def sort_key(t):
    return re.sub(r"^(The|A|An) ", "", t).lower()


def sources_md():
    lines = ["# Sources", "",
             "Every work cited in the notes, listed by the title used there. Each note links to its entry in this "
             "list, and each entry gives the address of the work itself. Page references in the notes are to "
             "the page of the PDF file as held, which can differ from the page number printed on the document. Web "
             "pages have no page numbers, so for them the notes give the heading of the section cited.", ""]
    for t in sorted(cited, key=sort_key):
        s = by_cite[t]
        if not s.get("url"):
            sys.exit(f"source list: no address for {s['id']} {s['title']}")
        a, p = s.get("authors") or "", s.get("publisher") or ""
        out = (f"{a}. " if a and a != p else "") + f"*{s['title']}* ({s.get('year')}). {p}."
        if s.get("pages_read"):
            out += f" Read in part: PDF pp. {s['pages_read'].replace('-', '–').replace(',', ', ')}."
        elif s.get("read_note"):
            out += f" {s['read_note']}"
        doi, urls = s.get("doi"), [s["url"]] + s.get("also", [])
        out += "".join(f" <{u}>" for u in urls if not (doi and u == f"https://doi.org/{doi}"))
        if doi:
            out += f" DOI: <https://doi.org/{doi}>"
        if s.get("later"):
            out += f". {s['later'].get('label', 'Later published in the')} {s['later']['where']}: <https://doi.org/{s['later']['doi']}>"
        lines.append(curly(f"- []{{#source-{s['id']}}}" + out.replace("..", ".").replace("). .", ").")))
    return "\n".join(lines)


def front_md():
    proof = f"\n\n**{PROOF}.**" if PROOF else ""
    cite = f"""

Cite as: Anonymous (2026). *{TITLE}: {SUBTITLE_TXT}*. Evidence Press.
<https://doi.org/{DOI}>

The record behind each sentence, the data and the code for the analyses are at <{REPO}>.""" if DOI else ""
    return curly(f"""Published by Evidence Press, {DATE}, as part of its Policy Identification Observatory. Author: Anonymous.

This work is dedicated to the public domain under CC0 1.0 Universal. It may be copied, adapted and
reused for any purpose without permission. Quoted material from cited sources remains subject to its
own terms.

The report was researched, written and checked with artificial intelligence, and no outside expert has
reviewed it. Annex B explains how it was made and what the checks can and cannot show. The full text of the
tests for each recommendation is published separately as *Stones Turned: the tests in full*.{cite}{proof}""")


def assemble(mode):
    parts = []
    for label, sub, names in PARTS:
        if not label:
            pass
        elif mode == "print":
            parts.append(f'<div class="part-title"><p class="part-label">{label}</p>'
                         + (f'<p class="part-sub">{sub}</p>' if sub else "") + "</div>")
        else:
            parts.append(f"# {label}{': ' + sub if sub else ''} {{.part}}")
        for n in names:
            md = chapter_md(n, mode)
            parts.append(md)
    parts.append(sources_md())
    parts.append(INDEX.markdown(PAGE, mode))
    return "\n\n".join(parts) + "\n"


def pandoc(md, *args):
    r = subprocess.run(["pandoc", "-f", "markdown+pipe_tables-implicit_figures-smart", *args],
                       input=md, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    return r.stdout


def build_print():
    md = assemble("print")
    body = pandoc(md, "-t", "html5", "--section-divs", "--wrap=none")
    # chapter sections: level-1 headings open a new chapter (footnote counter resets in CSS)
    front = pandoc(front_md(), "-t", "html5", "--wrap=none")
    css = (ROOT / "tools/book_print.css").read_text()
    body = re.sub(r"<colgroup>.*?</colgroup>", "", body, flags=re.S)  # pandoc's equal widths; let the layout size columns
    toc_html = []
    for chunk in re.split(r'(<div class="part-title">.*?</div>)', body, flags=re.S):
        pm = re.match(r'<div class="part-title">\s*<p class="part-label">(.*?)</p>\s*(?:<p class="part-sub">(.*?)</p>)?', chunk, flags=re.S)
        if pm:
            toc_html.append(f'<li class="toc-part">{pm.group(1).strip()}{("&emsp;" + pm.group(2)) if pm.group(2) else ""}</li>')
            continue
        for m in re.finditer(r'<section id="([^"]+)" class="level1[^"]*">\s*<h1>(.*?)</h1>', chunk):
            toc_html.append(f'<li><a href="#{m.group(1)}">{m.group(2)}</a></li>')
    doc = f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><title>{TITLE}</title>
<meta name="author" content="Anonymous"><meta name="description" content="{html.escape(SUBTITLE_TXT)}">
<style>{css}</style></head><body>
<section class="cover"><p class="press">Evidence Press</p><p class="series">Policy Identification Observatory</p><h1 class="book-title">{TITLE}</h1>
<p class="book-sub">{SUBTITLE}</p><p class="book-date">{DATE}</p></section>
<section class="colophon">{front}</section>
<nav class="toc"><h2>Contents</h2><ol>{''.join(toc_html)}</ol></nav>
{body}</body></html>"""
    (OUT / "print.html").write_text(doc)
    if figure_numbers():
        (OUT / "figures").mkdir(exist_ok=True)
        for n in figure_numbers():
            shutil.copy(ROOT / "figures" / f"{n}.svg", OUT / "figures" / f"{n}.svg")
    shutil.copytree(ROOT / "tools/fonts", OUT / "fonts", dirs_exist_ok=True) if (ROOT / "tools/fonts").exists() else None
    return OUT / "print.html"


def build_epub(cover):
    md = assemble("epub")
    meta = f"""---
title: "{TITLE}"
subtitle: "{SUBTITLE_TXT}"
author: Anonymous
publisher: Evidence Press
date: 2026-12
lang: en-GB
rights: CC0 1.0 Universal (public domain dedication)
---

# About this report {{.unnumbered}}

{front_md()}

"""
    src = OUT / "book.epub.md"
    src.write_text(meta + md)
    args = ["pandoc", str(src), "-f", "markdown+pipe_tables-implicit_figures-smart", "-t", "epub3",
            "--toc", "--toc-depth=1", "--split-level=1", "--css", str(ROOT / "tools/book_epub.css"),
            "-o", str(OUT / "stones-turned.epub")]
    for f in sorted((ROOT / "tools/fonts").glob("*.otf")) if (ROOT / "tools/fonts").exists() else []:
        args += ["--epub-embed-font", str(f)]
    if cover:
        args += ["--epub-cover-image", cover]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    return OUT / "stones-turned.epub"


if __name__ == "__main__":
    check_abbreviations()
    OUT.mkdir(parents=True, exist_ok=True)
    INDEX = Index({n: load(n)[0] for n in STEM.values()})
    PAGE = dict.fromkeys(INDEX.targets(), 1)
    from weasyprint import HTML
    for attempt in range(3):  # lay the book out, read off the pages, print them; the index comes last, so nothing before it moves
        p = build_print()
        laid = HTML(filename=str(p)).render()
        found = {a: n for n, pg in enumerate(laid.pages, 1) for a in pg.anchors if a in PAGE}
        if missing := set(PAGE) - set(found):
            sys.exit(f"index: marks lost in the layout: {sorted(missing)[:5]}")
        if found == PAGE:
            break
        PAGE = found
    else:
        sys.exit("index: the pages do not settle")
    laid.write_pdf(OUT / "stones-turned.pdf")
    cover = sys.argv[sys.argv.index("--cover") + 1] if "--cover" in sys.argv else None
    e = build_epub(cover)
    print(p, e, len(cited), "cited works;", len(INDEX.entries), "index headings,", len(PAGE), "marks",  f"; sentences awaiting a check: {sum(PENDING.values())} {PENDING}" if PENDING_OK else "")
