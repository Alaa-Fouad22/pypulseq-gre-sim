# Post-implementation validation

The proposal baseline and both separate phantom comparisons completed Scenarios 1 and 2 on CPU. All 111 original archived files retained their SHA-256 hashes. The baseline reproduction matched all 11 exported Pulseq files byte for byte, all five results CSVs byte for byte, and every field of the six results NPZ files exactly. The archived result directories were used as read-only references. [Full-run validation](verification/post_implementation/full_run_validation.json) · [Original hash manifest](verification/followup/archived_sha256.json)

## Automated tests

| Invocation | Passed | Failed | Skipped | Evidence |
| --- | ---: | ---: | ---: | --- |
| Initial existing regression suite | 79 | 0 | 0 | [Log](verification/post_implementation/initial_regression.log) · [JUnit](verification/post_implementation/initial_regression.xml) |
| Initial independent acceptance suite | 1 | 1 | 0 | [Log](verification/post_implementation/initial_acceptance.log) · [JUnit](verification/post_implementation/initial_acceptance.xml) |
| New proposal tests | 15 | 0 | 0 | [Log](verification/post_implementation/targeted.log) · [JUnit](verification/post_implementation/targeted.xml) |
| Final complete regression suite, including the 15 new cases | 94 | 0 | 0 | [Log](verification/post_implementation/final_regression.log) · [JUnit](verification/post_implementation/final_regression.xml) |
| Final independent acceptance suite | 1 | 1 | 0 | [Log](verification/post_implementation/final_acceptance.log) · [JUnit](verification/post_implementation/final_acceptance.xml) |

The independent acceptance failure is the unchanged historical CSF accuracy screen. It measures 3413.9 ms against 4300.0 ms. The proposal supplies no 5% accuracy threshold, and the new diagnostics apply no numerical pass threshold to CSF T1. The NEX acceptance test still passes. The new tests cover automatic fallback for an unavailable source, invalid MAT input and unsuitable spacing, reproducible native property extraction, both phantom kinds' MRzero smoke acquisitions, disk geometry, serialized timing at all five protocols, RF cycle offset, manifests, common image windows and difference-map signs. [Tests](tests/test_proposal_compliance.py) · [Historical checks](verification/tests/test_audit_acceptance.py)

## Scenarios 1 and 2

Each configuration exported 11 valid sequences, seven angles of complex Scenario 1 data, five Scenario 2 acquisitions with matched healthy controls, 15 lesion recovery measurements and 29 valid PNG files. The validator recomputed the ROI curves, ideal signal, Ernst angles, both contrast formulae and all VFA fits from archived acquisitions. It checked Cartesian metrics, the inverse DFT, phase-wrap flags, magnitude difference maps and lesion normalization in the matrix and FOV sweeps. The report and manifest in each run record its own materials and measured acquisition settings. [Full artifact checks](verification/check_proposal_runs.py)

| Run | WM true / fitted T1 | GM true / fitted T1 | CSF true / fitted T1 | Results |
| --- | ---: | ---: | ---: | --- |
| MRzero, Table 2 baseline | 832.0 / 839.5 ms | 1331.0 / 1354.4 ms | 4300.0 / 3413.9 ms | [Run report](verification/post_implementation/baseline/report.md) · [Manifest](verification/post_implementation/baseline/run_manifest.json) |
| Modified Shepp–Logan, synthetic compartments | 832.0 / 829.8 ms | 1331.0 / 1335.8 ms | 4300.0 / 3460.2 ms | [Run report](verification/post_implementation/shepp_logan/report.md) · [Manifest](verification/post_implementation/shepp_logan/run_manifest.json) |
| MRzero, native-property class comparison | 842.5 / 857.2 ms | 1477.4 / 1527.8 ms | 3804.4 / 3595.5 ms | [Run report](verification/post_implementation/native/report.md) · [Manifest](verification/post_implementation/native/run_manifest.json) |

The baseline still selects 45° among the acquired settings for maximum WM–GM difference. All three 45° Scenario 2 runs had phase wrap at 180 mm and met the two-pixel criterion for the 2 and 3 mm nominal disks at 240 mm / 256² in 25.6 s. The 1 mm disk met the criterion in none of the five protocols. At 240 mm / 256² the matched healthy-location recovery for the 2 and 3 mm disks was 77.6% / 82.9% for the baseline, 75.3% / 83.5% for Shepp–Logan, and 90.8% / 96.7% for the native comparison. The native intrinsic contrast is only −3.55% versus −25.44% for Table 2. The larger normalized recovery percentages therefore do not imply stronger absolute lesion contrast or improved detectability. [Baseline protocols](verification/post_implementation/baseline/scenario2/protocols.csv) · [Shepp–Logan panels](verification/post_implementation/shepp_logan/scenario2/protocol_images.png) · [Native lesion measurements](verification/post_implementation/native/scenario2/lesion_recovery.csv)

### Baseline timing and bandwidth

| Matrix at 240 mm | Measured TR | Central-sample TE | ADC dwell | ADC duration | Total bandwidth | Gx readout | Post-readout Gx spoiler |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 64² | 100 ms | 10.000 ms | 40 µs | 2.56 ms | 25 kHz | 2.447 mT/m | 0.533 cycles/mm |
| 128² | 100 ms | 10.000 ms | 20 µs | 2.56 ms | 50 kHz | 4.893 mT/m | 1.067 cycles/mm |
| 256² | 100 ms | 9.995 ms | 10 µs | 2.56 ms | 100 kHz | 9.786 mT/m | 2.133 cycles/mm |

