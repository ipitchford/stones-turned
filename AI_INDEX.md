# Guide to the package

*Stones Turned: England's growth policy since No Stone Unturned, and a strategy that can be tested* is a policy report of
151 pages. It looks at what became of the 89 recommendations that Michael Heseltine made to the government in 2012, and at which
policies for growth have since been shown to work, and it makes 35 recommendations of its own, each with two dated tests. It covers
England, with figures for the UK where they are needed. This package holds the report, a record of what each of its statements
rests on, and the data and programs of its own analyses.

Read the report as a [PDF](report/stones-turned.pdf), an [e-book](report/stones-turned.epub) or
[plain text](report/stones-turned.md), which is the easiest for a program. The [full tests](report/stones-turned-tests.md) are in a
separate document.

**Assurance.** Written and checked with artificial intelligence. No outside expert has reviewed it. Two AI models from different
companies each read every statement beside the passages it rests on. That bears on whether the statements say what their
sources say, not on whether the sources are right or the recommendations sound. See [ASSURANCE.md](ASSURANCE.md).

Version 0.1.0-candidate, 27 December 2026; doi:[10.5281/zenodo.25679974](https://doi.org/10.5281/zenodo.25679974) (all versions: doi:[10.5281/zenodo.25679973](https://doi.org/10.5281/zenodo.25679973)); repository
https://github.com/ipitchford/stones-turned; author Anonymous; publisher Evidence Press, Policy Identification Observatory.

## Where to start

- **For the findings:** the Summary at the start of the report, or [CLAIMS.json](CLAIMS.json), which gives each main finding with
  its limits and its basis. Please quote a finding together with its limits.
- **For the evidence behind one sentence:** find its words in [evidence/statements.jsonl](evidence/statements.jsonl).
- **For what is not claimed:** `notClaimed` in [CLAIMS.json](CLAIMS.json).
- **To check the package:** [verify.sh](verify.sh). `./verify.sh --record` needs only Python 3.12 or later.

## The evidence files

| File | Contents |
|---|---|
| [evidence/statements.jsonl](evidence/statements.jsonl) | One statement a line, 780 in all: its words, where it appears, the passages or results it rests on, the exceptions allowed and the readers who passed it |
| [evidence/sources.json](evidence/sources.json) | The 160 works cited, with address, the parts read, and the SHA-256 of the file that was read |
| [evidence/addresses.json](evidence/addresses.json) | What was found at each address on 27 December 2026 |
| [evidence/technical_record.md](evidence/technical_record.md) | Counts for each kind of check, the exceptions and the known faults |

In `statements.jsonl`, `evidence[].at` is source, page and sentence: `S0003:p057:017` is the 17th sentence on page 57 of source
S0003. Pages are counted from the first page of the file, so they can differ from the numbers printed on them. `quote` is given only where the publisher's
licence allows it. Otherwise `quote_words` and `quote_sha256` identify the passage. `model_values` points to a field in a result
file under `models/`, and `rests_on` to other statements.

## The analyses

Each folder has the plan (`PREREG.md`), the programs, the results, the reviews and an independent rebuild (`reimpl/`). `CARD.md` is a
one-page summary. Annex C of the report describes all of them in plain words.

| Folder | Question | Where it is used |
|---|---|---|
| [models/M1](models/M1/) | Did output per hour or jobs grow faster in areas that got a mayor? | Chapter 3 |
| [models/M2](models/M2/) | Did Levelling Up Fund money go to the places with most need? | Not used in the text; M11 starts from its table of awards |
| [models/M3](models/M3/) | Have the least productive firms fallen further behind? | Chapter 5 |
| [models/M4](models/M4/) | How long do decisions on major infrastructure take, and do projects finish later than planned? | Chapter 6 |
| [models/M5](models/M5/) | Did more adults take part in education where the budget was devolved? | Chapter 7 |
| [models/M7](models/M7/) | What happens to refusals and building after a council adopts a local plan? | Chapter 11 |
| [models/M8](models/M8/) | How much does it matter for output where new homes are built? | Chapters 8 and 11 |
| [models/M9](models/M9/) | How far do England's big cities fall short of the productivity expected of their size? | Chapters 8 and 9 |
| [models/M10](models/M10/) | Could an evaluation have shown whether the Local Growth Fund worked, and what is a trial worth? | Chapters 3 and 10 |
| [models/M11](models/M11/) | How would formulas have shared out the Levelling Up Fund? | Chapter 9 |
| [models/M12](models/M12/) | How far do the cost and end dates of major projects move in three years? | Chapter 11 |
| [models/M13](models/M13/) | What might two of the recommendations be worth, beside decisions already taken? | Summary and Chapter 8 |

The numbers skip M6, which was not used and is not included.

## The other documents

| File | Contents |
|---|---|
| [README.md](README.md) | What the report finds, how far to trust it, how to check it |
| [ASSURANCE.md](ASSURANCE.md) | What was checked, what that shows and what it does not |
| [CITATION_AUDIT.md](CITATION_AUDIT.md) | How the citations, quotations and links were checked |
| [PROVENANCE.md](PROVENANCE.md) | Where the text, sources, data and programs came from, and how the copies here differ from the originals |
| [SOURCES.md](SOURCES.md) | The works cited |
| [RESEARCH_GATES.json](RESEARCH_GATES.json) | Searches for earlier work, what each analysis adds to it, and the open limitations |
| [ENVIRONMENT.md](ENVIRONMENT.md) | Versions of the software used |
| [REPLAY_RECEIPT.md](REPLAY_RECEIPT.md) | The last run of the checks |
| [data/FILES.tsv](data/FILES.tsv) | Each data file, with its size and SHA-256 here and as published, and any change made to it |
| [licences/DATA.md](licences/DATA.md), [licences/FONTS.md](licences/FONTS.md) | Terms for the data, quotations and fonts |
| [CITATION.cff](CITATION.cff) | How to cite the report |
| [SHA256SUMS](SHA256SUMS) | SHA-256 of every file |
