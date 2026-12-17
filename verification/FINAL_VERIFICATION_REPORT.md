# Independent verification and validation

## Follow-up — CSF spoiling and NEX

**NEX is corrected. The CSF limitation remains.** The original NEX = 1 protocol was rerun with the updated acquisition code. Its 11 Pulseq files are byte-identical, and both scenarios produced identical CSVs and NPZ arrays. SHA-256 checks confirmed that all 111 files in the original results and the verification reproduction were preserved. All experimental spoiling configurations ran in separate output folders and the default spoiling remains 117° / 2 cycles per pixel. [Follow-up plan](FOLLOWUP_PLAN.md) · [Archive comparison](followup/archive_comparison.json)

### CSF cause and experimental result

The baseline CSF T1 was 3413.9 ms for a true T1 of 4300 ms. At 60°, the brain ROI reproduced 0.04749 a.u. versus 0.03670 a.u. for pure ideal-spoiled GRE, a 29.4% excess. Accounting for the anatomy and readout in the ideal reference increased the measured discrepancy to 31.0%. The reported tissue fits use the original flip angles and tissue masks and an independent regression on images reconstructed from the acquired complex ADC data. No analytical signal was substituted into the acquired VFA curves.

The first six transmitted phases in the exported 117° train were 0°, 117°, 351°, 342°, 90° and 315°. The ADC phases followed the transmit phases. At 240 mm and 128² the exported Gx spoiler area was 1.06667 cycles/mm, and the total unbalanced Gx area per TR was 1.33542 cycles/mm. The 8-cycle alternative raised these to about 4.26667 and 4.53542 cycles/mm. The tested files preserved the 100 ms TR and 10 ms center echo and respected the configured per-axis limits. [Serialized RF and gradient checks](followup/rf_and_gradient_checks.csv)

For the 60° uniform CSF slab, the PDG echo magnitude was 0.04566 a.u. The fresh contribution from the longitudinal zero-order state was 0.03097 a.u. and the rest of the complex echo had magnitude 0.03031 a.u. The remainder was mainly in quadrature with the fresh component. The calculation uses the simulated longitudinal state, which can itself contain contributions from earlier excitations. Thus a single emitted PDG state can include a substantial residual contribution from earlier RF pulses. Independent Bloch integration of the actual exported events agreed with PDG within 0.10% for the 60° and 90° slab echoes of all five arms. This supports residual coherence under the modeled long CSF T2 and zero diffusion as the source of the departure from ideal spoiling. [Complex echo decomposition and Bloch comparison](followup/csf_pathways.csv) · [Independent baseline convergence](independent_bloch_csf.csv)

| RF increment and Gx spoiler | WM T1, error | GM T1, error | CSF T1, error |
| --- | ---: | ---: | ---: |
| 117° / 2 cycles, baseline | 839.5 ms, +0.90% | 1354.4 ms, +1.76% | 3413.9 ms, −20.61% |
| 115.4° / 2 cycles | 843.4 ms, +1.37% | 1368.8 ms, +2.84% | 4919.0 ms, +14.40% |
| 169° / 2 cycles | 838.5 ms, +0.78% | 1344.1 ms, +0.98% | 4803.7 ms, +11.71% |
| 117° / 8 cycles | 839.5 ms, +0.90% | 1354.4 ms, +1.76% | 3414.7 ms, −20.59% |
| 169° / 8 cycles | 838.5 ms, +0.78% | 1344.0 ms, +0.98% | 4805.5 ms, +11.76% |

