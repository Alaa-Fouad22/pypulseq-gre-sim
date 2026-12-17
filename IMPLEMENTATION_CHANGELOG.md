# Proposal implementation changelog

## What changed

| Files | Change |
| --- | --- |
| [phantom.py](phantom.py), [config.yaml](config.yaml) | Added explicit MRzero and modified Shepp–Logan selection, logged automatic fallback for unavailable or unsuitable input, synthetic compartment and ROI checks, native material extraction, and phantom provenance. The baseline default remains MRzero anatomy with Table 2 materials. |
| [analytic.py](analytic.py), [scenario1.py](scenario1.py), [scenario2.py](scenario2.py) | Inherit the baseline configuration in separate experiment profiles and propagate the selected phantom's effective material values to the analytical reference and acquisition. A missing WM–GM crossover is reportable. A nonzero weak intrinsic lesion contrast emits a warning while remaining measurable. A zero normalization denominator raises an error. |
| [sequence.py](sequence.py), [run_project.py](run_project.py) | Measure central-sample TE, TR, ADC dwell, readout gradient and spoiler moment from each exported sequence. Validate timing and Cartesian coverage, then record the evidence and effective phantom materials in `run_manifest.json`. Added an RF cycle offset used by the verification controls. |
| [configs/validation_baseline.yaml](configs/validation_baseline.yaml), [configs/shepp_logan.yaml](configs/shepp_logan.yaml), [configs/mrzero_native.yaml](configs/mrzero_native.yaml) | Added separately rooted profiles for baseline validation, the mathematical fallback, and the native-property comparison. The two comparison profiles retain the proposal's 45° Scenario 2 setting. |
| [tests/test_proposal_compliance.py](tests/test_proposal_compliance.py), [verification/check_proposal_runs.py](verification/check_proposal_runs.py), [verification/csf_preparation.py](verification/csf_preparation.py) | Added automated phantom, native property, timing, manifest, RF phase and display checks. The verification scripts separately check full run artifacts, archive equality and CSF preparation at all seven baseline angles. |
| [README.md](README.md) | Documented the configurations, measured timing, effective manifest, source and T2′ model, and mathematical compartments. |

## Scientific assumptions and compatibility

- The archived acquisition settings remain 100 ms TR, 10 ms nominal TE, 117° RF phase increment, two Gx spoiler cycles per reconstructed pixel, NEX = 1 and no added noise. The two-cycle value is now explicit in the configuration. The RF-cycle control leaves the first transmitted phase at its original value when no offset is supplied.
- The fallback uses the modified Shepp–Logan intensity bands as synthetic material compartments. The physical geometry, origin and wrap-around are evaluated on that phantom's own grid. [Modified Shepp–Logan model](https://octave.sourceforge.io/image/function/phantom.html)
- The native comparison keeps the same anatomical labels and uses class medians from source PD, T1 and T2. T2* derives from T2 and a declared 30 ms T2′ using the MRzero Core 1.6.1 MAT-loader convention. It preserves uniform fields, zero diffusion and the original synthetic lesion material. The native run requires usable MRzero data to support that provenance.
- The baseline fixed readout duration and timing already implement the proposal's 50 kHz reference case. The measured 5 µs TE shortfall for 256² is recorded at the original raster. No fixed-bandwidth alternative is required.
- The CSF convergence runs preserve the original fit, analyze the actual acquired complex samples and report physical model disagreement. The 169° sensitivity results remain separate.

The previously implemented multi-average acquisition and its tests were retained. Run-level comparisons and evidence are summarized in [post-implementation validation](POST_IMPLEMENTATION_VALIDATION.md).
