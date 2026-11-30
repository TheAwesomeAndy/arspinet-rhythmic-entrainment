# Design rationale: from the initial proposal to the pre-specified design

*Written 2026-11-08, one day before the analysis plan was frozen. This document is the assessment that turned
the initial study proposal into the design recorded in [`PREREGISTRATION_DRAFT.md`](PREREGISTRATION_DRAFT.md).
It was edited on 2026-11-30 for readers outside the project: planning notes addressed to the author were
removed, and the initial proposal is summarised below instead of being reproduced. The scientific content,
the measured values and the evidence labels are unchanged. The frozen plan (section 8) cites this document
under its earlier name, `WEEK1_ASSESSMENT.md`. The original text is in the version history at commit
`df8a459`.*

Inputs: the initial proposal, three sets of literature notes ([`lit_entrainment_debate.md`](lit_entrainment_debate.md),
[`lit_datasets.md`](lit_datasets.md), [`lit_reservoir_novelty.md`](lit_reservoir_novelty.md)) and a same-day
feasibility pilot on three NMED-T songs ([`../pilot/RESULTS.md`](../pilot/RESULTS.md)). Evidence labels:
**[measured]** = computed on 2026-11-08, **[lit]** = located and read in the literature search,
**[inference]** = interpretation.

## 0. The initial proposal

The study began from one hypothesis about the NMED-T dataset. H1: when the ARSPI-Net leaky integrate-and-fire
reservoir is driven by EEG recorded during naturalistic music, its beat-locked spiking is not fully explained
by an evoked-superposition model. After a cross-validated forward TRF prediction from the audio is subtracted,
the EEG residual would still drive beat-phase-locked reservoir activity above a circular-shift null, and across
the ten song tempi the beat-locked phase lag would be flatter than a fixed-latency evoked response predicts.
H1b: reservoir features binned by beat phase would separate real EEG from a linear "evoked twin" better than
linear beat-cycle features do. The proposed readout was a modulation index on the reservoir's population rate.
The proposal scoped its own claim: a positive result would show structure beyond linear stimulus-driven
superposition and would not by itself show a self-sustained oscillator.

## 1. Summary of the assessment

The proposal asks a real question in a live debate. As written it would not have supported its headline
inference, and two of its assumptions fail on the actual data.

* The inference "real exceeds evoked twin, therefore beat-locked structure beyond linear superposition,
  therefore evidence relevant to entrainment" is already known to be non-diagnostic **[lit]**. Residual
  structure after a linear TRF shows nonlinearity or misfit, not oscillators. Doelling & Assaneo (2021) state
  that a leaky integrate-and-fire model "is both an oscillator and a model of evoked responses", and Damsma et
  al. (2025) show that the tempo-selective enhancement and spectral signatures are reproduced by both model
  classes, with EEG phase concentration falling between them.
* The primary null (circular shift) and the twin's surrogate (phase randomisation) are both invariant for
  magnitude statistics on a periodic beat grid. The phase-randomised drive gives the same per-unit tagging as
  the real drive (82 % against 77 % of units, song 28) **[measured]**.
* The proposed readout has no sensitivity: units lock at different phases and cancel in the population mean
  (group z 1.9 against 24.7 in the drive). Per-unit rates keep the information (77 % of units, unsupervised
  unit-PC1 z 22.2) **[measured]**.
* The ten-song cross-tempo slope rests on songs with very different tagging strength (none detectable for the
  56 BPM song at group level) and a tempo range (factor 2.7) narrower than Doelling et al. 2019 (factor 8) or
  Damsma et al. 2025 (factor 4), where the same test gave opposite verdicts **[measured, lit]**.
* The audio is not distributed with NMED-T, so the TRF twin would need ten tracks purchased and aligned
  **[lit, verified on the data record]**.

What the literature search did not find, and what was therefore worth keeping **[lit]**: a fixed spiking
reservoir applied to music EEG, a linear-model-matched surrogate of the TRF residual used as a null for a
nonlinear readout, and a beat-locked TRF or phase-lag analysis on NMED-T. These are statements about what the
searches described in the literature notes returned, not claims of priority. The "reservoir as detector"
framing has a citable lineage (Ibáñez-Soria et al. 2017, 2019; the HeteroRC preprint of 2026; the
reservoir-observer literature).

The conclusion was to reframe the study as **a characterised nonlinear readout benchmarked against linear and
trivial nonlinear detectors on naturalistic music, with an explicit evoked-model baseline**, designed so that
its result is informative whether or not the reservoir adds anything. Section 6 lays it out.

