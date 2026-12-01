# Contributing and record-keeping conventions

This repository is the computational record of a completed study. Its value depends on the record staying
intact: plans that were fixed before results, results files that still follow from the code, and corrections
that are visible as corrections. These conventions apply to anyone changing the repository, including its
author. The science and the document index are in [`README.md`](README.md).

## 1. Evidence layers

Every result belongs to exactly one layer. Name the layer whenever a result is described.

| Layer | Rules | Results documents | Code | Committed outputs |
|---|---|---|---|---|
| Confirmatory (plan frozen before the group tests, stages 1 and 2) | `docs/PREREGISTRATION_DRAFT.md`, frozen at `935c80a`, addendum A1 | `docs/STAGE1_RESULTS.md`, `docs/STAGE2_RESULTS.md` | `weineck/weineck_loader.py`, `mtrf.py`, `tagging.py`, `q2_residual.py`, `q2_group_merge.py`, `tempo_curve.py` | `weineck/results/q2_residual_stage1.json`, `q2_residual_stage2_chunk{1,2,3}.json`, `q2_residual_stage2_merged.json`, `tempo_curve_stage{1,2}.json` |
| Exploratory follow-ups (after the stage-2 merge) | `docs/OSCILLATOR_DECISION_RULE.md`, `docs/ROBUSTNESS_PLAN.md`, `docs/IDENTIFIABILITY_PLAN.md` with addenda A3, A4, A4.1 | `docs/UNDERFIT_CHECK.md`, `docs/THEORY3_RESULTS.md`, `docs/ROBUSTNESS_RESULTS.md`, `docs/CYCLE_COUNT_CONTROL.md`, `docs/IDENTIFIABILITY_RESULTS.md` | `underfit_check.py`, `underfit_merge.py`, `oscillator_bank.py`, `oscillator_heldout.py`, `oscillator_group.py`, `oscillator_merge.py`, `robustness.py`, `merge_robustness.py`, `cycle_count_control.py`, `identifiability_precompute.py`, `identifiability_sim.py`, `identifiability_procedure.py`, `identifiability_merge.py`, `identifiability_merge_a3.py`, `identifiability_merge_a4.py`, `identifiability_crit2_diag.py` (all in `weineck/`) | `weineck/results/underfit_*`, `oscillator_*`, `robustness/`, `robustness_table.json`, `cycle_count_*`, `identifiability/`, `identifiability.json` |
| Pilot (predates the frozen plan, exploratory) | none | `pilot/RESULTS.md`, `docs/DESIGN_RATIONALE.md` | `pilot/nmedt_pilot.py` (the loader every other pilot script imports; its own statistic is superseded), `nmedt_pilot_v2.py` (a recorded negative result), `nmedt_pilot_v3.py` (tagging statistic, imported by v4 and the ten-song script), `nmedt_pilot_v4_units.py`, `nmedt_tensong.py` | `pilot/results/` |
| Calibration (synthetic) | none | `calibration/RESULTS.md` | `calibration/synthetic_calibration.py`, `calibration/power_q2.py` | `calibration/results/` |
| Manuscript tooling | docstring of `docs/manuscript/make_numbers.py` | `docs/FIGURES.md` (generated) | `weineck/figures/make_figures.py`, `docs/manuscript/make_numbers.py` | `docs/figures/tnsre/`, `figure_numbers.json`, `docs/manuscript/numbers.tex` |
| Generative-audio investigation (independent of the EEG study) | `extensions/rhythm_preserving_audio/EXPERIMENT_PLAN.md`, `DECISION_RULES.md` | `extensions/rhythm_preserving_audio/RESULTS.md` | `extensions/rhythm_preserving_audio/src/`, `experiments/` | `extensions/rhythm_preserving_audio/results/`, `figures/` |

One-off checks behind the data notes in `weineck/README.md`: `align_scan.py`, `trf_align_check.py`,
`resolve_trials.py`, `tempo_tiebreak_selftest.py`. `verify_mapping.py` is superseded.

## 2. Records that are not edited

* `docs/PREREGISTRATION_DRAFT.md`. Frozen at `935c80a`. Later changes are dated addenda appended at the end,
  never edits to the frozen text.
