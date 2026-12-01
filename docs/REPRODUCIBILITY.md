# Reproducibility guide and verification record

This document states what an independent researcher needs in order to re-run the EEG study, what has been
verified so far and at which level, and which parts cannot currently be reproduced. It does not claim more than
was run. The generative-audio investigation under `extensions/rhythm_preserving_audio/` has its own guide in
that folder.

Verification levels used below:

| Level | Meaning |
|---|---|
| **Reproduced** | the computation was re-run and its output compared with the committed file |
| **Synthetic** | tested on synthetic fixtures. This is never a reproduction of a number from real EEG |
| **Consistent** | checked for internal consistency against other committed files, without re-running the generating computation |
| **Recorded** | documented by the repository and its version history, not re-run |
| **Not reproducible at present** | cannot be regenerated from the repository and the public data, for the reason given |

## 1. What the repository contains and what it does not

Contained: all analysis code, every analysis plan and decision rule, per-trial statistic tables and
participant-level scores for all 34 participants, fitted identifiability kernels, all simulated cells, run logs,
figures, and the scripts that turn the results files into the manuscript's numbers.

Not contained, by design:

* **Raw EEG and stimulus features.** Public, see section 3.
* **The LIF reservoir implementation.** An external file, see section 4.
* **Identifiability sufficient statistics** (`weineck/results/identifiability/*.npy`, `stimuli_meta.npz`,
  `standardisation.npz`, `noise_shape.npz`). Several gigabytes of derived arrays, excluded by `.gitignore`.
  One of them cannot be rebuilt, see section 7.

The committed results are derived statistics. No raw signal is stored, with one stated exception:
`weineck/results/fig1_traces.npz` holds one 15.3 s example trial of participant 10 (five arrays at 64 Hz) for
Fig. 1b.

## 2. Environment

Python 3.13. The versions in [`requirements.txt`](../requirements.txt) were verified to reproduce every merge
output, the figure numbers and `numbers.tex` bit for bit (section 6).
[`requirements-lock.txt`](../requirements-lock.txt) lists the complete resolved environment, transitive
packages included, with which a fresh clone passed that check on 2026-11-30. The versions used for the original
raw-data runs are not recorded beyond "Python 3.13, numpy 2.x" (visible in committed tracebacks).