## 2. What the proposal got right

* Choosing a stimulus-locked, falsifiable question over another classifier.
* Insisting that the reservoir be calibrated on synthetic drives (gain, group delay) before brain data are
  interpreted, and fixing beta, theta, rho and the seeds in advance.
* Treating "does the reservoir add anything?" as a test, not a premise. The pilot showed this was the correct
  instinct.
* The reservoir runs 282 s of continuous 256 Hz drive in 0.9 s at a firing rate of 0.126, the operating point
  at which it had been characterised on trial-averaged data **[measured]**.
* Noting that the reservoir's low-pass corner (2.09 Hz at 256 Hz) lies inside the beat range.

## 3. State of the literature (details in the three sets of notes)

**The debate.** Frequency tagging (Nozaradan 2011, 2012; Lenc 2018) against the evoked-superposition critique
(Novembre & Iannetti 2018; Rajendran & Schnupp 2019). Doelling et al. (2019) argued for an oscillator from
phase concentration across note rates (MEG). Damsma et al. (2025) found EEG phase concentration between the
oscillator and a fixed-kernel evoked model and concluded for mixed contributions. The recommendation shared by
Doelling & Assaneo (2021), Zoefel (2018), Haegens & Zion Golumbic (2018) and Damsma et al. (2025) is to stop
asking "oscillation or not" and to compare explicit, falsifiable models with an evoked model as baseline, on
the same data, out of sample.

**Diagnostic tests and their status** (from `lit_entrainment_debate.md` §2):

| Test | Status |
|---|---|
| Phase lag against rate, phase concentration | partially non-diagnostic as a binary test. Dispersive linear kernels keep a constant phase in band. Two laboratories reached opposite verdicts |
| Residual after a linear TRF | untested in the beat literature. Diagnostic only for "beyond this linear model", not for "not evoked" |
| Forward entrainment after stimulus offset | contested in both directions. Inapplicable to continuous full songs |
| Tempo-selective enhancement | non-diagnostic (Damsma 2025) |
| Frequency-tagged amplitude | non-diagnostic (both accounts predict the spectra) |
| Missing-pulse energy (Tal 2017) | rules out linear superposition only |
| Explicit model comparison with an evoked baseline | the endorsed path |

**Naturalistic music specifically.** Tracking is weaker than for speech (Zuk 2021). Spectral flux outperforms
the envelope (Weineck 2022). Frequency-tagged beat effects are small (Nave 2025, N = 152 registered report, in
which the imagery effect did not replicate). Kaneshiro et al. (2020, NMED-H) found that beat-frequency
coherence does not explain time-domain inter-subject correlation.

**Reservoirs and EEG.** Classification uses dominate (Fourati 2018 on DEAP and SEED; Moinnereau 2018 on
vowels; the review of Soures & Kudithipudi 2019). Detector uses: Ibáñez-Soria et al. 2017 and 2019 (generalised
synchronisation, SSVEP non-stationarity) and HeteroRC 2026 (reservoir states recover non-phase-locked EEG
structure that linear decoders miss). The searches found no reservoir applied to music or rhythm EEG.
Oscillatory reservoirs model rhythm perception and production without EEG (Yuan et al. 2025; Kawai et al.
2024).

**Datasets**, ranked for a beat-locked TRF with tempo as a factor:

1. Weineck, Wen & Henry (2022), OSF `y5xhs`: real music time-stretched to 13 tempi (1 to 4 Hz), raw EEG for
   34 analysed participants, released envelope, derivative, beat onsets and spectral flux per trial, 32
   channels, no audio.
2. NMED-T: 128 channels, 20 participants, 10 full songs at 10 steady tempi, tapping data. Audio not
   distributed, no beat annotations. The raw files carry a click every 60 s for alignment once audio is
   obtained.
3. Damsma et al. (2025), OSF `ghp94`: 5 tempi, 64 channels, waveforms and inter-onset intervals included,
   N = 12, a percussive pattern, the cleanest positive control.

Complementary: Lenc 2020 (audio recorded into an EEG channel, one tempo), OpenMIIR (8 tempi, audio and beat
times, 7 to 16 s fragments), MUSIN-G (open audio, 128 channels, no tempo design).

## 4. Pilot findings (full table in `pilot/RESULTS.md`)

