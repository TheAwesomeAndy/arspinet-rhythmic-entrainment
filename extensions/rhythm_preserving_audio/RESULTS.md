# Results: rhythm preservation under generative audio editing

Prepared 2026-11-26. Revised 2026-11-30: the report was reorganised for public reading, and section 6 was added.
Section 6 records where the work departed from its frozen plan and corrects statements of the first version. No
result file, figure, plan or decision rule was changed by the revision. Numbers in sections 1 to 4 are unchanged
from the first version. Where a number or a phrase needed correction, the original value stands in place and a
bracketed pointer `[C1]` to `[C6]` leads to the dated correction in section 6.

Evidence labels: **measured** (metrics on actual model outputs), **simulated** (synthetic controls),
**proposal** (not run), **interpretation**. Numbers are read from the committed result file named next to them.
The exceptions are listed in section 6, C5.

**Status of the pre-specification.** `EXPERIMENT_PLAN.md` and `DECISION_RULES.md` were committed to this
repository before the outputs they score (commit order, section 7). This is not an external registration. All
group results are exploratory.

**Summary.** Stable Audio 3 was audited and its flow-matching base checkpoint loaded and timed on CPU, but no
Stable Audio 3 edit or LoRA run was performed: the gated text encoder was not available, so no text-conditioned
edit was run. As a fallback [C1], two small conditional rectified-flow editors (about 2.8 M parameters each) were
implemented from scratch and trained on synthetic paired audio in the latent space of Stability AI's pretrained
SAME-S autoencoder. Under decision rules frozen before any model output was scored, the source-conditioned editor
(V1) preserved event timing better than the label-conditioned SDEdit-style editor (V0) at matched spectral change:
+0.206 floor-normalised onset F1 at the median matched point, 95 % CI [0.132, 0.283], 8 of 8 held-out compositions
(measured; exploratory, synthetic, n = 8). The matched points lie below the spectral change of the oracle
re-synthesis, a region the frozen rules label "no effective edit" [C2]. Beat-alignment and tempo measures were not
computed in the held-out evaluation.

---

## 1. Architecture and generative modelling

### 1.1 What was implemented (from scratch): `src/rf_model.py`

**Objective: rectified flow (a flow-matching objective).** Data at t = 0, Gaussian noise at t = 1, straight path

  x_t = (1 − t) x₀ + t ε,  ε ~ N(0, I),

with constant velocity dx_t/dt = ε − x₀. The network v_θ(x_t, t, c) is trained by regression onto that velocity:

  L(θ) = E_{x₀, ε, t} ‖ v_θ(x_t, t, c) − (ε − x₀) ‖²,  t = sigmoid(n), n ~ N(0, 1) (logit-normal).

This is the same convention as Stable Audio 3's `rectified_flow` objective (verified in its training code). It is
**not** a diffusion objective: there is no noise-prediction or v-prediction target on a variance-preserving
schedule, no stochastic reverse SDE and no score function; sampling integrates a deterministic ODE. (Rectified
flow and diffusion are related, and a diffusion ODE can be written as a flow, but the two terms are not used
interchangeably here.)

**Velocity network (`VelocityNet`).** A fully convolutional 1-D residual network over the latent sequence:

* input: 1×1 convolution from 256 latent channels (+256 source-latent channels in V1) to 192 hidden channels;
* 8 residual blocks, each GroupNorm(8) → FiLM → SiLU → dilated Conv1d(k = 3; dilations 1, 2, 4, 8, 1, 2, 4, 8)
  → GroupNorm → SiLU → Conv1d(k = 3), with a residual connection; receptive field 77 latent frames
  (about 7.0 s at 10.93 frames/s);
* conditioning embedding (256-d) = MLP(sinusoidal features of t) + learned embedding of the target-instrument
  label + linear map of sinusoidal features of the tempo (Hz); injected into every block by FiLM (per-channel
  scale and shift);
* output: 1×1 convolution back to 256 channels, zero-initialised (the network starts by predicting zero velocity).

