# Final Git staging plan

The following is the pre-publication audit snapshot. The approved additions and portable evidence are recorded in the [release publication section](#release-publication).

## Repository snapshot

- Branch `alaa-mri-implementation` at `bfd0655`, aligned with its upstream at audit time. The index is empty.
- Reviewed all 10 modified tracked paths and 742 nonignored untracked paths present before this plan. The allowlist contains 126 paths, including 116 new files with this plan, and excludes 627 of the pre-existing untracked paths. No required source, configuration, test module or test fixture matched an ignore rule.
- `git diff --check` exited 0 for current tracked changes. Git printed line-ending conversion notices. The separate read-only addition check covered prospective new text files and found the two hard breaks in the required final review and one trailing-space finding in a redundant native run transcript. The transcript stays local.
- Nothing was staged, committed, pushed or deleted. This plan was the only file written.

## Tracked files modified

| Path | Change reviewed |
| --- | --- |
| `.gitignore` | Local verification caches, test scratch and the isolated work directory |
| `README.md` | Regression, acceptance and archival validation instructions |
| `analytic.py` | Profile merging, NEX validation and reporting changes |
| `config.yaml` | Phantom choices, fallback grid and baseline acquisition parameters |
| `phantom.py` | MAT validation, native material mapping, fallback and lesion eligibility |
| `run_project.py` | Integrated phantom selection and run manifest |
| `scenario1.py` | Effective phantom configuration |
| `scenario2.py` | Prepared lesions and weak-contrast handling |
| `sequence.py` | Multi-pass acquisition and serialized timing and RF checks |
| `simulate.py` | Complex averaging across NEX acquisitions |

## New files required

The allowlist is definitive. It includes the three YAML profiles, pytest
discovery, the three new project test modules, both independent test modules
and the verification programs. It also includes the public MRzero MAT fixture,
its provenance and license, and the numerical NPZ needed for the historical
CSF acceptance test. The final implementation and validation reports,
per-profile manifests, numerical CSVs, selected validation logs, and three
summary figures are included.

## Scientific evidence to preserve

- The selected validation summary and test transcripts preserve the recorded 17 targeted, 94 original and 111 isolated regression passes. The acceptance transcript and numerical NPZ preserve the known CSF accuracy failure. The archive validator and the latest three manifests document both scenarios and the serialized acquisition measurements. [Validation report](FINAL_FIX_VALIDATION.md) · [Validation summary](verification/final_fix/full_run_validation.json)
- The 111 protected files still match their original SHA-256 values. Keep the full `results/` and `verification/reproduction/` archives, the two original checksum manifests, all 11 original Pulseq exports, and the baseline CSV and NPZ artifacts in their current local paths. The validator's full archive check needs that local evidence. The historical acceptance NPZ is the only reproduction file in the commit selection.
- The original checksum manifests contain a local account name in keys for pytest artifacts. Their bytes and file paths remain intact locally. The portable comparison summary records 111 matching hashes, 11 byte-identical Pulseq exports and identical baseline tables and arrays. [Archive comparison](verification/followup/archive_comparison.json)

## Credential and privacy check

The read-only scan covered the changed tracked files, all nonignored untracked
files, and retained scientific outputs and old test caches outside the
isolated work directory. It screened for private keys, common provider tokens,
literal credential assignments, authenticated URLs, patient identifiers and
local identity metadata. It found no credential or patient-identifier
matches. The email-like match in a verification script was a NumPy
matrix-multiplication expression. The selected binary files were inspected as
numeric MAT and NPZ arrays and plot metadata. The MAT fixture's SHA-256
matched its pinned provenance.

Raw JUnit XML, transcripts with machine metadata, and account-bearing checksum
manifests stay local. The old staging inventory is superseded and also contains
an account-bearing scratch path. Some existing reports link to these retained
local artifacts. Their links need the local archive in a fresh clone. The
regression suite and historical acceptance fixture are in the allowlist.

## Exact paths to stage

The following block contains one literal path per line, relative to the
repository root. It does not include any directory or wildcard pathspec.

<!-- BEGIN STAGING PATHS -->
```text
.gitignore
FINAL_CODE_REVIEW.md
FINAL_FIX_CHANGELOG.md
FINAL_FIX_VALIDATION.md
FINAL_GIT_STAGING_PLAN.md
IMPLEMENTATION_CHANGELOG.md
POST_IMPLEMENTATION_VALIDATION.md
PROPOSAL_COMPLIANCE_AUDIT.md
README.md
UPDATED_PROPOSAL_COMPLIANCE.md
analytic.py
config.yaml
configs/mrzero_native.yaml
configs/shepp_logan.yaml
configs/validation_baseline.yaml
phantom.py
pytest.ini
run_project.py
scenario1.py
scenario2.py
sequence.py
simulate.py
tests/fixtures/MRzero-LICENSE
tests/fixtures/README.md
tests/fixtures/numerical_brain_cropped.mat
tests/test_final_review_fixes.py
tests/test_nex.py
tests/test_proposal_compliance.py
verification/FINAL_VERIFICATION_REPORT.md
verification/FOLLOWUP_PLAN.md
verification/PLAN.md
verification/aliasing_control.json
verification/analytical_sampling.csv
verification/analytical_signals.csv
verification/analytical_summary.json
verification/audit.py
verification/bloch_control.py
verification/bloch_weighting_diagnostic.csv
verification/check_proposal_runs.py
verification/csf_preparation.py
verification/csf_spoiling_controls.csv
verification/final_fix/baseline.log
verification/final_fix/baseline/report.md
verification/final_fix/baseline/run_manifest.json
verification/final_fix/baseline/scenario1/contrast.csv
verification/final_fix/baseline/scenario1/signals.csv
verification/final_fix/baseline/scenario1/vfa_t1.csv
verification/final_fix/baseline/scenario2/lesion_recovery.csv
verification/final_fix/baseline/scenario2/protocols.csv
verification/final_fix/clean_regression.log
verification/final_fix/full_run_validation.json
verification/final_fix/full_run_validation.log
verification/final_fix/independent_acceptance.log
verification/final_fix/native/report.md
verification/final_fix/native/run_manifest.json
verification/final_fix/native/scenario1/contrast.csv
verification/final_fix/native/scenario1/signals.csv
verification/final_fix/native/scenario1/vfa_t1.csv
verification/final_fix/native/scenario2/lesion_recovery.csv
verification/final_fix/native/scenario2/protocols.csv
verification/final_fix/original_regression_final.log
verification/final_fix/shepp_logan.log
verification/final_fix/shepp_logan/report.md
verification/final_fix/shepp_logan/run_manifest.json
verification/final_fix/shepp_logan/scenario1/contrast.csv
verification/final_fix/shepp_logan/scenario1/signals.csv
verification/final_fix/shepp_logan/scenario1/vfa_t1.csv
verification/final_fix/shepp_logan/scenario2/lesion_recovery.csv
verification/final_fix/shepp_logan/scenario2/protocols.csv
verification/final_fix/targeted.log
verification/followup/archive_comparison.json
verification/followup/convergence_checks.csv
verification/followup/csf_pathways.csv
verification/followup/experimental_scenario2_comparison.csv
verification/followup/nex_measurements.json
verification/followup/pytest_acceptance.log
verification/followup/pytest_regression.log
verification/followup/rf_and_gradient_checks.csv
verification/followup/roi_comparison.csv
verification/followup/spoiling_comparison.png
verification/followup/vfa_comparison.csv
verification/homogeneous_csf.csv
verification/independent_bloch_csf.csv
verification/intrinsic_lesion_simulation.json
verification/lesion_geometry.csv
verification/lesion_inputs_sensitivity.csv
verification/measured_point_spread.csv
verification/mrzero_native_isochromat_control.csv
verification/nex_followup.py
verification/phantom_axis_support.json
verification/phantom_properties.csv
verification/post_implementation/baseline/run_manifest.json
verification/post_implementation/csf_diagnostics.log
verification/post_implementation/csf_diagnostics/coherent_slab_echoes.csv
verification/post_implementation/csf_diagnostics/roi_preparation.csv
verification/post_implementation/csf_diagnostics/summary.json
verification/post_implementation/final_acceptance.log
verification/post_implementation/final_regression.log
verification/post_implementation/full_run_validation.json
verification/post_implementation/full_run_validation.log
verification/post_implementation/initial_acceptance.log
verification/post_implementation/initial_regression.log
verification/post_implementation/native/run_manifest.json
verification/post_implementation/shepp_logan/run_manifest.json
verification/post_implementation/targeted.log
verification/preservation.json
verification/pytest_acceptance.log
verification/pytest_independent.log
verification/pytest_original.log
verification/reconstruction.json
verification/reference.py
verification/reproduction/scenario1/images.npz
verification/scenario1_independent.png
verification/scenario1_independent_signals.csv
verification/scenario1_independent_summary.json
verification/scenario1_independent_vfa.csv
verification/scenario2_independent.png
verification/scenario2_independent_lesions.csv
verification/scenario2_independent_protocols.csv
verification/scientific_controls.py
verification/sequence_checks.csv
verification/smoke_summary.json
verification/spoiling_followup.py
verification/studies.py
verification/tests/test_audit_acceptance.py
verification/tests/test_independent.py
```
<!-- END STAGING PATHS -->

## Exact paths to exclude

Existing ignored directories `results/`, `.venv/`, `.pytest_cache/`,
`verification/cache/matplotlib/`, `verification/post_implementation/mpl/`
and `verification/final_fix/work/` stay local in full. The existing rules
also exclude Python bytecode and pytest session directories under
`verification/`. To list the exact ignored paths on this machine without
copying the local account name into the plan, run
`git ls-files --others --ignored --exclude-standard -- results verification`.
The data and caches remain on disk.

Every other nonignored untracked path outside the staging allowlist is listed
below, grouped by its reason for exclusion.

<details>
<summary>Historical or redundant transcripts (16 paths)</summary>

```text
verification/bloch_corrected_run.log
verification/bloch_pilot.log
verification/bloch_run.log
verification/final_sequence.log
verification/followup/controls_pilot.log
verification/followup/metrics_run.log
verification/followup/nex_run.log
verification/followup/spoiling_controls_final.log
verification/followup/spoiling_sweeps.log
verification/post_implementation/baseline.log
verification/post_implementation/native.log
verification/post_implementation/shepp_logan.log
verification/reconstruction_run.log
verification/scenario1_run.log
verification/scenario2_run.log
verification/scientific_controls.log
```

</details>

<details>
<summary>Local numerical artifacts and reproducible exports (241 paths)</summary>

```text
verification/controls/extra_40_dummies.seq
verification/final_fix/baseline/phantom/numerical_brain_cropped.mat
verification/final_fix/baseline/scenario1/images.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov180_N128.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov240_N128.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov240_N256.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov240_N64.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov300_N128.npz
verification/final_fix/baseline/seq/gre_fa10_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa20_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa30_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa45_fov180_N128.seq
verification/final_fix/baseline/seq/gre_fa45_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa45_fov240_N256.seq
verification/final_fix/baseline/seq/gre_fa45_fov240_N64.seq
verification/final_fix/baseline/seq/gre_fa45_fov300_N128.seq
verification/final_fix/baseline/seq/gre_fa5_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa60_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa90_fov240_N128.seq
verification/final_fix/native/phantom/numerical_brain_cropped.mat
verification/final_fix/native/scenario1/images.npz
verification/final_fix/native/scenario2/gre_fa45_fov180_N128.npz
verification/final_fix/native/scenario2/gre_fa45_fov240_N128.npz
verification/final_fix/native/scenario2/gre_fa45_fov240_N256.npz
verification/final_fix/native/scenario2/gre_fa45_fov240_N64.npz
verification/final_fix/native/scenario2/gre_fa45_fov300_N128.npz
verification/final_fix/native/seq/gre_fa10_fov240_N128.seq
verification/final_fix/native/seq/gre_fa20_fov240_N128.seq
verification/final_fix/native/seq/gre_fa30_fov240_N128.seq
verification/final_fix/native/seq/gre_fa45_fov180_N128.seq
verification/final_fix/native/seq/gre_fa45_fov240_N128.seq
verification/final_fix/native/seq/gre_fa45_fov240_N256.seq
verification/final_fix/native/seq/gre_fa45_fov240_N64.seq
verification/final_fix/native/seq/gre_fa45_fov300_N128.seq
verification/final_fix/native/seq/gre_fa5_fov240_N128.seq
verification/final_fix/native/seq/gre_fa60_fov240_N128.seq
verification/final_fix/native/seq/gre_fa90_fov240_N128.seq
verification/final_fix/shepp_logan/scenario1/images.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov180_N128.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov240_N128.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov240_N256.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov240_N64.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov300_N128.npz
verification/final_fix/shepp_logan/seq/gre_fa10_fov240_N128.seq
verification/final_fix/shepp_logan/seq/gre_fa20_fov240_N128.seq
verification/final_fix/shepp_logan/seq/gre_fa30_fov240_N128.seq
verification/final_fix/shepp_logan/seq/gre_fa45_fov180_N128.seq
verification/final_fix/shepp_logan/seq/gre_fa45_fov240_N128.seq
verification/final_fix/shepp_logan/seq/gre_fa45_fov240_N256.seq
verification/final_fix/shepp_logan/seq/gre_fa45_fov240_N64.seq
verification/final_fix/shepp_logan/seq/gre_fa45_fov300_N128.seq
verification/final_fix/shepp_logan/seq/gre_fa5_fov240_N128.seq
verification/final_fix/shepp_logan/seq/gre_fa60_fov240_N128.seq
verification/final_fix/shepp_logan/seq/gre_fa90_fov240_N128.seq
verification/followup/baseline/phantom/numerical_brain_cropped.mat
verification/followup/baseline/scenario1/contrast.csv
verification/followup/baseline/scenario1/images.npz
verification/followup/baseline/scenario1/signals.csv
verification/followup/baseline/scenario1/vfa_t1.csv
verification/followup/baseline/scenario2/gre_fa45_fov180_N128.npz
verification/followup/baseline/scenario2/gre_fa45_fov240_N128.npz
verification/followup/baseline/scenario2/gre_fa45_fov240_N256.npz
verification/followup/baseline/scenario2/gre_fa45_fov240_N64.npz
verification/followup/baseline/scenario2/gre_fa45_fov300_N128.npz
verification/followup/baseline/scenario2/lesion_recovery.csv
verification/followup/baseline/scenario2/protocols.csv
verification/followup/baseline/seq/gre_fa10_fov240_N128.seq
verification/followup/baseline/seq/gre_fa20_fov240_N128.seq
verification/followup/baseline/seq/gre_fa30_fov240_N128.seq
verification/followup/baseline/seq/gre_fa45_fov180_N128.seq
verification/followup/baseline/seq/gre_fa45_fov240_N128.seq
verification/followup/baseline/seq/gre_fa45_fov240_N256.seq
verification/followup/baseline/seq/gre_fa45_fov240_N64.seq
verification/followup/baseline/seq/gre_fa45_fov300_N128.seq
verification/followup/baseline/seq/gre_fa5_fov240_N128.seq
verification/followup/baseline/seq/gre_fa60_fov240_N128.seq
verification/followup/baseline/seq/gre_fa90_fov240_N128.seq
verification/followup/convergence/baseline_45deg_extra40.seq
verification/followup/convergence/baseline_45deg_extra80.seq
verification/followup/convergence/baseline_60deg_extra40.seq
verification/followup/convergence/baseline_60deg_extra80.seq
verification/followup/convergence/baseline_90deg_extra40.seq
verification/followup/convergence/baseline_90deg_extra80.seq
verification/followup/convergence/rf169_45deg_extra360.seq
verification/followup/convergence/rf169_45deg_extra720.seq
verification/followup/convergence/rf169_60deg_extra360.seq
verification/followup/convergence/rf169_60deg_extra720.seq
verification/followup/convergence/rf169_90deg_extra360.seq
verification/followup/convergence/rf169_90deg_extra720.seq
verification/followup/nex1/seq/gre_fa45_fov64_N16.seq
verification/followup/nex2/seq/gre_fa45_fov64_N16.seq
verification/followup/rf115p4/scenario1/contrast.csv
verification/followup/rf115p4/scenario1/images.npz
verification/followup/rf115p4/scenario1/signals.csv
verification/followup/rf115p4/scenario1/vfa_t1.csv
verification/followup/rf115p4/seq/gre_fa10_fov240_N128.seq
verification/followup/rf115p4/seq/gre_fa20_fov240_N128.seq
verification/followup/rf115p4/seq/gre_fa30_fov240_N128.seq
verification/followup/rf115p4/seq/gre_fa45_fov240_N128.seq
verification/followup/rf115p4/seq/gre_fa5_fov240_N128.seq
verification/followup/rf115p4/seq/gre_fa60_fov240_N128.seq
verification/followup/rf115p4/seq/gre_fa90_fov240_N128.seq
verification/followup/rf169/scenario1/contrast.csv
verification/followup/rf169/scenario1/images.npz
verification/followup/rf169/scenario1/signals.csv
verification/followup/rf169/scenario1/vfa_t1.csv
verification/followup/rf169/scenario2/gre_fa45_fov180_N128.npz
verification/followup/rf169/scenario2/gre_fa45_fov240_N128.npz
verification/followup/rf169/scenario2/gre_fa45_fov240_N256.npz
verification/followup/rf169/scenario2/gre_fa45_fov240_N64.npz
verification/followup/rf169/scenario2/gre_fa45_fov300_N128.npz
verification/followup/rf169/scenario2/lesion_recovery.csv
verification/followup/rf169/scenario2/protocols.csv
verification/followup/rf169/seq/gre_fa10_fov240_N128.seq
verification/followup/rf169/seq/gre_fa20_fov240_N128.seq
verification/followup/rf169/seq/gre_fa30_fov240_N128.seq
verification/followup/rf169/seq/gre_fa45_fov180_N128.seq
verification/followup/rf169/seq/gre_fa45_fov240_N128.seq
verification/followup/rf169/seq/gre_fa45_fov240_N256.seq
verification/followup/rf169/seq/gre_fa45_fov240_N64.seq
verification/followup/rf169/seq/gre_fa45_fov300_N128.seq
verification/followup/rf169/seq/gre_fa5_fov240_N128.seq
verification/followup/rf169/seq/gre_fa60_fov240_N128.seq
verification/followup/rf169/seq/gre_fa90_fov240_N128.seq
verification/followup/rf169_spoiler8/scenario1/contrast.csv
verification/followup/rf169_spoiler8/scenario1/images.npz
verification/followup/rf169_spoiler8/scenario1/signals.csv
verification/followup/rf169_spoiler8/scenario1/vfa_t1.csv
verification/followup/rf169_spoiler8/seq/gre_fa10_fov240_N128.seq
verification/followup/rf169_spoiler8/seq/gre_fa20_fov240_N128.seq
verification/followup/rf169_spoiler8/seq/gre_fa30_fov240_N128.seq
verification/followup/rf169_spoiler8/seq/gre_fa45_fov240_N128.seq
verification/followup/rf169_spoiler8/seq/gre_fa5_fov240_N128.seq
verification/followup/rf169_spoiler8/seq/gre_fa60_fov240_N128.seq
verification/followup/rf169_spoiler8/seq/gre_fa90_fov240_N128.seq
verification/followup/spoiler8/scenario1/contrast.csv
verification/followup/spoiler8/scenario1/images.npz
verification/followup/spoiler8/scenario1/signals.csv
verification/followup/spoiler8/scenario1/vfa_t1.csv
verification/followup/spoiler8/seq/gre_fa10_fov240_N128.seq
verification/followup/spoiler8/seq/gre_fa20_fov240_N128.seq
verification/followup/spoiler8/seq/gre_fa30_fov240_N128.seq
verification/followup/spoiler8/seq/gre_fa45_fov240_N128.seq
verification/followup/spoiler8/seq/gre_fa5_fov240_N128.seq
verification/followup/spoiler8/seq/gre_fa60_fov240_N128.seq
verification/followup/spoiler8/seq/gre_fa90_fov240_N128.seq
verification/ideal_spoiled_brain.npz
verification/post_implementation/baseline/phantom/numerical_brain_cropped.mat
verification/post_implementation/baseline/scenario1/contrast.csv
verification/post_implementation/baseline/scenario1/images.npz
verification/post_implementation/baseline/scenario1/signals.csv
verification/post_implementation/baseline/scenario1/vfa_t1.csv
verification/post_implementation/baseline/scenario2/gre_fa45_fov180_N128.npz
verification/post_implementation/baseline/scenario2/gre_fa45_fov240_N128.npz
verification/post_implementation/baseline/scenario2/gre_fa45_fov240_N256.npz
verification/post_implementation/baseline/scenario2/gre_fa45_fov240_N64.npz
verification/post_implementation/baseline/scenario2/gre_fa45_fov300_N128.npz
verification/post_implementation/baseline/scenario2/lesion_recovery.csv
verification/post_implementation/baseline/scenario2/protocols.csv
verification/post_implementation/baseline/seq/gre_fa10_fov240_N128.seq
verification/post_implementation/baseline/seq/gre_fa20_fov240_N128.seq
verification/post_implementation/baseline/seq/gre_fa30_fov240_N128.seq
verification/post_implementation/baseline/seq/gre_fa45_fov180_N128.seq
verification/post_implementation/baseline/seq/gre_fa45_fov240_N128.seq
verification/post_implementation/baseline/seq/gre_fa45_fov240_N256.seq
verification/post_implementation/baseline/seq/gre_fa45_fov240_N64.seq
verification/post_implementation/baseline/seq/gre_fa45_fov300_N128.seq
verification/post_implementation/baseline/seq/gre_fa5_fov240_N128.seq
verification/post_implementation/baseline/seq/gre_fa60_fov240_N128.seq
verification/post_implementation/baseline/seq/gre_fa90_fov240_N128.seq
verification/post_implementation/csf_diagnostics/csf_10deg_extra40_phase0.seq
verification/post_implementation/csf_diagnostics/csf_10deg_extra80_phase0.seq
verification/post_implementation/csf_diagnostics/csf_10deg_extra80_phase1.seq
verification/post_implementation/csf_diagnostics/csf_20deg_extra40_phase0.seq
verification/post_implementation/csf_diagnostics/csf_20deg_extra80_phase0.seq
verification/post_implementation/csf_diagnostics/csf_20deg_extra80_phase1.seq
verification/post_implementation/csf_diagnostics/csf_30deg_extra40_phase0.seq
verification/post_implementation/csf_diagnostics/csf_30deg_extra80_phase0.seq
verification/post_implementation/csf_diagnostics/csf_30deg_extra80_phase1.seq
verification/post_implementation/csf_diagnostics/csf_45deg_extra40_phase0.seq
verification/post_implementation/csf_diagnostics/csf_45deg_extra80_phase0.seq
verification/post_implementation/csf_diagnostics/csf_45deg_extra80_phase1.seq
verification/post_implementation/csf_diagnostics/csf_5deg_extra40_phase0.seq
verification/post_implementation/csf_diagnostics/csf_5deg_extra80_phase0.seq
verification/post_implementation/csf_diagnostics/csf_5deg_extra80_phase1.seq
verification/post_implementation/csf_diagnostics/csf_60deg_extra40_phase0.seq
verification/post_implementation/csf_diagnostics/csf_60deg_extra80_phase0.seq
verification/post_implementation/csf_diagnostics/csf_60deg_extra80_phase1.seq
verification/post_implementation/csf_diagnostics/csf_90deg_extra40_phase0.seq
verification/post_implementation/csf_diagnostics/csf_90deg_extra80_phase0.seq
verification/post_implementation/csf_diagnostics/csf_90deg_extra80_phase1.seq
verification/post_implementation/native/phantom/numerical_brain_cropped.mat
verification/post_implementation/native/scenario1/contrast.csv
verification/post_implementation/native/scenario1/images.npz
verification/post_implementation/native/scenario1/signals.csv
verification/post_implementation/native/scenario1/vfa_t1.csv
verification/post_implementation/native/scenario2/gre_fa45_fov180_N128.npz
verification/post_implementation/native/scenario2/gre_fa45_fov240_N128.npz
verification/post_implementation/native/scenario2/gre_fa45_fov240_N256.npz
verification/post_implementation/native/scenario2/gre_fa45_fov240_N64.npz
verification/post_implementation/native/scenario2/gre_fa45_fov300_N128.npz
verification/post_implementation/native/scenario2/lesion_recovery.csv
verification/post_implementation/native/scenario2/protocols.csv
verification/post_implementation/native/seq/gre_fa10_fov240_N128.seq
verification/post_implementation/native/seq/gre_fa20_fov240_N128.seq
verification/post_implementation/native/seq/gre_fa30_fov240_N128.seq
verification/post_implementation/native/seq/gre_fa45_fov180_N128.seq
verification/post_implementation/native/seq/gre_fa45_fov240_N128.seq
verification/post_implementation/native/seq/gre_fa45_fov240_N256.seq
verification/post_implementation/native/seq/gre_fa45_fov240_N64.seq
verification/post_implementation/native/seq/gre_fa45_fov300_N128.seq
verification/post_implementation/native/seq/gre_fa5_fov240_N128.seq
verification/post_implementation/native/seq/gre_fa60_fov240_N128.seq
verification/post_implementation/native/seq/gre_fa90_fov240_N128.seq
verification/post_implementation/shepp_logan/scenario1/contrast.csv
verification/post_implementation/shepp_logan/scenario1/images.npz
verification/post_implementation/shepp_logan/scenario1/signals.csv
verification/post_implementation/shepp_logan/scenario1/vfa_t1.csv
verification/post_implementation/shepp_logan/scenario2/gre_fa45_fov180_N128.npz
verification/post_implementation/shepp_logan/scenario2/gre_fa45_fov240_N128.npz
verification/post_implementation/shepp_logan/scenario2/gre_fa45_fov240_N256.npz
verification/post_implementation/shepp_logan/scenario2/gre_fa45_fov240_N64.npz
verification/post_implementation/shepp_logan/scenario2/gre_fa45_fov300_N128.npz
verification/post_implementation/shepp_logan/scenario2/lesion_recovery.csv
verification/post_implementation/shepp_logan/scenario2/protocols.csv
verification/post_implementation/shepp_logan/seq/gre_fa10_fov240_N128.seq
verification/post_implementation/shepp_logan/seq/gre_fa20_fov240_N128.seq
verification/post_implementation/shepp_logan/seq/gre_fa30_fov240_N128.seq
verification/post_implementation/shepp_logan/seq/gre_fa45_fov180_N128.seq
verification/post_implementation/shepp_logan/seq/gre_fa45_fov240_N128.seq
verification/post_implementation/shepp_logan/seq/gre_fa45_fov240_N256.seq
verification/post_implementation/shepp_logan/seq/gre_fa45_fov240_N64.seq
verification/post_implementation/shepp_logan/seq/gre_fa45_fov300_N128.seq
verification/post_implementation/shepp_logan/seq/gre_fa5_fov240_N128.seq
verification/post_implementation/shepp_logan/seq/gre_fa60_fov240_N128.seq
verification/post_implementation/shepp_logan/seq/gre_fa90_fov240_N128.seq
verification/smoke/phantom/numerical_brain_cropped.mat
verification/smoke/seq/gre_fa45_fov240_N64.seq
verification/smoke/seq/gre_fa45_fov64_N16.seq
verification/smoke/seq/gre_fa5_fov240_N16.seq
verification/smoke_acquisitions.npz
```

</details>

<details>
<summary>Machine metadata and local paths (28 paths)</summary>

```text
verification/bloch_native_final.log
verification/bloch_native_random_run.log
verification/bloch_native_run.log
verification/final_fix/clean_regression.xml
verification/final_fix/independent_acceptance.xml
verification/final_fix/original_regression.log
verification/final_fix/original_regression.xml
verification/final_fix/original_regression_final.xml
verification/final_fix/targeted.xml
verification/followup/archived_sha256.json
verification/followup/baseline_run.log
verification/followup/pytest_acceptance.xml
verification/followup/pytest_regression.xml
verification/followup/spoiling_controls.log
verification/full_run.log
verification/initial_run.log
verification/inventory.json
verification/original_sha256.json
verification/post_implementation/final_acceptance.xml
verification/post_implementation/final_regression.xml
verification/post_implementation/initial_acceptance.xml
verification/post_implementation/initial_regression.xml
verification/post_implementation/targeted.xml
verification/pytest_acceptance.xml
verification/pytest_independent.xml
verification/pytest_original.xml
verification/sequence_smoke.log
verification/sequence_smoke_headless.log
```

</details>

<details>
<summary>Protected local reproduction (52 paths)</summary>

```text
verification/reproduction/analytic/signal_vs_flip.png
verification/reproduction/analytic/wm_gm_contrast.png
verification/reproduction/phantom/numerical_brain_cropped.mat
verification/reproduction/report.md
verification/reproduction/scenario1/contrast.csv
verification/reproduction/scenario1/flip_angle_images.png
verification/reproduction/scenario1/signal_vs_flip.png
verification/reproduction/scenario1/signals.csv
verification/reproduction/scenario1/vfa_t1.csv
verification/reproduction/scenario1/wm_gm_contrast.png
verification/reproduction/scenario2/gre_fa45_fov180_N128.npz
verification/reproduction/scenario2/gre_fa45_fov240_N128.npz
verification/reproduction/scenario2/gre_fa45_fov240_N256.npz
verification/reproduction/scenario2/gre_fa45_fov240_N64.npz
verification/reproduction/scenario2/gre_fa45_fov300_N128.npz
verification/reproduction/scenario2/lesion_closeups.png
verification/reproduction/scenario2/lesion_recovery.csv
verification/reproduction/scenario2/protocol_images.png
verification/reproduction/scenario2/protocols.csv
verification/reproduction/seq/gre_fa10_fov240_N128.seq
verification/reproduction/seq/gre_fa20_fov240_N128.seq
verification/reproduction/seq/gre_fa30_fov240_N128.seq
verification/reproduction/seq/gre_fa45_fov180_N128.seq
verification/reproduction/seq/gre_fa45_fov240_N128.seq
verification/reproduction/seq/gre_fa45_fov240_N256.seq
verification/reproduction/seq/gre_fa45_fov240_N64.seq
verification/reproduction/seq/gre_fa45_fov300_N128.seq
verification/reproduction/seq/gre_fa5_fov240_N128.seq
verification/reproduction/seq/gre_fa60_fov240_N128.seq
verification/reproduction/seq/gre_fa90_fov240_N128.seq
verification/reproduction/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/reproduction/seq/plots/gre_fa10_fov240_N128_tr.png
verification/reproduction/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/reproduction/seq/plots/gre_fa20_fov240_N128_tr.png
verification/reproduction/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/reproduction/seq/plots/gre_fa30_fov240_N128_tr.png
verification/reproduction/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/reproduction/seq/plots/gre_fa45_fov180_N128_tr.png
verification/reproduction/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/reproduction/seq/plots/gre_fa45_fov240_N128_tr.png
verification/reproduction/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/reproduction/seq/plots/gre_fa45_fov240_N256_tr.png
verification/reproduction/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/reproduction/seq/plots/gre_fa45_fov240_N64_tr.png
verification/reproduction/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/reproduction/seq/plots/gre_fa45_fov300_N128_tr.png
verification/reproduction/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/reproduction/seq/plots/gre_fa5_fov240_N128_tr.png
verification/reproduction/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/reproduction/seq/plots/gre_fa60_fov240_N128_tr.png
verification/reproduction/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/reproduction/seq/plots/gre_fa90_fov240_N128_tr.png
```

</details>

<details>
<summary>Redundant native transcript with trailing whitespace (1 paths)</summary>

```text
verification/final_fix/native.log
```

</details>

<details>
<summary>Regenerable plots and run reports (288 paths)</summary>

```text
verification/final_fix/baseline/analytic/signal_vs_flip.png
verification/final_fix/baseline/analytic/wm_gm_contrast.png
verification/final_fix/baseline/scenario1/flip_angle_images.png
verification/final_fix/baseline/scenario1/signal_vs_flip.png
verification/final_fix/baseline/scenario1/wm_gm_contrast.png
verification/final_fix/baseline/scenario2/lesion_closeups.png
verification/final_fix/baseline/scenario2/protocol_images.png
verification/final_fix/baseline/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa10_fov240_N128_tr.png
verification/final_fix/baseline/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa20_fov240_N128_tr.png
verification/final_fix/baseline/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa30_fov240_N128_tr.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov180_N128_tr.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov240_N128_tr.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov240_N256_tr.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov240_N64_tr.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa45_fov300_N128_tr.png
verification/final_fix/baseline/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa5_fov240_N128_tr.png
verification/final_fix/baseline/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa60_fov240_N128_tr.png
verification/final_fix/baseline/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/final_fix/baseline/seq/plots/gre_fa90_fov240_N128_tr.png
verification/final_fix/native/analytic/signal_vs_flip.png
verification/final_fix/native/analytic/wm_gm_contrast.png
verification/final_fix/native/scenario1/flip_angle_images.png
verification/final_fix/native/scenario1/signal_vs_flip.png
verification/final_fix/native/scenario1/wm_gm_contrast.png
verification/final_fix/native/scenario2/lesion_closeups.png
verification/final_fix/native/scenario2/protocol_images.png
verification/final_fix/native/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa10_fov240_N128_tr.png
verification/final_fix/native/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa20_fov240_N128_tr.png
verification/final_fix/native/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa30_fov240_N128_tr.png
verification/final_fix/native/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa45_fov180_N128_tr.png
verification/final_fix/native/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa45_fov240_N128_tr.png
verification/final_fix/native/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/final_fix/native/seq/plots/gre_fa45_fov240_N256_tr.png
verification/final_fix/native/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/final_fix/native/seq/plots/gre_fa45_fov240_N64_tr.png
verification/final_fix/native/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa45_fov300_N128_tr.png
verification/final_fix/native/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa5_fov240_N128_tr.png
verification/final_fix/native/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa60_fov240_N128_tr.png
verification/final_fix/native/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/final_fix/native/seq/plots/gre_fa90_fov240_N128_tr.png
verification/final_fix/shepp_logan/analytic/signal_vs_flip.png
verification/final_fix/shepp_logan/analytic/wm_gm_contrast.png
verification/final_fix/shepp_logan/scenario1/flip_angle_images.png
verification/final_fix/shepp_logan/scenario1/signal_vs_flip.png
verification/final_fix/shepp_logan/scenario1/wm_gm_contrast.png
verification/final_fix/shepp_logan/scenario2/lesion_closeups.png
verification/final_fix/shepp_logan/scenario2/protocol_images.png
verification/final_fix/shepp_logan/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa10_fov240_N128_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa20_fov240_N128_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa30_fov240_N128_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov180_N128_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov240_N128_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov240_N256_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov240_N64_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa45_fov300_N128_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa5_fov240_N128_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa60_fov240_N128_tr.png
verification/final_fix/shepp_logan/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/final_fix/shepp_logan/seq/plots/gre_fa90_fov240_N128_tr.png
verification/followup/baseline/analytic/signal_vs_flip.png
verification/followup/baseline/analytic/wm_gm_contrast.png
verification/followup/baseline/report.md
verification/followup/baseline/scenario1/flip_angle_images.png
verification/followup/baseline/scenario1/signal_vs_flip.png
verification/followup/baseline/scenario1/wm_gm_contrast.png
verification/followup/baseline/scenario2/lesion_closeups.png
verification/followup/baseline/scenario2/protocol_images.png
verification/followup/baseline/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa10_fov240_N128_tr.png
verification/followup/baseline/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa20_fov240_N128_tr.png
verification/followup/baseline/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa30_fov240_N128_tr.png
verification/followup/baseline/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa45_fov180_N128_tr.png
verification/followup/baseline/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa45_fov240_N128_tr.png
verification/followup/baseline/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/followup/baseline/seq/plots/gre_fa45_fov240_N256_tr.png
verification/followup/baseline/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/followup/baseline/seq/plots/gre_fa45_fov240_N64_tr.png
verification/followup/baseline/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa45_fov300_N128_tr.png
verification/followup/baseline/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa5_fov240_N128_tr.png
verification/followup/baseline/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa60_fov240_N128_tr.png
verification/followup/baseline/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/followup/baseline/seq/plots/gre_fa90_fov240_N128_tr.png
verification/followup/rf115p4/scenario1/flip_angle_images.png
verification/followup/rf115p4/scenario1/signal_vs_flip.png
verification/followup/rf115p4/scenario1/wm_gm_contrast.png
verification/followup/rf115p4/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/followup/rf115p4/seq/plots/gre_fa10_fov240_N128_tr.png
verification/followup/rf115p4/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/followup/rf115p4/seq/plots/gre_fa20_fov240_N128_tr.png
verification/followup/rf115p4/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/followup/rf115p4/seq/plots/gre_fa30_fov240_N128_tr.png
verification/followup/rf115p4/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/followup/rf115p4/seq/plots/gre_fa45_fov240_N128_tr.png
verification/followup/rf115p4/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/followup/rf115p4/seq/plots/gre_fa5_fov240_N128_tr.png
verification/followup/rf115p4/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/followup/rf115p4/seq/plots/gre_fa60_fov240_N128_tr.png
verification/followup/rf115p4/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/followup/rf115p4/seq/plots/gre_fa90_fov240_N128_tr.png
verification/followup/rf169/scenario1/flip_angle_images.png
verification/followup/rf169/scenario1/signal_vs_flip.png
verification/followup/rf169/scenario1/wm_gm_contrast.png
verification/followup/rf169/scenario2/lesion_closeups.png
verification/followup/rf169/scenario2/protocol_images.png
verification/followup/rf169/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa10_fov240_N128_tr.png
verification/followup/rf169/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa20_fov240_N128_tr.png
verification/followup/rf169/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa30_fov240_N128_tr.png
verification/followup/rf169/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa45_fov180_N128_tr.png
verification/followup/rf169/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa45_fov240_N128_tr.png
verification/followup/rf169/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/followup/rf169/seq/plots/gre_fa45_fov240_N256_tr.png
verification/followup/rf169/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/followup/rf169/seq/plots/gre_fa45_fov240_N64_tr.png
verification/followup/rf169/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa45_fov300_N128_tr.png
verification/followup/rf169/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa5_fov240_N128_tr.png
verification/followup/rf169/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa60_fov240_N128_tr.png
verification/followup/rf169/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/followup/rf169/seq/plots/gre_fa90_fov240_N128_tr.png
verification/followup/rf169_spoiler8/scenario1/flip_angle_images.png
verification/followup/rf169_spoiler8/scenario1/signal_vs_flip.png
verification/followup/rf169_spoiler8/scenario1/wm_gm_contrast.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa10_fov240_N128_tr.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa20_fov240_N128_tr.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa30_fov240_N128_tr.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa45_fov240_N128_tr.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa5_fov240_N128_tr.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa60_fov240_N128_tr.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/followup/rf169_spoiler8/seq/plots/gre_fa90_fov240_N128_tr.png
verification/followup/spoiler8/scenario1/flip_angle_images.png
verification/followup/spoiler8/scenario1/signal_vs_flip.png
verification/followup/spoiler8/scenario1/wm_gm_contrast.png
verification/followup/spoiler8/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/followup/spoiler8/seq/plots/gre_fa10_fov240_N128_tr.png
verification/followup/spoiler8/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/followup/spoiler8/seq/plots/gre_fa20_fov240_N128_tr.png
verification/followup/spoiler8/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/followup/spoiler8/seq/plots/gre_fa30_fov240_N128_tr.png
verification/followup/spoiler8/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/followup/spoiler8/seq/plots/gre_fa45_fov240_N128_tr.png
verification/followup/spoiler8/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/followup/spoiler8/seq/plots/gre_fa5_fov240_N128_tr.png
verification/followup/spoiler8/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/followup/spoiler8/seq/plots/gre_fa60_fov240_N128_tr.png
verification/followup/spoiler8/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/followup/spoiler8/seq/plots/gre_fa90_fov240_N128_tr.png
verification/gre_fa45_fov180_N128_waveform_and_trajectory.png
verification/gre_fa45_fov240_N256_waveform_and_trajectory.png
verification/phase_wrap_control.png
verification/post_implementation/baseline/analytic/signal_vs_flip.png
verification/post_implementation/baseline/analytic/wm_gm_contrast.png
verification/post_implementation/baseline/report.md
verification/post_implementation/baseline/scenario1/flip_angle_images.png
verification/post_implementation/baseline/scenario1/signal_vs_flip.png
verification/post_implementation/baseline/scenario1/wm_gm_contrast.png
verification/post_implementation/baseline/scenario2/lesion_closeups.png
verification/post_implementation/baseline/scenario2/protocol_images.png
verification/post_implementation/baseline/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa10_fov240_N128_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa20_fov240_N128_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa30_fov240_N128_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov180_N128_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov240_N128_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov240_N256_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov240_N64_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa45_fov300_N128_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa5_fov240_N128_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa60_fov240_N128_tr.png
verification/post_implementation/baseline/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/post_implementation/baseline/seq/plots/gre_fa90_fov240_N128_tr.png
verification/post_implementation/native/analytic/signal_vs_flip.png
verification/post_implementation/native/analytic/wm_gm_contrast.png
verification/post_implementation/native/report.md
verification/post_implementation/native/scenario1/flip_angle_images.png
verification/post_implementation/native/scenario1/signal_vs_flip.png
verification/post_implementation/native/scenario1/wm_gm_contrast.png
verification/post_implementation/native/scenario2/lesion_closeups.png
verification/post_implementation/native/scenario2/protocol_images.png
verification/post_implementation/native/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa10_fov240_N128_tr.png
verification/post_implementation/native/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa20_fov240_N128_tr.png
verification/post_implementation/native/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa30_fov240_N128_tr.png
verification/post_implementation/native/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa45_fov180_N128_tr.png
verification/post_implementation/native/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa45_fov240_N128_tr.png
verification/post_implementation/native/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/post_implementation/native/seq/plots/gre_fa45_fov240_N256_tr.png
verification/post_implementation/native/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/post_implementation/native/seq/plots/gre_fa45_fov240_N64_tr.png
verification/post_implementation/native/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa45_fov300_N128_tr.png
verification/post_implementation/native/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa5_fov240_N128_tr.png
verification/post_implementation/native/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa60_fov240_N128_tr.png
verification/post_implementation/native/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/post_implementation/native/seq/plots/gre_fa90_fov240_N128_tr.png
verification/post_implementation/shepp_logan/analytic/signal_vs_flip.png
verification/post_implementation/shepp_logan/analytic/wm_gm_contrast.png
verification/post_implementation/shepp_logan/report.md
verification/post_implementation/shepp_logan/scenario1/flip_angle_images.png
verification/post_implementation/shepp_logan/scenario1/signal_vs_flip.png
verification/post_implementation/shepp_logan/scenario1/wm_gm_contrast.png
verification/post_implementation/shepp_logan/scenario2/lesion_closeups.png
verification/post_implementation/shepp_logan/scenario2/protocol_images.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa10_fov240_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa10_fov240_N128_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa20_fov240_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa20_fov240_N128_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa30_fov240_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa30_fov240_N128_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov180_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov180_N128_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov240_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov240_N128_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov240_N256_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov240_N256_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov240_N64_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov240_N64_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov300_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa45_fov300_N128_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa5_fov240_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa5_fov240_N128_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa60_fov240_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa60_fov240_N128_tr.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa90_fov240_N128_kspace.png
verification/post_implementation/shepp_logan/seq/plots/gre_fa90_fov240_N128_tr.png
```

</details>

<details>
<summary>Superseded proposal and local machine metadata (1 paths)</summary>

```text
verification/final_fix/staging_inventory.tsv
```

</details>

## Remaining Git risks

- [FINAL_CODE_REVIEW.md](FINAL_CODE_REVIEW.md) has two Markdown hard breaks at lines 18 and 25. The untracked-file addition check flags both. A documentation-only cleanup can preserve the headings and paragraph breaks before the default staged check. The optional native run transcript also failed its whitespace check and is outside the allowlist.
- Tracked changes passed Git's current whitespace check. The Windows line-ending notices are configuration-dependent and should be reviewed in the staged diff. There is no need to renormalize the tree for this commit.
- The isolated 111-test run and the historical CSF acceptance run use different fixture sets. The complete archived checksum check additionally needs the protected local files and manifests. Keep those data through commit, and do not force-add files from the local archive.
- The historical staging inventory describes an earlier, broader selection. The allowlist in this plan is the one to use after approval.

## Selective PowerShell staging after approval

Run from the repository root after the two report hard breaks have been
cleaned up with approval. The commands below were prepared for that later
step. An empty index is required so this commit contains just the reviewed
paths.

```powershell
$branch = git branch --show-current
if ($LASTEXITCODE -ne 0 -or $branch -ne 'alaa-mri-implementation') {
    throw 'Unexpected branch.'
}
$head = git rev-parse --short HEAD
if ($LASTEXITCODE -ne 0 -or $head -ne 'bfd0655') {
    throw 'HEAD changed since the audit. Review the staging plan again.'
}
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    throw 'The index already contains changes or could not be checked.'
}

$lines = Get-Content -LiteralPath 'FINAL_GIT_STAGING_PLAN.md' -Encoding UTF8
$start = [Array]::IndexOf($lines, '<!-- BEGIN STAGING PATHS -->')
$end = [Array]::IndexOf($lines, '<!-- END STAGING PATHS -->')
if ($start -lt 0 -or $end -le ($start + 3)) {
    throw 'Staging allowlist not found.'
}
$releaseStart = [Array]::IndexOf($lines, '<!-- BEGIN RELEASE ADDITIONS -->')
$releaseEnd = [Array]::IndexOf($lines, '<!-- END RELEASE ADDITIONS -->')
if ($releaseStart -lt 0 -or $releaseEnd -le ($releaseStart + 3)) {
    throw 'Release additions not found.'
}
$paths = @($lines[($start + 2)..($end - 2)]) + @($lines[($releaseStart + 2)..($releaseEnd - 2)])
if ($paths.Count -ne 186 -or ($paths | Sort-Object -Unique).Count -ne $paths.Count) {
    throw 'Unexpected allowlist count or duplicate paths.'
}
foreach ($path in $paths) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Missing planned file $path"
    }
}

$ignored = @($paths | git check-ignore --stdin)
if ($LASTEXITCODE -ne 1 -or $ignored.Count -ne 0) {
    throw 'A planned file is ignored or the ignore check failed.'
}
git diff --check
if ($LASTEXITCODE -ne 0) {
    throw 'Working-tree whitespace check failed.'
}
git -c core.safecrlf=false diff --no-index --check -- /dev/null FINAL_CODE_REVIEW.md
if ($LASTEXITCODE -gt 1) {
    throw 'Final review still has whitespace findings.'
}

git --literal-pathspecs add --dry-run -- @paths
if ($LASTEXITCODE -ne 0) {
    throw 'Selective staging preview failed.'
}
git --literal-pathspecs add -- @paths
if ($LASTEXITCODE -ne 0) {
    throw 'Selective staging failed.'
}

$staged = @(git diff --cached --name-only)
if ($LASTEXITCODE -ne 0 -or @(Compare-Object ($paths | Sort-Object) ($staged | Sort-Object)).Count -ne 0) {
    throw 'The index differs from the approved list.'
}
git diff --cached --check
if ($LASTEXITCODE -ne 0) {
    throw 'Staged whitespace check failed.'
}
git diff --cached --name-status
```

## Release publication

The original audit above records the state before publishing approval.
The two Markdown hard breaks in the final code review have been cleaned up.
For publication use the audit allowlist plus the additions below. These
paths supersede any entries marked for exclusion in the historical audit.

The additions include all final Scenario 1 and Scenario 2 arrays and
reconstructed figures for the three profiles, the 11 byte-identical
baseline Pulseq exports, and the portable JUnit and checksum evidence.
The raw reports and manifests with workstation identifiers remain local.
The scoped Git attributes preserve the Pulseq serializer padding and
validated CSV line endings while leaving source whitespace checks enabled.
[Published evidence and provenance](verification/release_evidence/README.md)

<!-- BEGIN RELEASE ADDITIONS -->
```text
.gitattributes
verification/final_fix/baseline/analytic/signal_vs_flip.png
verification/final_fix/baseline/analytic/wm_gm_contrast.png
verification/final_fix/baseline/scenario1/flip_angle_images.png
verification/final_fix/baseline/scenario1/images.npz
verification/final_fix/baseline/scenario1/signal_vs_flip.png
verification/final_fix/baseline/scenario1/wm_gm_contrast.png
verification/final_fix/baseline/scenario2/gre_fa45_fov180_N128.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov240_N128.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov240_N256.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov240_N64.npz
verification/final_fix/baseline/scenario2/gre_fa45_fov300_N128.npz
verification/final_fix/baseline/scenario2/lesion_closeups.png
verification/final_fix/baseline/scenario2/protocol_images.png
verification/final_fix/baseline/seq/gre_fa10_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa20_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa30_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa45_fov180_N128.seq
verification/final_fix/baseline/seq/gre_fa45_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa45_fov240_N256.seq
verification/final_fix/baseline/seq/gre_fa45_fov240_N64.seq
verification/final_fix/baseline/seq/gre_fa45_fov300_N128.seq
verification/final_fix/baseline/seq/gre_fa5_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa60_fov240_N128.seq
verification/final_fix/baseline/seq/gre_fa90_fov240_N128.seq
verification/final_fix/native/analytic/signal_vs_flip.png
verification/final_fix/native/analytic/wm_gm_contrast.png
verification/final_fix/native/scenario1/flip_angle_images.png
verification/final_fix/native/scenario1/images.npz
verification/final_fix/native/scenario1/signal_vs_flip.png
verification/final_fix/native/scenario1/wm_gm_contrast.png
verification/final_fix/native/scenario2/gre_fa45_fov180_N128.npz
verification/final_fix/native/scenario2/gre_fa45_fov240_N128.npz
verification/final_fix/native/scenario2/gre_fa45_fov240_N256.npz
verification/final_fix/native/scenario2/gre_fa45_fov240_N64.npz
verification/final_fix/native/scenario2/gre_fa45_fov300_N128.npz
verification/final_fix/native/scenario2/lesion_closeups.png
verification/final_fix/native/scenario2/protocol_images.png
verification/final_fix/shepp_logan/analytic/signal_vs_flip.png
verification/final_fix/shepp_logan/analytic/wm_gm_contrast.png
verification/final_fix/shepp_logan/scenario1/flip_angle_images.png
verification/final_fix/shepp_logan/scenario1/images.npz
verification/final_fix/shepp_logan/scenario1/signal_vs_flip.png
verification/final_fix/shepp_logan/scenario1/wm_gm_contrast.png
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov180_N128.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov240_N128.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov240_N256.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov240_N64.npz
verification/final_fix/shepp_logan/scenario2/gre_fa45_fov300_N128.npz
verification/final_fix/shepp_logan/scenario2/lesion_closeups.png
verification/final_fix/shepp_logan/scenario2/protocol_images.png
verification/gre_fa45_fov180_N128_waveform_and_trajectory.png
verification/gre_fa45_fov240_N256_waveform_and_trajectory.png
verification/release_evidence/README.md
verification/release_evidence/archived_sha256.json
verification/release_evidence/junit/clean_regression.xml
verification/release_evidence/junit/independent_acceptance.xml
verification/release_evidence/junit/original_regression_final.xml
verification/release_evidence/junit/targeted.xml
verification/release_evidence/original_sha256.json
```
<!-- END RELEASE ADDITIONS -->

READY TO COMMIT