Three cleaned NMED-T songs, the ARSPI-Net reservoir (`experiment_zero.LIFReservoir`), the group-PC1 drive and
each participant's single-listen projection, windowed Welch tagging z against neighbouring frequencies.

| | song 21 (56 BPM) | song 28 (120 BPM) | song 30 (150 BPM) |
|---|---|---|---|
| nominal tempo against EEG-refined | +0.5 % (weak peak) | +0.005 % | +0.012 % |
| drive, best harmonic z | 0.8 | 24.7 (4 × tempo) | 21.4 (2 × tempo) |
| reservoir population rate z | 1.7 | 1.9 | 2.5 |
| reservoir unit-PC1 z | not run | 22.2 | 18.2 |
| units with z > 1.96 (chance 0.025) | not run | 0.77 | 0.64 |
| single listens detected, drive / population rate | 0.10 / 0.00 | 0.70 / 0.05 | 0.50 / 0.15 |
| phase-randomised drive, unit tagging | not run | 0.82 (same as real) | 0.65 (same as real) |

Readings: (i) beat-related tagging is present and strong at the group level for two of three songs, mostly at
metrical subdivisions, and absent for the slow, bass-heavy song. (ii) The population-rate readout destroys it
and per-unit readouts keep it. (iii) In its standard configuration the reservoir does not exceed its own
linear input. (iv) The two surrogates in the proposal are not nulls for magnitude statistics on a periodic
grid.

Data-quality facts established at the same time: tap times are quantised to 4096/44100 s (92.9 ms), so
tapping verifies tempo (all ten songs within about 1 %) but cannot supply beat phase. The cleaned files are
MATLAB v7.3.

## 5. Problems with the proposed design, ranked

**Fatal to the stated claim**

1. "Beyond linear superposition" cannot be read as evidence about entrainment. The live null is the
   nonlinear-evoked alternative (adaptation, amplitude-dependent latency, rectification; Rajendran 2017, 2020;
   Drennan & Lalor 2019), not linear superposition. The claim must be re-scoped to "beat-locked structure not
   captured by a maximal linear encoding model", and then compared against an adaptive-evoked model, not
   only a ridge TRF.
2. Circular-shift and phase-randomisation nulls are non-diagnostic for locking magnitude on a periodic grid
   (measured). Neighbour-frequency or neighbour-tempo baselines are needed. Circular shifts are valid only for
   phase-sensitive statistics or aperiodic grids.
3. A single ridge-TRF residual with one listen per song is expected to carry beat-locked linear leakage
   (feature misspecification, lag truncation, shrinkage, non-stationarity over 4.5 minutes). "Real exceeds
   twin" is then nearly guaranteed and uninformative. The linear family must be maximised (several features,
   per channel, nested cross-validation over the penalty and the lags, held-out prediction), and a
   shifted-residual surrogate reported alongside.

**Major**

4. The population-rate modulation index is the wrong readout (measured). The minimum is a per-unit readout
   followed by a fixed unsupervised combination, with the combination rule fixed in advance.
5. The phase-lag-against-tempo slope has already yielded opposite verdicts in two laboratories. The range here
   is a factor of 2.7, one song per tempo confounds tempo with instrumentation, spectral flux, lyrics and
   familiarity, and the 56 BPM song shows no measurable tagging. It can be reported descriptively at most.
6. The reservoir adds no diagnostic power by itself. A real-against-twin difference in its output is a
   statement about the residual of its input. A reader will ask why a phase-locking value or a bispectrum of
   the residual does not suffice, and will expect a shuffled-weights reservoir to exclude self-generated phase
   concentration. The pilot already shows the linear statistic is at least as sensitive as the unit readout.
7. Audio would have to be obtained and aligned. Different masters and trims are a real risk, and alignment
   would have to be verified with the 60 s click grid and envelope cross-correlation.
8. Stimulus-side controls are required (López-Madrona 2026): beat-locked residual structure can come from
   features absent from the TRF.

**Minor**

9. The 2.09 Hz low-pass corner sits inside 0.93 to 2.5 Hz. Real and twin pass the same filter, but per-tempo
   gain must be calibrated and reported.
10. Multiple comparisons across 256 units, four harmonics, 125 electrodes and several descriptors. The plan
    must name one drive, one readout and one or two statistics.
11. Power: n = 20 gives 80 % power for d_z of about 0.66 only. Nave et al. (2025) found 0.03 µV beat effects
    at N = 152.