**Numerical sampling.** Explicit Euler integration of dx/dt = v_θ from t_start to 0 on a uniform grid with
round(32 · t_start) steps (32 steps over the full interval); Heun (second-order) is implemented and unit-tested but
was not used in the evaluation. **Editing** is SDEdit-style (Meng et al. 2021; reference not yet checked against the source): the source latent is
noised to x_{t_start} = (1 − t_start) x_src + t_start ε, then integrated to 0. t_start is the editing strength
(0 = identity, 1 = generation from pure noise), the analogue of Stable Audio 3's `init_noise_level`.

### 1.2 V0 vs V1 (identical except for the source input)

| | V0 "label" | V1 "paired" |
|---|---|---|
| conditioning | target-instrument label, tempo | label, tempo, **source latent concatenated on the channel axis** |
| training data | every latent as its own example (electronic renders labelled 0, acoustic renders labelled 1): 432 examples | pairs: x₀ = acoustic render, condition = electronic render of the same composition: 216 examples |
| how it edits | only through SDEdit noising of the source | SDEdit noising **and** the source latent at every network evaluation |
| parameters (all trainable) | 2,815,936 | 2,865,088 |

Rhythm is not given to either network as a separate input: there is no beat grid, onset track or rhythm loss.
Tempo enters only as a scalar embedding. V1's access to timing comes from the source latent itself.

### 1.3 Pretrained components used (adapted, not trained)

* **SAME-S autoencoder** (Stability AI, from `stabilityai/stable-audio-3-small-music-base`, 108.2 M parameters,
  frozen): 44.1 kHz stereo ↔ 256 × (10.93 Hz) latents. The rectified-flow models operate entirely in this latent
  space. Reconstruction control (measured, `results/reconstruction_control.json`): encode → decode preserves timing
  (nonperiodic probe floor-normalised onset F1 0.939 vs 0.945 for the untouched audio [C5]; 0.7 dB LTAS
  colouration).
* **Stable Audio 3 small-music-base** (459.1 M-parameter DiT, `rectified_flow` objective per its config): audited,
  loaded through the official package and timed on CPU with zero text embeddings (engineering smoke test only,
  `results/smoke_cpu_timing.json`: about 3.3 s per sampler step [C5] for an 8.6 s clip, 4 cores, 3.8 GB RAM). **No
  Stable Audio 3 edit was generated with a real prompt, scored or fine-tuned.**

### 1.4 Software

Python 3.13; PyTorch 2.7.1 (CPU), torchaudio 2.7.1; NumPy 2.5.5; SciPy 1.18.1 (STFT, filtering, statistics);
matplotlib; mir_eval 0.8.2 (cross-check of onset F-measure); safetensors; Hugging Face Hub; the official
`stable-audio-3` package (commit `4007b6f`) for loading SAME-S and the DiT; transformers 5.24.1 and
pytorch_lightning 2.5.5 installed for the Stable Audio 3 path but not exercised in a training run.

### 1.5 Implemented vs proposed

Implemented and executed: rectified-flow objective, velocity network, label / tempo / source-latent conditioning,
Euler sampling, SDEdit-style editing, training, held-out evaluation, metric suite, controls.
Implemented, not executed in results: Heun sampler (unit-tested only), Stable Audio 3 prompt-based editing path.
Proposed only: Stable Audio 3 LoRA fine-tuning, inpainting-based source-conditioned LoRA, explicit beat-grid
conditioning, rhythm-aware auxiliary loss, training-free latent guidance.

## 2. Training record (measured, `results/rf_training.json`)

* **Data** (`experiments/build_latents.py`, `results/latents_manifest.json`): procedurally synthesised music,
  no recorded or licensed audio. 12 rhythmic templates (kick / snare / hat / tonal-note patterns) split **by
  template**: train T01–T06 (melody seeds 0–2), validation V01–V02 (seed 10), test H01–H04 (seed 20). Each
  composition exists in two stimulus families (periodic: one bar repeated; nonperiodic: sparse non-repeating
  sequence) and is rendered twice with identical event times (electronic source, acoustic target). Tempi
  1.0–4.0 Hz; every excerpt holds exactly 16 beats (fixed-cycle-count rule). Train 216 compositions, validation 24,
  test 16 (tempi 2.0 and 3.0 Hz only). A leakage assertion (no template in two splits) passed.
