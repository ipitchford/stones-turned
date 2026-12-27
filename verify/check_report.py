#!/usr/bin/env python3
"""Check the report against the record behind it. Standard library only.

    python3 verify/check_report.py          exit 0 if every check passes and every planted fault is caught

  C1  every statement in the record is printed in the report, and every numbered note belongs to one of them
  C2  every number in a statement is in the passages it cites, or in the calculation written down for it
  C3  every figure from the report's own analyses equals the value in the results file, as rounded
  C4  words in a source that limit its meaning ("about", "up to", "may") survive, or the record says why not
  C5  no statement is firmer than its sources: a plan is not reported as something done
  C6  the wording that Claude and a second reader passed is the wording in the record
  C7  every source has an entry in the report's list, with a working form of address, and every entry is used
  C8  the 35 recommendations agree between the record, the report and the full tests

What this cannot show: that a passage says what the statement says (two AI readers judged that, and the record gives
their verdicts), or that the source is right. verify/check_quotes.py checks the quotations against the sources.
"""
import copy, hashlib, json, math, pathlib, random, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RANK = {"paid": 4, "observed": 4, "allocated": 3, "reported": 3, "estimated": 2, "planned": 2, "asserted": 2, "recommended": 1, "conditional": 1}
CLASSES = [{"about", "around", "approximately", "roughly", "nearly", "almost", "some", "circa"}, {"up to", "at most", "no more than"},
           {"at least", "over", "more than"}, {"most"}, {"many"}, {"few", "little"}, {"several"}, {"only"}, {"in part", "partly", "partially"},
           {"may", "might", "could"}, {"likely", "probably"}, {"would"}, {"suggests", "suggest", "indicates"}, {"expects", "expected", "expect"},
           {"usually", "generally", "typically"}, {"sometimes", "often"}, {"not yet"}, {"so far", "to date"}, {"not systematically"},
           {"not consistently"}, {"gross"}, {"conditional"}, {"if", "provided"}, {"unless"}, {"subject to"}]
TOKENS = sorted({t for c in CLASSES for t in c}, key=len, reverse=True)
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
FORMS = {"£": "£", "‑": "-", "‐": "-", "–": "-", "−": "-", "’": "'", "‘": "'", "“": '"', "”": '"', "\u00a0": " "}


def flat(s):
    for a, b in FORMS.items():
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def low(s): return flat(s).lower()
def has(tok, text): return re.search(r"(?<![a-z])" + re.escape(tok) + r"(?![a-z])", text) is not None
def nums(s): return {n.replace(",", "").rstrip(".") for n in NUM.findall(s)}
def words(s): return re.sub(r"[^a-z0-9£%]+", "", low(s))   # letters and digits only: house style changes punctuation, not words


def house(s):
    """The report's house style for sums, per cent and a few terms, so that a statement can be found in the printed text."""
    s = flat(s)
    s = re.sub(r"\b([Ww]hil|[Aa]mong)st\b", lambda m: {"whil": "while", "Whil": "While"}.get(m[1], m[1]), s)
    s = re.sub(r"£(\d+)k\b", r"£\1,000", s)
    s = re.sub(r"([£€$]\d[\d,.]*)(bn|m)\b", lambda m: m[1] + {"bn": " billion", "m": " million"}[m[2]], s)
    s = re.sub(r"(\d) per ?cent\b", r"\1%", s)
    s = re.sub(r"\[\[(A\d+-\d+(?:(?:\.\.|,)A\d+-\d+)*)\]\]", "", s)
    return words(s)


def shown(r):
    """A statement as it is printed. In the table of Annex A the row and the headings say who speaks and about which
    recommendation, so the opening words are left out there."""
    t = r["text"]
    if r["part"] == "Annex A":
        t = re.sub(r"^Recommendation \d+(?: of the review)? (?:proposed )?", "", t)
        t = re.sub(r"^The government (accepted(?: in part)?|rejected|left) Recommendation \d+", r"\1", t)
    return t


def model_value(m, files):
    v = files(m["file"])
    for k in m["path"].split("."):
        v = v[int(k)] if isinstance(v, list) else v[k]
    t = m.get("transform", "none")
    return v * 100 if t == "x100" else 100 * (math.exp(v) - 1) if t == "pct_from_log" else v


def results(path, cache={}):
    if path not in cache:
        cache[path] = json.loads((ROOT / path).read_text())
    return cache[path]