The 256² difference is 5 µs within the half-raster tolerance. The indicated spoiler is two phase cycles per reconstructed pixel, so the physical moment grows with matrix size at fixed FOV. The fixed 2.56 ms readout approximately equalizes the echo-window decay interval. With the 50 kHz reference at 128², the convention is consistent with the proposal's approximate starting value. [Measured acquisitions](verification/post_implementation/baseline/run_manifest.json)

## Phantom implementation evidence

The test suite loaded the actual MRzero MAT file and the explicit synthetic alternative. It also exercised three automatic fallback causes and verified the output redirect and warning. The full Shepp–Logan run used the same synthetic implementation, selected explicitly. Its 960 × 960 grid at 0.25 mm supported WM disk placement and all tissue-compartment ROIs. The synthetic phase extent is 220.75 mm, compared with 222.25 mm for the MRzero anatomy. [Phantom code](phantom.py) · [Synthetic labels and material manifest](verification/post_implementation/shepp_logan/run_manifest.json)

The original MAT source contains 141 × 161 × 5 values in the following order. PD is relative, T1 and T2 are seconds, B0 is off-resonance in Hz, and B1 is relative. The native-property branch computes PD, T1 and T2 medians on the original pixel grid, classified by nearest baseline T1. It models uniform B0/B1 and zero diffusion, as in the archived experiment, and retains piecewise-constant materials.

| Class | Native PD median | T1 median (ms) | T2 median (ms) | Derived T2* (ms) |
| --- | ---: | ---: | ---: | ---: |
| WM | 0.705793 | 842.527 | 73.650 | 21.317 |
| GM | 0.793749 | 1477.376 | 93.297 | 22.701 |
| CSF | 0.933906 | 3804.365 | 549.671 | 28.447 |

The MAT file supplies no native T2* measurement. The explicit T2′ of 30 ms is sourced from the installed MRzero Core 1.6.1 MAT-loader default as a model assumption. T2* is derived by adding the inverse T2 and T2′ rates. The effective native parameters are used jointly by the simulation, the theoretical ROI signals and the intrinsic lesion reference. The native CSF fit is about 5.49% below its own model reference and cannot be interpreted as the accuracy of the Table 2 baseline. [Native configuration](configs/mrzero_native.yaml) · [Materials and provenance](verification/post_implementation/native/run_manifest.json) · [MRzero numerical source](https://github.com/MRsources/MRzero-Core/blob/main/documentation/playground_mr0/numerical_brain_cropped.mat)

## CSF diagnostics and remaining limitations

At every original flip angle the verification compares actual brain CSF ROI means with the analytical prediction and with additional 40 and 80 dummy repetitions, which are complete phase-increment cycles for the 117° protocol. A fourth case offsets the RF cycle by one excitation at the same +80 dummy count. The nominal preparation meets the ideal 1% longitudinal criterion under the analytical recurrence. Full RF-cycled CSF signal behavior is examined independently at the acquired ROI level. The independent uniform-slab Bloch comparison at 60° and 90° and the pathway decomposition distinguish physical coherence from a software fitting defect. [Measured ROI preparation](verification/post_implementation/csf_diagnostics/roi_preparation.csv) · [Independent slab echoes](verification/post_implementation/csf_diagnostics/coherent_slab_echoes.csv) · [Diagnostic summary](verification/post_implementation/csf_diagnostics/summary.json)

Across the seven flip angles the greatest +40 to +80 dummy ROI change was **1.68%**. Shifting the RF-cycle start by one step after +80 dummies changed the mean CSF ROI by at most **0.0173%** with this metric. The independent slab echoes and MRzero PDG agreed within **0.094%** at 60° and 90°. At 60° the PDG echo magnitude was 0.04566 a.u., with a 0.03031 a.u. complex remainder magnitude beyond the newly excited longitudinal component.

The default 60° brain CSF ROI is approximately 29.4% above the ideal spoiled prediction, and baseline VFA T1 error is −20.61%. CSF agreement remains a scientific limitation. The experiment supplies the fit and error required by the proposal while preserving the default 117° and two-cycle protocol. In-vivo field variation, diffusion effects, scanner operation and clinical lesion detection are outside these noise-free numerical comparisons.

### Commands

Run from the project root using the existing Python environment. The baseline and native validation folders can be seeded with the cached `results/phantom/numerical_brain_cropped.mat` for an offline replay.

```powershell
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider tests/test_proposal_compliance.py
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider tests verification/tests/test_independent.py
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider verification/tests/test_audit_acceptance.py
& .venv/runtime/Scripts/python.exe -B run_project.py --config configs/validation_baseline.yaml
& .venv/runtime/Scripts/python.exe -B run_project.py --config configs/shepp_logan.yaml
& .venv/runtime/Scripts/python.exe -B run_project.py --config configs/mrzero_native.yaml
& .venv/runtime/Scripts/python.exe -B verification/csf_preparation.py
& .venv/runtime/Scripts/python.exe -B verification/check_proposal_runs.py
```
