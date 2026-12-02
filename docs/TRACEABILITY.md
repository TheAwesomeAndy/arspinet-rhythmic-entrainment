# Publication-to-code traceability

This map leads from a statement in the manuscript to the code that produced it, the results file that holds
it, and its reproduction status. Reproduction levels are defined in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## 1. Which manuscript this map covers

| Item | State |
|---|---|
| Manuscript source in the repository | `docs/manuscript/main.tex`, a six-page draft dated 2026-11-12, with `main.pdf` built from it. No macro used by `main.tex` has changed value since that build (checked against `numbers.tex` at commit `4ddf1e0`) |
| Submitted text | The submitted manuscript is not in the repository. The passages staged for it are in `docs/manuscript/staged_revisions.md`. Statements that occur only in that revision (Propositions 1 and 2, the NMED-T sentence, the ethics statement) are mapped in section 6 from the staged text |
| Article | Andrew A. Lane, "Beat-Locked EEG Measures Stimulus-Locked Processing: Calibrated Bounds on Detecting Neural Entrainment", under review (status of 2026-12-01). The six-page draft carries an earlier working title. Section names and figure numbers below follow the draft and must be re-checked against the published article |

Correspondence marked **verified** was checked by following the chain from the manuscript macro to the results
file in the current tree. Correspondence marked **inferred** follows from the documents but was not traced
value by value.

## 2. How a number reaches the manuscript

Every number in `main.tex` is a LaTeX macro. No number is typed by hand.

```
weineck/results/*.json                      committed results
        │   weineck/figures/make_figures.py
        ▼
docs/figures/tnsre/figure_numbers.json      645 values, each with its source key
        │   docs/manuscript/make_numbers.py   (the table M: macro, JSON path, format)
        ▼
docs/manuscript/numbers.tex                 175 macros, 138 used by main.tex
        ▼
docs/manuscript/main.tex
```

The table `M` in `make_numbers.py` is the authoritative, machine-readable macro map. `docs/FIGURES.md` holds
the generated figure captions, with the source key beside every number. The test
`weineck/tests/test_committed_results.py` regenerates `numbers.tex` and fails on any difference.

Example, the H2 effect size: `\NumHTwoDelta` (0.228) is the entry `('HTwoDelta', 'fig2/resid_median_delta', '3')`,
which reads `figure_numbers.json` key `fig2.resid_median_delta` = 0.2283059621647527, which `make_figures.py`
takes as the median of `q2_residual_stage2_merged.json` key `group.resid_N0.delta`, which `q2_group_merge.py`
computes from the participant scores in `q2_residual_stage2_chunk{1,2,3}.json`, which `q2_residual.py` computes
from the per-trial statistics stored in the same files.

## 3. Hypotheses and analyses

"Layer" is the evidential status the manuscript assigns: confirmatory (specified in the plan frozen at
`935c80a`), exploratory (run after the stage-2 result was known, in most cases under a plan or rule committed
beforehand, with the exceptions named in the table), or simulated.

