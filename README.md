# ARSPI-Net rhythmic entrainment

**Beat-Locked EEG Measures Stimulus-Locked Processing: Calibrated Bounds on Detecting Neural Entrainment**

Andrew Lane, PhD

**At a glance.** On open music-listening EEG (Weineck, Wen & Henry 2022; 34 participants, 3,300 trials), a cross-validated linear encoding model leaves residual beat-locked power (confirmatory: median δ = 0.228 [0.121, 0.277], 31/34 participants positive, p = 8.0×10⁻⁹). A fixed spiking reservoir, used here as a measurement operator rather than a classifier, is equivalent to its own linear input (90% intervals inside ±0.10). Oscillator-bank models do not beat the TRF at held-out tempi; an identifiability map shows why that comparison is weak.

A separate, non-EEG investigation in [`extensions/rhythm_preserving_audio/`](extensions/rhythm_preserving_audio/) trains two small rectified-flow latent editors and finds that source-latent conditioning improves floor-normalised onset F1 by +0.206 [0.132, 0.283] at matched spectral change (exploratory, synthetic audio, n = 8). The matched comparison lies below the oracle re-synthesis level, a region the frozen rules label “no effective edit.”

[Manuscript draft](docs/manuscript/) · [Fig. 2 (confirmatory test)](docs/figures/tnsre/fig2_confirmatory.png) · [Audio RESULTS.md](extensions/rhythm_preserving_audio/RESULTS.md) · [Reproducibility](docs/REPRODUCIBILITY.md)

This repository is the computational companion of the article above, a study of beat-locked EEG during music
listening. It holds the
analysis plan as it was frozen before the group tests, every later plan and decision rule,
the analysis code, the derived results for all participants, and the scripts that generate the manuscript's
figures and numbers from those results.

* **Associated article.** Andrew A. Lane, "Beat-Locked EEG Measures Stimulus-Locked Processing: Calibrated
  Bounds on Detecting Neural Entrainment". Under review. The DOI will be added on acceptance.
  [`docs/manuscript/`](docs/manuscript/) holds an earlier six-page draft under a working title. The submitted
  text is not in the repository.
* **Data.** Weineck, Wen & Henry (2022), open EEG, 34 participants, music at 13 tempi. Not redistributed here.
* **Status of the study.** Confirmatory two-stage test complete. Exploratory follow-ups and the identifiability
  simulation complete. Generalization to a second dataset not done.
* **Beyond the manuscript.** [`extensions/rhythm_preserving_audio/`](extensions/rhythm_preserving_audio/) holds a
  separate investigation that is not part of the EEG study or its manuscript.

## 1. The scientific problem

Rhythmic music produces EEG activity at the beat frequency. Two accounts of that activity have been argued for
more than a decade. In one, endogenous neural oscillators are entrained by the stimulus. In the other, each
sound event evokes a transient response and the responses superpose. The accounts matter because they describe
different dynamical systems: an autonomous nonlinear oscillator with its own state, or a driven system whose
output is a filtered copy of its input.

The difficulty is one of identifiability. Scalp EEG is a noisy, partial observation of the underlying system,
and the input here is nearly periodic. A linear time-invariant system driven by a periodic input, and an
oscillator locked to that input, both produce a line spectrum at the beat and its harmonics. Magnitude
statistics at the beat frequency therefore cannot separate the two, which is why frequency-tagging amplitudes
have not settled the question. In single listens the stimulus-locked part of the signal is also small: a
cross-validated linear model predicts held-out EEG at a correlation of about 0.04.

This study does not ask whether the brain entrains. It asks three narrower questions that these data can
answer, and it measures how much each answer can bear.

1. **What does a linear encoding model leave behind?** After a cross-validated temporal response function
   (TRF) of four stimulus features is subtracted, does the residual still carry beat-locked power (H2)?
2. **Does a fixed nonlinear system add information?** A spiking reservoir is a fixed, untrained nonlinear
   dynamical system. Read out linearly, does it detect beat-locked structure that a linear statistic misses,
   on the EEG (H1) and on the residual (H3)?
