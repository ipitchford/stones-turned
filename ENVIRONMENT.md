# Environment

## The checks and the analyses

- Python 3.13.5 with NumPy 2.4.4, pandas 3.0.2, SciPy 1.17.1, statsmodels 0.14.6 and openpyxl 3.1.5, the versions in
  `requirements.txt`; Apple M2, macOS 27.3. Each program uses one thread, and several run at a time.
- `verify/check_report.py` needs only Python 3.12 or later. `verify/check_quotes.py` also needs PyMuPDF and copies of the sources.
- The workflow in `.github/workflows/verify.yml` runs `./verify.sh` on Ubuntu 24.04 with Python 3.13 and the same packages.

Random draws start from fixed seeds. Results are compared field by field, and numbers may differ by one part in a million,
which allows for a different processor or library. Text, counts and missing values must match exactly.
Times, versions, and the encodings and fingerprints of the input files are not compared, because some of the data files are cut-down
or re-saved copies ([licences/DATA.md](licences/DATA.md) lists them).

## The PDF and the e-book

Python 3.14.7, pandoc 3.9 and WeasyPrint 68.1. From the top of the package:

```sh
python3 source/tools/build_book.py out --cover source/cover.jpg --doi 10.5281/zenodo.25679974
cd out && weasyprint print.html stones-turned.pdf
```

The programs also build the companion with the full tests: `python3 source/tools/build_tests_pdf.py out-tests --doi 10.5281/zenodo.25679974`, then
`weasyprint tests.html tests.pdf` in that folder. The text and the page numbers should come out the same with these versions. The files will not be identical byte
for byte, because each records when it was made.
