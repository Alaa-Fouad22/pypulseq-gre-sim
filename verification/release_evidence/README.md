# Published scientific verification evidence

The three final run directories contain the Scenario 1 and Scenario 2
numerical arrays, figures, CSVs, acquisition manifests and run reports.
The final baseline's [11 Pulseq exports](../final_fix/baseline/seq/)
match the original production files byte for byte. The original archive
remains local. [Full comparison](../final_fix/full_run_validation.json)

The release Git attributes preserve the bytes of the signed baseline
Pulseq exports and final scenario CSV tables. The generated Pulseq padding
is excluded from source whitespace checks.

## Test results

| Suite | Passed | Failed | Evidence |
| --- | ---: | ---: | --- |
| Targeted final fixes | 17 | 0 | [JUnit](junit/targeted.xml) · [Log](../final_fix/targeted.log) |
| Original regression | 94 | 0 | [JUnit](junit/original_regression_final.xml) · [Log](../final_fix/original_regression_final.log) |
| Isolated clean-source regression | 111 | 0 | [JUnit](junit/clean_regression.xml) · [Log](../final_fix/clean_regression.log) |
| Independent historical acceptance | 1 | 1 | [JUnit](junit/independent_acceptance.xml) · [Log](../final_fix/independent_acceptance.log) |

The published JUnit copies retain the test cases, timings and failure details.
Workstation hostnames are removed, and any local account or absolute checkout
paths are redacted. The historical acceptance failure records the documented
CSF T1 limitation at 3413.9 ms against 4300 ms.

## Checksum manifests

- [Protected archive](archived_sha256.json) contains the 111 verified SHA-256 values.
- [Original project snapshot](original_sha256.json) contains the hashes recorded at the start of independent verification.

The publication copies replace the account-bearing pytest cache directory
name with `pytest-session-cache`. Every digest value and all other path components are
unchanged. The original manifests and their original files remain local for
an exact replay of the complete archived verification.