```bash
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

Three places where results could depend on versions, none of them tested across versions:
`scipy.stats.wilcoxon` method selection (p-values at n = 34), BLAS summation order (identifiability cells, at
the 1e-10 level), and `scipy.signal` filtering and resampling (per-trial statistics).

All computation is CPU only. The identifiability cells require single-threaded BLAS for exact reproduction
(`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`). The queue scripts and the test set this.

## 3. Data

No data are redistributed here. Obtain them from the original sources and observe their licences.

| Dataset | Source | Licence | Size | Used for |
|---|---|---|---|---|
| Weineck, Wen & Henry (2022), EEG during music at 13 tempi, 34 participants | OSF project `y5xhs`, doi:10.17605/OSF.IO/Y5XHS | CC BY 4.0 (stated in the project's `ReadMe.pdf`) | 14.1 GB (`rawEEGdata_examples/` 13.9 GB, `SourceData/` 0.2 GB) | every confirmatory and exploratory EEG analysis |
| NMED-T, cleaned per-song EEG, 20 participants, 10 songs | Stanford Digital Repository, https://purl.stanford.edu/jn859kj8079 | CC BY (3.0 on the record) | 39.7 GB | exploratory pilot only (`pilot/`) |

The stimulus features of the Weineck data (spectral flux, beat onsets, envelope, derivative, 128 Hz) are in
`SourceData/Figure1_SourceData1.mat` of the OSF project (a flat download from OSF names the file
`SourceData__Figure1_SourceData1.mat`, the name that appears in the committed logs). Every script that needs them takes the file as
`--feats`. The NMED-T audio is not distributed by its authors and is not used here.

Directory layout. Scripts read the data location from the environment variable `ARSPINET_DATA_DIR`, which
must contain `weineck2022/` and, for the pilot, `nmedt/`. The loader expects the BrainVision files of
`rawEEGdata_examples/` flat in `weineck2022/`, named `Musentrain_subj<N>_block<k>.vhdr` with their `.vmrk` and
`.eeg` files. The pilot expects the cleaned song files `song<NN>_Imputed.mat` in `nmedt/`. `SourceCode/` of the
OSF project is not needed. If the variable is unset,
the default is a directory `data_local/` next to the repository checkout, which is the layout the committed
results were produced with. `--data` overrides it per run. See `weineck/paths.py`. Two scripts that take no
`--feats` argument read the feature file from `ARSPINET_WEINECK_FEATS`: `weineck/run_robustness_queue.sh`, and
`weineck/figures/make_figures.py` when it rebuilds the Fig. 1b example traces.

Facts about the data that were established from the files themselves (marker codes, the 1.0 s feature offset,
subgroup recovery, the one-to-one matching rule and its yield) are in [`weineck/README.md`](../weineck/README.md).

## 4. External code: the ARSPI-Net LIF reservoir

Every reservoir readout uses the class `LIFReservoir` from the file
`chapter5Experiments/experiment_zero.py` of the ARSPI-Net dissertation codebase
(https://github.com/TheAwesomeAndy/dissoAdventureExperiments). That file is not part of this repository.
Scripts locate it through `ARSPINET_RESERVOIR_DIR`, which must name the directory that contains
`experiment_zero.py` itself (default: `chapter5Experiments/` in a checkout of that repository next to this
one).
Without it, the scripts that compute reservoir readouts stop at import with `No module named
'experiment_zero'`.

**Open provenance gap.** The revision of `experiment_zero.py` used for the committed runs was not recorded.
The scripts construct the reservoir as `LIFReservoir(seed=42)` and pass nothing else. The unit count (256), leak
(beta 0.05), threshold (0.5) and spectral radius (0.9) stated in the pre-registration are that file's defaults.
Nothing in this repository sets or asserts them. Two indirect checks are possible from committed files: the
`baseline` robustness row sets beta 0.05 explicitly and rescales the weights by 0.9 / 0.9, and it reproduces
the stage-2 values exactly, and the two rows with other beta values move the reservoir columns, so the `beta`
attribute is live and consistent with a default of 0.05. The default spectral radius, unit count and threshold
cannot be checked from here. The shuffled-weight control rescales to a spectral radius of 0.9, which matches
"same spectral radius" only if the default is 0.9.

Consequence. H2, the IAAFT decomposition, the underfitting check, Theory 3 and the identifiability map do not
pass through the reservoir. H1, H3, R minus Rs, the reservoir columns of the tempo curve, the calibration's
reservoir columns and the pilot do. Those results are recorded, and consistent across the committed files, but
they cannot be regenerated or audited by a third party until the file revision is pinned (commit hash and
SHA-256 of the file as used). That has not yet been done.

Note on execution. `q2_residual.py`, `tempo_curve.py`, `robustness.py` and `cycle_count_control.py` import the
reservoir when they start and compute its readouts in the same run as the reservoir-free statistics. They
therefore need the file to be present even when only H2 or the IAAFT decomposition is of interest.
`underfit_check.py`, `oscillator_heldout.py`, `oscillator_group.py` and the identifiability scripts do not
import it.

## 5. Run order

All commands are run from `weineck/` unless noted. `F` is the path to `Figure1_SourceData1.mat`. Outputs go to
the path given by `--out`. Write to a directory outside `weineck/results/` unless the intent is to add results.

| Step | Command | Committed output | Notes |
|---|---|---|---|
| Synthetic calibration | `python3 ../calibration/synthetic_calibration.py --n-rep 8 --tempi 1.0,1.5,2.0,2.5,3.0,4.0 --snrs 0.05,0.1,0.2,0.4` | `calibration/results/synthetic_calibration_full.json` | reservoir needed for the R columns |
| Power tables | `python3 ../calibration/power_q2.py --alphas 9:0.01,34:0.04 --amps 0.0,0.02,0.03,0.04 --reps 200 --out ...` and `python3 ../calibration/power_q2.py --alphas 8:0.01,34:0.04 --amps 0.0,0.03,0.04 --reps 200 --out ...` (arguments recovered from the committed files and the frozen plan, and confirmed by a byte-identical re-run) | `calibration/results/power_q2_twostage.json`, `power_q2_n8.json` | no data, no reservoir |
| Stage 1 (Q2) | `python3 q2_residual.py --feats F --subjects 10,11,12,13,14,16,17,18 --out ...` | `results/q2_residual_stage1.json` | reservoir needed |
| Stage 2 (Q2) | `python3 q2_residual.py --feats F --subjects <chunk> --out ...`, three chunks (participants 1 to 13, 14 to 25, 26 to 37), then `python3 q2_group_merge.py <merged.json> <chunk1> <chunk2> <chunk3>` | `results/q2_residual_stage2_chunk{1,2,3}.json`, `q2_residual_stage2_merged.json` | reservoir needed. Single-threaded BLAS |
| Tempo curve (Q1) | `python3 tempo_curve.py --feats F --subjects ... --out ...` | `results/tempo_curve_stage{1,2}.json` | reservoir needed |
| Underfitting check | `python3 underfit_check.py --feats F --subjects <chunk> --out ...`, then `python3 underfit_merge.py <merged> <chunks>` | `results/underfit_chunk{1,2,3}.json`, `underfit_merged.json` | |
| Theory 3 | `python3 oscillator_heldout.py --feats F --subjects <chunk> --out ...` (plus `--simulate hopf` and `--simulate trf` for the two validation worlds), then `python3 oscillator_merge.py <merged> <chunks>` for the real data and one further call per validation world, `python3 oscillator_merge.py results/oscillator_sim_hopf_merged.json results/oscillator_sim_hopf.json` and the same with `trf` | `results/oscillator_heldout_*`, `oscillator_sim_*` | about 15 minutes per participant |
| Robustness grid | `python3 robustness.py --row <row> --feats F --out ...` for each of the eleven rows (without `--out` the script writes to `results/robustness/<row>.json`, the committed file), then `python3 merge_robustness.py` | `results/robustness/<row>.json`, `results/robustness_table.json` | reservoir needed. 58 to 72 minutes per row. The merge also writes `results/robustness_table.md` |
| Cycle-count control | `python3 cycle_count_control.py --feats F --subjects <part> --out ...` | `results/cycle_count_part{1..4}.json` | reservoir needed |
| Identifiability, statistics | `python3 identifiability_precompute.py --feats F --part kernels`, then `--part stimuli` | `results/identifiability/kernels_*.json`. The statistics are not committed | **see section 7** |
| Identifiability, cells | `bash run_identifiability_queue.sh`, `run_identifiability_a3.sh`, `run_identifiability_a4.sh`, or `python3 identifiability_procedure.py ...` (README) | `results/identifiability/cells*/` | about 13 minutes per cell of 20 datasets. 91 minutes for a nested cell of 10 |
| Identifiability, merges | `python3 identifiability_merge.py`, then `identifiability_merge_a3.py` (needs the statistics), then `identifiability_merge_a4.py` | `results/identifiability.json`, `identifiability/a4_summary.json` | |
| Figures and numbers | `python3 figures/make_figures.py`, then `python3 ../docs/manuscript/make_numbers.py` | `docs/figures/tnsre/*`, `figure_numbers.json`, `docs/FIGURES.md`, `docs/manuscript/numbers.tex` | needs the full Git history, because provenance commits are resolved from the log |

Run times are taken from the committed logs (4 cores). They are observations from one machine, not benchmarks.

## 6. Verification record

### 6.1 Reproduced from committed intermediate files

These checks start from the committed per-trial statistics, row files and cells. They were first run in an
audit of commit `9df833d` on 2026-11-26. The column "2026-11-30" marks the checks repeated after
the scripts were made independent of their original filesystem location, in the environment of section 2 and
in a copy of the tree at a different location. "byte" means the regenerated file is byte-identical to the
committed one, "value" that the recomputed values equal the stored ones, "test" that the automated tests
repeat the check on every run, and "no" that the check rests on the earlier audit.

| Claim | Check | Result | 2026-11-30 |
|---|---|---|---|
| Stage-2 participant scores | all 12 scores for 34 participants recomputed from the committed per-trial grid statistics with `tagging.participant_shuffle_z` and the script's random-stream protocol | 3,300 trials, maximum difference 0.0 | test |
| Stage-1 participant scores | same, 8 participants, 719 trials | maximum difference 0.0 | no |
| Stage-2 group tests and the H2 result | `q2_group_merge.py` re-run on the three committed chunk files | median delta 0.2283, 31 of 34 positive, p = 7.97e-9, H1 and H3 equivalent | byte, test |
| Theory 3 merge and both validation worlds | `oscillator_merge.py` re-run three times | identical | byte |
| Underfitting merge | `underfit_merge.py` re-run | identical (0.039 against 0.228) | byte |
| Eleven-row robustness table | `merge_robustness.py` re-run | identical | byte |
| Each robustness row changes only what it names | every row compared with the baseline row per participant | seed, rho and beta rows: reservoir-free columns identical, reservoir columns move. TRF rows: drive columns identical | test |
| IAAFT decomposition | recomputed from `robustness/iaaft.json` | spectral 0.1562, phase-dependent 0.0451, 26 of 34 positive, p = 0.00025 | value |
| Identifiability base map | `identifiability_merge.py` re-run | W80 = 0.893, false-positive rate 0.0 in all 18 evoked-only cells. Both heat-map images identical | byte |
| Identifiability addendum A4 | `identifiability_merge_a4.py` re-run | identical | byte |
| Decision rule applied in every cell | `supported` recomputed from the stored statistics, rates recomputed from `supported`, gamma compared with `calibration.json`, seeds compared with the seed rule | 0 mismatches over 141 cells | test |
| Cycle-count summary, group-level Theory 3 summary | recomputed from the part files (these two summaries have no committed generator) | match | no |
| Figure numbers and manuscript macros | `make_figures.py` then `make_numbers.py` re-run | `figure_numbers.json` (645 values), `docs/FIGURES.md` and `numbers.tex` (175 macros) | byte. The tests cover `numbers.tex` only |
| Pre-registration power tables | `calibration/power_q2.py` re-run with the stated arguments | JSON and log text identical (a simulation reproduced, not an EEG number) | byte |
| Stage-2 refactor equivalence | per-trial statistics and scores of the seven unchanged stage-1 participants compared between the stage-1 and stage-2 files | maximum difference 1.3e-11 (per-trial), 3.4e-13 (scores), identical lambda choices | value |

Figure images. The images were rendered with the Inter font, hinting off and a figure resolution of 200 dpi.
These settings used to come from a machine-wide matplotlib configuration and are now set in the figure scripts.
With them, the PNG files of figures 1 and 6 and both identifiability heat maps regenerate byte for byte, also
on a machine without that configuration, provided the Inter font is installed. Without the font matplotlib
falls back to DejaVu Sans: the numbers are unchanged and the images differ. The PNG files of figures 2, 3, 4, 5
and 7 were last committed on 2026-11-11 (`9e0f343`). Their plotting code has not changed since and their
numbers are identical, but a re-render differs from the committed images at the sub-pixel level: between
0.5 % and 2 % of pixels differ at all, under 1 % by more than a tenth of the intensity range, and figures 4
and 7 come out one pixel narrower. The cause was not established. The committed images were left as they are.
The PDF files embed their creation time and are never byte-identical.

The automated tests repeat most of this table on every run (section 8).

### 6.2 Recorded, not re-run

* Everything upstream of the per-trial statistics: reading the EEG, trial matching, filtering, the TRF fits,
  the residuals and the reservoir readouts. The public data make this reproducible in principle for every
  reservoir-free quantity. It has not been re-run by a third party.
* All 141 identifiability cells as simulations (section 7).
* The NMED-T pilot, the alignment checks in `weineck/README.md`, the tempo curve.
* The reservoir columns of the synthetic calibration and the instrument gain range quoted from them.

### 6.3 The decision record

The order of commits supports the claim that rules preceded results. The pre-registration body is unchanged
since the freeze commit `935c80a` apart from appended addenda and one status line (`a88b923`, which records
the commit hash). Addendum A1 was committed when the stage-1 log held participant lines and no group table.
The Theory 3 rule, the robustness plan, the identifiability plan and its addenda A3, A4 and A4.1 were each
committed before the first output they govern. Two exploratory analyses have a weaker record. For the
underfitting check, what was committed before the first output (`8f89920`) is the comparison itself, as code in
`underfit_merge.py`. Its written decision rule first appears in the commit that reports the results
(`932787f`). The cycle-count control has no plan document: its script was committed (`a40b615`) before its
outputs (`7b3f2b8`), and the reading is stated with the result. No confirmatory results file was modified after the commit that
reported it. Limits of this evidence: the plan was frozen in this repository's history and was not deposited
with an external registry, commit timestamps are set by the committer, and version history cannot show what
was seen before it was committed. The pre-registration's own disclosure sections state what had been seen.

Two points of the record that a reader should know. The stage-2 numbers come from a computationally refactored
`q2_residual.py` (commit `b658693`), not from the script as it stood at the freeze. On the seven stage-1
participants whose data did not change, the two agree to 1.3e-11 on per-trial statistics and 3.5e-13 on
scores, with identical lambda choices. Participant 18 has 71 trials at stage 1 and 89 at stage 2, because its
fourth recording block was fetched between the stages, as addendum A1 and the launch commit state.

## 7. The identifiability noise statistics: what can and cannot be reconstructed

The identifiability map (Fig. 6, `docs/IDENTIFIABILITY_RESULTS.md`) simulates participants from fitted
kernels, real stimulus features and a bank of noise realisations with the pooled spectral shape of the real
TRF residuals. The simulator works from precomputed sufficient statistics. One input to those statistics has
no recorded origin.

**The defect.** As the committed runs used it, `identifiability_precompute.py --part kernels` fitted the
kernels, wrote them, and then called `noise_shape()`, which stacked Welch spectra with `nperseg = 512`. A residual trial shorter than 512 samples
(8 s at 64 Hz) yields a shorter spectrum, and the stack failed. Both committed kernel logs
(`results/identifiability/kernels_part{1,2}.log`) end in that exception, after the kernels were saved. Had the
step succeeded, it would have written `noise_shape_<first subject>.npz`. The stimuli part reads
`noise_shape.npz` and otherwise falls back to a 1/f shape with a printed warning. The committed `stimuli.log`
contains no warning, so a file named `noise_shape.npz` existed when the committed statistics were built. How
that file was produced is not recorded in the code, the documents or the commit messages. It is not in the
repository (`*.npz` is ignored).

**What follows, artifact by artifact.**

| Artifact | Committed | Can be rebuilt from repository plus public data | Status |
|---|---|---|---|
| Fitted kernels `kernels_*.json` (34 participants) | yes | yes in principle (deterministic ridge fits). Not yet re-run | Recorded |
| Bank standardisation, Gram matrices `A_*.npy`, `C_*.npy` | no | yes in principle (deterministic functions of the feature file) | Recorded |
| Pooled residual noise shape `noise_shape.npz` | no | **no**: the procedure that produced the file used is unknown. Since 2026-12-01 the documented commands build a noise shape by a defined procedure, but not that file | Not reproducible at present |
| Noise bank inside `stimuli_meta.npz` (`Bn_*`, `nsum`, `nsq`) | no | **no**: depends on the noise shape | Not reproducible at present |
| Noise scale `calibration.json` (gamma per target r) | yes | no (calibrated on the noise bank). The committed values are usable as they are | Consistent |
| The 141 simulated cells, `cells*/` | yes, with per-dataset values | **not bit for bit**. A rebuilt noise bank is a different random bank. Statistical agreement within the binomial uncertainty of each cell is expected but untested | Consistent |
| `identifiability.json` base keys and `A4`, `a4_summary.json` | yes | yes, from the committed cells | Reproduced |
| `identifiability.json` key `A3`, `criterion2_diagnostic.json`, `prediction_overlap.json`, `component_correlation.json` | yes | not without the sufficient statistics (the Gram matrices suffice for the last three, the noise bank is not involved) | Recorded |

**Which reported results are affected.**

* Not affected: every result on real EEG. H1, H2, H3, the underfitting check, the IAAFT decomposition, the
  robustness grid, the cycle-count control and the Theory 3 comparison on the real data never touch the noise
  bank.
* Affected in reproducibility, not in internal consistency: every simulated rate and every W80 value. That
  covers the 0.89 headline of the committed rule, the World B, World C and nested-lambda values, the
  criterion-1 values of addendum A4, and therefore the exploratory bound of about 0.59 on the real data, which
  is read off the simulated W80. These numbers follow exactly from the committed cells. The cells cannot
  be regenerated.
* The description of the noise in `docs/IDENTIFIABILITY_RESULTS.md` ("Gaussian with the pooled residual
  spectrum shape and no spectral lines") is consistent with the code path and with the absence of the fallback
  warning. It cannot be confirmed beyond that.
* The regression test that re-runs a committed cell from its seed (`weineck/tests/test_identifiability_procedure.py`)
  needs the original statistics. It has only ever run on the machine that produced them and is skipped
  elsewhere.

**Correction of the procedure (2026-12-01).** The identifiability procedure is offered as a tool for other
studies, so its documented commands have to run. They now do. `noise_shape()` leaves out residual trials
shorter than 512 samples instead of failing. Each kernels run writes its mean log spectrum with its trial count
(`noise_shape_<first subject>.npz`), and the stimuli part combines those files into `noise_shape.npz` when that
file does not exist. For trials of 512 samples or more the computation is the one in the original code, which
the tests check. The kernel fits are unchanged. A noise bank built this way is defined and reproducible. It is
not the bank behind the committed cells, so a map computed from it is a new map.

**What was not done, and why.** The committed cells were not regenerated with the corrected procedure. That
would be a new analysis: it needs the public raw data (not reachable from the environment used for this
revision) and about 30 CPU-hours, and its results would differ from the numbers in the article under review.
If it is done, it should follow the repository's convention for new analyses: a dated addendum to
`docs/IDENTIFIABILITY_PLAN.md` committed before the cells are run, stating that W80 at the operating point is
compared with the committed 0.89 and that any difference is reported. Recovering the original
`noise_shape.npz`, if a copy exists outside the repository, would close the gap without a new analysis.

## 8. Tests

```bash
python3 -m unittest discover -s weineck/tests -v
```

No data are needed. About two seconds. 64 tests, of which 3 are skipped on a fresh clone.

* `test_pipeline_invariants.py` (synthetic): trial matching, the lag matrix, kernel recovery, leave-one-trial-out
  against an explicit refit, agreement of the three ridge implementations, the tagging statistic against an
  independent implementation of the pre-registered definition, the shuffle null, the Theory 3 decision rule.
* `test_committed_results.py` (consistency): the committed summary files follow from the files they were built
  from, `numbers.tex` is what `make_numbers.py` writes, and the merge scripts no longer drop or overwrite
  parts of the record. A failure means a committed result, or the code between two results, has changed.
* `test_identifiability_procedure.py`: the seed rule and summary statistics always run. Three tests need the
  sufficient statistics and are **skipped** when they are absent: two re-run a committed cell and one
  recomputes a component correlation. On a fresh clone the skip is
  expected, and it means "exact reproduction not checked here", not "passed".

Passing tests show that the committed record is internally consistent and that the building blocks behave as
specified. They are not evidence that the study has been reproduced from raw data.

## 9. Known issues and open questions

Engineering and provenance:

1. Reservoir revision not pinned (section 4).
2. Identifiability noise shape not reproducible (section 7).
3. Six committed outputs have no committed generating script: `cycle_count_summary.json`,
   `oscillator_group_loto_summary.json`, `robustness/iaaft_components.json`, the assembly of
   `robustness/iaaft.json` from its five part files, `residual_discrepancy_check.json` and
   `identifiability/prediction_overlap.json`. The first four were recomputed independently from the files they
   summarise and match. `residual_discrepancy_check.json` needs the raw data and `prediction_overlap.json`
   needs the uncommitted statistics.
4. Interim and scratch outputs sit beside results without a marker: `oscillator_interim_partial.json`,
   `oscillator_sim_hopf_partial.json`, `osc_smoke_subj{10,14}.json`, `robustness/iaaft_part{0..4}.json`,
   `iaaft_split.json`, six empty queue and lock files, and `calibration/results/power_q2.json` (superseded by
   the two-stage table). They are kept as part of the record. None is a result.
5. Run logs and tracebacks under `results/` keep the absolute paths of the machine they were produced on.
   They are records and were not edited.
6. The raw-data stage of the confirmatory pipeline (`q2_residual.main`) has no automated test, because its
   science and file handling share one function. Its pure building blocks are tested.
7. The manuscript source in `docs/manuscript/` is an earlier six-page draft. The longer revision is not in the
   repository (see `docs/TRACEABILITY.md`).

Scientific questions raised by the audit, none of which changes a committed result:

1. **Lambda at the edge of its grid.** In the stage-2 chunks the smallest penalty, 0.1, was selected for 1,974
   of 3,300 held-out trials (0.1: 1,974, 1: 932, 10: 234, 100: 160). A selection that mostly returns its
   boundary may be censored. The linear-world simulation ran through the same grid and left a residual effect
   of 0.039 against 0.228, which argues against the grid edge explaining H2. It does not test a wider grid.
2. **Inner validation folds.** Lambda is selected on the first 12 training trials in recording order. This was
   in the code at the freeze. The frozen text says "nested CV within participant".
3. **"Recomputed here, must match stage 2"** in the underfitting check holds for the group median and the count
   of positive participants, not for every participant: the two pipelines score the residual at slightly
   different lengths (up to 4 samples), and per-participant values differ by up to 0.024
   (`residual_discrepancy_check.json`).
4. **The shuffle null's 5 % exclusion** is implemented on a placeholder grid for any grid size other than 13.
   No committed result uses another grid. A second dataset would.
5. **Cell count.** The macro `\NumNCells` resolves to 102, which includes 8 refinement cells added by addendum
   A3. The documents describe the base grid as 94 cells plus addenda.
6. **Stated tolerances.** Dated notes in `docs/STAGE2_RESULTS.md` and `docs/IDENTIFIABILITY_RESULTS.md` record
   that two stated numerical tolerances are tighter than what the committed files support. Decisions are
   identical in every case.
