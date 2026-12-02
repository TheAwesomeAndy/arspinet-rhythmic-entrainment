# Rhythm preservation under generative audio editing

An independent computational investigation by Andrew Lane, PhD. It is separate from the EEG publication that the
repository root supports, and it is not part of that publication. It shares the repository because it grew out of
the same question (what does a processing chain keep of a signal's rhythmic structure, and when can that be
measured at all?) and because it reuses one statistic of the EEG code.

Status: exploratory. One evaluation was run, on synthetic audio, on CPU. Results and their corrections are in
[`RESULTS.md`](RESULTS.md).

## The question

A generative audio editor changes how a piece sounds. Whether it leaves the timing of musical events where they
were is a separate property, and it has to be measured from the output audio. Two things make that measurement
harder than it looks.

1. **A measure of acoustic change must not respond to timing, and a measure of timing must not respond to acoustic
   change.** Otherwise "the editor kept the rhythm" and "the editor did very little" cannot be told apart. The
   comparison used here is made at matched acoustic change.
2. **On periodic music, event-matching timing measures alias.** If every onset is displaced by one grid step,
   most displaced onsets land on other true onsets. Onset F1 and matched-onset deviation then report near-perfect
   timing for an output that is wrong everywhere. A timing error of a whole grid step is not identifiable from
   event matches on a periodic grid. This is the audio counterpart of a limit met in the EEG study, where
   circular-shift and phase-randomisation nulls leave beat-locked magnitudes unchanged on a periodic stimulus.

The investigation therefore has two parts: a calibration of timing measures on synthetic controls with known
ground truth, and one comparison of two editors under decision rules fixed before any model output existed.

