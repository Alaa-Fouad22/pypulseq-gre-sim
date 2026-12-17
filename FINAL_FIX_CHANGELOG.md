# Final review fixes

| Review finding | Change |
| --- | --- |
| Truncated MAT could bypass fallback | The MAT reader wraps SciPy's malformed-input errors, including its specific short-buffer TypeError and corrupt compressed-data errors. Fallback logs the original reader message. Explicit native mode preserves the failure and its cause. An unrelated TypeError still propagates. [MAT reader](phantom.py#L110) |
| Scenario 2 suitability was checked after Scenario 1 | Integrated and standalone Scenario 2 runs now select a brain only after checking the grid, all three tissue ROIs and placement of every requested disk. Placement checks WM clearance, the smallest tested FOV and clearance between disk boundaries. The integrated run reuses the prepared disks for acquisition and the manifest. Standalone Scenario 1 still requires only its own ROIs. [Phantom selection](phantom.py#L216) · [Integrated runner](run_project.py#L134) · [Scenario 2](scenario2.py#L64) |
| Regression depended on ignored artifacts | The native and phantom tests use a pinned copy of the original MRzero example. The independent suite creates temporary exports, smoke acquisitions and both scenario outputs, and checks them using independent reference calculations. The byte-identical archived export checks run separately in the full-run validator. [Fixture provenance](tests/fixtures/README.md) · [Independent tests](verification/tests/test_independent.py) · [Archive validator](verification/check_proposal_runs.py#L101) |
| The manifest could report the wrong RF increment | The event reader uses circular second differences of serialized RF phases to measure the quadratic increment. It checks the phase train and the receiver phase at each acquisition within tolerance for Pulseq serialization. It rejects a mismatch and records the configured increment, measured increment and validation status on success. [RF measurement](sequence.py#L166) |
| The default README command selected the failing historical screen | Bare pytest now defaults to `tests/`. The README gives explicit commands for the full regression, the original 94 cases and the separate historical acceptance suite. [Pytest discovery](pytest.ini) · [README commands](README.md#tests-and-archived-validation) |
| Untracked artifacts made the staging scope unclear | Ignore rules name only local scratch directories and caches. The staging plan identifies the release files and classifies the remaining files. Historical results and caches remain on disk. [Ignore rules](.gitignore) · [Release staging plan](FINAL_GIT_STAGING_PLAN.md#release-publication) |

The 17 added tests cover seven malformed or missing MAT inputs, a valid MAT input,
an unrelated loader exception, the edge-only WM fallback and a valid integrated
baseline, both 117° and 169° serialized RF trains, a mismatched configuration,
corrupted ADC and RF phases, and phase rounding. [Test source](tests/test_final_review_fixes.py)

The baseline retains its original MRzero input, lesion centers, TR, nominal TE,
seven flip angles, matrix and FOV settings, 117° RF spoiling, gradient spoiling
and NEX = 1. Scenario 2 still uses 45° in the tested baseline. The CSF acceptance
screen remains a real failure. [Final validation](FINAL_FIX_VALIDATION.md)
