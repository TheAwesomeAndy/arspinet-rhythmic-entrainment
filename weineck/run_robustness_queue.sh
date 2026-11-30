#!/bin/bash
# Lock-file queue over robustness rows: several runners can be started; each row runs once.
# Usage: ARSPINET_WEINECK_FEATS=<path to SourceData__Figure1_SourceData1.mat> bash run_robustness_queue.sh
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
F=${ARSPINET_WEINECK_FEATS:?set ARSPINET_WEINECK_FEATS to the Weineck stimulus feature file (SourceData__Figure1_SourceData1.mat)}
R=results/robustness; mkdir -p $R
for row in baseline seed7 seed99 rho0 rho0.3 rho1.2 beta0.01 beta0.004 trf_flux trf_long iaaft; do
  mkdir "$R/.lock_$row" 2>/dev/null || continue
  nice -n 5 python3 robustness.py --row $row --feats "$F" > "$R/$row.log" 2>&1
done