* **Optimisation (both)**: AdamW (lr 2e-4, weight decay 0.01), batch 32 random 32-frame crops (about 2.9 s),
  gradient clipping 1.0, EMA 0.999 (EMA weights used for validation and evaluation), seed 0, 6000 steps
  completed, CPU (4 threads).

| | V0 | V1 |
|---|---|---|
| training examples | 432 | 216 |
| train MSE, first 50 steps → last 50 steps | 1.832 → 0.809 | 1.718 → 0.585 |
| validation MSE (held-out templates, fixed t and noise), step 500 → 6000 | 1.902 → 1.025 | 1.788 → 0.781 |
| parameter tensors changed by training | 91 / 91 | 91 / 91 |
| wall time | 444 s | 439 s |
| peak RSS | about 0.6 GB | about 0.6 GB |
| checkpoint | `checkpoints/rf_V0.pt` (local, git-ignored, 11 MB [C5]) | `checkpoints/rf_V1.pt` (local, git-ignored) |

Validation loss fell monotonically and was still decreasing at 6000 steps for both models (no sign of
over-fitting at the loss level, and no claim of convergence). No instability (NaN, divergence) occurred. The two
validation losses are **not comparable** (V0 also models the electronic renders, V1 predicts only acoustic targets
given the source), and a lower loss is not evidence of better edits; the held-out evaluation below is.

## 3. Held-out results (measured, `results/rf_eval.json`, frozen `DECISION_RULES.md`)

**Protocol.** 16 held-out compositions (H01–H04 × 2 tempi × 2 families), each edited electronic → acoustic by V0
and V1 at strengths 0.1, 0.3, 0.5, 0.7, 0.9, 1.0 with 3 seeds (576 edits), plus 4 reference points per composition
(identity, SAME-S reconstruction, oracle acoustic re-synthesis, DSP low-pass 1500 Hz). Seeds are averaged within a
composition; the composition is the unit. All group results are exploratory (8 compositions per family, built from
4 templates at 2 tempi, so the 8 are not fully independent).

**Measures.** D1 (primary): onsets detected in the edited audio vs ground-truth onsets (±50 ms), as
floor-normalised F1 = (F1 − alias floor)/(1 − alias floor), on the nonperiodic probe family; "timing preserved"
requires D1 ≥ 0.5, lag-0 specificity > 0 and |best global lag| ≤ 50 ms. T1: timing-blind change of spectral
shape (long-term-average log-mel distance from the source, dB). Editing fidelity: LTAS distance to the oracle
acoustic target.

### 3.1 Primary decision: matched transformation, nonperiodic probe (8 compositions)

| matched T1 (dB) | V1 − V0 in D1, mean | 95 % CI (bootstrap) | compositions with V1 > V0 | Wilcoxon p |
|---|---|---|---|---|
| 1.63 (25th pct) | +0.094 | [0.043, 0.156] | 8 / 8 | 0.0078 |
| **2.29 (median)** | **+0.206** | **[0.132, 0.283]** | 8 / 8 | 0.0078 |
| 2.94 (75th pct) | +0.315 | [0.203, 0.428] | 8 / 8 | 0.0078 |