3. **What can an explicit model comparison decide?** At held-out tempi, does an oscillator-bank encoding model
   predict the EEG better than the TRF? And, given the signal-to-noise ratio of these data, how large would an
   oscillator's contribution have to be before that comparison could detect it?

## 2. Contributions

* A pre-specified, calibrated test of residual beat-locking, with its null model validated in simulation and
  the rejected null models recorded with their measured false-positive rates.
* A measured equivalence result for a fixed spiking reservoir against its own linear input, with a
  weight-shuffled control. It is a negative result about the instrument, reported as such.
* An identifiability map of the oscillator-versus-evoked comparison at held-out tempi: where the comparison
  can decide, where it cannot, and how strongly its verdict depends on the regularization of the models being
  compared. The procedure is provided as a documented entry point
  ([`weineck/identifiability_procedure.py`](weineck/identifiability_procedure.py)).

Novelty is claimed for none of the component techniques. The TRF, frequency tagging, reservoir computing,
surrogate methods and Hopf-oscillator models are established. What the study adds is the calibrated chain from
question to bound, on open data, with the evidence for each link in this repository.

## 3. How to read the evidence

Every result carries one of three labels, used consistently in the documents and the manuscript.

| Label | Meaning here |
|---|---|
| **Confirmatory** | Specified in the analysis plan frozen at commit `935c80a` (2026-11-09) before any group-level test: two-stage design, hypotheses H1 to H3, statistic, null, equivalence bounds |
| **Exploratory** | Run after the stage-2 result was known. The oscillator comparison, the robustness grid and the identifiability map each have a plan or decision rule committed before their first output. For the underfitting check the comparison was committed as code before it ran and its written rule appears with the results. The cycle-count control has no separate plan |
| **Simulated** | Computed on synthetic or simulated signals, never a statement about measured EEG |