def leaves(i, by, seen=()):
    """The facts a statement rests on, however many steps down."""
    r = by[i]
    return [r] if not r.get("rests_on") or i in seen else [x for j in r["rests_on"] for x in leaves(j, by, seen + (i,))]


def reach(i, by, seen):
    """A statement and everything it rests on, at every step."""
    if i not in seen:
        seen.add(i)
        for j in by[i].get("rests_on") or []: reach(j, by, seen)
    return seen


def check(rows, report, sources, files=results):
    """All faults found in the record as given: a list of (check, statement, what is wrong)."""
    bad, by = [], {r["id"]: r for r in rows}
    if len(by) != len(rows):
        bad.append(("C1", "", "an identifier is used twice"))
    year = {s["id"]: str(s["year"]) for s in sources}
    used = set()
    for r in rows:
        i, text = r["id"], r["text"]
        facts = leaves(i, by)
        ev = [e for f in facts for e in f.get("evidence", [])]
        mv = [m for f in facts for m in f.get("model_values", [])]
        used |= {e["at"][:5] for e in r.get("evidence", [])}
        skip = {(x["check"], x.get("token")) for x in r.get("exceptions", [])}
        if not ev and not mv:
            bad.append(("C2", i, "nothing cited"))
        if house(shown(r)) not in report:
            bad.append(("C1", i, "not printed in the report"))
        allowed = {n for e in ev for n in e["numbers"]} | {year.get(e["at"][:5], "") for e in ev} | {n for m in mv for n in nums(m["shown"]) | nums(m["model"])}
        allowed |= {"95"} if mv else set()
        allowed |= {str(n) for n in (r.get("derived") or {}).get("numbers", [])}
        bad += [("C2", i, f"number {n} is not in the passages cited") for n in sorted(nums(text) - allowed) if ("G3", n) not in skip]
        for m in r.get("model_values", []):
            fig = m["shown"].replace("−", "-").replace("+", "")
            d = len(fig.split(".")[1]) if "." in fig else 0
            try:
                v = model_value(m, files)
                if abs(round(v, d) - float(fig)) > 0.5 * 10 ** -d + 1e-9:
                    bad.append(("C3", i, f"{m['file']} {m['path']} is {v:.6g}, not {fig}"))
            except (KeyError, IndexError, TypeError, OSError) as e:
                bad.append(("C3", i, f"{m['file']} {m['path']}: {e!r}"))
        if not r.get("rests_on"):
            t = low(text)
            for e in r.get("evidence", []):
                for tok in TOKENS:
                    if has(tok, low(e.get("limits", ""))) and not any(has(x, t) for c in CLASSES if tok in c for x in c) and ("G4", tok) not in skip:
                        bad.append(("C4", i, f"'{tok}' in {e['at']} is lost"))
        st = {e.get("status") for e in ev} - {None, ""} | ({"estimated"} if mv else set())
        if r["status"] not in RANK:
            bad.append(("C5", i, f"unknown status {r['status']}"))
        elif st and r["status"] not in st and all(RANK[r["status"]] >= RANK.get(s, 0) for s in st) and ("G5", None) not in skip:
            bad.append(("C5", i, f"{r['status']} is firmer than {sorted(st)}"))
        stamp = hashlib.sha256(text.encode()).hexdigest()[:12]
        ok = {w for w, v in r["readers"].items() if v["verdict"] == "pass" and v["wording"] == stamp}
        if "claude" not in ok or not ok - {"claude"}:
            bad.append(("C6", i, f"passed in this wording by {sorted(ok) or 'nobody'}"))
    if used != set(year):
        bad.append(("C7", "", f"sources without a use, or used without an entry: {sorted(used ^ set(year))}"))
    return bad


def check_lists(md, rows, sources, recs, tests):
    bad = []
    listing = md.split("\n# Sources\n", 1)[1].split("\n# Index\n", 1)[0]
    entries = [l for l in listing.split("\n") if l.startswith("- ")]
    if len(entries) != len(sources):
        bad.append(("C7", "", f"{len(entries)} entries in the list, {len(sources)} sources in the record"))
    for s in sources:
        if not any(words(s["title"]) in words(e) and s["url"] in e or (s.get("doi") and s["doi"] in e) for e in entries):
            bad.append(("C7", s["id"], "no entry with this title and address"))
        if not re.match(r"https://[^\s/]+\.[a-z]+/\S*$", s["url"]) and not re.match(r"http://\S+$", s["url"]):
            bad.append(("C7", s["id"], f"address {s['url']!r}"))
    notes = set(re.findall(r"^\[\^([\w-]+)\]:", md, re.M)); marks = re.findall(r"\[\^([\w-]+)\](?!:)", md)
    if set(marks) != notes or len(marks) != len(set(marks)):
        bad.append(("C1", "", "note marks and notes do not match one to one"))
    if len(recs) != 35 or len({r["number"] for r in recs}) != 35:
        bad.append(("C8", "", f"{len(recs)} recommendations"))
    for r in recs:
        for name, text in (("report", md), ("full tests", tests)):
            if words(r["title"]) not in words(text):
                bad.append(("C8", r["number"], f"title not in the {name}"))
    return bad