Per-composition differences at the median point ranged from +0.044 to +0.367. All 8 compositions covered every
grid point for both editors (V1's own T1 range includes the comparison points), so the frozen rule's coverage
condition holds and V1 is not winning by editing less. **Decision under the frozen rule: V1 better** (exploratory)
[C2]. 0.0078 is the smallest two-sided Wilcoxon p attainable with 8 units.

### 3.2 Strength sweep (medians over the 8 probe compositions)

| strength | V0 D1 | V0 T1 dB | V0 dist. to target dB | V1 D1 | V1 T1 dB | V1 dist. to target dB |
|---|---|---|---|---|---|---|
| 0.1 | 0.933 | 0.92 | 3.65 | 0.933 | 1.14 | 3.53 |
| 0.3 | 0.846 | 1.61 | 3.16 | 0.904 | 2.19 | 2.85 |
| 0.5 | 0.702 | 2.29 | 2.50 | 0.869 | 2.99 | 2.17 |
| 0.7 | 0.529 | 3.00 | 1.89 | 0.821 | 3.40 | 1.79 |
| 0.9 | −0.060 | 3.46 | 1.97 | 0.780 | 3.49 | 1.62 |
| 1.0 | −0.377 | 6.00 | 5.78 | 0.780 | 3.45 | 1.58 |

References (same compositions): identity D1 0.939 (T1 0); SAME-S reconstruction 0.939 (0.70 dB); oracle acoustic
target 0.939 (3.46 dB from the source, 0 to itself); DSP low-pass 1500 Hz 0.939 (32.6 dB).

* **Monotonicity was tested, not assumed.** D1 fell with strength in 8/8 compositions for V0 (sign test
  p = 0.0078; median Spearman ρ −1.00) and in 7/8 for V1 (p = 0.016 [C3]; ρ −0.97), while T1 rose with strength
  (median ρ 1.00 and 0.94). The trade-off exists for both editors; for V1 it is much shallower (0.93 → 0.78 vs
  0.93 → −0.38).
* **Fraction of outputs with timing preserved** (D1 rule, 24 outputs per strength): V0 0.88 / 1.00 / 0.83 / 0.46 /
  0.00 / 0.00; V1 0.88 / 0.96 / 1.00 / 1.00 / 0.96 / 0.92 at strengths 0.1 → 1.0 [C4].
* **Editing fidelity.** V1 at full strength lands 1.58 dB (LTAS) from the oracle target, closer than V0 at any
  strength (best 1.89 dB at 0.7). V0 at full strength over-transforms (6.0 dB from the source, 5.8 dB from the
  target) and loses timing: generation from noise conditioned only on a label carries no information about the
  source's events.
* **Timing precision** (D2, only for preserved outputs): matched-onset deviation 4.7–5.2 ms for V0 (strengths ≤ 0.7)
  and 4.8–5.2 ms for V1, the same as the untouched audio (5.3 ms; the detector's own offset). Best global lag
  within ±4 ms for V1 at every strength.
* **Gap to the ceiling.** Even V1 does not reach the untouched audio (0.78–0.93 vs 0.94): some onsets are lost.

### 3.3 Secondary: periodic family (8 compositions)

V1 kept D1 = 1.00 at every strength; V0 fell to 0.53 at 0.7 and below zero at 0.9–1.0. Matched comparison at the
median point: +0.280, CI [0.074, 0.522], Wilcoxon p = 0.0625 (ties among compositions). On this family the alias
floor is close to 1 (median 0.906 [C5]), so floor-normalisation is ill-conditioned: V0 at full strength reads −16.2
and the DSP low-pass −3.5 because a small raw-F1 drop is divided by a small 1 − floor. These values are reported,
not interpreted as magnitudes, which is why the periodic family was frozen as secondary.

### 3.4 Not measured in the held-out evaluation

* **Beat alignment (informed beat F1) and tempo error** were pre-specified as secondary measures but the
  evaluation script did not compute them for model outputs. They exist in the metric suite and were validated on
  synthetic controls only. Outputs are deterministic (fixed seeds) and can be re-scored; this was not done. Section 6, C2, lists the other pre-specified quantities the script does not
  compute.
* **Stable Audio 3** (pretrained edit or LoRA): not run (section 5).
* **No perceptual, emotional, neurological or therapeutic outcome** was measured or is implied.

### 3.5 Interpretation (labelled)

The result says that, for this synthetic paired task, conditioning the velocity field on the source latent lets
the flow model change timbre while carrying the source's event timing through, whereas label-only SDEdit editing
trades timing for transformation as the noise level rises. This is close to the expected behaviour of a paired
(supervised translation) model whose targets share the source's timing exactly: the experiment measures and
bounds that advantage with calibrated, alias-aware metrics, it does not show that it transfers to real music,
to unpaired editing or to large pretrained models.

## 4. Relation to the EEG study, and what is new

**Connection.** The EEG study in this repository asked what a measurement chain (scalp EEG → linear encoding
model → spiking reservoir) preserves of a stimulus's rhythm, and calibrated every statistic on synthetic signals
with known structure before reading real data. This investigation applies the same discipline to a generative
editor. It is a separate investigation with its own evidence. It is not part of the EEG publication and none of
its results enters that publication.

* **Periodic-grid aliasing.** The EEG pre-registration rejected circular-shift and phase-randomisation nulls
  because they are "invariant for magnitude statistics on a periodic grid". Here the same structure defeats
  event-matching timing measures: on the periodic stimuli a copy displaced by a whole beat scored onset F1 0.885
  and a matched-onset deviation of 0.8 ms, better than the untouched audio's 2.5 ms (simulated,
  `results/aliasing_validation.json`). Order-preserving alignment gave identical values; signed displacement was
  also fooled. The remedy in both projects was a design that breaks periodicity (here, sparse nonperiodic probes
  with a measured alias floor, 0.39 vs 0.91 [C5]), not a cleverer statistic.
* **Temporal identifiability.** The identifiability work showed that on periodic stimuli evoked and oscillator
  accounts produce near-identical beat-locked output. The audio analogue: on a periodic grid, a timing error of a
  whole grid step is not identifiable from event matches.
* **Fixed cycle count.** Every excerpt holds 16 beats regardless of tempo (from the cycle-count control of the EEG
  study), so tempo comparisons are made on equal numbers of cycles; beat-band statistics use a tempo-scaled baseline.
* **Power vs timing.** The EEG study measured beat-locked power. Here the timing-blind spectral measure (LTAS) reads
  0.001 dB for a time-reversed excerpt: preserving spectral power says nothing about event timing, so every
  spectral measure is paired with an event-timing measure.

**Classification.**

| | items |
|---|---|
| Established methods (references not yet checked against their sources) | rectified flow / flow matching (Liu et al. 2022; Lipman et al. 2022), SDEdit (Meng et al. 2021), FiLM (Perez et al. 2018), spectral-flux onset detection and ±50 / ±70 ms MIR tolerances, dynamic-programming beat tracking (Ellis 2007), Stable Audio 3 (arXiv:2605.17991) |
| Experimental contributions of this investigation | the paired synthetic editing benchmark with exact timing ground truth and template-level splits; the matched-transformation comparison rule (rhythm compared at equal spectral change); the measured V0 vs V1 result under frozen rules |
| Possible methodological contributions (no literature check has been made) | alias-floor normalisation and lag-0 specificity as a correction for periodic-grid aliasing in onset-based evaluation of generative audio; nonperiodic probe stimuli as an evaluation design; pairing a timing-blind spectral measure with alias-aware timing measures |
| Future work (proposal) | the same protocol on Stable Audio 3 (pretrained and LoRA); real recordings with annotated onsets; explicit beat conditioning or rhythm-aware losses; unpaired editing; perceptual validation (would need a human-subjects protocol) |

## 5. Scope and limitations

* **Synthetic data only.** Every stimulus is procedurally synthesised. Nothing here shows transfer to recorded
  music.
* **One edit type.** Electronic → acoustic timbre change, with targets that share the source's event times
  exactly. Unpaired editing was not studied.
* **Small n, not fully independent.** 8 compositions per family, built from 4 templates at 2 tempi. All group
  results are exploratory.
* **One training seed per model**, no hyperparameter search, 6000 steps, no claim of convergence.
* **CPU only.** Two models of about 2.8 M parameters. Nothing here bears on GPU-scale training.
* **No Stable Audio 3 result.** The planned question (does LoRA fine-tuning of a pretrained flow-matching model
  improve rhythm preservation at matched acoustic change?) was not answered. The gated text encoder was not
  available, so no text-conditioned edit was run, and no LoRA or other fine-tuning of a pretrained generative
  model was performed. The base checkpoint was loaded and timed only.
* **The predictable direction of the comparison.** A model that receives the source latent at every step and is
  trained on timing-identical pairs is expected to keep timing better than one that receives a label. The
  contribution is the calibrated measurement of that difference, not its direction.
* **The matched comparison lies below the oracle level of spectral change** (section 6, C2). It compares the two
  editors where neither has completed the intended edit.
* **Beat and tempo measures were not computed on model outputs** (section 3.4), nor were the other pre-specified
  quantities listed in section 6, C2.
* **The timing rule rejects one untouched source in each family** (section 6, C4), so its ceiling on these
  16 compositions is 7 of 8, not 8 of 8.
* **No literature review was carried out.** The references to established methods in the table of section 4
  have not been checked against their sources. Whether alias-floor normalisation, lag-0 specificity
  and nonperiodic probes are new in the evaluation of generative audio has not been checked.
* **No perceptual, emotional, neurological or therapeutic claim** is made or implied.

## 6. Deviations from the frozen plan and corrections (2026-11-30)

Each item below was checked against the committed files on 2026-11-30. Recomputed values come from
`results/rf_eval.json` (640 per-output rows, 256 per-composition rows) unless another file is named. The stored
`preserved` flag equals the frozen rule in 640 of 640 rows, and the matched comparison of section 3.1 was
recomputed from the per-composition rows with the rule in `DECISION_RULES.md` and reproduced exactly (grid 1.628,
2.289, 2.935 dB; +0.0944, +0.2060, +0.3146; intervals and p-values identical to the stored ones).

**C1. The evaluated experiment is not in the frozen plan.** `EXPERIMENT_PLAN.md` plans experiments on Stable
Audio 3 (smoke test and baseline, strength sweep, LoRA). The word "fallback" does not occur in it, and neither
editor name (V0, V1) does. Its section 3, row 4, considers a small flow-matching model trained from scratch and
rejects it. The two rectified-flow editors first appear in commit `376ccfe`, after the plan and the decision rules
were frozen, and no dated addendum recorded the change at the time, although the plan's header says that changes
are recorded as addenda. What was fixed in advance is therefore the measures and the decision rules
(`DECISION_RULES.md`, frozen in `17063fb` before any model output). The choice of what to score with them was not.
The first version of this report called the editors "a pre-planned fallback" and, in two passages since removed,
the evaluation and its rules "pre-registered". Both phrases overstated the record. The summary now reads "a
fallback", the rules are described as "decision rules frozen before any model output was scored" (pre-specified
decision rules), and the header states that this is not an external registration.