* `docs/OSCILLATOR_DECISION_RULE.md`, `docs/ROBUSTNESS_PLAN.md` and
  `extensions/rhythm_preserving_audio/DECISION_RULES.md`. A rule is fixed before the outputs it scores.
  `docs/IDENTIFIABILITY_PLAN.md` and `EXPERIMENT_PLAN.md` grow only by dated addenda.
* Every committed results file: all JSON, `fig1_traces.npz`, and the logs under `weineck/results/`,
  `calibration/results/`, `pilot/results/` and `extensions/rhythm_preserving_audio/results/`. Logs keep the
  paths of the machine that produced them.
* The original text of a results document. If a later analysis changes a reading, or a stated value turns out
  to be inaccurate, add a dated "Superseded" or "Correction" note in place and leave the original sentence
  as it was (see `docs/STAGE2_RESULTS.md`).
* `docs/manuscript/numbers.tex`, `docs/figures/tnsre/figure_numbers.json` and `docs/FIGURES.md` are generated.
  Regenerate them, never edit them by hand.

Scripts that produced committed results may be changed only in ways that leave their numerical behaviour
unchanged, with the equivalence demonstrated (section 5). A change that could alter a result is a new analysis
and follows section 6.

## 3. Invariants

`python3 -m unittest discover -s weineck/tests -v` checks the starred items. The others are checked by
reading.

* \* Stimulus features are at 128 Hz. A feature vector spans the listening window (marker S40 to S80) minus
  1.0 s trimmed from the start. A trial is matched to the one stimulus of its subgroup within ±20 ms. Trials
  with no candidate or several are dropped (`weineck_loader.match_trials`).
* \* The one-to-one rule (two trials claiming the same stimulus are both dropped) is applied by the callers,
  not by the loader: `q2_residual.py`, `underfit_check.load_participant_arrays`,
  `tempo_curve.tempo_known_trials`. A new caller must apply it too.
* \* TRF: ridge on lags 0 to 400 ms at 64 Hz, penalty scaled by the trace of X'X, bias unpenalised. The
  held-out trial never enters its own fit. `q2_residual.py`, `underfit_check.solve` and
  `identifiability_sim.ridge` are copies of the estimator in `mtrf.fit_trf` and must stay identical to it.
* Lambda is chosen from {0.1, 1, 10, 100} inside the training trials only (inner folds: the first 12 training
  trials). EEG band 0.5 to 30 Hz. Fronto-central set Fz, FC1, FC2, Cz, F3, F4, C3, C4.
* \* The tagging statistic follows `docs/PREREGISTRATION_DRAFT.md` section 3 (Welch, 10 s Hann segments, local
  quadratic baseline 0.15 to 0.8 Hz away, maximum over harmonics 1 and 2).
* \* Shuffle null: 500 relabellings, each trial relabelled with another grid tempo, all N trials kept. The
  participant scores use one `RandomState(int(subject))` shared across the twelve statistics in a fixed order.
* \* Stage-2 group tests: one-sided Wilcoxon at alpha 0.04 for H2, TOST bounds ±0.10 for H1 and H3
  (`q2_group_merge.py`).
* \* Theory 3 rule: median gain over the best TRF above zero with one-sided p < .01, and the Hopf-augmented
  model above the linear-bank-augmented model with p < .05 (`identifiability_sim.decide`,
  `oscillator_merge.py`).
* \* Identifiability cells: seed = `cksum("<w> <r> <trials> <ntempi>\n") % 100000`, single-threaded BLAS,
  gamma from `weineck/results/identifiability/calibration.json`.
* Reservoir: constructed as `LIFReservoir(seed=42)` and nothing else. Unit count, leak, threshold and
  spectral radius are the external file's defaults (`docs/REPRODUCIBILITY.md` section 4).
* Robustness rows change only the parameter they name (\* for the columns that can be checked from the
  committed JSON).

The duplicated building blocks (three ridge solvers, four `pc1()`, the shuffled-weight reservoir) were measured
to agree and are pinned together by tests. They are left duplicated on purpose: consolidating them would
change scripts behind committed results for no measured gain. The four `w80()` functions are not equivalent,
by design. They encode different reporting rules for different addenda.

## 4. Generated files and scripts that write into the tree

* `python3 weineck/figures/make_figures.py` writes `docs/figures/tnsre/*`, `figure_numbers.json` and
  `docs/FIGURES.md`. Then `python3 docs/manuscript/make_numbers.py` writes `numbers.tex`. `make_figures.py`
  resolves provenance commits from the Git log, so it needs the full history. A shallow clone fails.
