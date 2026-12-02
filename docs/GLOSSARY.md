# Terms and labels used in this repository

The plans and results documents were written while the study ran and use a compact working vocabulary. This
page defines it. Definitions follow the frozen plan ([`PREREGISTRATION_DRAFT.md`](PREREGISTRATION_DRAFT.md))
and the decision rules. Where a document and this page differ, the document's own definition holds.

## Signals and statistics

| Term | Meaning |
|---|---|
| ARSPI-Net | the spiking-reservoir framework introduced in Lane, Tang & Nelson (2024). This study uses only its leaky integrate-and-fire reservoir |
| TRF | temporal response function: a linear encoding model that predicts EEG from lagged stimulus features |
| drive | the one signal that is scored and that drives the reservoir: the mean of eight fronto-central EEG channels, z-scored per trial, at 256 Hz. "Drive" without qualification is the EEG before the TRF prediction is subtracted |
| residual | the EEG minus the held-out TRF prediction |
| tagging statistic | Welch power at a tempo and its octave relative to a local baseline, as defined in the frozen plan, section 3 |
| delta (δ) | per-trial standardized effect: mean over trials of the tagging statistic at the trial's own tempo minus its mean at the other grid tempi, divided by its standard deviation across trials |
| L | the tagging statistic of the drive |
| N0 | the tagging statistic of the residual |
| N2a, N2b | the tagging statistic of the 0.5 to 8 Hz Hilbert envelope, and of the squared signal |
| R, unit-PC1 | the tagging statistic of the first principal component across reservoir units |
| R_pop | the same for the reservoir's population rate |
| Rs | R for a reservoir whose recurrent weights are shuffled and rescaled to the same spectral radius |
| rho, beta, theta | the reservoir's spectral radius, leak and firing threshold |
| group-PC1 | the spatial filter used for the NMED-T pilot (first principal component across participants, after Losorelli et al. 2017) |
| IAAFT | iterative amplitude-adjusted Fourier transform, a surrogate method that keeps the amplitude spectrum and the value distribution and randomises phase |
| TOST | two one-sided tests, the equivalence test used for H1 and H3 |

## Questions and hypotheses

| Term | Meaning |
|---|---|
| Q1 | detector power across the 13 tempi (the tempo curve) |
| Q2 | whether the TRF residual carries beat-locked structure, and whether the reservoir is more sensitive to it than simple statistics |
| H1 | on the drive, δ of R equals δ of L within ±0.10 |
| H2 | on the residual, the participant score of N0 is above zero |
| H3 | on the residual, δ of R against N0, N2a and N2b, within ±0.10 |
| stage 1, stage 2 | the two looks of the confirmatory test: 8 participants at alpha 0.01, then all 34 at alpha 0.04 |
| Theory 3 | the working label of the oscillator-encoding analysis: banks of oscillators as encoding models, compared with the TRF at held-out tempi. The number has no further meaning in this repository |

## The oscillator comparison and its identifiability map

| Term | Meaning |
|---|---|
| committed rule | the decision rule of [`OSCILLATOR_DECISION_RULE.md`](OSCILLATOR_DECISION_RULE.md), fixed before the comparison ran |
| criterion 1 | the Hopf-bank-augmented model predicts held-out tempi better than the best TRF (median gain above zero, one-sided p < .01) |
| criterion 2 | the Hopf-bank-augmented model predicts better than the linear-bank-augmented model (p < .05) |
| lambda | the ridge penalty. "Nested lambda": chosen per model in an inner cross-validation loop, as in the real pipeline. "Lambda pair": the two fixed penalties given to the two models that criterion 2 compares |
| w | the oscillator's share of the stimulus-locked amplitude in a simulated participant, from 0 (evoked only) to 1 |
| W80 | the value of w at which a rule reaches 80 % detection, by linear interpolation between simulated values |
| cell | one point of the simulation grid: a value of w, a target held-out correlation, a number of trials per tempo and a number of training tempi, simulated as 20 datasets of 20 participants |
| operating point | the cell settings that match the real data: held-out r 0.04, 40 trials per tempo, 12 training tempi |
| World A | the main simulation: evoked and oscillator predictions mixed by amplitude |
| World B | as A, with the signal variance held constant across w |
| World C | the oscillator prediction replaced by the part of it that the TRF design cannot express (its residual after projection onto the TRF design), with the signal variance held constant as in World B |
| tier (a), tier (b) | the two readings in `FRAMING.md`, item 11: (a) what the full committed rule can detect, (b) what criterion 1 alone, outside the committed rule, lets the real data exclude |
| sufficient statistics | the Gram matrices and noise projections from which the simulator computes every fit without the raw time series |
| A1, A3, A4, A4.1 | dated addenda. A1 belongs to the frozen plan. A3, A4 and A4.1 belong to the identifiability plan. The audio investigation has its own A1 and A2 |

## Working vocabulary of the frozen records

| Term | Meaning |
|---|---|
| the brief | the author's written specification of an analysis |
| headline | the principal number of an analysis |
| frozen | committed, and not edited afterwards except by dated addenda |
| interim | a commit or file that records a run in progress. Not a result |