**C2. Frozen rules that the evaluation script does not apply, and the "no effective edit" region.**
`DECISION_RULES.md` says that an edit whose T1 is below the oracle re-synthesis value of the same composition "is
labelled 'no effective edit', not a success". `experiments/eval_rf.py` computes the oracle only as a reference
point and applies no such label. On the probe family the oracle T1 is 3.14 to 3.78 dB per composition (group
median 3.46 dB). All three matched levels of section 3.1 (1.63, 2.29, 2.94 dB) are below the smallest of these.
Under the frozen text, the matched comparison therefore sits wholly in the "no effective edit" region.

Recomputed counts, probe family, 144 outputs per editor:

| | V0 | V1 |
|---|---|---|
| timing preserved (D1 rule) | 76 | 137 |
| timing preserved and T1 at or above the oracle value of the same composition | 0 | 51 |
| timing preserved and T1 at or above the group-median oracle value (3.46 dB) | 1 | 36 |

On the periodic family the corresponding counts against the own-composition oracle are 6 (V0) and 68 (V1) of
144. In the medians of section 3.2, the two editors reach the oracle level at strength 0.9 (V0 3.46 dB, V1
3.49 dB), where D1 is −0.060 for V0 and 0.780 for V1.

Reading: the direction of the V1 versus V0 difference is unchanged, and it also holds at the oracle level of
spectral change. The statement "V1 better" in section 3.1 is the outcome of the matched-transformation rule as
frozen. It should not be read as demonstrating an effective edit, because the frozen rules withhold that label at
the three matched levels.

