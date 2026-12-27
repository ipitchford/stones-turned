#!/bin/bash
# Run the report's own analyses again from the data and compare every result with the one published here.
#   verify/run_analyses.sh [--quick] [WORKDIR]
# Needs Python 3.12 or later with the packages in requirements.txt (set PYTHON to choose one). Works in a copy, so the
# published results are never overwritten. --quick leaves out the slow resampling runs for M1 (about ten minutes).
set -u
HERE="$(cd "$(dirname "$0")/.." && pwd -P)"; QUICK=0; [ "${1:-}" = "--quick" ] && { QUICK=1; shift; }
WORK="${1:-$(mktemp -d)}"; PY="${PYTHON:-python3}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
mkdir -p "$WORK" && cp -R "$HERE/models" "$HERE/data" "$WORK/" || exit 2
cd "$WORK" || exit 2; WORK="$(pwd -P)"; L="$WORK/logs"; mkdir -p "$L"; : > "$L/summary.txt"
find data -name '*.gz' -exec gunzip {} +
find models -path '*/results*' -name '*.json' -exec touch -t 200001010000 {} +   # a file the run does not write keeps this date
find models -path '*/reimpl/*' -name '*.json' -exec touch -t 200001010000 {} +

step(){ n="$1"; shift; s=$(date +%s); if "$PY" "$@" > "$L/$n.log" 2>&1; then r=ok; else r=FAILED; fi; echo "$r $n $(( $(date +%s) - s ))s" >> "$L/summary.txt"; }
m1(){ ( cd models/M1 && step "M1_$1" estimate.py --B 999 "${@:2}" --out "results/$1.json" ); }
rebuild(){ ( cd "models/$1/reimpl" && step "$1_rebuild" rebuild.py ); }
link(){ mkdir -p "models/$1/reimpl/data"; ln -sf "$WORK/data/$2" "models/$1/reimpl/data/${3:-$(basename "$2")}"; }

GVA=raw/ons_gva_industry/regionalgrossvalueaddedbalancedbyindustryandallinternationalterritoriallevelsitlregions.xlsx
GDP=raw/ons_gdp_lad/regionalgrossdomesticproductgdplocalauthorities.xlsx
for f in raw/mhclg_supply/LT122.ods raw/mhclg_supply/LT125.ods; do link M7 $f; link M8 $f; done
link M7 raw/mhclg_planning/PS2_202609.csv
for f in raw/ons_hp_earnings/aff1ratioofhousepricetoworkplacebasedearnings.xlsx raw/ons_productivity_lad/labourproductivitylad2026.xlsx \
         raw/mhclg_lhn/lhn_outcome_new_method.ods raw/ons_lookup_lad24_itl325/lookup.json raw/nomis_pop/pop_lad.csv; do link M8 $f; done
for f in raw/nomis_bres/bres_lad_ind_2023.csv raw/oecd_fua/economy.csv raw/ons_lookup_lad24_itl325/lookup.json $GVA; do link M9 $f; done
for m in M10 M11 M13; do link $m $GDP gdp_local_authority.xlsx; done
link M11 m2/panel.csv levelling_up_fund.csv; link M12 raw/m4_probe/gmpp; link M12 raw/m4_probe/gmpp_manifest.json

if [ $QUICK = 0 ]; then
  ( m1 primary_gva --outcome gva; m1 check2_anticipation --outcome gva --treat-col deal_year; m1 check3_no_covid --outcome gva --drop-covid ) &
  ( m1 check4_restricted --outcome gva --restrict-controls; m1 robust_g_plus_1 --outcome gva --shift 1; m1 secondary_emp --outcome emp; m1 secondary_births --outcome births ) &
  ( for a in s1 s2 primary; do step M1_sens_$a models/M1/sens_unsmoothed.py $a; done; step M1_synth models/M1/synth_control.py ) &
fi
( step M1_rebuild models/M1/reimpl/reimpl.py; step M2 models/M2/estimate.py; step M2_rebuild models/M2/reimpl/reimpl.py; step M3 models/M3/estimate.py
  step M3_added models/M3/posthoc.py; step M3_rebuild models/M3/reimpl/reimpl.py; step M4 models/M4/estimate.py; step M4_added models/M4/posthoc.py
  step M4_rebuild models/M4/reimpl/reimpl.py; step M5_first models/M5/estimate.py; step M5 models/M5/estimate_v2.py; step M5_rebuild models/M5/reimpl/reimpl.py
  step M5_rebuild_extra models/M5/reimpl/reimpl_extra.py
  for m in M8 M10 M12 M13; do rebuild $m; done ) &
( for m in M7 M9 M11; do rebuild $m; done ) &
( step M7_crosswalk models/M7/crosswalk.py --build
  for x in M7/panel M7/estimate M7/robust M12/panel M12/estimate M12/linking M12/pairs M12/added M10/part_ab M10/part_cd M10/part_e M10/part_f \
           M8/model M8/increment M8/added M9/part_a M9/part_a_added M9/part_a_change M9/part_b M11/estimate M13/model; do step "$(echo $x | tr / _)" models/$x.py; done
  for m in M7 M8 M9 M10 M11 M12; do step ${m}_second_review models/$m/after_second_review.py; done
  step M13_second_review models/M13/after_second_review.py; step headlines models/headlines.py ) &
wait
sort "$L/summary.txt"
"$PY" "$HERE/verify/compare_results.py" "$HERE" "$WORK" $([ $QUICK = 1 ] && echo --quick)