The documents call the frozen plan the pre-registration. It was frozen in this repository's version history
and was not deposited with an external registry. What can be verified is the order of commits: the plan and
its addendum precede the results they govern, and no confirmatory results file was modified afterwards
([`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md), section 6.3).

Plans, decision rules and results documents are kept as they were written. Corrections appear as dated notes
beside the original text, and the frozen documents retain their working vocabulary. Labels such as L, N0, R,
Rs, Q1, Q2, "Theory 3", W80 and "World A" are defined in [`docs/GLOSSARY.md`](docs/GLOSSARY.md).

## 4. Principal findings

Effect sizes are the per-trial standardized effect δ: the mean over trials of the tagging statistic at the
trial's own tempo minus its mean at the other grid tempi, divided by its standard deviation across trials.
Intervals are 95 % bootstrap intervals over participants unless stated. n = 34 participants, 3,300 trials.

| Finding | Evidence | Layer |
|---|---|---|
| **H2 supported.** The TRF residual keeps beat-locked power | median δ = 0.228 [0.121, 0.277], 31 of 34 participants positive, one-sided Wilcoxon p = 8.0 × 10⁻⁹ at α = 0.04. Stage 1 alone (8 participants) was inconclusive: p = 0.055 against α = 0.01 | Confirmatory |
| **H1, H3: the reservoir is equivalent to its linear input.** | reservoir minus linear statistic, 90 % intervals [−0.010, +0.003] on the EEG and [−0.007, +0.006] on the residual, inside the equivalence bounds of ±0.10 | Confirmatory |
| Shuffling the reservoir's recurrent weights, or removing recurrence, changes nothing | R minus shuffled: −0.0045 [−0.011, +0.006]. R at spectral radius 0.9 minus 0: −0.0035 [−0.016, +0.013], per-participant correlation 0.984 | Exploratory |
| The residual is not an underfitting artifact | a simulated linear world through the identical pipeline leaves δ = 0.039 against the real 0.228 (p = 7.3 × 10⁻⁸). A pooled 33-participant TRF leaves 0.245 | Exploratory, simulated |
| The residual is mostly spectral, with a smaller phase-dependent part | IAAFT surrogates retain 0.156 [0.113, 0.231] and remove 0.045 [0.022, 0.072], 26 of 34 positive, p = 0.0003 | Exploratory |
| Oscillator-bank encoding models do not beat the TRF at held-out tempi | Hopf bank plus TRF minus best TRF: median Δr = −0.010, 3 of 34 positive, p = 1.00, negative at all 13 held-out tempi | Exploratory |
| The apparent preference for fast tempi is a cycle-count artifact | participant slopes fall from +0.484 z/Hz (p = 0.0001) to +0.015 z/Hz (p = 0.37) when every tempo is scored on the same number of beat cycles | Exploratory |
| The oscillator comparison is conservative and weak | false-positive rate 0.00 in every evoked-only cell (upper 95 % bound 0.17 with 20 datasets). 80 % power is reached only when the oscillator supplies about 89 % of the stimulus-locked amplitude. The second criterion of the rule has no regularization-stable answer | Simulated |
| What the null on real data excludes | at about 80 % power, structure a Hopf bank can express beyond the TRF above about 59 % of the stimulus-locked amplitude (about 45 % of its variance). A weak exclusion, and not guaranteed conservative | Exploratory, from simulated power |
| No robustness row changed a verdict | 0 of 11 rows (seeds, spectral radius, leak, TRF variants, IAAFT) | Exploratory |

![Stage 2 of the confirmatory test](docs/figures/tnsre/fig2_confirmatory.png)

*Fig. 2 of the manuscript. (a) Beat-locking effect δ per participant on the EEG drive and on the TRF residual.
Lines join participants. Diamonds show the median with its 95 % bootstrap interval. (b) Reservoir statistic
minus comparison statistic, mean with 90 % t interval, against the equivalence bounds of ±0.10 (shaded). The
reservoir exceeds the envelope and squared-signal statistics only because those are null on the residual.
Source: `weineck/results/q2_residual_stage2_merged.json`.*

![Identifiability of an oscillator component](docs/figures/tnsre/fig6_identifiability.png)

*Fig. 6 of the manuscript (simulated). (a) Rate at which the committed decision rule reports "oscillator
supported" (solid) and at which its first criterion alone passes (dotted), against the oscillator's share w of
the stimulus-locked amplitude, at the operating point of the real data (held-out r 0.04, 40 trials per tempo,
12 training tempi). (b) Median gain in held-out correlation of the oscillator-augmented model over the TRF,
against w. The horizontal line is the real data. Source: `weineck/results/identifiability.json`.*

What these results do not show. H2 is a statement about one linear encoding model with four features and lags
of 0 to 400 ms. It is not evidence for oscillators. The failure of the oscillator models at held-out tempi is
not evidence against oscillators below the bound stated above. The reservoir result concerns one reservoir
configuration on one task and says nothing about reservoirs as classifiers.

## 5. Method in brief

* **Data.** EEG of Weineck, Wen & Henry (2022): 34 participants, 32 channels, music time-stretched to 13 tempi
  from 1 to 4 Hz. Stimulus features (spectral flux, beat onsets, envelope, envelope derivative) come from the
  authors' source data and are matched to trials one-to-one by duration. Ambiguous trials are dropped.
* **Linear encoding model.** Per participant, a ridge TRF with lags 0 to 400 ms, the penalty chosen by nested
  leave-one-trial-out cross-validation, predicts each held-out trial. The residual is the EEG minus that
  prediction. The target is the mean of eight fronto-central channels, band-passed 0.5 to 30 Hz.
* **One statistic for every signal.** Welch power at the trial's own tempo and its octave, relative to a
  local baseline, compared with the same score at the other grid tempi. The null relabels trials with other
  tempi (500 shuffles). Circular-shift and phase-randomisation nulls were rejected because they are invariant
  for magnitude statistics on a periodic grid.
* **Reservoir.** The ARSPI-Net leaky integrate-and-fire reservoir (256 units, fixed weights), driven by the
  EEG or by the residual, read out as the first principal component across units. Controls: shuffled recurrent
  weights, no recurrence, other seeds and leaks.
* **Oscillator encoding models.** Banks of driven Hopf oscillators, resonate-and-fire units and linear damped
  oscillators, fitted by ridge regression and evaluated at held-out tempi under a decision rule fixed in
  advance.
* **Identifiability simulation.** Simulated participants built from the real fitted kernels and the real
  stimulus features, with an oscillator component of known amplitude share w and noise scaled to the observed
  held-out correlation, passed through the identical comparison and rule.

The reasoning behind the design, including the proposal it replaced and the pilot that changed it, is in
[`docs/DESIGN_RATIONALE.md`](docs/DESIGN_RATIONALE.md). The full statement of results with evidence labels is
in [`docs/FRAMING.md`](docs/FRAMING.md).

## 6. Relation to the ARSPI-Net research programme

ARSPI-Net was introduced as a spiking-reservoir feature extractor for affective EEG classification (Lane, Tang
& Nelson, 2024, doi:[10.1109/LISAT63094.2024.10808138](https://doi.org/10.1109/LISAT63094.2024.10808138)).
This study uses the same reservoir for a different purpose: as a fixed measurement operator whose transfer
characteristics are calibrated before it is applied, and whose contribution is tested against a linear
statistic and a weight-shuffled control instead of being assumed. The measured outcome is that, in the beat
band and at this configuration, the reservoir's linear readout is a scaled copy of its input. The study shares
no code with the affective-decoding work apart from the reservoir class itself
([`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md), section 4).

