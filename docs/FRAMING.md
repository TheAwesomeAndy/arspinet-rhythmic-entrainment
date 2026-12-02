# Framing: the question is the contribution

Updated 2026-11-16 (stage 2 in `docs/STAGE2_RESULTS.md`). Editorial revision 2026-11-30: status items brought up
to date, no result changed. Evidence labels: **measured** (real data), **simulated** (synthetic drives or
Monte-Carlo), **literature**.

Working title:
**What can scalp EEG tell us about neural entrainment to music? A pre-registered,
instrument-calibrated test of beat-locking beyond a linear encoding model**

Shorter alternative: *Beat-locking beyond a linear encoding model: what a calibrated spiking
reservoir does and does not add in naturalistic-music EEG*

## The core question

When the brain "locks" to a musical beat, the field disagrees about whether that reflects an
internal oscillator being captured or evoked responses stacking up (Nozaradan 2011; Novembre
& Iannetti 2018; Doelling 2019; Doelling & Assaneo 2021; Damsma 2025). We ask a narrower,
answerable question underneath it: **which classes of measurement on single-listen scalp
EEG can carry information about that distinction, does an interpretable fixed nonlinear
instrument add anything to them, and how much beat-locked structure does a maximal linear
encoding model leave unexplained?** The pre-registered test (frozen at commit `935c80a`,
addendum A1) was designed to be informative whichever way it came out; it has now come out.

## Results (stage 2, 34 participants, frozen rules)

1. **H2 supported: beat-locking beyond this linear encoding model** (measured). After a
   cross-validated four-feature ridge TRF (spectral flux, beat onsets, envelope, derivative;
   0-400 ms lags; nested lambda) is subtracted, the residual still carries beat-locked power
   at the trial's own tempo relative to other grid tempi: median per-trial standardized
   effect delta = 0.228, 31 of 34 participants positive, one-sided Wilcoxon p < 1e-4 against
   a stimulus-label shuffle null. By the simulated calibration mapping this corresponds to
   roughly a 4 % amplitude component. **This is a statement about the linear model, not
   about oscillators**: the TRF predicts single trials at r ~ 0.04 and removes about a
   quarter of the drive's beat-locking effect (delta 0.317 -> 0.228), so underfitting of a
   stimulus-locked response at single-listen SNR was the parsimonious account when stage 2 was
   read. The exploratory underfitting check has since excluded it (item 7). Envelope and squared
   statistics on the residual are null: what survives is phase-coherent power at the beat
   and its octave, not amplitude modulation. (The IAAFT decomposition in item 9 refines this reading: about
   two thirds of the residual effect is retained by surrogates that keep only the amplitude spectrum, so
   "phase-coherent" applies to the smaller, phase-dependent part.)
2. **H1 and H3: the reservoir is equivalent to the linear statistic** (measured). On the
   drive, delta(reservoir unit-PC1) - delta(linear) = -0.005, TOST within +-0.10 passes; on
   the residual the same, -0.001. The reservoir exceeds the envelope and square statistics
   only because those are null. A reservoir with shuffled recurrent weights (same spectral
   radius) matches the real one (0.219 vs 0.223). Its population mean rate loses the
   information at every tempo.
3. **A class-level limit, in the configurations calibrated** (simulated). Every
   stimulus-locked magnitude statistic we tested, linear tagging, envelope and squared
   statistics, and the reservoir read out linearly across its units, detected an
   evoked-kernel drive and a forced Stuart-Landau oscillator with the same sensitivity at
   every SNR and tempo tested. In these configurations such statistics do not distinguish
   the oscillator from the evoked account; this is consistent with Damsma et al. 2025 and
   Doelling & Assaneo 2021, who reached the same conclusion for frequency tagging and
   tempo-selective enhancement with parametric models. The design implication is positive:
   phase-sensitive, model-comparison or perturbation designs (missing pulses, tempo changes,
   offset persistence with ringing controls) are where the distinction can live.
4. **Null models, measured on real data.** Circular shift and phase randomisation leave
   beat-locking magnitudes unchanged on a periodic grid; a neighbour-debiased score tested
   against zero and a pseudo-tempo label permutation inflated simulated false positives
   (0.08-0.26 and 0.10-0.36) for identifiable reasons; the stimulus-label shuffle held the
   nominal rate (0.00-0.04, simulated). The rejected nulls are recorded in the
   pre-registration.
5. **What single-listen data can see** (measured, NMED-T): beat tagging detectable in 5-90 %
   of single listens depending on the song, mostly at metrical subdivisions. No published
   single-listen tagging table for NMED-T was located in the searches recorded in `docs/lit_datasets.md`.
6. **The instrument, characterised** (simulated and measured): gain 1.42-1.44 flat over
   1-4 Hz, zero measurable group delay, firing rate 0.126-0.128 on every drive,
   weight-shuffled control indistinguishable. The canonical reservoir's linear readout is a
   scaled copy of its drive in the beat band; "fixed weights" is a calibration statement.

