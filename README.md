# Stones Turned

**England's growth policy since *No Stone Unturned*, and a strategy that can be tested**

Evidence Press, Policy Identification Observatory · version 0.1.0-candidate · 27 December 2026 · author: Anonymous ·
doi:[10.5281/zenodo.25679974](https://doi.org/10.5281/zenodo.25679974) (all versions: doi:[10.5281/zenodo.25679973](https://doi.org/10.5281/zenodo.25679973))

> Written with artificial intelligence. No outside expert has reviewed it.

In 2012 the Prime Minister asked Michael Heseltine, a former minister, how the UK might create wealth more effectively.
His report, *No Stone Unturned in Pursuit of Growth*, made 89 recommendations, and the government accepted 81 of them in
full or in part. *Stones Turned* looks at what became of them and at which policies for growth have since been shown to work. It then
says what the government, mayors and councils should do, with dated tests of whether each recommendation was carried
out and whether it worked.

**Read it:** [PDF, 151 pages](report/stones-turned.pdf) · [e-book](report/stones-turned.epub) ·
[plain text](report/stones-turned.md) · [the tests in full, 39 pages](report/stones-turned-tests.pdf)

## What it finds

- **Most of the main proposals of 2012 were carried out only in part**, and there is no consistent evidence that any of them made the
  economy grow faster. In most cases no evaluation was done that could have shown it.
- **Three policies passed every test that was set for them:** a bonus for long-term unemployed people who stay in work, grants for
  research in any field, and more English classes. None of the three is large.
- **Two decisions already taken are worth more** than any recommendation here that could be valued: more public
  investment, about £11 billion a year by the middle of the 2030s if it is sustained, and the changes to the planning
  rules, about £9 billion. The two recommendations that could be valued in the same way might add £1.7 billion, in a
  range from a loss of £1.1 billion to a gain of £4.6 billion.
- **Whether mayors raise growth is not known.** Output per hour did not rise in the areas that got one, compared with
  others, and a gain of 2% or more can be ruled out over the years studied.
- **What the £12 billion Local Growth Fund did for growth is not known, and probably never will be.** Even if the fund had
  been a clear success, the figures that exist could not reliably have shown it.

Of the 35 recommendations none has strong evidence that it would work, four have moderate evidence, eight limited, and
for 23 no study of the effect was found.

## How far to trust it

Each of the 780 statements in the report was read against the passages it rests on by two AI models, made by different
companies and working separately. Any that either of them faulted was corrected and read again, or dropped. Nearly all
of the errors planted to test the readers were caught. That shows that the statements say what their sources say. It does
not show that the sources are right, that nothing better was missed, or that the judgements are sound.
[ASSURANCE.md](ASSURANCE.md) sets out what was checked and what was not.

## Check it

The first command needs only Python 3.12 or later. The second needs the packages in `requirements.txt`, and runs the report's own analyses
again from the data.

```sh
./verify.sh --record
pip install -r requirements.txt && ./verify.sh
```

On an Apple M2 the first takes a few seconds and the second about 9 minutes. `./verify.sh --full` adds the slow
runs for the analysis of mayors, about ten minutes more. To look at one statement, search for its words in
[`evidence/statements.jsonl`](evidence/statements.jsonl), which gives the source, the page and the passage.

## What is here

| Folder | Contents |
|---|---|
| [`report/`](report/) | the report and the full tests |
| [`evidence/`](evidence/) | every statement with what it rests on and who passed it; the recommendations; the sources; the technical record |
| [`models/`](models/) | the report's eleven analyses and one that was not used in the text: plans, programs, results, reviews and independent rebuilds |
| [`data/`](data/) | the official figures that the analyses use, with [their publishers and terms](licences/DATA.md) |
| [`verify/`](verify/) | the programs that check the report and run the analyses again |
| [`source/`](source/) | what is needed to build the PDF and e-book again |

[AI_INDEX.md](AI_INDEX.md) is a fuller guide for people and programs. [CLAIMS.json](CLAIMS.json) lists the main findings
with their limits, and [SOURCES.md](SOURCES.md) the 160 works cited.

## Terms

Everything made for this package is in the public domain under [CC0 1.0](LICENSE). Quotations, the official data and the fonts keep
their own terms: see [licences/DATA.md](licences/DATA.md) and [licences/FONTS.md](licences/FONTS.md). To cite the report, use
[CITATION.cff](CITATION.cff).