## 7. Repository organization

**Research associated with the manuscript**

| Path | Contents |
|---|---|
| [`docs/PREREGISTRATION_DRAFT.md`](docs/PREREGISTRATION_DRAFT.md) | the analysis plan, frozen at `935c80a`, with addendum A1 |
| [`weineck/`](weineck/) | all analysis code for the Weineck data: loader and trial matching, TRF, tagging statistic and null, confirmatory pipeline, exploratory follow-ups, identifiability simulation. [`weineck/README.md`](weineck/README.md) documents the data facts established from the files |
| [`weineck/results/`](weineck/results/) | derived results: per-trial statistics and participant scores, row files of the robustness grid, simulated cells, run logs |
| [`weineck/figures/make_figures.py`](weineck/figures/make_figures.py), [`docs/figures/tnsre/`](docs/figures/tnsre/), [`docs/FIGURES.md`](docs/FIGURES.md) | the seven manuscript figures, their numbers and generated captions |
| [`docs/manuscript/`](docs/manuscript/) | manuscript draft, the generated macro file `numbers.tex` and its generator, bibliography |
| [`calibration/`](calibration/) | synthetic calibration of every detector and the power simulations of the two-stage design |

**Supporting and supplementary material**

| Path | Contents |
|---|---|
| [`pilot/`](pilot/) | feasibility pilot on the NMED-T dataset. It predates the frozen plan and is exploratory |
| [`docs/lit_*.md`](docs/) | working literature notes compiled during study design |
| [`weineck/tests/`](weineck/tests/) | automated tests: pipeline invariants on synthetic fixtures, consistency of the committed results |

**Scientific documentation**