## Follow-up results (exploratory, after the stage-2 merge; pre-registration untouched)

7. **Not underfitting** (simulated and measured, `docs/UNDERFIT_CHECK.md`): a linear world built
   from the fitted kernels and the real stimulus features at the observed SNR leaves a residual
   delta of 0.039 against the real 0.228; a pooled 33-participant TRF leaves the real result
   unchanged (0.245). The residual is structure this linear encoding model misses, not noise from
   a model fitted on too little data.
8. **Theory 3 (oscillator encoding) not supported** (measured, rule fixed in advance,
   `docs/THEORY3_RESULTS.md`): at held-out tempi, Hopf, resonate-and-fire and linear oscillator
   banks added to the TRF do not predict EEG better than the TRF alone (median delta r = -0.010,
   3/34 participants positive; group-level -0.002), and there is no preferred-rate effect. The
   recovery and false-positive worlds behaved as required before the real data were touched.
9. **Robustness grid: no row flipped** (`docs/ROBUSTNESS_RESULTS.md`). Audit: the H2 statistic is
   the tagging of the TRF residual and never touches the reservoir, so the seed, rho and beta (leak, tau) rows
   are identical by construction and are labelled so; the reservoir-sensitive quantities are the
   H1/H3 equivalence and R minus Rs, which also held. The IAAFT decomposition splits the residual
   effect into a spectral part the surrogates keep (0.156) and a phase-dependent part they destroy
   (0.045, 95 % CI [0.022, 0.072], 26/34 positive, p = 0.0003): the residual beat-locking is
   nonlinear and predominantly spectral, with a smaller but reliable phase-coherent component.
10. **The rise of the tempo curve toward 4 Hz is a cycle-count artefact**
    (`docs/CYCLE_COUNT_CONTROL.md`). Scored on a fixed number of beat cycles per tempo, the
    participant slopes of the tagging statistic over tempo fall from +0.48 z/Hz (p = 0.0001) to
    +0.015 z/Hz (p = 0.37) for the drive, and the same for the reservoir unit-PC1. Beat-locked
    power is present at all 13 tempi; there is no evidence of a rate preference.
11. **Identifiability map** (simulated, `docs/IDENTIFIABILITY_RESULTS.md`; 94 grid cells plus addenda A3 and A4,
    20 participants per simulated dataset; false-positive rate 0.00 in every evoked-only cell). Two tiers:
    (a) *Committed rule, with its committed lambda pair.* At Weineck's operating point (held-out r 0.04, 40 trials
    per tempo, 12 training tempi) the rule reaches 80 % detection only when the oscillator supplies about 89 % of
    the stimulus-locked amplitude (99 % of its variance). This does not move with an eightfold change in SNR or
    trials, with 4 to 12 training tempi, or with power matching (0.92); addendum A3's pre-committed decision is
    that the 0.89 headline stands as a property of the rule. That property belongs to the rule together with its
    lambda pair (10 for Hopf + TRF, 1 for linear bank + TRF), because what limits detection is the second criterion,
    the Hopf bank beating a linear oscillator bank, and that criterion has no lambda-stable answer (addendum A4):
    in World A its passes vanish at matched lambda 1 (0/20 datasets at w = 0.8-1) and persist at matched lambda 10
    (18/20 at w = 1) and under the real pipeline's nested lambda (10/10 at w = 1; full-rule W80 0.96); in World C,
    the TRF-inexpressible oscillator, it fails under the committed pair and under nested lambda (0/10 at every w)
    but passes in every dataset at matched lambda 10 from w = 0.8, an artefact of holding the linear bank at a
    lambda it does not prefer. The defensible reading is the one with each model at its own inner-loop lambda, the
    real pipeline's procedure: Hopf-specific structure is detected only near w = 1 (W80 0.96) and not at all when
    it is confined to the TRF-inexpressible part.
    (b) *Exploratory, outside the committed rule.* The comparison against the TRF alone (criterion 1) reaches 80 %
    power at w = 0.58 (Worlds A, B, fixed lambda), 0.47 (World C, fixed lambda), 0.59 (World A, nested lambda,
    bracket 0.5-0.6) and at or below 0.5 (World C, nested lambda; 9/10 at w = 0.5). The conservative bound, the
    largest of these, is 0.59 (World A, nested lambda), about 0.6. On the real data criterion 1 itself failed (median delta r -0.010, 3/34 positive, p = 1.00). So,
    at about 80 % power and under the real pipeline's lambda procedure, the real data exclude structure a Hopf
    bank can express beyond the TRF supplying more than about 59 % of the stimulus-locked amplitude, which is
    about 45 % of its variance (median over participants, range 42-50 %), accounting for the measured
    correlation of the evoked and Hopf-bank predictions (rho median 0.53, range 0.37-0.66;
    v = W^2 / (W^2 + (1 - W)^2 + 2 W (1 - W) rho)). With uncorrelated components the same formula gives 67 %,
    and it turns 0.89 into 99 % (88 %, range 85-91 %, with the measured rho). Criterion 1
    compares the Hopf-augmented model with the TRF only, so it cannot tell a Hopf bank from a linear oscillator
    bank: the bound is on what a Hopf bank can express, not on Hopf-specific (nonlinear) structure. It is a weak
    exclusion: an oscillator supplying 59 % of the stimulus-locked amplitude could go undetected about one time
    in five. It is also not guaranteed conservative: the real delta r (-0.010) is more negative than the
    simulated evoked-only world (-0.0067), so the simulation may penalise the augmented model less than real EEG
    does, and the W80 values may be optimistic.
    The Theory 3 null therefore does not exclude an oscillator at half the amplitude, and it says nothing stable
    about Hopf-specific structure as such; it does bound structure a Hopf bank can express beyond the TRF at
    roughly 59 % of the amplitude (about 45 % of the variance, accounting for the measured correlation), weakly. This is the methods contribution: a calibrated statement of what an encoding-model comparison
    can and cannot decide at single-listen SNR, including how much of the answer rides on the regularisation of
    the comparison model.

