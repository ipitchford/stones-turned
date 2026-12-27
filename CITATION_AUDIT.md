# How the citations were checked

The report cites 160 works in 611 notes. This file says what was compared with what, and what was not.

## Does each statement say what its source says?

- **Words.** For each of the 2,631 passages cited, a program found the quoted words in the text taken from the source.
- **Numbers, limits and status.** A program compared the numbers, the words that limit the meaning ("about", "may", "only")
  and the status of the claim (planned, reported, estimated). An exception needs a written reason. They are listed in
  `evidence/statements.jsonl` and `evidence/technical_record.md`.
- **Meaning.** Claude and Astra each read every statement beside its passages, over 277 rounds in all with the models that read before Astra, and both have passed
  every one in its present wording. See [ASSURANCE.md](ASSURANCE.md).

## Are the quotations in the published documents?

`verify/check_quotes.py` takes the text out of the source PDFs again, with a different library, and looks for each
quotation in the sentence that the record names. On 27 December 2026 it found all 2,172 quotations from 123
sources. As a test of the program, 583 of them were also looked for five sentences too far on, and none was found there.
The other 37 sources are web pages, which it does not cover. Their passages were found in the saved copies.

## Do the references lead to the right places?

- Every note links to its entry in the list of sources, and every entry is used in at least one note, in both the PDF and
  the e-book. A program checked each link, and each address against the register of sources.
- Every address was opened by a script on 27 December 2026, and the results are in `evidence/addresses.json`:
  83 gave a file identical, byte for byte, to the one that was read; 52 gave a changed page on which every passage cited was still
  found; and 17 led to a page about the work, under its title, with the text behind a link or in another form. One, an
  ONS series, showed the figure cited in another format. Six refused automatic requests, and at one, the repository of the University of Cambridge,
  the server failed. Four of those seven entries carry a DOI as well, and the other three are pages of the UK Parliament.
- All 19 DOIs are registered at doi.org.
- The GOV.UK pages cited were checked for changes made after they had been read.

## What was not checked

- Whether the sources are right, or cite their own sources correctly.
- Whether later work contradicts them, apart from the searches described in [RESEARCH_GATES.json](RESEARCH_GATES.json).
- The 15 works read in part were read only in the parts named in their entries.