| Document | What it holds |
|---|---|
| [`docs/FRAMING.md`](docs/FRAMING.md) | the question, and every result with its evidence label |
| [`docs/DESIGN_RATIONALE.md`](docs/DESIGN_RATIONALE.md) | how the initial proposal became the frozen design |
| [`docs/STAGE1_RESULTS.md`](docs/STAGE1_RESULTS.md), [`docs/STAGE2_RESULTS.md`](docs/STAGE2_RESULTS.md) | confirmatory results, read against the frozen plan |
| [`docs/UNDERFIT_CHECK.md`](docs/UNDERFIT_CHECK.md) | exploratory: H2 is not explained by underfitting |
| [`docs/OSCILLATOR_DECISION_RULE.md`](docs/OSCILLATOR_DECISION_RULE.md), [`docs/THEORY3_RESULTS.md`](docs/THEORY3_RESULTS.md) | exploratory: oscillator encoding models at held-out tempi, rule fixed in advance |
| [`docs/ROBUSTNESS_PLAN.md`](docs/ROBUSTNESS_PLAN.md), [`docs/ROBUSTNESS_RESULTS.md`](docs/ROBUSTNESS_RESULTS.md) | exploratory: eleven-row robustness grid and the IAAFT decomposition |
| [`docs/CYCLE_COUNT_CONTROL.md`](docs/CYCLE_COUNT_CONTROL.md) | exploratory: tempo curve rescored on a fixed number of beat cycles |
| [`docs/IDENTIFIABILITY_PLAN.md`](docs/IDENTIFIABILITY_PLAN.md), [`docs/IDENTIFIABILITY_RESULTS.md`](docs/IDENTIFIABILITY_RESULTS.md) | simulated: what the oscillator comparison can detect, with addenda A3, A4 and A4.1 |
| [`docs/GLOSSARY.md`](docs/GLOSSARY.md) | the labels and working vocabulary of the plans and results documents |
| [`docs/TRACEABILITY.md`](docs/TRACEABILITY.md) | from each manuscript statement to its code, results file and reproduction status |
| [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md) | environment, data, run order, verification record, known issues |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | record-keeping conventions: evidence layers, records that are not edited, invariants, how to add an analysis |

**Research extending beyond the manuscript**

| Path | Contents |
|---|---|
| [`extensions/rhythm_preserving_audio/`](extensions/rhythm_preserving_audio/) | An independent computational investigation of whether event timing survives generative audio editing, and of when timing preservation can be certified at all. It has its own plan, decision rules, code, results and limitations. It is not part of the EEG study, uses none of its data, and is not described in the manuscript. Its one link to the EEG code is a read-only import of the tagging statistic |

## 8. Installation and verification

Python 3.13.

```bash
git clone https://github.com/TheAwesomeAndy/arspinet-rhythmic-entrainment.git
cd arspinet-rhythmic-entrainment
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt        # or requirements-lock.txt for the complete resolved environment
python3 -m unittest discover -s weineck/tests -v
```

The tests need no data and take a few seconds. They check that the building blocks behave as specified on
synthetic fixtures, and that the committed summary files and manuscript macros still follow from the committed
results. Three tests are skipped on a fresh clone, because they need statistics that are not distributed: two
re-run a simulated cell and one recomputes a component correlation. A skip there means "not checked here", not "passed".

Passing tests are not a reproduction of the study. What has been reproduced, what is only recorded, and what
cannot be reproduced at present is set out in [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md).

## 9. Reproducing the results

Three levels, in increasing cost.

1. **From the committed results to the manuscript numbers** (no data, seconds). Re-run the merge scripts, then
   `weineck/figures/make_figures.py` and `docs/manuscript/make_numbers.py`. Every merge output that can be
   rebuilt from committed files, the figure numbers, the captions and `numbers.tex` were regenerated
   byte-identical. Two exceptions are documented: the merge of addendum A3 needs statistics that are not
   distributed, and five of the seven figure images differ from a re-render in under 1 % of pixels. The figure
   script needs the full Git history.
2. **From the public data to the results** (14.1 GB of EEG, hours on four cores). Set `ARSPINET_DATA_DIR`
   (layout in [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md), section 3) and
   follow the run order in [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md), section 5. The underfitting
   check, the oscillator comparison and the identifiability kernels need only this repository and the public
   data. The confirmatory script and the robustness grid compute the reservoir readouts in the same run as
   H2 and the IAAFT decomposition, so they also need the external reservoir file to start, although the
   values of H2 and of the decomposition do not pass through the reservoir.