The 169° / 2-cycle option had the smallest absolute CSF T1 error, an improvement of **8.89 percentage points**. Its CSF image-ROI errors against the spatially encoded ideal model were **−23.41%, −0.50% and +11.47%** at 45°, 60° and 90°, respectively. A better 60° signal alone does not validate the multi-angle fit. The fourfold increase of the constant spoiler moment at 117° changed the fit by 0.8 ms, consistent with the persistence of rephased contributions. The tested alternatives are sensitivity arms informed by experiments and simulations of RF and gradient spoiling. [VFA comparison](followup/vfa_comparison.csv) · [ROI comparison](followup/roi_comparison.csv) · [RF increments in liquids](https://doi.org/10.1371/journal.pone.0324455) · [MRzero and FLASH pathway analysis](https://doi.org/10.1002/mrm.30318)

![CSF signal and tissue T1 error by spoiling configuration](followup/spoiling_comparison.png)

### Dummy and simulator convergence

Doubling the PDG state limit from 200 to 400 and lowering both thresholds tenfold changed the CSF brain ROI by at most **0.059%** in the tested scans. Additional dummy pulses shifted the ROI considerably. At 117°, adding 40 and 80 repetitions preserved the phase-increment ordering and changed the 90° CSF ROI by −13.78% and −12.33% relative to the default preparation. At 169°, the +360 and +720 repetition controls agreed with each other within **0.003%** across the three high-angle CSF ROIs. Compared with the initial acquisition, the +720 control moved the 45°/60°/90° signals by **+7.43% / −10.29% / −14.72%**. Even after this longer preparation, the 169° CSF ROI remained about **17.7% below** the ideal-spoiled image at 45° and **10.7% below** at 60°. Within this experiment, additional preparation can stabilize the RF-cycled signal while leaving it measurably different from the ideal model. [Convergence measurements](followup/convergence_checks.csv)

No tested arm met the diagnostic screens for quantitative CSF VFA. The default CSF estimate remains a diagnostic result. The original WM and GM estimates remain supported for this simulation, and the 169° protocol remains experimental.

### Scenario 2 replay

The original Scenario 2 replay matched every archived acquisition array and results table. The 169° / 2-cycle experiment also ran all five protocols at the archived 45° flip angle. Nominal scan times, pixel sizes and phase-wrap flags were identical. The largest absolute difference in matched-location lesion contrast recovery among the 15 comparisons was **1.80 percentage points**, for the 3 mm disk at 240 mm / 64². At 240 mm / 256² the 2 mm and 3 mm disks retained **76.55% and 81.61%** of the ideal contrast, versus **77.64% and 82.86%** in the baseline. The two-pixel protocol choice and the 180 mm phase-wrap finding held. [Scenario 2 comparison](followup/experimental_scenario2_comparison.csv) · [Experimental protocol results](followup/rf169/scenario2/protocols.csv)

### NEX acquisition and scaling

The sequence now plays NEX complete Cartesian passes with one shared dummy preparation and continuous RF phase cycling. Both MRzero acquisition paths validate all passes and average corresponding complex k-space samples before the inverse FFT. The NEX = 2 data cannot be interpreted as a single pass by changing the reconstruction configuration. NEX must be a positive integer.

| NEX, 16² case | Acquired ADC lines | Acquired samples | RF-center spacing | Nominal acquisition | Total with 20 dummies | Uniform WM image mean |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 16 | 256 | 100 ms | 1.6 s | 3.6 s | 0.12100863 |
| 2 | 32 | 512 | 100 ms | 3.2 s | 5.2 s | 0.12100843 |

The returned k-space matched the independently calculated complex mean of the raw uniform-slab passes exactly. The regression test also used asymmetric geometry, where the two complex passes differ, and compared direct and accelerated averaging to the explicit MRzero mean. Both preserved scaling. The original acceptance test at 64² now acquires the expected 128 lines for NEX = 2. Noise performance is outside this noise-free model. [NEX measurements](followup/nex_measurements.json) · [Regression tests](../tests/test_nex.py)

### Regression status

- **79 passed** across the original project tests, the 23 independent default checks and six new NEX tests. [Regression log](followup/pytest_regression.log)
- The unchanged independent acceptance suite had **1 pass and 1 failure**. NEX passed, and the archived default CSF result still failed the 5% diagnostic screen. No tests were skipped. [Acceptance log](followup/pytest_acceptance.log)

The follow-up ran on the same CPU environment. The baseline used the original configuration with output redirected to `verification/followup/baseline` and a copy of the cached phantom. The first control run used an absolute tolerance on the spoiler area. The exported 8-cycle area differed by 3.08 parts per million, consistent with Pulseq amplitude serialization. The final audit used a relative tolerance appropriate to that precision. [Baseline log](followup/baseline_run.log) · [Final control log](followup/spoiling_controls_final.log)

```powershell
& .venv/runtime/Scripts/python.exe -B verification/spoiling_followup.py sweeps
& .venv/runtime/Scripts/python.exe -B verification/spoiling_followup.py controls
& .venv/runtime/Scripts/python.exe -B verification/nex_followup.py
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --junitxml=verification/followup/pytest_regression.xml tests verification/tests/test_independent.py
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --junitxml=verification/followup/pytest_acceptance.xml verification/tests/test_audit_acceptance.py
```

The original audit below records the status of commit `bfd0655` before this follow-up.

---

## A. Executive summary

**Partially verified.** The analytical model, all 11 exported Cartesian spoiled GRE sequences, MRzero acquisition, centered inverse FFT, and both default sweeps were reproduced. The exported files are byte-identical and the new magnitude arrays match the archived arrays exactly on this CPU setup. The verification checked commit `bfd0655` and found the SHA-256 hashes of all 74 original project and result files unchanged.

The WM–GM contrast result and the lesion resolution and wrap-around trends are supported for the stated noise-free phantom. Quantitative CSF T1 recovery is the main scientific failure. Its estimate was **3414 ms versus 4300 ms (−20.6%)**. The 60° CSF ROI signal was **29.4% above** the pure spoiled GRE prediction, and that discrepancy persisted with extra dummy pulses and tighter PDG pruning. The two-pixel criterion selected **240 mm / 256² / 25.6 s** for the 2 mm and 3 mm disks. The 1 mm disk met that criterion in none of the tested protocols.

The 50 existing tests and 23 independent tests passed. Two separately reported acceptance checks failed, one for the CSF T1 accuracy screen and one for the behavior of nondefault NEX.

## B. Component-by-component verification

| Component | Test performed | Result | Evidence | Issues |
| --- | --- | --- | --- | --- |
| `README.md`, `.gitignore` | Inspected run order, scientific assumptions and generated-output conventions | WARNING | [Plan](PLAN.md), [run log](full_run.log) | Initial setup and simulation reproduce with the installed environment. The documented workflow lacks a native-map or alternate-phantom route. |
| `requirements.txt` and Python environment | Imported every application module and numerical dependency | PASS | [Installed versions](inventory.json) | Windows CPU environment verified. GPU and other operating systems were NOT TESTED. |
| `config.yaml` | Compared proposed and actual sweep settings, units and tissue parameters | WARNING | [Version and input inventory](inventory.json), [material properties](phantom_properties.csv) | Default parameters agree with the proposed experiments. NEX changes only the reported time when set above 1. |
| `analytic.py` | Independent longitudinal recurrence, scalar optimization, regression and SI sampling arithmetic | PASS | [Signals and dummies](analytical_signals.csv), [summary](analytical_summary.json), [sampling](analytical_sampling.csv) | Ideal transverse spoiling is a premise of this reference calculation. |
| `sequence.py` and 11 archived `.seq` files | Re-opened and integrated serialized events, compared PyPulseq and MRzero trajectories, checked event timing and bounds | PASS | [Per-file results](sequence_checks.csv), [256² waveform and grid](gre_fa45_fov240_N256_waveform_and_trajectory.png), [180 mm waveform and grid](gre_fa45_fov180_N128_waveform_and_trajectory.png) | Pass applies to the configured per-axis specifications and one average. Simultaneous vector limits require scanner-specific review. |
| `phantom.py` and MRzero MAT input | Verified source axes, channel interpretation, label map, fine-grid material assignment and disk geometry | WARNING | [Input properties](inventory.json), [material properties](phantom_properties.csv), [geometry](lesion_geometry.csv) | Segmented and remapped anatomy. The lesion design is synthetic. |
| `simulate.py`, `study.py` | Ran real ADC acquisitions, checked direct MRzero against accelerated pathway encoding and traced data into both scenarios | PASS | [Smoke test](smoke_summary.json), [raw smoke samples](smoke_acquisitions.npz), [rerun](full_run.log) | Direct and accelerated encoding agree for the tested small object. Long-T2 prediction is a separate scientific limitation. |
| `recon.py` | Compared complex reconstruction against an independent inverse DFT for a known asymmetric object, a uniform acquisition and acquired brain k-space | PASS | [Reconstruction checks](reconstruction.json) | No detected axis reversal or scale error. |
| `scenario1.py` | Recomputed ROIs, all seven acquired contrasts and all three VFA fits | WARNING | [Signal CSV](scenario1_independent_signals.csv), [VFA CSV](scenario1_independent_vfa.csv), [figure](scenario1_independent.png) | WM and GM agreement passed. The CSF quantitative accuracy screen failed. |
| `scenario2.py` | Repeated the five unique acquisitions and controls, measured the disks, local contrast, resolution and wrap | WARNING | [Protocol CSV](scenario2_independent_protocols.csv), [lesion CSV](scenario2_independent_lesions.csv), [point response](measured_point_spread.csv) | Results apply to three fixed disks in a single synthetic anatomy and a noise-free model. |
| `run_project.py` and existing output directories | Reproduced the complete workflow in a separate folder, compared image arrays and hashed originals | PASS | [Reproduced report](reproduction/report.md), [run log](full_run.log), [hash check](preservation.json) | The selected acquisition angle was 45°. |
| `tests/test_analytic.py`, `tests/test_sequence.py`, `tests/test_simulation.py` | Inspected and ran the existing suite, then added independent evidence and acceptance tests | PASS | [Original suite](pytest_original.log), [independent suite](pytest_independent.log), [acceptance checks](pytest_acceptance.log) | The existing suite checks ideal algebra and selected encoding behavior. It does not cover the two failed acceptance checks. |

### Parameters, file formats and serialized event audit

- **Environment.** Python 3.12.16, PyPulseq 1.5.0.post2, MRzeroCore 1.6.1, NumPy 2.5.5, SciPy 1.18.1, FINUFFT 2.6.0 and PyTorch 2.15.0+cpu ran successfully. The project uses YAML for input, Pulseq 1.5 text for sequences, MATLAB MAT for the source phantom, and NPZ, CSV, PNG and Markdown for outputs. [Inventory](inventory.json)
- **Timing and RF.** Every exported file passed PyPulseq timing checks. Independently measured RF-center spacing was 100 ms. Center ADC TE was 10.000 ms except 256² at 9.995 ms, within one half of the 10 µs block raster. The block RF areas matched the specified angles. The ADC receiver followed the 117° quadratic RF phase train. The native acquisition window is 2.56 ms with the center sample at index `N/2`.
- **Gradients and ordering.** All files had a negative Gx prephaser, linear Gy phase encode with rewinder, positive constant readout, and a positive Gx spoiler. ADC count was N samples on each of N imaging TRs and zero on dummy TRs. Both libraries agreed with independent integration at the sampled locations. The maximum offset from the intended Cartesian grid was 0.00234 cycles/m. Per-axis peaks were 27.992 mT/m and 147.324 T/m/s, below 28 mT/m and 150 T/m/s. Peaks of the vector norm were 38.964 mT/m and 205.074 T/m/s. Those vector values matter if a scanner specifies limits on simultaneous-axis activity. No scanner acceptance, SAR, PNS or real hardware test was performed. [Per-file results](sequence_checks.csv)
- **Dummy scans and spoiling.** The exported dummy counts at 5/10/20/30/45/60/90° are 103/109/65/38/20/11/1. Independent ideal longitudinal recurrence verified the 1% criterion before the first acquired RF for all tissues. The Gx spoiler is two phase cycles across one reconstructed pixel, with an additional unbalanced moment from the readout. This verifies the design of the gradient event. Full RF-cycled transverse steady state is a separate test discussed below.
- **Reconstruction.** The reference direct DFT used a negative-frequency-first grid and an unscaled complex inverse because the acquired coefficients already include voxel area divided by FOV area. An asymmetric MRzero-acquired object at (x, y) = (12, −8) mm peaked at image index (row 6, column 11) for 16² and a 64 mm FOV. The 16² uniform CSF smoke test was 0.07193 versus 0.07074 (+1.69%) and spatially uniform within 0.0008% coefficient of variation. The fast production path and direct encoding differed by 4.15 × 10⁻⁷ in relative complex L2 on a second asymmetric multi-tissue object. [Checks](reconstruction.json) · [Smoke summary](smoke_summary.json)

## C. Scientific validation and proposal compliance

### Analytical model and acquired signal

An explicit free-recovery and flip recurrence in milliseconds verified the steady-state signal to 5.5 × 10⁻¹⁶ a.u. The independent Ernst angles were WM 27.532°, GM 21.933° and CSF 12.309°. The WM−GM theoretical crossing was 15.621° and the maximum absolute difference was 0.025405 a.u. at 47.829°. VFA on the independently generated ideal signals recovered the configured T1 values to numerical precision. Sampling and acquisition calculations independently reproduced the proposed pixel sizes and nominal times. The 45° pure intrinsic lesion-to-WM contrast was −25.439% analytically and −25.885% in the homogeneous MRzero controls. [Analytical summary](analytical_summary.json) · [Intrinsic contrast control](intrinsic_lesion_simulation.json)

The simulator imported the actual files and ran MRzero's phase distribution graph with tissue-specific relaxation times and RF/ADC phase. The production path evaluates pathway magnetization at the origin and applies the mask Fourier transform at each pathway's k-space coordinates, with rectangular cell dephasing. This relies on the test model's uniform B0 and B1, D = 0 and one uniform receive coil. Analytic values enter comparisons and the intrinsic lesion normalization. The image arrays were recovered from complex ADC data. [MRzero PDG method](https://doi.org/10.1002/mrm.30055) · [Project source](../simulate.py)

### Tissue parameters and geometry

| Property | Verified provenance and limitation |
| --- | --- |
| WM and GM T1 | 832 and 1331 ms match the 3 T means in Wansapura et al., Table 2. |
| WM and GM T2 | 80 and 110 ms are consistent with Table 2 means of 79.6 and 110 ms and with the cited Table 1 regions. The abstract reverses the tissue order compared with the tables. |
| WM and GM T2* | 47 ms for both matches proposal Table 2 and is a rounded modeling choice. Wansapura et al., Table 3, measures separate regions at 44.7/48.4 ms in WM and 51.8/41.6 ms in GM. |
| CSF T1 and T2 | 4300 and 1886 ms are rounded subarachnoid CSF values. Jiang et al. measured 4308.7 and 1885.5 ms and reported different frontal-horn values. A single assignment is a simplification used by this study. |
| WM/GM/CSF proton density and CSF T2* | Proposal assumptions of 0.70/0.80/1.00 and CSF T2* of 170 ms. Effective T2* was verified after the conversion to MRzero T2 and T2′ in seconds. |
| Lesion | PD 0.75 and T1/T2/T2* 1400/140/60 ms. The longer T1 and higher PD satisfy the proposal's qualitative constraints. The numerical choices are illustrative, without tissue-specific citation or clinical calibration. Independently varying lesion T1 and PD by ±10% gave pure-contrast estimates from −38.0% to −10.6%. |

[Wansapura et al., Tables 1–3](https://rayusradiology.mriquestions.com/uploads/3/4/5/7/34572113/magnetic_resonance_imaging_-_1999_-_wansapura_-_nmr_relaxation_times_in_the_human_brain_at_3_0_tesla.pdf#page=5) · [Jiang et al.](https://pubmed.ncbi.nlm.nih.gov/37582262/) · [Measured phantom properties](phantom_properties.csv) · [Lesion parameter sensitivity](lesion_inputs_sensitivity.csv)

The source MAT file has 141 × 161 × 5 values and a native anatomical sampling interval of about 1.49 mm after mapping the longest axis to 240 mm. The code segments source T1, replaces source material properties with three configured classes, and resamples those labels to 960² at 0.25 mm. This lets the disks be represented at submillimeter spacing. The resampling preserves approximately 1.49 mm native anatomical detail and introduces hard class boundaries. The proposal's conditional path for recalculating predictions using differing native phantom values is missing. The remapping yields internally consistent analytical and simulated values as a documented modeling choice. [MRzero source phantom](https://github.com/MRsources/MRzero-Core/blob/main/documentation/playground_mr0/numerical_brain_cropped.mat) · [Source and checksum](inventory.json)

### Readout bandwidth, noise and resolution

The proposal's starting bandwidth was about 50 kHz. The matrix sweep keeps readout duration at 2.56 ms, so total bandwidth is 25/50/100 kHz at 64/128/256. The nominal bandwidth per readout pixel is 390.625 Hz throughout. Echo sampling spans essentially the same decay interval at each size, with small differences from sample-center timing. The readout amplitude increases with matrix size at fixed FOV, and the spoiler rises from 0.533 to 2.133 cycles/mm at 240 mm. The latter changes physical spoiling across the object. The selected design therefore compares full simulated protocols, with both spatial sampling and sequence-moment changes.

The noise-free assumption follows the proposal. It supports deterministic contrast, point-spread and wrap-around comparisons. It provides no estimate of thermal noise, scanner SNR, reader performance, detection probability or clinically usable scan time. A two-pixel rule is a geometric screen. A real comparison would require a noise model, voxel volume, bandwidth, coil and acquisition assumptions, along with a detection task.

### Spoiling and the CSF discrepancy

At 60°, the independently reconstructed ideal-spoiled brain gave CSF ROI signal 0.03626, just 1.19% below the pure prediction of 0.03670. The default project gave 0.04749. Using only pixels with wholly contained CSF footprints still yielded VFA T1 of 3401 ms, while the ideal-spoiled spatial model yielded 4429 ms. Fourier truncation, boundary mixing and ROI selection therefore fail to explain the dominant discrepancy under these controls. A larger, dedicated 128² uniform CSF acquisition also exceeded the analytical prediction by 24.4% at 60° and 111.5% at 90°.

An extra 40 dummy pulses, one cycle of the RF phase increments, changed the 60° brain ROI to 0.04816 and the full magnitude image by 5.09% in relative L2. Tightening the prepass and execution thresholds and doubling the state limit changed the ROI to 0.04751 and the image by 0.35%. The ideal longitudinal criterion and low-angle slab check are insufficient as proofs of full CSF steady state.

An independent explicit Bloch quadrature of the serialized uniform-slab sequence gave center echoes of 0.04563 at 60° and 0.04585 at 90°. These agree with the PDG to within 0.06%. MRzero's separate explicit isochromat engine with 262,144 spins also agreed within 0.34%, and independent NumPy rotations matched that engine on the same spin samples. These controls support residual coherent pathways under the configured long CSF T2 and zero diffusion as an explanation for the departure from ideal spoiling. They do not establish how much bias would persist with diffusion or other in-vivo conditions.

[Uniform angles](homogeneous_csf.csv) · [Dummy and pruning controls](csf_spoiling_controls.csv) · [Independent Bloch convergence](independent_bloch_csf.csv) · [Native isochromat cross-check](mrzero_native_isochromat_control.csv) · [RF spoiling dependence on relaxation and diffusion](https://doi.org/10.1371/journal.pone.0324455)

## D. Scenario 1 — flip-angle sweep

Executed at 240 mm / 128², TR 100 ms and TE 10 ms. ROI signals below give the independent ideal and measured MRzero values in a.u. ROI selection retained pixels with at least 90% physical tissue footprint. Each measured value was recalculated from its acquired complex k-space and verified against the project CSV.

| Flip | WM ideal | WM acquired | GM ideal | GM acquired | CSF ideal | CSF acquired |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5° | 0.04789 | 0.04784 | 0.05374 | 0.05370 | 0.07074 | 0.07204 |
| 10° | 0.08781 | 0.08781 | 0.09399 | 0.09406 | 0.09949 | 0.10138 |
| 20° | 0.13146 | 0.13156 | 0.12475 | 0.12494 | 0.09050 | 0.08829 |
| 30° | 0.13808 | 0.13809 | 0.11900 | 0.11900 | 0.07042 | 0.07393 |
| 45° | 0.12149 | 0.12100 | 0.09619 | 0.09572 | 0.04958 | 0.06263 |
| 60° | 0.09970 | 0.09848 | 0.07560 | 0.07397 | 0.03670 | 0.04749 |
| 90° | 0.06408 | 0.06377 | 0.04681 | 0.04619 | 0.02167 | 0.02557 |

| Tissue | Ground truth T1 (ms) | Measured VFA T1 (ms) | Relative error | Sampled peak |
| --- | ---: | ---: | ---: | ---: |
| WM | 832 | 839.5 | +0.9% | 30° |
| GM | 1331 | 1354.4 | +1.8% | 20° |
| CSF | 4300 | 3413.9 | −20.6% | 10° |

The sampled maximum absolute WM−GM difference occurred at **45°**, with 0.02528 a.u. At 90° the relative contrast was highest, about 16.0%. The crossing interpolated to 14.86° versus a theoretical 15.62°. The project reports a quadratic peak near 50.8° from the coarse measurements. The data support 45° as the best tested setting, and the intermediate optimum remains an interpolation. The maximum absolute ROI-signal errors were 1.22% for WM and 2.16% for GM. H1 holds for the principal WM–GM trend and approximately for WM and GM quantitative T1. CSF quantitative agreement fails the audit's 5% diagnostic screen.

![Independent flip-angle and contrast comparisons](scenario1_independent.png)

[ROI measurements](scenario1_independent_signals.csv) · [VFA and alternative ROIs](scenario1_independent_vfa.csv) · [Reproduced flip-angle images](reproduction/scenario1/flip_angle_images.png) · [Absolute and relative contrasts](reproduction/scenario1/contrast.csv)

## E. Scenario 2 — matrix, FOV and lesion sweeps

The three disks replaced only WM and stayed at the same physical locations in both sweeps. The 1/2/3 mm nominal disks occupied 13/49/113 fine-grid cells of area 0.0625 mm², giving area-equivalent diameters of **1.017/1.975/2.999 mm**. Cell-edge bounding widths are 1.25/2.25/3.25 mm due to the inclusive rasterization. This is a small mask discretization effect on area, with stronger sensitivity possible for subpixel placement. Each size samples one location and one position relative to the image grid. [Disk geometry](lesion_geometry.csv)

| Sweep | FOV (mm) | Matrix | Pixel (mm) | Measured point FWHM x/y (mm) | Time (s) | Phase wrap | Control-ring recovery, 1 / 2 / 3 mm |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| A | 240 | 64² | 3.750 | 4.53 / 4.53 | 6.4 | No | −1.9% / 6.0% / 28.4% |
| A/B | 240 | 128² | 1.875 | 2.27 / 2.27 | 12.8 | No | 17.5% / 38.6% / 64.4% |
| A | 240 | 256² | 0.938 | 1.14 / 1.14 | 25.6 | No | 36.9% / 77.6% / 83.1% |
| B | 180 | 128² | 1.406 | 1.70 / 1.70 | 12.8 | Yes | 23.7% / 57.1% / 74.2% |
| B | 300 | 128² | 2.344 | 2.83 / 2.83 | 12.8 | No | 9.2% / 30.1% / 59.4% |

**Experiment A.** Doubling the matrix at fixed FOV halved nominal pixel size and nearly halved the measured in-plane point width, while doubling nominal time. The matched-location recovery for the 1 mm disk grew from 3.5% to 37.3%. At 64² the reported control-ring estimate reversed sign (−1.9%) even though the matched-location signal change corresponded to +3.5% recovery. This demonstrates the dependence of weak disk contrast on the chosen reference region and local image structure.

**Experiment B.** Shrinking the FOV preserved nominal time and improved both point response and recovery. Phantom phase support was −106.625 to 115.625 mm. At FOV 180 mm, **10.26% of the object area** was outside the phase interval when integrating full cell edges. Readout support was −84.125 to 90.125 mm, so there was also about 0.0132% beyond the readout interval. Phase wrap dominated. The actual healthy image was 3.89% away in relative L2 from the independent periodic model, versus 27.92% when tissue outside the FOV was removed in that model.

The observed spatial and scan-time trends support H2 for the specified phantom. At 240 mm / 256², the 2 mm and 3 mm disks span 2.13 and 3.20 pixels, respectively. The finest acquisition gives the 1 mm disk 1.07 pixels across. The 3 mm disk spans 2.13 pixels at 180 mm, where wrap is present. The control-ring metric uses simulated healthy WM at nearby positions. The matched-location metric uses the same coordinates in the healthy image. Both were verified, and an independent same-image ring measurement provided a third reference. The denominator is the analytic pure-material contrast, whose simulated homogeneous estimate differs by 0.45 percentage points.

![Independent lesion recovery by matrix and FOV](scenario2_independent.png)

[Measured disk recovery](scenario2_independent_lesions.csv) · [Protocol and alias metrics](scenario2_independent_protocols.csv) · [Point-spread control](measured_point_spread.csv) · [Wrap control image](phase_wrap_control.png) · [Reproduced acquisitions and difference maps](reproduction/scenario2/protocol_images.png) · [Lesion close-ups](reproduction/scenario2/lesion_closeups.png)

## F. Problems and severity

| ID | Severity | Status | Finding |
| --- | --- | --- | --- |
| F1 | High | FAIL | Quantitative CSF T1 missed ground truth by 20.6%. The 5° slab check establishes low-angle scale, while independent Bloch and MRzero both show high-angle deviations from ideal spoiling. |
| F2 | Medium | WARNING | Lesion recovery depends on illustrative relaxation/PD, the local reference, one position per lesion and a noise-free model. No detection claim follows from the output. |
| F3 | Medium | WARNING | The configured phantom is a remapped, upsampled anatomy. It never evaluates the alternative native-property model specified conditionally in the proposal. |
| F4 | Medium | WARNING | Experiment A changes readout bandwidth and physical spoiler moment along with matrix. This constrains causal interpretation of the contrast-recovery changes. |
| F5 | Medium | FAIL | Nondefault NEX is read by reporting and ignored by sequence assembly. At NEX = 2, it reports 12.8 s for 64 lines, while 64 ADC lines still occupy 6.4 s excluding dummies. NEX = 1 was verified and remains the proposal setting. |
| F6 | Low | NOT IMPLEMENTED | Shepp–Logan fallback path when the numerical brain source is unavailable or unsuitable. |
| F7 | Low | WARNING | Scalar timing and per-axis limits pass. Metadata stores nominal TE and the report does not communicate the 5 µs error at 256² or simultaneous vector maxima. |
| F8 | Low | WARNING | Source downloads use the upstream main branch and package versions are ranges. The archived controls keep healthy magnitude and lesion k-space, leaving the healthy complex k-space unavailable for independent reconstruction at four of five settings. |

No critical defect invalidated all default results. The verified scope is computational and phantom-specific.

## G. Missing or unverified functionality

- **NOT IMPLEMENTED, proposal contingency.** The Shepp–Logan fallback and the native-property analytical recalculation path.
- **NOT IMPLEMENTED, proposal workflow validation.** A high-angle or per-tissue empirical steady-state check inside the normal pipeline. The project sanity function checks one CSF slab at 5°. This audit adds measurements and controls under `verification/`; it does not change the pipeline.
- **NOT TESTED.** Physical scanner execution, clinical lesion detectability, GPU, and cross-platform reproducibility. None was needed to reproduce the course simulations on the available CPU. Nondefault multi-average acquisition is unsupported as implemented.

All primary deliverables in proposal §9 were present and exercised.

## H. Recommended corrections and follow-up tests

| ID | Where and why | Correction | Verification |
| --- | --- | --- | --- |
| F1 | `sequence.py:36`, `simulate.py:158`, `scenario1.py:74`. Ideal dummies do not guarantee the time course of coherent pathways. The CSF fit has material bias. | Calibrate the solver against explicit Bloch or EPG controls at the actual spoiler and RF train. Sweep dummy counts in complete phase-increment cycles and assess fitted values with identical ROIs. Consider a convergence-tested spoiling configuration or explicitly limit quantitative claims to WM and GM. | Require stable ROI signals with doubled graph thresholds/state settings and a prespecified T1 accuracy limit. Include uniform 45°/60°/90° and registered brain CSF controls. |
| F2 | `config.yaml:44`, `scenario2.py:32`. Recovery is conditional on a synthetic material and three fixed locations. | Identify a target lesion model or declare an illustrative sensitivity sweep. Use multiple positions and subpixel offsets and publish the reference definition. Add controlled noise, repetitions and a detection endpoint if making detectability claims. | Check area convergence at finer mask grids and verify robust contrast recovery or ROC performance across offsets, tissue parameters and noise levels. |
| F3 | `phantom.py:61`. Hard nearest-T1 classes and label upsampling alter the phantom material distributions. | Update the methods to describe the remapping precisely. Add a documented native-map or probabilistic-tissue alternative if required by the proposal. | Compare the two acquisition outputs, their tissue distributions and the corresponding recomputed analytical targets. |
| F4 | `sequence.py:71`, `sequence.py:91`. The bandwidth and spoiler differences accompany matrix changes. | Report total and per-pixel bandwidth and spoiler cycles/mm per protocol. Add a control that compares resolution under matched physical spoiling, and separately evaluate fixed-bandwidth versus fixed-duration acquisitions. | Check per-variant k-space, TE and acquired point response before comparing intrinsic and recovered contrast. |
| F5 | `sequence.py:146`, `scenario2.py:96`. NEX changes only the scan-time calculation. | Enforce the proposal's NEX = 1 in validation or implement repeated acquisition and correct averaging in the normal acquisition path. | Set NEX = 2 and verify ADC counts, repetition timing and reconstruction scaling. |
| F6 | `phantom.py:44`. A missing or unusable MAT source stops the study. | Add an explicit selectable fallback with disclosed geometry and tissue mapping, or revise the proposal contingency. | Exercise a deterministic missing-source run and inspect its labels, disk geometry and analytical targets. |
| F7 | `sequence.py:96`. The export can differ by half a gradient raster from nominal TE, and per-axis limits alone cannot certify scanner operation. | Report measured RF-to-center ADC TE and the applicable axis/vector conventions. Use scanner-specific constraints when planning deployment. | Re-integrate the serialized events after any timing change and apply the target scanner's acceptance checks before deployment. |
| F8 | `phantom.py:43`, `requirements.txt`, `scenario2.py:108`. Reproducibility depends on the resolved input and package versions, and most control k-space is unavailable in the archive. | Pin the phantom revision and hash, export resolved config and package versions with each run, and save the healthy complex k-space. | Recreate a run from the recorded inputs and independently reconstruct each lesion and control acquisition. |

## I. Final conclusion

**Partially verified.** Scenario 1 is ready for a simulation study of sampled WM–GM contrast and WM/GM VFA performance with the stated ideal-model comparison. The CSF experiment is ready only as a diagnostic demonstration of model disagreement. Scenario 2 A and B are ready for deterministic resolution, wrap and synthetic contrast-recovery comparisons. Clinical detection and generalization beyond the chosen phantom and lesion settings need additional validation.

### Execution record

PowerShell commands were run from the repository root. Environment variables set `MPLBACKEND=Agg`, `MPLCONFIGDIR` to `verification/cache/matplotlib`, `OPENBLAS_NUM_THREADS=4` and, for the original fixture run, `PYTEST_DEBUG_TEMPROOT` to `verification/`. The Python `-B` flag and pytest's disabled cache plugin prevented verification caches from being written alongside the original files.

```powershell
& .venv/runtime/Scripts/python.exe -B verification/audit.py inventory analytic sequence smoke reconstruction
& .venv/runtime/Scripts/python.exe -B verification/audit.py sequence smoke reconstruction
& .venv/runtime/Scripts/python.exe -B verification/audit.py sequence
& .venv/runtime/Scripts/python.exe -B verification/audit.py reconstruction
& .venv/runtime/Scripts/python.exe -B -c "import sys; sys.path.insert(0,'verification'); import audit, run_project; cfg=audit.configuration(); audit.prepare_brain(cfg); run_project.main(cfg)"
& .venv/runtime/Scripts/python.exe -B verification/studies.py scenario1
& .venv/runtime/Scripts/python.exe -B verification/studies.py scenario2
& .venv/runtime/Scripts/python.exe -B verification/scientific_controls.py
& .venv/runtime/Scripts/python.exe -B verification/bloch_control.py
& .venv/runtime/Scripts/python.exe -B verification/bloch_control.py --native
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --junitxml=verification/pytest_original.xml tests
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --junitxml=verification/pytest_independent.xml verification/tests/test_independent.py
& .venv/runtime/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --junitxml=verification/pytest_acceptance.xml verification/tests/test_audit_acceptance.py
& .venv/runtime/Scripts/python.exe -B verification/audit.py preservation
```

| Test invocation | Passed | Failed | Skipped | Evidence |
| --- | ---: | ---: | ---: | --- |
| Existing `tests` | 50 | 0 | 0 | [Log](pytest_original.log) · [JUnit](pytest_original.xml) |
| Independent default checks | 23 | 0 | 0 | [Log](pytest_independent.log) · [JUnit](pytest_independent.xml) |
| Targeted acceptance checks | 0 | 2 | 0 | [Log and assertion messages](pytest_acceptance.log) · [JUnit](pytest_acceptance.xml) |

The failed assertions recorded 64 ADC lines where NEX = 2 calls for 128 and CSF T1 of 3413.9 ms versus 4300.0 ms. All tests ran. Interim audit issues from nearly coincident gradient time knots, a local Tk backend, complex64 roundoff and an incorrect fractional phase-interval quadrature weight were corrected in the verification harness. MRzero's optional native R2 spin sampler raised a tensor shape error in version 1.6.1, so the additional native isochromat check used seeded random spins. Neither issue altered the project pipeline or its saved results. [Initial log](initial_run.log) · [Final serialized sequence check](final_sequence.log) · [Final reconstruction check](reconstruction_run.log) · [First quadrature diagnostic](bloch_weighting_diagnostic.csv) · [R2-mode diagnostic](bloch_native_run.log)
