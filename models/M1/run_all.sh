#!/bin/bash
# Pre-registered M1 runs (PREREG.md + amendments 1-3). One process per specification.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P="python3 -I estimate.py --B 999"
$P --outcome gva --out results/primary_gva.json > results/primary_gva.log 2>&1 &
$P --outcome gva --treat-col deal_year --out results/check2_anticipation.json > results/check2.log 2>&1 &
$P --outcome gva --drop-covid --out results/check3_no_covid.json > results/check3.log 2>&1 &
$P --outcome gva --restrict-controls --out results/check4_restricted.json > results/check4.log 2>&1 &
$P --outcome gva --shift 1 --out results/robust_g_plus_1.json > results/robust_shift.log 2>&1 &
$P --outcome emp --out results/secondary_emp.json > results/secondary_emp.log 2>&1 &
$P --outcome births --out results/secondary_births.json > results/secondary_births.log 2>&1 &
wait
echo done
