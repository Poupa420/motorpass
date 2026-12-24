#!/bin/sh
# Full Rev E verification from scripts/spec_final.py. Set S to the shared scratch dir to take the heavy-job lock.
set -e
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
L=${S:+flock -w 3000 $S/heavy.lock}
PY=${PY:-python3}
sha256sum ../../scripts/spec_final.py > ../spec_final.sha256
for v in B1 E1; do
  MP_SPEC=../../scripts/spec_final.py MP_CONCEPT=$v MP_OUT=../cad_$v $L timeout 900 freecadcmd fc_build.py | grep "^DONE"
  MP_FCSTD=../cad_$v/MotorPass_revE_$v.FCStd MP_JSON=../cad_$v/parts.json MP_OUT=../cad_$v/clearance.json $L timeout 900 freecadcmd clearance.py | grep "^near"
done
mkdir -p ../fea ../drawings
$L timeout 1500 $PY -B phase2.py >/dev/null
$PY -B plot_fea.py ../revE_fea.png
python3 -B cost.py ../cad_B1 ../SOURCES.csv ../cad_B1 >/dev/null
python3 -B cost.py ../cad_E1 ../SOURCES.csv ../cad_E1 --module >/dev/null
for v in B1 E1; do $PY -B drawings.py ../cad_$v ../drawings/MotorPass_revE_${v}_drawings.pdf; done
sha256sum -c ../spec_final.sha256
