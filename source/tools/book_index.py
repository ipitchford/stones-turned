"""The index of the report. Entries are written by hand in prose/index.txt; page numbers are never typed.

A locator names a chapter and the first few words of a passage. The build finds those words (they must occur exactly
once in the chapter), marks the first of them, lays the book out, and prints the page on which the mark falls. If the
wording changes, the build stops until the entry is corrected.
A locator that starts a paragraph covers the paragraph; one that starts inside a paragraph, or has ! before its words, covers
the sentence. Two more marks go on the twelfth word and twelve words from the end, so a page that holds fewer than twelve
words of a passage is not given for it.

prose/index.txt, one entry a line:
  heading = LOCATORS             a heading with its own page numbers (LOCATORS may be left out if it has subheadings)
    - subheading = LOCATORS      indented, under the heading above
    >> heading; heading          'see also', after the subheadings
  heading -> heading; heading    'see'
LOCATORS, separated by ' ; ':
  12:Since April 2017 employers            one passage (S summary, 1-14 chapters, P summary of Part I, A B C annexes)
  12:Since April 2017 .. The levy may      from the first passage to the second
  9:!The Single Regeneration Budget        the sentence only, although it starts a paragraph
  fig:luf                                  a figure
  R12.6                                    the whole of a recommendation (its pages are printed in bold)
  WHO:HM Treasury|Treasury                 every recommendation whose 'Who acts' line matches, with its number
Headings and subheadings are put in alphabetical order by the build (a leading 'of', 'for' or the like is ignored in a
subheading). *italic* may be used in a heading for the title of a publication.
"""
import pathlib, re, sys, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
STEM = {"S": "summary", "1": "ch1_question", "2": "ch2_money", "3": "ch3_places", "4": "ch4_centre", "5": "ch5_firms",
        "6": "ch6_big_decisions", "7": "ch7_skills", "P": "synth_part1", "8": "ch8_what_to_do", "9": "ch9_places_finance",
        "10": "ch10_firms", "11": "ch11_infrastructure", "12": "ch12_skills", "13": "ch13_innovation", "14": "ch14_centre",
        "A": "annexA_scorecard", "B": "annexB_methods", "C": "annexC_models"}
WORD = re.compile(r"[\w£][\w£’'.,&-]*")


def quote(t):
    return t.replace("'", "’")


