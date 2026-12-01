# Change history

The repository has no tagged release yet. This file records the states that matter for citing the work and
the changes between them. Commit hashes are the reference until a release is tagged. Results files are never
modified after the commit that reports them (see `CONTRIBUTING.md`).

## Unreleased: licence, citation metadata, corrected noise-shape step (2026-12-01)

* Licence: code under Apache License 2.0 (`LICENSE`, `NOTICE` with the citation request); documentation,
  figures, manuscript draft and derived results under CC BY 4.0 (`LICENSE-docs.md`).
* Citation metadata: the associated article (Andrew A. Lane, "Beat-Locked EEG Measures Stimulus-Locked
  Processing: Calibrated Bounds on Detecting Neural Entrainment", under review) as the preferred citation in
  `CITATION.cff`, the README and `NOTICE`.
* `weineck/identifiability_precompute.py`: the noise-shape step no longer fails on residual trials shorter than
  512 samples, and the stimuli part combines the spectra of the kernels runs. Kernel fits unchanged. The
  committed cells were not regenerated; their noise shape remains of unrecorded origin
  (`docs/REPRODUCIBILITY.md`, section 7). Three tests added.
* AI-assistance statement added to the README.

## Unreleased: preparation for public release (2026-11-30)

Documentation and portability only. No results file, analysis plan, decision rule or numerical routine was
changed. Every merge output that can be rebuilt from committed files, the figure numbers and `numbers.tex`
were regenerated and found byte-identical to the committed files after these changes
(`docs/REPRODUCIBILITY.md`, section 6).

* README rebuilt as the scientific entry point. New `docs/REPRODUCIBILITY.md`, `docs/TRACEABILITY.md`,
  `CONTRIBUTING.md`, `requirements.txt`, and a README and results document for the generative-audio
  investigation.
* Machine-specific absolute paths replaced by `weineck/paths.py` with the environment variables
  `ARSPINET_DATA_DIR`, `ARSPINET_RESERVOIR_DIR` and `ARSPINET_WEINECK_FEATS`. Defaults reproduce the original
  directory layout.
* Two scripts no longer damage the record when re-run in place: `weineck/merge_robustness.py` no longer
  overwrites `docs/ROBUSTNESS_RESULTS.md`, and `weineck/identifiability_merge.py` keeps the `A3` and `A4`
  keys of `identifiability.json`.
* Dated correction notes added to `docs/STAGE2_RESULTS.md`, `docs/IDENTIFIABILITY_RESULTS.md` and
  `docs/UNDERFIT_CHECK.md` (stated tolerances and one table label). No verdict is affected.
* Fig. 1 caption corrected: the example trial is stored in the repository.
* Superseded working documents removed or renamed (README, section 14).
* Known and unresolved: the external reservoir revision is not pinned, and the noise statistics of the
  identifiability simulation cannot be rebuilt (`docs/REPRODUCIBILITY.md`, sections 4 and 7).

## Generative-audio investigation merged (`a78d143`, 2026-11-26)

A separate investigation under `extensions/rhythm_preserving_audio/`. It touches nothing outside that folder.

## Manuscript preparation (`de3269e`, 2026-11-17)

Last commit that changes a results file, a figure number, a manuscript macro or the numerics of an analysis
script.
Identifiability procedure documented as an entry point with a regression test (`66a496d`).

## Exploratory follow-ups (2026-11-09 to 2026-11-12)

For each analysis the table gives what was committed before its first output.

| Analysis | Plan or rule committed | Results |
|---|---|---|
| Underfitting check | comparison as code, `8f89920`. Written rule with the results, `932787f` | `docs/UNDERFIT_CHECK.md` |
| Oscillator encoding models (Theory 3) | `d54f0ef` | `docs/THEORY3_RESULTS.md` |
| Robustness grid, IAAFT decomposition | `499972d` | `docs/ROBUSTNESS_RESULTS.md` |
| Cycle-count control | script `a40b615`, no plan document | `docs/CYCLE_COUNT_CONTROL.md` |
| Identifiability map | `8b4abe0`; addenda A3 `cf0a65e`, A4 `a0013f4`, A4.1 `ce2d574` | `docs/IDENTIFIABILITY_RESULTS.md` |

## Confirmatory study (2026-11-09)

| State | Commit |
|---|---|
| Analysis plan frozen | `935c80a` |
| Addendum A1, before the stage-1 group test | `73626a0` |
| Stage-1 results | `4e0d5fc` |
| Confirmatory script refactored for run time, equivalence recorded | `b658693` |
| Stage-2 results, all 34 participants | `c8b1503` |

## Design and pilot (2026-11-08)

Literature notes, NMED-T feasibility pilot, synthetic calibration, design rationale.

## Versioning convention for future releases

`vMAJOR.MINOR`: the major number changes when a results file, plan or decision rule is added or a published
number could change, the minor number for documentation, tests and portability. The release that accompanies
the article should be tagged at the commit its code-availability statement names, archived with a DOI, and
recorded in `CITATION.cff` and in the README.
