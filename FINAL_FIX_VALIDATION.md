# Validation of the final review fixes

## Test selection and reproduction

The runs used Python 3.12 from `.venv/runtime`, the existing CPU MRzero Core
1.6.1 and PyPulseq 1.5 environment, and the pinned MAT input. The clean checkout
was modeled by copying the working-tree versions of `git ls-files` plus
`pytest.ini`, the three files under `configs/`, the proposed `tests/` additions
and `verification/audit.py`, `verification/reference.py` and
`verification/tests/test_independent.py` to `verification/final_fix/work/checkout`.
No `results/`, saved smoke data or historical reproduction was copied. The
test log includes preflight checks for those paths and a postflight check for
`results/`. Scratch paths for pytest and Matplotlib are under
`verification/final_fix/work/`. [Fixture provenance](tests/fixtures/README.md)

Here are the test commands. For the clean run, the working directory was the
isolated checkout and the Python executable and JUnit destination were
absolute paths back to the original workspace.

```powershell
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider tests/test_final_review_fixes.py --junitxml=verification/final_fix/targeted.xml
& $python -B -m pytest -q -p no:cacheprovider tests verification/tests/test_independent.py --junitxml="$root/verification/final_fix/clean_regression.xml"
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider tests verification/tests/test_independent.py --ignore=tests/test_final_review_fixes.py --junitxml=verification/final_fix/original_regression_final.xml
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider verification/tests/test_audit_acceptance.py --junitxml=verification/final_fix/independent_acceptance.xml
```

| Suite | Passed | Failed | Skipped | Evidence |
| --- | ---: | ---: | ---: | --- |
| New MAT, eligibility and RF tests | 17 | 0 | 0 | [Log](verification/final_fix/targeted.log) · [JUnit](verification/release_evidence/junit/targeted.xml) |
| Original regression selection | 94 | 0 | 0 | [Log](verification/final_fix/original_regression_final.log) · [JUnit](verification/release_evidence/junit/original_regression_final.xml) |
| Clean-checkout regression including the 17 new cases | 111 | 0 | 0 | [Log](verification/final_fix/clean_regression.log) · [JUnit](verification/release_evidence/junit/clean_regression.xml) |
| Independent historical acceptance | 1 | 1 | 0 | [Log](verification/final_fix/independent_acceptance.log) · [JUnit](verification/release_evidence/junit/independent_acceptance.xml) |

The truncated-input tests exercise missing, empty, plain-text, 127-byte,
128-byte, 180-byte, 500-byte and valid MAT inputs. Invalid inputs log the
original cause and select Shepp–Logan when fallback is enabled. An unrelated
loader TypeError propagates. The edge-only WM test hits the original clearance
error, then verifies the fallback places all three lesions. Valid MRzero data
keeps the original three disk centers. RF tests exercise serialized 117° and
169° increments, configuration disagreement, invalid RF and receiver phases,
and the expected Pulseq rounding.

The historical CSF accuracy screen failed at 3413.9 ms versus 4300 ms, while the
NEX acceptance check passed. The 5% screen remains outside the proposal's
requirements. The independent Bloch and MRzero controls from the original
protocol continue to support a residual-coherence limitation. [Original CSF evidence](verification/post_implementation/csf_diagnostics/coherent_slab_echoes.csv)

An initial regression replay exposed a format difference in the test fixture.
The fresh Scenario 2 CSV stores FOV as `240.0`, while the historical
independent CSV used `240`. The fresh-output reader now parses FOV as a
float. The five independent recovery assertions passed on the saved output
and in the final reruns. [Regression check](verification/tests/test_independent.py#L91)

## Fresh integrated runs and archive comparison

Each profile was loaded via `analytic.load_config()`, the output root was
changed to an isolated directory, and the integrated `run_project.main()`
entry point ran both scenarios. For the two MRzero configurations, the
hash-verified MAT was copied into the isolated phantom cache. The exact
profile/output pairs were:

| Profile | Output | Evidence |
| --- | --- | --- |
| `configs/validation_baseline.yaml` | `verification/final_fix/baseline` | [Log](verification/final_fix/baseline.log) · [Manifest](verification/final_fix/baseline/run_manifest.json) |
| `configs/shepp_logan.yaml` | `verification/final_fix/shepp_logan` | [Log](verification/final_fix/shepp_logan.log) · [Manifest](verification/final_fix/shepp_logan/run_manifest.json) |
| `configs/mrzero_native.yaml` | `verification/final_fix/native` | [Run report](verification/final_fix/native/report.md) · [Manifest](verification/final_fix/native/run_manifest.json) |

To replay one profile in a new directory, use this from the repository root
and change the profile and output together for the other configurations.
The native run also needs the MAT copy. The explicit synthetic run does not
read a MAT file.

```powershell
$profile = 'configs/validation_baseline.yaml'
$out = 'verification/final_fix/work/baseline-replay'
New-Item -ItemType Directory -Force -Path "$out/phantom" | Out-Null
Copy-Item -LiteralPath tests/fixtures/numerical_brain_cropped.mat -Destination "$out/phantom/numerical_brain_cropped.mat"
@'
import sys
from analytic import load_config
from run_project import main
cfg = load_config(sys.argv[1])
cfg["output"]["dir"] = sys.argv[2]
main(cfg)
'@ | & .venv/runtime/Scripts/python.exe -B - $profile $out
```

The archived validation command was:

```powershell
& .venv/runtime/Scripts/python.exe -B verification/check_proposal_runs.py --runs-dir verification/final_fix
```

The three profiles each completed both scenarios, with 11 distinct exports,
29 valid plot files and 15 lesion measurements per profile. The verifier
checked the new RF fields against all serialized acquisitions. It compared
all 111 archived SHA-256 hashes, all 11 original Pulseq exports, five CSVs
and six NPZ files against the fresh baseline. The original hashes and all
Pulseq and CSV bytes matched. The NPZ fields matched in name, dtype, shape
and raw value bytes. [Machine-readable validation](verification/final_fix/full_run_validation.json) · [Published archive manifest](verification/release_evidence/archived_sha256.json)

| Fresh run | WM true / fitted T1 (ms) | GM true / fitted T1 (ms) | CSF true / fitted T1 (ms) |
| --- | ---: | ---: | ---: |
| Table 2 baseline | 832.0 / 839.5 | 1331.0 / 1354.4 | 4300.0 / 3413.9 |
| Shepp–Logan | 832.0 / 829.8 | 1331.0 / 1335.8 | 4300.0 / 3460.2 |
| Native-property comparison | 842.5 / 857.2 | 1477.4 / 1527.8 | 3804.4 / 3595.5 |

The baseline estimate remains 20.61% below the CSF reference and remains
diagnostic. All three profiles again showed phase wrap only at 180 mm. The
native comparison retains its distinct materials and modeled T2′ assumption.
[Validation data](verification/final_fix/full_run_validation.json)
