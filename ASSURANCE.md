# What was checked, and what was not

Status: version 0.1.0-candidate, 27 December 2026. The report was researched, written and checked with artificial intelligence.
**No outside expert has reviewed it.** Annex B of the report describes the same checks at more length, and
[evidence/technical_record.md](evidence/technical_record.md) gives the counts.

## The statements

The report rests on 780 statements, each a sentence or a short paragraph. 575 state facts from the 160 works cited,
45 give results of the report's own analyses, and 160 draw other statements together or make a judgement. For
each of them:

- a program found the supporting passage in the source, word for word;
- it checked that every number is in that passage, or follows from it by a calculation that is written down;
- it checked that words that limit a source's meaning, such as "about" or "may", were kept, and that nothing planned is
  reported as done. Exceptions were allowed one word at a time, with the reason recorded;
- two readers compared the statement with the passage and its surroundings, each without seeing the other's verdict: Claude (made by
  Anthropic, which also wrote the text) and Astra (made by OpenAI). A statement is in the report only if both passed its
  present wording.

Some of the statements given to the readers had been altered on purpose. In the rounds for which a full record survives,
Claude caught 240 of 241 and Astra 195 of 195. Two models that read earlier versions, Sol and Fable, caught 75 of 75 and
36 of 37. Claude also missed one in an early round whose full record was not kept. After each miss, the
statements that the reader had judged in that round were read again.

`verify/check_report.py` repeats the checks that a program can make on the files in this package. `verify/check_quotes.py`
compares the quotations with the sources, for anyone who has copies of them.

## The analyses

Each analysis was planned in writing before its results were seen, apart from changes that are listed. An AI agent that had not seen
the results built it again from the plan, and AI models that were looking for mistakes reviewed it. The main results
were reproduced in every case. Annex C says where the rebuilds were incomplete, and which corrections have not been built again
from a written plan. The plans, reviews and rebuilds are in `models/`. The dates of the plans rest on the project's
own records and cannot be audited from outside.

`verify/run_analyses.sh` runs the programs again and compares every result with the one published. The last run is in
[REPLAY_RECEIPT.md](REPLAY_RECEIPT.md).

## What these checks do not show

- **That the sources are right.** A statement can report a source correctly and the source can be mistaken.
- **That nothing better was missed.** The choice of sources is a judgement. The searches were wide, but not a systematic review.
- **That the readers have no blind spot in common.** All of them were AI models.
- **That the analyses are well designed.** Running them again shows that the numbers follow from the data and the code.
- **That any policy caused what followed it.** None of the analyses is a randomised trial.
- **That the recommendations are sound.** They are the report's own, and so are the grades and the tests.

## Known limits

- 145 of the 160 sources were read from beginning to end and 15 in part. The list of sources says which parts.
- 41 of the sources were labelled, as a first step before the statements were written, by one model and without an audit. What was taken from them
  was still read by both readers.
- A few of the assumptions in the analysis of new homes come from reviews of the literature that were not read in full (Annex C).
- An employment figure in the analysis of mayors differs by 0.02 of a percentage point between the original and the rebuild, for a
  reason that has not been found.
- The register of planning cases, the lists of major projects and the fund awards were read from published files that
  contain gaps and errors of their own. Each analysis says how it dealt with them.
