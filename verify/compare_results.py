#!/usr/bin/env python3
"""Compare the results of a fresh run with the published ones, field by field. Used by run_analyses.sh.

    compare_results.py PUBLISHED FRESH [--quick]

Numbers may differ by one part in a million, which allows for a different processor or library. Anything else that
differs is reported, and so is any result file that the run did not write again.
"""
import json, math, pathlib, sys

TOL = 1e-6
# Facts about the run or about the form of its input files, not results. Some data files here are cut-down or re-saved copies
# (licences/DATA.md lists them), so their encodings and fingerprints are not those that the original runs recorded.
SAY = {"generated_at", "environment", "python", "versions", "runtime_seconds", "elapsed", "platform",
       "encoding", "encodings", "gmpp_encodings", "sha256", "input_sha256"}


def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in SAY:
                yield from flat(v, f"{p}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flat(v, f"{p}.{i}")
    else:
        yield p, x


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        return a == b
    return (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, rel_tol=TOL, abs_tol=1e-9)


def differences(a, b):
    a, b = dict(flat(a)), dict(flat(b))
    return [k for k in sorted(set(a) | set(b)) if k not in a or k not in b or not same(a[k], b[k])], len(a)


def main():
    old, new, quick = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), "--quick" in sys.argv
    files = [p.relative_to(old) for p in sorted(old.glob("models/*/results*/*.json")) + sorted(old.glob("models/*/reimpl/*.json"))]
    bad, stale, fields, compared = 0, [], 0, 0
    for f in files:
        if not (new / f).exists() or (new / f).stat().st_mtime < 1e9:
            stale.append(str(f)); continue
        d, n = differences(json.loads((old / f).read_text()), json.loads((new / f).read_text()))
        fields += n; compared += 1; bad += bool(d)
        if d:
            print(f"DIFFERS {f}: {len(d)} of {n} fields, e.g. {d[:4]}")
    probe = json.loads((old / "models/M9/results/headline.json").read_text()); probe["no_orbit1"] *= 1.0001
    caught = len(differences(json.loads((old / "models/M9/results/headline.json").read_text()), probe)[0]) == 1
    failed = [l for l in (new / "logs/summary.txt").read_text().splitlines() if not l.startswith("ok ")]
    print(f"{compared} result files run again, {fields} fields compared, {bad} files differ; {len(failed)} steps failed {failed}")
    print(f"not written by this run: {stale}")
    print("planted change of one part in ten thousand:", "caught" if caught else "MISSED")
    return 0 if not bad and not failed and caught else 1


if __name__ == "__main__":
    sys.exit(main())