def controls(rows, report, sources, n=25):
    """Plant one fault at a time in a copy of the record; each must be caught by the check it is meant for."""
    rng, by, out = random.Random(20261227), {r["id"]: r for r in rows}, []
    clean = {x[:2] for x in check(rows, report, sources)}
    pick = lambda test: rng.sample([r["id"] for r in rows if test(r)], min(n, sum(1 for r in rows if test(r))))

    def plant(kind, want, ids, change, files=results):
        caught = 0
        for i in ids:
            new = copy.deepcopy(by[i]); change(new)
            need = reach(i, by, set())
            sub = [new if j == i else by[j] for j in need]
            caught += any(x[0] == want and x[1] == i and (want, i) not in clean for x in check(sub, report, sources, files))
        out.append((kind, want, caught, len(ids)))

    plant("a word dropped from the wording", "C1", pick(lambda r: True), lambda r: r.update(text=" ".join(r["text"].split()[:-3] + r["text"].split()[-2:])))
    def digit(r):
        m = rng.choice(list(NUM.finditer(r["text"]))); v = m[0].replace(",", "")
        r["text"] = r["text"][:m.start()] + str(float(v) + 1713.7) + r["text"][m.end():]
    plant("a number changed", "C2", pick(lambda r: NUM.search(r["text"])), digit)
    plant("an analysis figure changed", "C3", pick(lambda r: r.get("model_values")), lambda r: r["model_values"][0].update(shown=str(float(r["model_values"][0]["shown"].replace("−", "-").replace("+", "")) + 3)))
    plant("a limiting word in the source ignored", "C4", pick(lambda r: r.get("evidence") and "unless" not in r["text"].lower()), lambda r: r["evidence"][0].update(limits="unless"))
    def firm(r):
        r["status"] = "paid"
        for e in r["evidence"]: e["status"] = "planned"
    plant("a plan reported as done", "C5", pick(lambda r: r.get("evidence") and not r.get("model_values") and not r.get("exceptions")), firm)
    plant("wording changed after it was checked", "C6", pick(lambda r: True), lambda r: r.update(text=r["text"] + " "))
    plant("the second reader's pass removed", "C6", pick(lambda r: True), lambda r: r.update(readers={"claude": r["readers"]["claude"]} if "claude" in r["readers"] else {}))
    lost = [s for s in sources if s["id"] != "S0001"]
    out.append(("a source dropped from the record", "C7", int(any(x[0] == "C7" for x in check(rows, report, lost))), 1))
    return out


def main():
    ev = ROOT / "evidence"
    rows = [json.loads(l) for l in (ev / "statements.jsonl").read_text().splitlines()]
    sources, recs = json.loads((ev / "sources.json").read_text()), json.loads((ev / "recommendations.json").read_text())
    md, tests = (ROOT / "report/stones-turned.md").read_text(), (ROOT / "report/stones-turned-tests.md").read_text()
    printed = words(re.sub(r"\[\^[\w-]+\]", "", re.sub(r"^\[\^[\w-]+\]:.*$", "", md, flags=re.M)).replace("*", ""))
    bad = check(rows, printed, sources) + check_lists(md, rows, sources, recs, tests)
    print(f"{len(rows)} statements, {sum(len(r.get('evidence', [])) for r in rows)} passages in {len(sources)} sources, "
          f"{sum(len(r.get('model_values', [])) for r in rows)} figures from the report's own analyses, {len(recs)} recommendations")
    for x in bad[:40]:
        print("FAULT", *x)
    missed = 0
    for kind, want, got, of in controls(rows, printed, sources):
        missed += of - got
        print(f"planted: {kind}: {got} of {of} caught by {want}")
    print(f"{len(bad)} faults; {missed} planted faults missed")
    return 1 if bad or missed else 0


if __name__ == "__main__":
    sys.exit(main())