class Index:
    def __init__(self, bodies):
        """bodies: {stem: chapter text as the build will print it, before any mark is added}"""
        self.bodies, self.marks, self.errors, self.entries = bodies, {}, [], []
        self.recs = self.find_recommendations()
        self.parse((ROOT / "prose/index.txt").read_text())
        self.check()
        if self.errors:
            sys.exit("index:\n  " + "\n  ".join(self.errors))

    # -- finding passages --------------------------------------------------------------------------------------------
    def mark(self, stem, offset):
        """Name the word that starts at or after offset; the same word always gets the same name."""
        body = self.bodies[stem]
        m = WORD.search(body, offset)
        line = body[body.rfind("\n", 0, m.start()) + 1:]
        if line.startswith(("#", "{")):
            self.errors.append(f"{stem}: a mark cannot go in a heading or a figure line: {m.group(0)}")
        return self.marks.setdefault((stem, m.start(), m.end()), f"ix-{stem.split('_')[0]}-{m.start()}")

    def mark_end(self, stem, offset, end=None, sentence=False):
        """Name the word twelve from the end of the paragraph that starts at offset, or of the sentence if offset is inside one."""
        body = self.bodies[stem]
        bol = body.rfind("\n", 0, offset) + 1
        if body[bol] == "|":  # a row of a table is never split over pages
            return self.mark(stem, offset)
        clean = re.sub(r"\[\^\d+\]|\{[^}]*\}", lambda m: " " * len(m.group(0)), body)  # no marks inside notes or figure references
        if end is None:
            end = body.find("\n", offset) if "\n" in body[offset:] else len(body)
            if sentence or body[bol:offset].strip("> *-“‘"):
                stop = re.search(r"[.?!][”’)*]*\s", clean[offset:end + 1])
                end = offset + stop.end() if stop else end
        m = list(WORD.finditer(clean, offset, end))[-12:][0]
        return self.marks.setdefault((stem, m.start(), m.end()), f"ix-{stem.split('_')[0]}-{m.start()}")

    def mark_start(self, stem, offset, last):
        """Name the twelfth word after offset, or the word named by `last` if that comes sooner."""
        body = self.bodies[stem]
        end = next(a for (s, a, b), name in self.marks.items() if name == last and s == stem)
        bol = body.rfind("\n", 0, offset) + 1
        if body[bol] == "|":  # a row of a table is never split over pages
            return self.mark(stem, offset)
        clean = re.sub(r"\[\^\d+\]|\{[^}]*\}", lambda m: " " * len(m.group(0)), body[offset:end + 40])
        m = [x for x in WORD.finditer(clean) if offset + x.start() <= end][:12][-1]
        k = (stem, offset + m.start(), offset + m.end())
        return self.marks.setdefault(k, f"ix-{stem.split('_')[0]}-{k[1]}")

    def passage(self, key, words, where):
        stem = STEM.get(key)
        if not stem:
            self.errors.append(f"{where}: no chapter called {key!r}"); return None
        words, body = quote(words.strip().lstrip("!")), self.bodies[stem]
        n = body.count(words)
        if n != 1:
            self.errors.append(f"{where}: {key}:{words!r} occurs {n} times"); return None
        return stem, body.index(words)

    def find_recommendations(self):
        out = {}
        for stem, body in self.bodies.items():
            heads = [m for m in re.finditer(r"^#{2,3} .*$", body, re.M)]
            for i, m in enumerate(heads):
                r = re.match(r"### Recommendation (\d+\.\d+)\.", m.group(0))
                if r:
                    end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
                    block = body[m.end():end]
                    who = re.search(r"\*\*Who acts:\*\* (.*)", block).group(1)
                    out[r.group(1)] = (stem, m.end(), end, who)
        return out

    def locator(self, text, where):
        """-> list of (mark on the first word, mark on the last word, recommendation number or '', show the number?, mark on
        the first word of the last passage, mark on the twelfth word)"""
        t = text.strip()
        if t.startswith("fig:"):
            if not any(f"{{figure:{t[4:]} " in b for b in self.bodies.values()):
                self.errors.append(f"{where}: no figure {t[4:]}")
            return [(f"fig-{t[4:]}", f"fig-{t[4:]}", "", False, f"fig-{t[4:]}", f"fig-{t[4:]}")]
        if re.fullmatch(r"R\d+\.\d+", t) or t.startswith("WHO:"):
            who = t.startswith("WHO:")
            hit = [n for n, r in self.recs.items() if (re.search(quote(t[4:]), r[3]) if who else n == t[1:])]
            if not hit:
                self.errors.append(f"{where}: no recommendation for {t}")
            hit.sort(key=lambda n: [int(x) for x in n.split(".")])
            out = []
            for n in hit:
                stem, a, b, _ = self.recs[n]
                z = self.mark_end(stem, a, b)
                out.append((self.mark(stem, a), z, n, who, self.mark(stem, a), self.mark_start(stem, a, z)))
            return out
        key, _, words = t.partition(":")
        a, _, b = words.partition(" .. ")
        first = self.passage(key.strip(), a, where)
        last = self.passage(key.strip(), b, where) if b else first
        whole = not (b or a).strip().startswith("!")
        if not (first and last):
            return []
        z = self.mark_end(*last, sentence=not whole)
        return [(self.mark(*first), z, "", False, self.mark(*last), self.mark_start(*first, z))]

    # -- reading prose/index.txt -------------------------------------------------------------------------------------
    def parse(self, text):
        for n, raw in enumerate(text.splitlines(), 1):
            line = raw.rstrip()
            if not line or line.startswith("#"):
                continue
            where = f"line {n}"
            if " -> " in line and not line.startswith(" "):
                h, to = line.split(" -> ")
                self.entries.append({"h": quote(h.strip()), "see": [quote(x.strip()) for x in to.split(";")], "loc": [], "sub": [], "also": [], "n": n})
                continue
            if line.strip().startswith(">>"):
                self.entries[-1]["also"] = [quote(x.strip()) for x in line.strip()[2:].split(";")]
                continue
            head, _, locs = line.strip().partition(" = ")
            loc = [x for t in locs.split(" ; ") if t.strip() for x in self.locator(t, where)]
            if line.startswith(" "):
                self.entries[-1]["sub"].append((quote(head.lstrip("- ")), loc))
                if not loc:
                    self.errors.append(f"{where}: subheading without a page: {head}")
            else:
                self.entries.append({"h": quote(head), "see": [], "loc": loc, "sub": [], "also": [], "n": n})

    def check(self):
        names = [e["h"] for e in self.entries]
        for h in {h for h in names if names.count(h) > 1}:
            self.errors.append(f"heading used twice: {h}")
        real = {e["h"] for e in self.entries if not e["see"]}
        for e in self.entries:
            for to in e["see"] or e["also"]:
                if to not in real:
                    self.errors.append(f"line {e['n']}: {e['h']} points to {to!r}, which has no entry of its own")
            if not e["see"] and not e["loc"] and not e["sub"]:
                self.errors.append(f"line {e['n']}: nothing under {e['h']}")

    # -- marking the text and printing the index ---------------------------------------------------------------------
    def marked(self, stem):
        body = self.bodies[stem]
        for (s, a, b), name in sorted(self.marks.items(), key=lambda x: -x[0][1]):
            if s == stem:
                body = body[:a] + f"[{body[a:b]}]{{#{name}}}" + body[b:]
        return body

    @staticmethod
    def order(h):
        t = unicodedata.normalize("NFKD", h.replace("*", "")).encode("ascii", "ignore").decode().lower()
        return re.sub(r"[^a-z0-9 ]", "", t.replace("-", " "))

    def pages(self, loc, page):
        """Page numbers as links: passages on one page are given once, runs of pages are joined, recommendations are bold."""
        # a passage whose first few words are at the foot of a page starts, for the index, on the next one
        loc = [(a if page[a] == page[s] else s, b, n, who, c if page[c] >= page[s] else s) for a, b, n, who, c, s in loc]
        numbered = [x for x in loc if x[3]]
        if numbered:  # 'recommendations for': each page with the numbers of the recommendations on it
            return ", ".join(f"**{self.span(a, b, page)}** ({n})" for a, b, n, _, _ in numbered)
        got = {}  # page -> (mark to link to, is it a recommendation?)
        for a, b, n, _, c in sorted(loc, key=lambda x: (page[x[0]], not x[2])):
            for p in range(page[a], page[b] + 1):
                if p not in got or (n and not got[p][1]):
                    got[p] = (a if p == page[a] else c if p == page[c] else b, bool(n))
        runs = []  # [first page, last page, bold, mark on the first page, mark on the last page]
        for p in sorted(got):
            m, bold = got[p]
            if runs and runs[-1][1] == p - 1 and runs[-1][2] == bold:
                runs[-1][1], runs[-1][4] = p, m
            else:
                runs.append([p, p, bold, m, m])
        out = []
        for a, b, bold, m, k in runs:
            t = f"[{a}](#{m})" if a == b else f"[{a}](#{m})–[{b}](#{k})"
            out.append(f"**{t}**" if bold else t)
        return ", ".join(out)

    @staticmethod
    def span(a, b, page):
        return f"[{page[a]}](#{a})" if page[a] == page[b] else f"[{page[a]}](#{a})–[{page[b]}](#{b})"

    def markdown(self, page, mode):
        note = ("The numbers are pages of the PDF edition. In this e-book each one is a link to the passage. " if mode == "epub" else "The numbers are pages. ")
        out = ["# Index", "", note + "Those in bold have a recommendation on the subject. Where a number follows in brackets, it is the number of the "
               "recommendation. The notes, the abbreviations and the sources are not indexed.", "", "::: {.ix}"]
        ids = {e["h"]: f"ixh-{e['n']}" for e in self.entries}
        letter = ""
        for e in sorted(self.entries, key=lambda e: self.order(e["h"])):
            if self.order(e["h"])[0].upper() != letter:
                letter = self.order(e["h"])[0].upper()
                out += ["", f"## {letter}", ""]
            if e["see"]:
                out.append(f"- {e['h']}, *see* " + "; ".join(f"[{h}](#{ids[h]})" for h in sorted(e["see"], key=self.order)))
                continue
            head = f"- [{e['h']}]{{#{ids[e['h']]}}}"
            out.append(head + (", " + self.pages(e["loc"], page) if e["loc"] else ""))
            for s, loc in sorted(e["sub"], key=lambda s: self.order(re.sub(r"^((a|an|and|at|between|by|for|from|in|of|on|the|to|with) )+", "", s[0]))):
                out.append(f"    - {s}, {self.pages(loc, page)}")
            if e["also"]:
                out.append("    - *see also* " + "; ".join(f"[{h}](#{ids[h]})" for h in sorted(e["also"], key=self.order)))
        return "\n".join(out + ["", ":::"])

    def targets(self):
        return {x for e in self.entries for loc in [e["loc"], *(l for _, l in e["sub"])] for a, b, _, _, c, s in loc for x in (a, b, c, s)}