| Manuscript statement (draft section) | Layer | Plan or rule | Code | Results file and key | Results document | Status |
|---|---|---|---|---|---|---|
| H2: the TRF residual keeps beat-locked power (Results, H2) | confirmatory | `PREREGISTRATION_DRAFT.md` §4 | `weineck/q2_residual.py`, `q2_group_merge.py`, `tagging.py`, `mtrf.py`, `weineck_loader.py` | `q2_residual_stage2_merged.json`: `H2`, `group.resid_N0` | `STAGE2_RESULTS.md` | group test and participant scores reproduced from per-trial statistics. Raw data to per-trial statistics recorded. **verified** |
| Stage 1 did not reach its threshold (Results, H2) | confirmatory | same, §5, addendum A1 | `q2_residual.py` | `q2_residual_stage1.json`: `group.resid_N0` | `STAGE1_RESULTS.md` | participant scores reproduced. **verified** |
| H1, H3: the reservoir statistic is equivalent to the linear statistic (Results, reservoir) | confirmatory | same, §4 | `q2_residual.py`, `q2_group_merge.py` | `q2_residual_stage2_merged.json`: `H1`, `H3` | `STAGE2_RESULTS.md` | TOST reproduced from participant scores. The reservoir readouts themselves are recorded and depend on an external file whose revision is not pinned. **verified** |
| Shuffled-weight reservoir matches (Results, reservoir) | exploratory | `ROBUSTNESS_PLAN.md` | `weineck/robustness.py`, `merge_robustness.py` | `robustness/<row>.json`: `subjects.*.resid_R`, `resid_Rs`; `robustness_table.json` | `ROBUSTNESS_RESULTS.md` | table reproduced from row files. **verified** |
| Removing recurrence changes nothing (Results, reservoir) | exploratory | same | same | `robustness/rho0.json`, `baseline.json` | same | **verified** |
| Not explained by underfitting: linear world, pooled TRF (Results, H2) | exploratory | comparison fixed as code in `underfit_merge.py` before the run. Written rule in `UNDERFIT_CHECK.md` | `weineck/underfit_check.py`, `underfit_merge.py` | `underfit_merged.json`: `rows`, `decision` | `UNDERFIT_CHECK.md` | merge reproduced. **verified** |
| IAAFT split into spectral and phase-dependent parts (Results, H2) | exploratory | `ROBUSTNESS_PLAN.md` (row `iaaft`) | `robustness.py --row iaaft` | `robustness/iaaft.json`, `robustness/iaaft_components.json` | `ROBUSTNESS_RESULTS.md` | decomposition recomputed from `iaaft.json`. `iaaft_components.json` has no committed generator. **verified** |
| No robustness row flipped H2 (Results, H2) | exploratory | `ROBUSTNESS_PLAN.md` | `robustness.py`, `merge_robustness.py` | `robustness_table.json`: `flips`, `H2_robust` | `ROBUSTNESS_RESULTS.md` | reproduced. **verified** |
| Oscillator encoding models do not beat the TRF at held-out tempi (Results, oscillator models) | exploratory | `OSCILLATOR_DECISION_RULE.md` | `weineck/oscillator_bank.py`, `oscillator_heldout.py`, `oscillator_merge.py` | `oscillator_heldout_merged.json`: `delta_r_aug`, `p_aug`, `verdict`, `curve` | `THEORY3_RESULTS.md` | merge reproduced. **verified** |
| Recovery and false-positive worlds of that comparison (Methods) | simulated | same | `oscillator_heldout.py --simulate hopf`, `--simulate trf` | `oscillator_sim_hopf_merged.json`, `oscillator_sim_trf_merged.json` | `THEORY3_RESULTS.md` | merges reproduced. **verified** |
| Group-level (pooled) Theory 3 comparison (Results, oscillator models) | exploratory | same | `weineck/oscillator_group.py` | `oscillator_group_loto.json`, `oscillator_group_loto_summary.json` | `THEORY3_RESULTS.md` | summary recomputed. It has no committed generator. **inferred** |
| The rise of the tempo curve toward 4 Hz does not survive a fixed cycle count (Results, oscillator models) | exploratory | no plan document. Reading stated with the result in `CYCLE_COUNT_CONTROL.md` | `weineck/cycle_count_control.py` | `cycle_count_part{1..4}.json`, `cycle_count_summary.json` | `CYCLE_COUNT_CONTROL.md` | summary recomputed. It has no committed generator. **verified** |
| Thirteen-tempo curve (Q1) | confirmatory question, descriptive | `PREREGISTRATION_DRAFT.md` §1 | `weineck/tempo_curve.py` | `tempo_curve_stage{1,2}.json` | `STAGE2_RESULTS.md` | recorded. **inferred** |
| The committed rule has no false positives and 80 % power only at amplitude share 0.89 (Results, identifiability) | simulated | `IDENTIFIABILITY_PLAN.md` | `weineck/identifiability_precompute.py`, `identifiability_sim.py`, `identifiability_merge.py` | `identifiability.json`: `headline`, `false_positive_summary`, `cells` | `IDENTIFIABILITY_RESULTS.md` | merge reproduced from the committed cells. The cells cannot be regenerated (noise statistics, `REPRODUCIBILITY.md` §7). **verified** |
| Worlds B and C, nested regularization (Results, identifiability) | simulated | same, addendum A3 | `identifiability_sim.py --world`, `--nested`, `identifiability_merge_a3.py` | `identifiability.json`: `A3` | same | consistent. The merge needs the uncommitted statistics. **inferred** |
| Criterion 1 alone, and the regularization dependence of criterion 2 (Results, identifiability) | simulated, exploratory | same, addenda A4, A4.1 | `identifiability_sim.py --lampair`, `--diag`, `identifiability_merge_a4.py`, `identifiability_crit2_diag.py` | `identifiability.json`: `A4`; `identifiability/a4_summary.json`, `criterion2_diagnostic.json` | same | A4 merge reproduced. **verified** |
| Overlap of the evoked and oscillator predictions, variance explained by the TRF design (Results, identifiability) | exploratory | same | `identifiability_merge_a3.py`, `identifiability_procedure.py --rho-report` | `identifiability/prediction_overlap.json`, `component_correlation.json` | same | recorded. Needs the uncommitted statistics. **inferred** |
| Bound on structure a Hopf bank can express beyond the TRF, about 59 % of the amplitude (Results, identifiability) | exploratory, from simulated W80 | `FRAMING.md` item 11, addendum A4 | `make_figures.py` (`ms/ident`) | `figure_numbers.json`: `ms.ident`; `identifiability.json`: `A4` | `IDENTIFIABILITY_RESULTS.md`, `FRAMING.md` | arithmetic reproduced. Rests on simulated cells. **verified** |
| Instrument characterisation: flat gain 1.42 to 1.44, no detector separates evoked from oscillator drives (Methods, Discussion) | simulated | `PREREGISTRATION_DRAFT.md` §6 | `calibration/synthetic_calibration.py` | `calibration/results/synthetic_calibration_full.json` | `calibration/RESULTS.md` | linear-detector columns reproduced with a stand-in reservoir. Reservoir columns recorded. **inferred** |
| Power of the two-stage design | simulated | `PREREGISTRATION_DRAFT.md` §5, addendum A1 | `calibration/power_q2.py` | `calibration/results/power_q2_twostage.json`, `power_q2_n8.json` | `calibration/RESULTS.md` | reproduced. **verified** |