Other pre-specified quantities that `eval_rf.py` does not compute or apply:

* the direction check (the frozen text ties it to prompts, and the evaluated editors take no prompt; the centroid
  shift is stored per output, but no check is applied);
* the sign test on ρ(strength, T1) (the correlations are stored; recomputed here, ρ is positive in 8 of 8
  compositions for both editors and both families, two-sided sign test p = 0.0078);
* the signed displacement of matched onsets restricted to preserved outputs (the mean absolute deviation is
  restricted as required; the signed value is stored without the restriction);
* the secondary acoustic measures RMS change, crest-factor change and chroma correlation;
* informed beat F1 (P2) and tempo error (already stated in section 3.4).

**C3. Sign-test denominator.** Section 3.2 reads "in 7/8 for V1 (p = 0.016)". For one probe composition
(`H04NP_m20_f2`) D1 is constant across strengths, so its Spearman correlation is undefined and the script drops
it. The stored p-value (0.015625) is the two-sided sign test for 7 negative of 7 defined. Correct statement: D1
fell with strength in 7 of the 7 compositions with a defined correlation (p = 0.016), and was constant in the
eighth. A sign test on 7 of 8 would give p = 0.070.

**C4. The timing rule rejects one untouched source in each family.** On the probe family the identity (untouched
source) of `H04NP_m20_f2` has F1 0.966 at lag 0 and 0.966 at its best wrong lag. Lag-0 specificity is exactly 0,
the rule requires it to be above 0, and the output is labelled "not preserved". The same holds for that
composition's reconstruction, oracle target and low-pass reference. The fractions in section 3.2 include this
composition: the value 0.88 at strength 0.1 for both editors is 21 of 24, the three missing outputs being its
three seeds. Without it, the fractions are V0 1.00 / 1.00 / 0.81 / 0.52 / 0.00 / 0.00 and V1 1.00 / 1.00 / 1.00 /
1.00 / 0.95 / 0.90 (21 outputs per strength). On the periodic family the untouched source of `H02_m20_f3` fails
the rule through the floor normalisation (raw F1 0.889, alias floor 0.975, D1 −3.44), and every V1 output of that
composition fails with it, which is why the periodic V1 fraction is 0.875 at every strength. The first version of
this report did not state either failure. The rule's ceiling on these compositions is 7 of 8.