12. Two of the ten nominal tempi are exact (120.006 and 150.018 BPM measured from EEG), but 56 BPM is
    uncertain (+0.5 %, weak peak). Coherent full-song statistics need the tempo to 0.1 % and should be
    windowed instead.

## 6. Redesign

### Study A: a fixed spiking reservoir as a beat-locking detector for naturalistic-music EEG, calibrated and compared with linear and trivial nonlinear detectors

Question: does a pre-characterised, untrained LIF reservoir detect beat-locked structure in single-listen
music EEG, and how does its sensitivity compare with linear tagging and with trivial nonlinear statistics?

* Datasets: Weineck 2022 (13 tempi, released features) for the tempo manipulation, NMED-T (128 channels, 10
  songs) at song level, Damsma 2025 as a positive control with known evoked structure.
* Detectors, all with the identical null and windowing: (L) linear tagging of the drive, (N1) phase-locking
  value or inter-trial phase coherence of the residual at beat harmonics, (N2) tagging of the Hilbert envelope
  and of the squared residual, (N3) amplitude-binned TRF gain (Drennan & Lalor 2019), (R) the reservoir
  per-unit readout at its standard parameters, and (R') the reservoir with shuffled weights and with spectral
  radius in {0, 0.3, 0.9, 1.2}.
* Calibration on synthetic drives: a beat-locked sinusoid in pink noise at matched SNR, an evoked kernel
  convolved with beat impulses, and a forced oscillator, reporting per-tempo gain, group delay and detection
  curves for each detector.
* Outcomes: the fraction of single listens detected at a matched false-positive rate, participant-level paired
  contrasts, and equivalence bounds fixed in advance.

Both outcomes are informative. If the reservoir does not exceed the linear statistic on real data, which the
pilot suggests, the study is a calibrated negative result with a documented reason (thresholding and leak act
as a low-pass filter, and a population readout cancels phase-diverse units). If it exceeds the trivial
nonlinear statistics on the residual, it is a positive methods result.

### Study B, conditional on A: is residual beat-locked structure better explained by adaptive-evoked or by oscillator dynamics?

Only if A shows residual beat-locked structure by any detector: fit an adaptive-evoked family and an
oscillator family to the residual and compare them out of sample. This is the comparison the literature asks
for. It does not need the reservoir. The reservoir enters as one readout whose sensitivity A has
characterised.

### What this study can and cannot say about ARSPI-Net

The study is auditory cognitive neuroscience on healthy listeners, with no affective or clinical variable, and
the pilot shows the reservoir does not out-detect its own linear input here. It therefore cannot establish
that the reservoir is necessary for affective or clinical EEG analysis, the setting in which ARSPI-Net was
introduced. What it can deliver is a characterisation of the reservoir as a measurement operator: calibration
curves, stability over seed and spectral radius, and its known filtering.

### Links to subjective experience

The proposal's longer arc, relating an index of entrainment to enjoyment, absorption or meditative states, is
not supportable from this design. Familiarity ratings in NMED-T are near floor (means 1.0 to 2.2 of 9),
enjoyment is modest (3.1 to 6.8), and there is one rating per song, so any correlation with a reservoir index
would be exploratory at best. No open EEG dataset of rhythmic practice with audio was found. This question is
left for a design built for it.

## 7. How the frozen plan settled the open choices

| Choice left open on 2026-11-08 | As frozen on 2026-11-09 (`PREREGISTRATION_DRAFT.md`) |
|---|---|
| Scope: the original H1 / H1b claim, or the detector-power framing of Study A | Study A. The plan states that it does not ask whether the brain "entrains" |
| Dataset order | Weineck 2022 as the primary dataset. NMED-T at song level, with the residual analysis only if the audio is obtained |
| Drive | one fronto-central cluster mean (Weineck), the group-PC1 spatial filter (NMED-T) |
| Readout | reservoir unit-PC1 as the primary readout. Population rate reported as a comparison |
| Statistic and null | one tagging statistic for every signal, a stimulus-label shuffle null. Circular shift and phase randomisation recorded as rejected |
| Detector set | L, the residual statistic N0, envelope N2a, square N2b, R, population rate, shuffled-weight Rs. The phase-locking detector N1 and the amplitude-binned TRF N3 listed above were not carried into the frozen plan |
| Equivalence bounds | ±0.10 in the per-trial standardized effect delta |
| Reservoir variant | `experiment_zero.LIFReservoir` with seeds 7 and 99, a spectral-radius sweep and shuffled weights as controls. A second, sparse reservoir variant suggested here as a robustness row was not adopted |
