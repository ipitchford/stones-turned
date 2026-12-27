"""House style, applied when text is rendered (Annex B says so). It changes no number and no meaning.

Per cent signs, en dashes in numeric ranges, minus signs, curly quotation marks and apostrophes; sums of
money written out ("£2.4 billion", not "£2.4bn"); and one spelling and one capitalisation for each term.
Footnote definitions, code spans, web addresses and footnote markers are left exactly as they are:
source titles and locators must print as the source gives them.
"""
import re

KEEP = re.compile(r"`[^`]*`|<https?://[^>]*>|https?://\S+|\[\^[^\]]+\]|</?[a-z][^>]*>")


UNIT = {"bn": " billion", "m": " million"}
TERMS = [(re.compile(p), s) for p, s in [
    (r"\b([Bb])enefit-cost\b", r"\1enefit–cost"),
    (r"\b([Ss])ub-set", r"\1ubset"),
    (r"\b([Cc])o-ordinat", r"\1oordinat"),
    (r"\b([Gg])eneralized\b", r"\1eneralised"),
    (r"\b([Ww])hilst\b", r"\1hile"),
    (r"\b([Aa])mongst\b", r"\1mong"),
    (r"\blevel(s?) (?=[2-6]\b)", r"Level\1 "),                    # qualification levels
    (r"\bapprenticeship levy\b(?! (?:funds|receipts))", "Apprenticeship Levy"),
    (r"\bgrowth and skills levy\b", "Growth and Skills Levy"),
    (r"(?<!Apprenticeship )(?<!Skills )(?<!Infrastructure )(?<=[a-z,-] )Levy\b", "levy"),
    (r"\bnon-Levy\b", "non-levy"),
    (r"\blevy paying\b", "levy-paying"),
    (r"(?<=[a-z,;0-9] )Mayoral Strategic Authorit", "mayoral strategic authorit"),
    (r"(?<=[a-z,;0-9] )Foundation Strategic Authorit", "foundation strategic authorit"),
    (r"\bMayoral Strategic Authorit", "Mayoral strategic authorit"),
    (r"(?<=[a-z,;0-9] )Strategic Authorit", "strategic authorit"),
    (r"\bthe Government(?=(?:’s|'s)? [a-z(]|[,.;:]|$)", "the government"),
]]


def _plain(t):
    t = re.sub(r"([£€$]\d[\d,.]*)(bn|m)\b", lambda m: m.group(1) + UNIT[m.group(2)], t)
    t = re.sub(r"£(\d+)k\b", r"£\1,000", t)
    t = re.sub(r"(^|[\s(])\.(?=\d)", r"\g<1>0.", t)
    t = re.sub(r"(^|[\s(])–(?=\d)", r"\1−", t)
    for p, s in TERMS:
        t = p.sub(s, t)
    t = re.sub(r"(\d) per ?cent\b", r"\1%", t)
    t = re.sub(r"(?<![\d\w–-])((?:£|€|\$)?\d[\d,.]*)-(\d[\d,.]*)(?![\d-])", r"\1–\2", t)
    t = re.sub(r"(^|[\s(])-(?=\d)", r"\1−", t)
    return _curl(t)


def _curl(t):
    t = re.sub(r"(^|[\s(\[—–/‘“])\"(?=\S)", r"\1“", t)
    t = t.replace('"', "”")
    t = re.sub(r"(^|[\s(\[—–/“])'(?=\S)", r"\1‘", t)
    return t.replace("'", "’")


def _held(line, fn):
    held = []
    def hold(m):
        held.append(m.group(0)); return f"\x00{len(held) - 1}\x00"
    return re.sub("\x00(\\d+)\x00", lambda m: held[int(m.group(1))], fn(KEEP.sub(hold, line)))


def curly(text):
    """Quotation marks and apostrophes only: for notes, titles and front matter, whose wording and numbers stay as given."""
    return "\n".join(_held(l, _curl) for l in text.split("\n"))


def house_line(line):
    if re.match(r"\[\^[^\]]+\]: ", line):
        return line
    return _held(line, _plain)


def house(text):
    return "\n".join(house_line(l) for l in text.split("\n"))


if __name__ == "__main__":
    cases = {
        "at -1.9%, -0.9% or -2.0% (-5.1 to -0.3)": "at −1.9%, −0.9% or −2.0% (−5.1 to −0.3)",
        "2015-16 and 2026-27, 1-2 points, a 90-10 spread": "2015–16 and 2026–27, 1–2 points, a 90–10 spread",
        "COVID-19, GPT-5.6, 10-year, 2026-12-22": "COVID-19, GPT-5.6, 10-year, 2026-12-22",
        "fell by 64 per cent, 14 percent, 5 percentage points, the 10th percentile": "fell by 64%, 14%, 5 percentage points, the 10th percentile",
        "firms' 'managed' plan (\"none\") isn't": "firms’ ‘managed’ plan (“none”) isn’t",
        "see `results/b1-2.json` 'x'[^3]": "see `results/b1-2.json` ‘x’[^3]",
        "[^3]: Title 'as is' 2019-20 (2020).": "[^3]: Title 'as is' 2019-20 (2020).",
        "£2.4bn, £12m a year, from £16k to £41m, 5m people": "£2.4 billion, £12 million a year, from £16,000 to £41 million, 5m people",
        "elasticity of –0.50 (p-value .068), 0.5": "elasticity of −0.50 (p-value 0.068), 0.5",
        "The apprenticeship levy: that Levy payers and non-Levy firms; the Community Infrastructure Levy": "The Apprenticeship Levy: that levy payers and non-levy firms; the Community Infrastructure Levy",
        "18 Mayoral Strategic Authorities. Strategic Authorities and a Strategic Authority": "18 mayoral strategic authorities. Strategic Authorities and a strategic authority",
        "that the Government allocate; the Government Major Projects Portfolio; the Government's view": "that the government allocate; the Government Major Projects Portfolio; the government’s view",
        "early-2000s and £20,000-£30,000": "early-2000s and £20,000-£30,000",
    }
    bad = [(k, house(k), v) for k, v in cases.items() if house(k) != v]
    print("house:", len(cases) - len(bad), "of", len(cases), "ok"); [print(b) for b in bad]
    raise SystemExit(bool(bad))