**C5. Numbers whose cited file does not contain them.**

| Statement | Where | What the committed files hold |
|---|---|---|
| "0.945 for the untouched audio" | section 1.3, cited to `reconstruction_control.json` | 0.945 is the identity value on the 24-composition validation set (`aliasing_validation.json`, simulated). On the 8 evaluated probe compositions the untouched audio reads 0.939 (`rf_eval.json`), the same as the reconstruction: 0.939 vs 0.939 |
| "about 3.3 s per sampler step" | section 1.3, cited to `smoke_cpu_timing.json` | the file gives 48.4 s for 8 steps and `a2a_s_per_step_upper_bound` 6.05 s. No file holds 3.3 s |
| checkpoint size "11 MB" | section 2 | not in any committed file (checkpoints are git-ignored) |
| alias floor "median 0.906" (periodic) | section 3.3 | validation-set value (`aliasing_validation.json`, 24 compositions). On the 8 evaluated periodic compositions the median floor is 0.953 (`rf_eval.json`) |
| alias floors "0.39 vs 0.91", called "measured" | section 4 | validation-set values, simulated (0.388 and 0.906). On the evaluated compositions: 0.450 and 0.953 |

The first version also gave an estimate of about 10 s per step for LoRA training of Stable Audio 3 on CPU. That
estimate rests on no committed file and no run, and it is not repeated here.

**C6. Missing generators.** `results/reconstruction_control.json` (16 rows) has no generating script in the tree.
Its probe-family values agree with the reconstruction reference rows of `rf_eval.json` (median D1 0.939, T1
0.70 dB), which `eval_rf.py` does generate. The loader (`src/model.py`) expects the weights as
`base_bf16.safetensors` with `base_config.json`, while the published file is `model.safetensors` (fp32). The
conversion step (fp32 to bf16, and the extraction of the configuration) is not recorded in the repository, so the
latents, the checkpoints and every measured row cannot currently be regenerated from the repository and the public
weights without reconstructing that step.