3. **Reservoir readouts and simulated cells.** These currently have barriers that a third party cannot remove,
   stated in the next section.

### Using the identifiability procedure

`weineck/identifiability_procedure.py` answers the question "how large would an oscillator-bank contribution
to the stimulus-locked EEG have to be before this encoding-model comparison detects it, at a given
single-listen SNR?" It wraps the simulator behind every committed cell without changing its numerics.

```bash
cd weineck
python3 identifiability_precompute.py --feats <Figure1_SourceData1.mat> --part kernels
python3 identifiability_precompute.py --feats <Figure1_SourceData1.mat> --part stimuli
python3 identifiability_procedure.py --r 0.04 --trials 40 --ntempi 12 \
    --w-grid 0,0.5,0.6,0.7,0.8,0.9,1 --datasets 20 --participants 20 --workers 4 \
    --out-dir <directory outside the repository>
```

Output: `summary.json` with, per cell, the detection rate of the full rule and of its first criterion with
Clopper-Pearson 95 % intervals, the false-positive rate at w = 0, and the amplitude share at 80 % power with
its bracket and variance share. `--world A|B|C` and `--nested` select the variants of addendum A3.
`--rho-report` computes the correlation of the evoked and oscillator predictions without simulating.

The two precompute commands build the noise bank from the pooled residual spectrum of the real data. Before
2026-12-01 the first of them failed at that step. The corrected procedure produces a valid map, but its noise
bank is not the one behind the committed cells, whose noise shape has no recorded origin. The next section
explains what follows.

## 10. Known limits of reproducibility

Two gaps are open. Neither changes a reported number. Both mean that a result cannot at present be
regenerated by someone who has only this repository and the public data.

1. **The reservoir implementation is external and its revision is not pinned.** The class `LIFReservoir` is
   imported from a file of the ARSPI-Net dissertation codebase. `ARSPINET_RESERVOIR_DIR` names the directory
   that holds that file. The
   revision used for the committed runs was not recorded, and the reservoir's stated parameters are that
   file's defaults. The values of H2, the IAAFT decomposition, the underfitting check and the oscillator
   comparison do not depend on the reservoir. H1, H3 and every reservoir column do.
2. **The noise statistics of the identifiability simulation cannot be rebuilt.** The step that computes the
   pooled noise spectrum failed in the committed runs, and the file that the committed cells actually used has
   no recorded origin. The procedure has since been corrected so that it runs, but the noise it produces is not
   the noise behind the committed cells. The 141 simulated cells are committed with their per-dataset values,
   and every summary follows from them exactly, but the cells themselves cannot be regenerated bit for bit. No
   result on real EEG depends on this.

