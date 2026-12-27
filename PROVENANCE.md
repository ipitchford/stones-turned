# Where everything came from

**The report.** Researched and written between 20 and 27 December 2026 with Claude (Anthropic), which did most of the
work, and two models made by OpenAI: Sol (GPT-5.6) and later Astra (GPT-6.3). A second Anthropic model, Fable 5.2, reviewed
seven of the analyses and stood in for Sol as a reader for a time. The
author of record is Anonymous and the publisher is Evidence Press.

**The sources.** [SOURCES.md](SOURCES.md) lists the 160 works cited. `evidence/sources.json` adds the SHA-256 of the file that was
read, so that a copy can be compared with it. The sources themselves are not included, because most of them belong to
others. Where the publisher uses the Open Government Licence or the Open Parliament Licence, `evidence/statements.jsonl`
quotes the passage. For the rest it gives the page, the number of the sentence, the figures in it, and the length and SHA-256 of
the passage.

**The data.** `licences/DATA.md` gives the publisher, address and terms of each set, and `data/FILES.tsv` the size and SHA-256
of each file, here and as published, and what was changed. `data/m1/SOURCES.md` records how the panel of districts was put together. The scripts that
built it are in `data/m1/scripts/` for the record, but the files they read are not all here, so they cannot be run from this
package. Two dates on which deals were signed were first entered from memory and then checked against the
published documents.

**The analyses.** The folders in `models/` are copies of the project's own, with four differences:

- An analysis called M6, which tried to put a probability on each test, is left out. The report does not use it.
- Test files are left out, and so are results that were run again after a mistake in a program was put right. The first results of M1
  to M5, as they stood before review, are kept as `RESULTS.v1.md` in each folder.
- The awards from the Local Growth Fund are given as a table and not as the 38 factsheets they were read from (`data/NOT_INCLUDED.tsv`).
- In 32 files, addresses of folders on the computer that was used have been replaced by short ones. Nothing else in
  them was changed, except that a note about when a review could be run was taken out of `models/M1/RESULTS.v1.md`. They are listed below, so their checksums differ from any that the project recorded earlier. No plan
  is among them.

M2 is an early look at the Levelling Up Fund. The report's text does not use its results, but the analysis called M11 starts
from its table of awards.

**The PDF and the e-book.** Built from `source/` by the two programs there, with pandoc and WeasyPrint
([ENVIRONMENT.md](ENVIRONMENT.md)). The SHA-256 of every file in this package is in `SHA256SUMS`.

## Files in which a folder's address was shortened

- `data/m1/scripts/bd_build.py`
- `data/m1/scripts/bd_parse.py`
- `data/m1/scripts/build_panel.py`
- `models/M1/RESULTS.v1.md`
- `models/M1/REVIEW_SOL.md`
- `models/M1/run_all.sh`
- `models/M10/REVIEW_FABLE.md`
- `models/M10/reimpl/SPEC.md`
- `models/M11/REVIEW_FABLE.md`
- `models/M11/reimpl/RESULTS.md`
- `models/M11/reimpl/SPEC.md`
- `models/M11/reimpl/rebuild.py`
- `models/M12/REVIEW_FABLE.md`
- `models/M12/reimpl/RESULTS.md`
- `models/M12/reimpl/rebuild.py`
- `models/M13/REVIEW_FABLE.md`
- `models/M13/reimpl/RESULTS.md`
- `models/M13/reimpl/SPEC.md`
- `models/M13/reimpl/rebuild.py`
- `models/M2/REVIEW_SOL.md`
- `models/M2/reimpl/reimpl.py`
- `models/M3/REVIEW_SOL.md`
- `models/M3/reimpl/reimpl.py`
- `models/M4/reimpl/NOTES.md`
- `models/M4/reimpl/reimpl.py`
- `models/M5/REVIEW_SOL.md`
- `models/M7/REVIEW_FABLE.md`
- `models/M7/reimpl/RESULTS.md`
- `models/M7/reimpl/rebuild.py`
- `models/M8/REVIEW_FABLE.md`
- `models/M9/REVIEW_FABLE.md`
- `models/M9/reimpl/rebuild.py`