* The merge scripts write to `weineck/results/` and `docs/figures/`. To re-check a merge without touching the
  record, export the tree (`git archive HEAD | tar -x -C <dir>`) and run there.
* `weineck/identifiability_merge.py` rewrites the base keys of `identifiability.json`. The `A3` key can only be
  regenerated by `identifiability_merge_a3.py`, which needs the uncommitted sufficient statistics.
* The identifiability queue scripts (`weineck/run_identifiability*.sh`) do nothing while their committed,
  empty queue files exist. That protects the committed cells from an accidental re-run.
  `weineck/run_robustness_queue.sh` skips every row whose result file exists, for the same reason.
  `robustness.py` itself writes to `results/robustness/<row>.json` unless `--out` is given. Pass `--out` when
  re-running a row.

## 5. Tests and equivalence checks

Run the test suite before and after any change (`docs/REPRODUCIBILITY.md` section 8). A failure in
`test_committed_results.py` means a committed result, or the code between two results, has changed. Do not
regenerate the expected file to make it pass.

For a change to a script behind a committed result, show equivalence: re-run the script in an exported copy
and compare its output with the committed file. State in the commit message what was compared and how.

## 6. Adding an analysis

The pattern for a follow-up analysis. The oscillator comparison, the robustness grid and the identifiability
map followed it. The underfitting check and the cycle-count control fell short of step 1
(`docs/REPRODUCIBILITY.md`, section 6.3).

1. Write a dated plan or rule document in `docs/` and commit it before any output exists. State the layer
   (exploratory unless the frozen plan already covers it), the decision rule, and what stays untouched. The
   commit is the timestamp.
2. Put new code in new files. Reuse `weineck_loader.py`, `mtrf.py` and `tagging.py` by import. If a
   confirmatory script cannot be reused as it is, wrap or copy it in the new file and say so.
3. Write outputs to new file names or a new sub-folder of `weineck/results/`. Never overwrite an earlier
   output.
4. Write a results document that names its layer in the title, the plan commit, the code and the output
   files. Apply the rule verbatim and report every row, including the unfavourable ones.
5. Add one row to the README document table and to the table in section 1 above. If the reading of an earlier
   result changes, add a dated note in that earlier document.

## 7. Reporting results

* Label every statement with its evidence type, in the scheme of the document being edited (measured,
  simulated, literature, interpretation; `\Conf`, `\Expl`, `\Simul` in the manuscript).
* A number in a document must exist in a committed results file. Name the file and key.
* A number for the manuscript goes into `make_figures.py` (`figure_numbers.json`) and then into
  `make_numbers.py` as a macro.
* A null or accuracy-limited result is reported as measured. It is not reworded into a positive claim.

## 8. Finding out why something was decided

Read in this order: the addenda at the end of the plan documents, the dated "Superseded" and "Correction" notes
in the results documents, `docs/FRAMING.md`, and then the commit messages, which carry the reasoning
(`git log --follow -- <file>`). The commits that matter most: `935c80a` (freeze), `73626a0` (addendum A1),
`b658693` (refactor of the Q2 script during stage 2), `c8b1503` (stage 2), `d54f0ef` (Theory 3 rule),
`70360de` (simulator generalised), `a78d143` (merge of the generative-audio investigation).

## 9. Long runs

Long runs were committed while in progress under messages that start with `Interim:` and say what is
finished. An interim file is not a result. A cell file with `datasets_done` below its target, or a robustness
row file without an `ended` key, is incomplete. `identifiability_procedure.py --out-dir` skips finished cells
and re-runs the others. `identifiability_sim.py` restarts a cell from its first dataset.

## 10. Version control

* Fetch the full history (`git fetch --unshallow`) before working with provenance.
* One branch per task, no unrelated edits, no reformatting of files that are not otherwise changed.
* History is not rewritten. Tags mark published states and are created by the author only.
* Changes under `extensions/` touch nothing outside it, and the other way round.
* Never commit raw EEG, audio, stimulus feature files, sufficient statistics, model weights or generated
  audio. The `.gitignore` files list the patterns.
* Licence, authorship and citation metadata are changed only by the author.