Details, the artifact-by-artifact accounting and the remaining open questions (among them the regularization
penalty sitting at the edge of its grid in 60 % of held-out trials) are in
[`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md), sections 4, 7 and 9.

## 11. Data availability and provenance

| Dataset | Source | Licence | In this repository |
|---|---|---|---|
| Weineck, Wen & Henry (2022). Neural synchronization is strongest to the spectral flux of slow music and depends on familiarity and beat salience. *eLife* 11:e75515 | OSF, doi:[10.17605/OSF.IO/Y5XHS](https://doi.org/10.17605/OSF.IO/Y5XHS) | CC BY 4.0 | derived statistics only, plus one 15 s example trial of one participant for Fig. 1b (`weineck/results/fig1_traces.npz`) |
| NMED-T (Losorelli, Nguyen, Dmochowski & Kaneshiro, 2017) | Stanford Digital Repository, https://purl.stanford.edu/jn859kj8079 | CC BY 3.0 (as stated on the record) | derived pilot statistics only. The audio is not distributed by its authors and is not used |

Apart from that one excerpt, no raw recording is redistributed. Participant identifiers in the results files are the numeric codes of the
public, de-identified datasets. The original study was approved by the Ethics Council of the Max Planck Society
(Weineck et al. 2022, Methods). Users of the derived results should cite the original datasets.

## 12. Versioning and citation

No release has been tagged yet. Until one exists, cite a commit.

| State | Commit |
|---|---|
| Analysis plan frozen | `935c80a` (2026-11-09) |
| Stage-2 confirmatory results | `c8b1503` (2026-11-09) |
| Last change to a results file, a figure number or the numerics of an analysis script | `de3269e` (2026-11-17). Later commits add tests, documentation, portable paths and the separate audio investigation. No results file has changed since |

A tagged release and an archived copy with a DOI are planned to accompany the publication. The name
`v1.0-tnsre-submission`, which appears in earlier versions of this repository, was a planned name and is not an
existing tag.

If you use this code, its derived results or the identifiability procedure, please cite the article and the
repository. [`CITATION.cff`](CITATION.cff) holds both (GitHub shows them under "Cite this repository").

```bibtex
@unpublished{lane_beat_locked_eeg,
  author = {Lane, Andrew A.},
  title  = {Beat-Locked {EEG} Measures Stimulus-Locked Processing: Calibrated Bounds on Detecting Neural
            Entrainment},
  note   = {Under review}
}

@software{lane_arspinet_rhythmic_entrainment,
  author = {Lane, Andrew A.},
  title  = {{ARSPI-Net} rhythmic entrainment: a pre-specified test of residual beat-locking and an
            identifiability procedure for encoding-model tests of entrainment},
  year   = {2026},
  url    = {https://github.com/TheAwesomeAndy/arspinet-rhythmic-entrainment},
  note   = {Cite the commit hash used}
}
```

The reservoir was introduced in:

```bibtex
@inproceedings{lane2024towards,
  author    = {Lane, Andrew and Tang, Wendy and Nelson, Brady},
  title     = {Towards {ARSPI-NET}: Advancing {EEG} Feature Extraction with Neuromorphic Algorithms},
  booktitle = {2024 IEEE Long Island Systems, Applications and Technology Conference (LISAT)},
  year      = {2024},
  doi       = {10.1109/LISAT63094.2024.10808138}
}
```

## 13. Licence

* **Code** (`*.py`, `*.sh`): Apache License 2.0 ([`LICENSE`](LICENSE)). Redistributions and derivative works must
  keep the [`NOTICE`](NOTICE) file, which names the article and asks for it to be cited.
* **Documentation, figures, manuscript draft and derived results**: CC BY 4.0
  ([`LICENSE-docs.md`](LICENSE-docs.md)), which requires attribution.

No software licence can oblige anyone to cite a paper. These licences require that the notice and the credit be
kept. Citation in published work is requested in the notice and in [`CITATION.cff`](CITATION.cff), and rests on
scholarly practice.

The EEG datasets remain under their own licences (section 11). The external reservoir file and the pretrained
audio models referred to in the extension are not redistributed here and are not covered by these licences.

## 14. Paths that changed

Earlier documents and commit messages refer to some files under previous names.

| Earlier path | Now |
|---|---|
| `WEEK1_ASSESSMENT.md` (cited in the frozen plan, section 8) | [`docs/DESIGN_RATIONALE.md`](docs/DESIGN_RATIONALE.md), edited for publication. The original text is in the version history of that file |
| `docs/manuscript/pending_submission_edits.md` | [`docs/manuscript/staged_revisions.md`](docs/manuscript/staged_revisions.md) |
| `extensions/rhythm_preserving_audio/RESEARCH_EVIDENCE.md` | [`extensions/rhythm_preserving_audio/RESULTS.md`](extensions/rhythm_preserving_audio/RESULTS.md) |
| `docs/FINAL_ENGINEERING_AUDIT.md` | findings carried into [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md) |

## 15. Author

Andrew Lane, PhD. GitHub: [@TheAwesomeAndy](https://github.com/TheAwesomeAndy).
Questions about the analysis, and reports of errors, are welcome through the repository's issue tracker.

AI assistance (Claude, Anthropic) was used for the development and review of code and documentation.