## Interpretability as the lens (planned, not carried out)

Per-unit analyses (which units carry the beat, at which harmonics, stable across tempi and
seeds) were planned as secondary analyses and have not been run. Scope: all units share one leak
(beta = 0.05), so "timescale" means integration set by the recurrent weights. The beta rows of the
robustness grid (item 3 of the programme below) make integration time an explicit factor.

## The bridge to the larger question (discussion, flagged as perspective)

Entrainment is the field's working model for how music takes hold of a listener. If what
scalp EEG measures at these tempi is dominated by stimulus-locked responses that a linear
model underfits rather than by oscillatory capture, the mechanism of being moved by rhythm
must be sought elsewhere: prediction and timing expectation, motor simulation, absorption.
This is a discussion point and a bridge to the author's longer-term interest in rhythmic
practice and absorptive states; it is not a result of this study and is written as such.

## Analysis programme after stage 2, and its status

The study is written up as an instrument-calibration and measurement-validity paper. The analyses that
the stage-2 result made necessary, in the order they were set:

1. **Underfitting check** (DONE, `docs/UNDERFIT_CHECK.md`; exploratory, labelled as such): (A) a group-level pooled TRF,
   leave-one-participant-out, same features and lags, with the Q2 residual statistic rerun;
   (B) the tagging statistic of the TRF prediction itself, to report how much of the drive's
   beat-locked power the linear model reproduces; (C) a linear-world simulation: fitted
   kernels convolved with each trial's real stimulus features plus noise matched to the
   observed held-out r (~0.04), run through the identical pipeline and null. Decision rule:
   a linear-world residual delta comparable to 0.228 means H2 is explained by underfitting;
   a linear-world delta near zero against the real 0.228 means the residual is structure the
   linear model misses.
2. **Held-out-tempo superposition test** (DONE as Theory 3, `docs/THEORY3_RESULTS.md`; identifiability map DONE, item 11 above and `docs/IDENTIFIABILITY_RESULTS.md`), plus a cycle-count control on the tempo curve (DONE, `docs/CYCLE_COUNT_CONTROL.md`: the rise does not survive)
   (the number of beat cycles per trial rises with tempo and could drive the rising tagging
   curve on its own).
3. **Robustness rows** (DONE, `docs/ROBUSTNESS_RESULTS.md`, no row flipped; eight of the eleven rows are named in the frozen plan as robustness rows without hypothesis tests, the beta rows were added, and the whole grid is reported as exploratory): seeds 7 and 99; rho in {0, 0.3, 1.2}; spectral-flux-
   only TRF; 0-600 ms lags; IAAFT surrogate of the residual; plus a beta / integration-time
   sweep (about 78, 390 and 980 ms).
4. **A figure set** (DONE, `docs/FIGURES.md`, `docs/figures/tnsre/`) built from the existing results JSON: calibration curves
   with the evoked-vs-oscillator indistinguishability panel; rejected nulls; NMED-T
   single-listen table; the 13-tempo curve, drive vs reservoir, with the cycle-count control; the identifiability heat map; the Q2 residual result with
   its inconclusive region and the underfitting check.
5. **NMED-T generalization** of the Q2 pipeline (NOT DONE; requires the ten tracks, which are not
   distributed with the dataset, and alignment via the 60-s click grid). The NMED-T pilot in `pilot/`
   predates the frozen plan and is exploratory.

## What the study contributes whichever way the underfitting check came out

A pre-registered, calibrated test with its nulls validated and its rejected nulls recorded;
a measured answer to whether a fixed spiking reservoir adds detection power over linear
statistics in this setting (it does not, and a shuffled-weight copy does the same); a
quantified gap between what a maximal linear encoding model predicts and what single-listen
EEG carries at the beat frequency; and a demonstration, in the calibrated configurations,
of which measurement class cannot settle the oscillator question.