**Not re-verified here.** The measured rows themselves (`rf_eval.json`, `rf_training.json`,
`reconstruction_control.json`, `smoke_cpu_timing.json`) need the SAME-S weights and were not regenerated in this
revision. The two synthetic validations were re-run from a clean export and reproduced
`metric_validation.json` and `aliasing_validation.json` byte for byte, and the 23 unit tests pass (Python 3.13,
numpy 2.5.5, scipy 1.18.1, mir_eval 0.8.2, torch 2.7.1).

## 7. Provenance and reproduction

**Commit order** (oldest first): `6ebbd2d` plan; `4dd6d30` metric validation on synthetic controls; `e459b29`
addendum A1; `c6e2a3f` unit tests, model loader, CPU timing; `17063fb` addendum A2 and the frozen
`DECISION_RULES.md` (SHA-256 `f4512b15…`, quoted in that commit's message); `376ccfe` rectified-flow
implementation, dataset and reconstruction control (first scored model output); `d64209f` and `2300e63` training
records; `89af6d5` and `4067d8b` held-out evaluation and figures. The subtree was merged into `main` at `a78d143`.
`git diff --name-only a78d143^1 a78d143` lists 37 files, all under `extensions/`.

**Files.** Model `src/rf_model.py`; training `experiments/train_rf.py`; evaluation `experiments/eval_rf.py`;
metrics `src/rhythmic_metrics.py`, `src/acoustic_metrics.py`; stimuli `src/synthetic_audio.py`; DSP baselines
`src/baselines.py`; SAME-S wrapper `src/latents.py`; Stable Audio 3 loader `src/model.py`; figures
`src/visualize.py`. Results: `results/rf_training.json` (losses, parameters, times), `results/rf_eval.json` (640
per-output rows, per-composition means, decision quantities) with `results/rf_eval.log`,
`results/metric_validation.json`, `results/aliasing_validation.json`, `results/reconstruction_control.json`,
`results/smoke_cpu_timing.json`, `results/latents_manifest.json`. Figures: `figures/fig_tradeoff`,
`fig_training`, `fig_aliasing`, `fig_example` (PDF and PNG). No audio is committed. Every clip is synthetic and
can be regenerated from the scripts.

**Reproduction** (from the repository root, CPU). The first block needs no model weights.

```bash
python3 -m venv .venv-rpa
.venv-rpa/bin/pip install -r extensions/rhythm_preserving_audio/requirements.txt
cd extensions/rhythm_preserving_audio
../../.venv-rpa/bin/python -m unittest discover -s tests -v        # 23 tests
../../.venv-rpa/bin/python experiments/validate_metrics.py         # simulated controls -> results/metric_validation.json
../../.venv-rpa/bin/python experiments/validate_aliasing.py        # simulated controls -> results/aliasing_validation.json
```

The two validation scripts write into `results/`. Run them in a copy of the tree if the committed files are to
stay untouched. Their output is deterministic and was byte-identical to the committed files on 2026-11-30.

The second block needs the `stable-audio-3` package and the SAME-S weights (Stability AI Community License) in the
directory named by `RPA_MODEL_DIR`, in the form `src/model.py` expects (see C6).

```bash
.venv-rpa/bin/pip install --no-deps git+https://github.com/Stability-AI/stable-audio-3@4007b6f2987bcb760626c2b4ae3e3541753984e9
export RPA_MODEL_DIR=/path/to/sa3      # base_bf16.safetensors, base_config.json
cd extensions/rhythm_preserving_audio
../../.venv-rpa/bin/python experiments/build_latents.py            # synthetic dataset + SAME-S latents
../../.venv-rpa/bin/python experiments/train_rf.py --steps 6000    # V0, V1 (about 7.5 min each on 4 CPU threads)
../../.venv-rpa/bin/python experiments/eval_rf.py                  # held-out evaluation, frozen rules
../../.venv-rpa/bin/python src/visualize.py                        # figures
```
