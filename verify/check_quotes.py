#!/usr/bin/env python3
"""Check the quotations against the sources themselves. Needs PyMuPDF (pip install pymupdf) and copies of the sources.

    python3 verify/check_quotes.py DIR      DIR holds the PDFs, named by source number: S0079.pdf and so on

The sources are not included here, because most of them belong to others. evidence/sources.json gives the address of
each one and the SHA-256 of the file that was read. For every PDF found in DIR this script takes out the text, divides
it into sentences by the rule used for the report, and looks for each quotation in the sentence that the record names.
Sources held as web pages are listed as not checked: they have no file that can be compared.
"""
import hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ABBR = r"(?:e\.g|i\.e|etc|para|paras|fig|figs|no|nos|vol|cf|vs|approx|c|mr|mrs|ms|dr|prof|st|co|ltd|plc|inc|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec|op|cit|ibid|al|ed|eds|pp|p|hc|cm|cmnd)"
BOUNDARY = re.compile(r"(?<=[.!?])([\"'’”)\]]*)\s+(?=[\"'‘“(\[]?[A-Z0-9£•–-])")

def split_sentences(s):
    out, start = [], 0
    for m in BOUNDARY.finditer(s):
        end = m.start() + len(m.group(1))
        before = s[start:end]
        tail = re.search(r"(\S+)$", before)
        tok = tail.group(1).lower().rstrip(".") if tail else ""
        if re.fullmatch(ABBR, tok) or re.fullmatch(r"[a-z]", tok) or re.fullmatch(r"\d+(\.\d+)*", tok) and before.endswith(tok + "."):
            # abbreviation, single initial, or a numbered paragraph like "2.17." -> not a boundary
            continue
        out.append(s[start:end].strip())
        start = m.end()
    out.append(s[start:].strip())
    return [x for x in out if x]

def units_for_page(text):
    blocks = re.split(r"\n\s*\n", text)
    units = []
    for b in blocks:
        lines = [l.strip() for l in b.split("\n") if l.strip()]
        if not lines:
            continue
        # join wrapped prose: a line that does not end with terminal punctuation continues into the next one,
        # unless both are short (likely a list of labels / table cells)
        merged, cur = [], ""
        for l in lines:
            if not cur:
                cur = l
                continue
            prose_like = len(cur) > 45 or len(l) > 45 or l[:1].islower()
            if prose_like and not l.startswith("•") and not re.search(r"[.!?:;]['’”\")]*$", cur):
                cur = (cur[:-1] + l) if re.search(r"\w-$", cur) and l[:1].islower() else (cur + " " + l)
            else:
                merged.append(cur)
                cur = l
        if cur:
            merged.append(cur)
        for m in merged:
            for s in split_sentences(m):
                kind = "sent" if (len(s) >= 40 and re.search(r"[.!?:;]['’”\")]*$", s)) or len(s.split()) >= 12 else "frag"
                units.append((kind, s))
    return units


def norm(s):
    s = (s or "").replace("\u2011", "-").replace("\u2010", "-").replace("\u2019", "'").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip().lower()


def sentences(pdf, sid):
    import fitz
    return {f"{sid}:p{n:03d}:{i:03d}": s for n, page in enumerate(fitz.open(pdf), 1)
            for i, (_, s) in enumerate(units_for_page(page.get_text("text")), 1)}


def found(e, text):
    """True if the quotation is in this sentence: compared directly, or by its fingerprint where it is not printed."""
    t = norm(text)
    if "quote" in e:
        return norm(e["quote"]) in t
    n, want = e["quote_words"], e["quote_sha256"]
    starts = [m.start() for m in re.finditer(r"(?<!\w)\S|(?<=[^\w\s])\w|(?<=\d)[^\W\d]", t)]
    for a in starts:   # the quotation may start after a bracket, a quotation mark or a note number, and end before a stop
        b, k = a, 0
        for m in re.finditer(r"\S+", t[a:]):
            k += 1
            if k == n:
                w = a + m.start(); b = a + m.end()
                if any(hashlib.sha256(t[a:c].encode()).hexdigest() == want for c in range(w + 1, b + 1)):
                    return True
                break
    return False


def one(job):
    """Check one source: (found, not found, found in the wrong place)."""
    sid, pdf, items = job
    L = sentences(pdf, sid); keys = list(L)
    lost = [e["at"] for e in items if e["at"] not in L or not found(e, L[e["at"]])]
    # the test of the test: the same quotations must not be found in the next sentence but five
    long = [e for e in items if e["at"] in L and e.get("quote_words", len(e.get("quote", "").split())) > 5][:5]
    wrong = [e["at"] for e in long if found(e, L[keys[(keys.index(e["at"]) + 5) % len(keys)]])]
    return len(items) - len(lost), lost, wrong, len(long)


def main(folder):
    from concurrent.futures import ProcessPoolExecutor
    folder = pathlib.Path(folder)
    src = {s["id"]: s for s in json.loads((ROOT / "evidence/sources.json").read_text())}
    cited = {}
    for l in (ROOT / "evidence/statements.jsonl").read_text().splitlines():
        for e in json.loads(l).get("evidence", []):
            cited.setdefault(e["at"][:5], {})[(e["at"], e.get("quote") or e["quote_sha256"])] = e
    here = {sid: folder / f"{sid}.pdf" for sid in cited if src[sid]["kind"] == "pdf" and (folder / f"{sid}.pdf").exists()}
    other = [sid for sid, p in sorted(here.items()) if hashlib.sha256(p.read_bytes()).hexdigest() != src[sid].get("sha256_of_file_read")]
    with ProcessPoolExecutor(4) as pool:
        done = list(pool.map(one, [(sid, str(p), list(cited[sid].values())) for sid, p in sorted(here.items())]))
    good, lost, wrong = sum(d[0] for d in done), [x for d in done for x in d[1]], [x for d in done for x in d[2]]
    absent = sorted(set(cited) - set(here))
    print(f"{good} quotations from {len(here)} sources found where the record says; {len(lost)} not found {lost}")
    print(f"{sum(d[3] for d in done)} looked for five sentences further on, where they should not be: {len(wrong)} found {wrong}")
    print(f"not checked, no PDF here: {len(absent)} sources {absent}")
    if other:
        print(f"a different file from the one read (publishers replace files): {other}")
    return 1 if lost or wrong or not good else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