## 4. Figures

All figures are written by `weineck/figures/make_figures.py` to `docs/figures/tnsre/` (PDF and 300 dpi PNG).
Captions with source keys: `docs/FIGURES.md`.

| Figure | Content | Function | Source files |
|---|---|---|---|
| 1 | pipeline and one example trial | `fig1()` | schematic. Panel b from `weineck/results/fig1_traces.npz` (one 15.3 s trial of participant 10, stored so the figure can be rebuilt without the raw data) |
| 2 | stage 2: H2, and the H1 / H3 equivalence intervals | `fig2()` | `q2_residual_stage2_merged.json` |
| 3 | underfitting check, IAAFT decomposition | `fig3()` | `underfit_merged.json`, `robustness/iaaft.json`, `robustness/iaaft_components.json` (the caption also cites `residual_discrepancy_check.json`) |
| 4 | reservoir against shuffled weights and against no recurrence | `fig4()` | `robustness/<row>.json` |
| 5 | Theory 3 at held-out tempi, cycle-count control | `fig5()` | `oscillator_heldout_merged.json`, `oscillator_heldout_chunk*.json`, `cycle_count_summary.json` |
| 6 | identifiability of an oscillator component | `fig6()` | `identifiability.json` (`cells`, `A3`, `A4`), `oscillator_heldout_merged.json` |
| 7 | robustness grid | `fig7()` | `robustness_table.json`, `robustness/<row>.json` |

Status of all seven: regenerated in a copy of the tree, `figure_numbers.json` identical to the committed file
(645 values). The draft manuscript has no numbered tables. The result tables are in the results documents
named in section 3.

## 5. Methodological controls

| Control | Where specified | Code | Evidence |
|---|---|---|---|
| Stimulus-label shuffle null, 500 relabellings, own tempo never drawn | `PREREGISTRATION_DRAFT.md` §3 | `tagging.participant_shuffle_z` | synthetic tests. Simulated false-positive rate in `calibration/results/power_q2_*.json` |
| Rejected nulls (circular shift, phase randomisation, neighbour-debiased score, pseudo-tempo permutation) | same | `calibration/power_q2.py`, `pilot/nmedt_pilot_v2.py`, `nmedt_pilot_v3.py` | `calibration/RESULTS.md`, `pilot/RESULTS.md` |
| No leakage: the held-out trial never enters its own fit or its lambda selection | `q2_residual.py` docstring | `q2_residual.py`, `mtrf.py` | synthetic test of the estimator. Code reading |
| One-to-one trial matching | `weineck/README.md` | `weineck_loader.match_trials` and its callers | synthetic tests. Subgroup assignment checked for 34 of 34 participants against the stage-2 files |
| Equivalence bounds ±0.10, TOST | `PREREGISTRATION_DRAFT.md` §4 | `q2_group_merge.py` | synthetic test of the decision constants. Group tests reproduced |
| Seed rule and single-threaded BLAS for simulated cells | `IDENTIFIABILITY_PLAN.md` | `run_identifiability*.sh`, `identifiability_procedure.py` | seed rule checked on all cells that store a seed |
| Decision rules fixed before outputs | each plan document | commit order | `REPRODUCIBILITY.md` §6.3 |

## 6. Statements that occur only in the staged revision

| Staged passage (`staged_revisions.md`) | Macros | Source | Status |
|---|---|---|---|
| A2, NMED-T: the reservoir readout tracked the linear statistic song by song | `\NumNmedtSongs`, `\NumNmedtDiff` | `pilot/nmedt_tensong.py`, `pilot/results/nmedt_tensong.json`, `pilot/RESULTS.md`. Exploratory pilot that predates the frozen plan | recorded. **inferred** |
| B3, variance share accounting for the correlation of the two predictions | `\NumTierBVarRhoPct`, `\NumRhoMed`, `\NumWAVarRhoPct` and their ranges | `identifiability_procedure.py --rho-report`, `identifiability/component_correlation.json` | recorded. **inferred** |
| C5, Proposition 1: flat beat-band transfer of the reservoir | `\NumGainLo`, `\NumGainHi` | `calibration/results/synthetic_calibration_full.json` | recorded (reservoir columns). **inferred** |
| C6, Proposition 2: steady-state response as superposed transients | none | literature (`references.bib`: `galambos1981forty`, `bohorquez2008generation`, `capilla2011steady`) | the proposition and its proof are not in the repository |
| E8, ethics statement of the original study | none | Weineck et al. (2022), Methods | quoted from the source article |

## 7. What is missing for a complete map

1. The final manuscript text. Section and figure numbers above follow the six-page draft.
2. The statements and proofs of Propositions 1 and 2.
3. A DOI or official URL for the publication, and the release tag that corresponds to it
   (see the README, "Versioning and citation").
4. The pinned revision of the external reservoir file and the original noise-shape file
   (`REPRODUCIBILITY.md` §4 and §7).
