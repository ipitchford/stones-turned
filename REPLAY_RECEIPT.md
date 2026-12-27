# The last run of the checks

All runs were on 27 December 2026, on an Apple M2 with 16 GB of memory, macOS 27.3 and Python 3.13.5, with the packages in `requirements.txt`. The machine was busy with other work.

**The report against its record.** `verify/check_report.py` found no faults. It then changed the record on purpose in several ways, and every change was caught.

**Every analysis, from the data in this package** (`./verify.sh --full`, 19 minutes). All 61 steps were run. In that run one step (`M9_part_b`) stopped, because the shortened copy of a workbook of the Office for National Statistics lacked three of the years that the step reads. The years were put back, and the step was run again and finished. After that, 81 result files were compared with the published ones, 30,932 fields in all, and none differed.

**The standard check of the corrected package** (`./verify.sh`, 9 minutes). It leaves out the slow resampling for analysis M1. No step failed, 70 result files and 30,199 fields were compared, and none differed.

In each comparison one number was changed on purpose by one part in ten thousand, and the change was caught.

Four result files are published but are not written by these runs: `models/M10/results/pride_in_place.json`, `models/M2/results/m2.v1.json`, `models/M2/results/synth_validation.json` and `models/M4/results/sector_a1.json`. Times, software versions, text encodings and the fingerprints of input files are not compared.

**On Linux.** The workflow in `.github/workflows` runs the standard check again on Ubuntu 24.04. Its first run gave every number as published but listed some cities with equal figures in another order (`models/M9/results/second_review.json`). The program now puts them in alphabetical order, and no number changed.

These are repeat runs by the project itself. Nobody outside the project has reproduced the results.