**Planned and executed questions differ.** The plan ([`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md)) asked whether
LoRA fine-tuning of a pretrained flow-matching model (Stable Audio 3) improves rhythm preservation at comparable
acoustic change. That question was not answered: the model's gated text encoder was not available, so no
text-conditioned edit and no fine-tuning was run. What was executed instead is a comparison of two small
rectified-flow editors trained from scratch in the latent space of the pretrained SAME-S autoencoder: one
conditioned on a target label (V0), one also conditioned on the source latent (V1). The frozen plan does not
contain this experiment and had set aside training from scratch. The measures and decision rules were frozen
before any model output. The choice of what to score with them was not (`RESULTS.md`, section 6, C1).

## Findings

Evidence labels as in the results document: **simulated** (synthetic controls), **measured** (metrics on model
outputs), **interpretation**.

* **Matched-onset deviation is aliased on periodic stimuli (simulated).** On repeated-bar stimuli a copy shifted
  by a whole beat scores onset F1 0.885 and a matched-onset deviation of 0.83 ms, smaller than the 2.5 ms of the
  unshifted audio. Order-preserving alignment gives the same values. Signed displacement is fooled as well.
* **The stimulus has to break the periodicity (simulated).** Sparse, non-repeating probe sequences lower the
  alias floor (the best F1 a copy reaches at a wrong global lag) from a median of 0.906 to 0.388. On them a
  one-step shift scores F1 0.000 and a one-beat shift 0.280. Floor-normalised F1 together with a lag-0
  specificity check then separates preservation from re-alignment.
* **A timing-blind measure of acoustic change exists and is blind by construction (simulated).** The
  long-term-average log-mel distance reads at most 0.105 dB for every shift, jitter and tempo control and 0.001 dB
  for a time-reversed excerpt, while responding to timbre changes. It is never read without a timing measure.
* **Source conditioning carried event timing through the edit (measured, exploratory, n = 8 synthetic
  compositions).** At matched spectral change, V1 exceeded V0 by +0.206 in floor-normalised onset F1 (95 %
  bootstrap interval [0.132, 0.283], 8 of 8 compositions, Wilcoxon p = 0.0078, the smallest value attainable with
  8 units). With rising editing strength V0 traded timing for transformation (0.93 to −0.38) and V1 much less so
  (0.93 to 0.78).
* **Caveats that belong with that result** (`RESULTS.md`, section 6). The three matched levels of spectral change
  (1.63, 2.29, 2.94 dB) are all below the oracle re-synthesis level (3.46 dB), a region the frozen rules label
  "no effective edit". The comparison shows which editor keeps timing better on the way to the edit, not that
  either completed it there. Counting outputs that are both timing-preserved and at or above the oracle level of
  their composition gives 0 of 144 for V0 and 51 of 144 for V1, so the direction holds at the oracle level too.
  The timing rule rejects one untouched source in each stimulus family. Several pre-specified secondary
  quantities, among them beat F1 and tempo error, were not computed on model outputs. The direction of the result
  is the expected one for a model trained on timing-identical pairs (interpretation). The contribution is the
  calibrated measurement, not the direction.

No claim is made about recorded music, unpaired editing, large pretrained generators, or any perceptual,
emotional, neural or therapeutic outcome.

![Timing measures under exact grid shifts, periodic and nonperiodic stimuli](figures/fig_aliasing.png)

*Timing measures under an exact global shift of the audio, in 16th-note steps (4 steps = one beat). Simulated:
group medians over 24 compositions per stimulus family (`results/aliasing_validation.json`). Left:
onset F1 within ±50 ms. Dotted lines mark each family's alias floor (0.906 periodic, 0.388 nonperiodic). After a
one-beat shift the periodic family recovers to 0.885, the nonperiodic probe stays at 0.280. Middle: matched-onset
deviation. On the periodic family it is 2.7 ms after a one-step shift and 0.83 ms after a one-beat shift, against
2.5 ms with no shift, so it cannot certify timing. The nonperiodic curve has no point at one step because no
onset is matched there. Right: lag-0 specificity (F1 at lag 0 minus the best F1 at a wrong lag) is positive only
for the unshifted audio (0.062 periodic, 0.182 nonperiodic).*

![Timing preservation against spectral change for the two editors](figures/fig_tradeoff.png)

*Timing preservation (D1, floor-normalised onset F1) against spectral change (T1, LTAS log-mel distance from the
source) for the two editors. Measured: medians over 8 held-out compositions per family, labels give the editing
strength (`results/rf_eval.json`). Left, nonperiodic probe (primary). Right, periodic family (secondary, where
the alias floor is close to 1 and the normalisation is ill-conditioned). Reference points: untouched source
(star), SAME-S reconstruction (plus), oracle acoustic re-synthesis (diamond, 3.46 dB on the probe family) and a
DSP low-pass at 1500 Hz (triangle, off scale at 32.6 dB and drawn at the edge). Vertical lines are the three
matched comparison levels, and the dotted horizontal line is the D1 threshold of 0.5. Points outside the axes are
drawn at the edge with their values. Note that the three matched levels lie to the left of the oracle point: the
matched comparison is made below the spectral change of the intended edit (`RESULTS.md`, section 6, C2).*

## Contents

| Path | What it holds |
|---|---|
| [`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md) | plan written before any control or model output, with addenda A1 and A2 (frozen record, kept in its original wording, including the description of the machine it was written on) |
| [`DECISION_RULES.md`](DECISION_RULES.md) | decision rules, frozen in commit `17063fb` before any model output |
| [`RESULTS.md`](RESULTS.md) | method, training record, held-out results, relation to the EEG study, limitations, deviations from the plan and corrections |
| `src/synthetic_audio.py` | procedural stimuli with exact onset and beat times, periodic and nonperiodic families, template-level splits |
| `src/rhythmic_metrics.py`, `src/acoustic_metrics.py` | onset, beat and tempo measures, alias floor, lag specificity. Spectral-change measures |
| `src/baselines.py` | DSP edits and the oracle re-synthesis |
| `src/rf_model.py` | rectified-flow objective, velocity network, Euler and Heun samplers, SDEdit-style editing |
| `src/latents.py`, `src/model.py` | SAME-S encode and decode. Loader for the Stable Audio 3 base checkpoint |
| `src/visualize.py` | the four figures |
| `experiments/validate_metrics.py`, `validate_aliasing.py` | metric calibration on synthetic controls (no model needed) |
| `experiments/build_latents.py`, `train_rf.py`, `eval_rf.py` | dataset and latents, training of V0 and V1, held-out evaluation |
| `experiments/smoke_cpu_timing.py` | CPU load-and-timing check of the Stable Audio 3 base model (engineering only, no result) |
| `tests/` | 23 unit tests: 18 on stimuli and metrics, 5 on the rectified-flow implementation |
| `results/` | committed outputs: validations, latent manifest, training record, per-output evaluation rows and decision quantities, logs |
| `figures/` | `fig_aliasing`, `fig_training`, `fig_tradeoff`, `fig_example` (PDF and PNG) |

## Running it

Python 3.13. Versions are in [`requirements.txt`](requirements.txt). The environment is separate from the EEG
study's (about 5 GB with torch). From the repository root:

```bash
python3 -m venv .venv-rpa
.venv-rpa/bin/pip install -r extensions/rhythm_preserving_audio/requirements.txt
.venv-rpa/bin/python -m unittest discover -s extensions/rhythm_preserving_audio/tests -v
```

**Without any model weights** the unit tests and the two synthetic validations run
(`experiments/validate_metrics.py`, `experiments/validate_aliasing.py`, about 5 minutes each on 4 CPU cores). The
validations are deterministic and reproduce the committed `results/metric_validation.json` and
`results/aliasing_validation.json` byte for byte (checked 2026-11-30 with numpy 2.5.5 and scipy 1.18.1). They
write into `results/`, so run them in a copy of the tree to leave the committed files untouched.

**With the SAME-S weights** the dataset, training, evaluation and figures can be run. The weights are part of
`stabilityai/stable-audio-3-small-music-base` and are loaded through the official `stable-audio-3` package
(https://github.com/Stability-AI/stable-audio-3, commit `4007b6f`). Point the environment variable `RPA_MODEL_DIR`
at the directory that holds them. Its default is a directory `models/sa3` next to the repository checkout. The
commands are in `RESULTS.md`, section 7.

Known reproduction gaps (`RESULTS.md`, section 6, C6): the loader expects the weights in a converted form
(`base_bf16.safetensors`, `base_config.json`) and the conversion step is not in the repository. One committed
control, `results/reconstruction_control.json`, has no generating script. The measured rows of the evaluation were
not regenerated after the original run.

## Dependencies on the rest of the repository

One, read-only: `src/rhythmic_metrics.py` imports the tagging statistic `tag_z` from `weineck/tagging.py` for a
secondary beat-band measure. Nothing under `extensions/` writes outside this directory, and nothing in the EEG
study depends on it.

## Data, models and licences

* **Stimuli.** All audio is synthesised by `src/synthetic_audio.py`. No recorded or licensed audio is used, and no
  audio is committed.
* **Model weights.** None are redistributed here. Stable Audio 3 and its SAME-S autoencoder are released by
  Stability AI under the Stability AI Community License, which permits research and non-commercial use. Anyone
  running the model-dependent steps obtains the weights from the publisher and accepts that licence. Latents and
  checkpoints derived from them are git-ignored.
* **Code and documents.** The code is licensed under the Apache License 2.0, and the documentation, figures and
  results under CC BY 4.0, as for the whole repository (root `LICENSE`, `NOTICE` and `LICENSE-docs.md`). Neither
  licence extends to the pretrained model or to third-party packages.

## Citation

See `CITATION.cff` in the repository root. When referring to this investigation, cite the repository and name the
directory, since it is not described in the EEG publication.
