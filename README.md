# PyPulseq spoiled GRE simulation

Medical Imaging course project, Team 16. The pipeline exports a Cartesian spoiled
GRE sequence from PyPulseq, runs MRzero phase distribution graph (PDG)
simulations, reconstructs by centered inverse FFT, and compares the images with
the analytical spoiled GRE model.

## Setup

Python 3.12 on Windows or Linux is recommended. A CPU build of PyTorch is sufficient.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_project.py
```

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python run_project.py
```

The first brain run downloads the MRzero anatomy into `results/phantom/`.
Subsequent runs read the cached file. [MRzero numerical phantom and documentation](https://mrsources.github.io/MRzero-Core/)

## Run in proposal order

The analytical and sequence code was already implemented. The simulation,
reconstruction, studies, and report are now runnable.

| Step | Command | Result |
| --- | --- | --- |
| 1. Analytical predictions | `python analytic.py` | Proposal Tables 4–7 and reference curves in `results/analytic/` |
| 2. Sequence export and timing validation | `python sequence.py` | Eleven unique `.seq` files and waveform and trajectory plots in `results/seq/` |
| 3. Uniform phantom sanity check | `python simulate.py` | Check the absolute CSF signal and reconstructed image uniformity against the spoiled GRE model |
| 4. Scenario 1 | `python scenario1.py` | Flip-angle images, WM/GM/CSF signal, WM–GM contrast, and VFA T1 estimates in `results/scenario1/` |
| 5. Scenario 2 | `python scenario2.py --flip-angle 45` | Protocol images, matched-control difference maps, contrast recovery, scan time, and phase wrap in `results/scenario2/` |
| 6. Integrated run and report | `python run_project.py` | Runs the pipeline, selects the Scenario 2 angle from Scenario 1, exports the sequences it uses, and writes `results/report.md` |

Use your virtual environment's Python for each command.

## Tests and archived validation

### Regression and clean checkout

From the repository root, run the complete regression suite:

```bash
python -m pytest -q tests verification/tests/test_independent.py
```

The expected result is 111 passes, covering the original 94 regression cases
and 17 final-review cases.
To replay the original 94 cases on their own, use:

```bash
python -m pytest -q tests verification/tests/test_independent.py --ignore=tests/test_final_review_fixes.py
```

The same commands work from a clean checkout after installing the dependencies.
The suite uses the [pinned MRzero MAT fixture](tests/fixtures/README.md) and
generates Pulseq files, MRzero acquisitions and scenario artifacts in pytest
temporary directories. It requires neither the ignored `results/` directory
nor a previous simulation run. Running pytest without test paths selects the
`tests/` directory. Use the explicit paths above to include independent regression.

### Independent acceptance

```bash
python -m pytest -q verification/tests/test_audit_acceptance.py
```

This suite uses the historical
[`verification/reproduction/scenario1/images.npz`](verification/reproduction/scenario1/images.npz)
artifact for the CSF screen. The expected result is one pass and one failure.
NEX acquisition passes and the separate 5% CSF accuracy screen fails at 3413.9 ms
versus 4300 ms. The failure documents residual coherence under the baseline
protocol. [CSF verification](verification/FINAL_VERIFICATION_REPORT.md)

### Archived scientific outputs

Keep the archived `results/` and `verification/reproduction/` directories
intact. They contain the protected baseline evidence. To check the archive
against isolated baseline, Shepp–Logan and native runs, use
`python verification/check_proposal_runs.py --runs-dir verification/final_fix`.
The validator checks all 111 original hashes, the 11 production Pulseq files,
the CSVs and the NPZ fields. See the [run procedure and results](FINAL_FIX_VALIDATION.md).

## Modeling choices

- The MRzero source anatomy is assigned WM, GM, or CSF by its source T1. The
  resulting labels are sampled on a 0.25 mm grid and assigned the literature
  and assumed tissue values in `config.yaml`. The anatomy retains the detail
  of the original source grid. Synthetic disks are inserted on the finer grid.
- WM and GM use T2 values of 80 and 110 ms, respectively, from the parietal WM
  and frontal GM rows in Table 1. [Wansapura et al., 1999, Table 1](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/%28SICI%291522-2586%28199904%299%3A4%3C531%3A%3AAID-JMRI4%3E3.0.CO%3B2-L#page=4)
- Readout stays at 2.56 ms as the matrix changes. Bandwidth is 25, 50, or
  100 kHz at matrix sizes 64, 128, or 256. The center readout sample is at kx = 0.
- MRzero computes the PDG pathway signals from each exported sequence.
  FINUFFT applies the spatial Fourier encoding of each tissue mask along
  the pathway trajectories. The simulation uses uniform B0 and B1, zero
  diffusion, and a single receive coil with uniform sensitivity.
- Interpret the default CSF VFA estimate as diagnostic. Residual coherence
  at high flip angles violates the ideal spoiling assumption for this phantom.
- `sequence.NEX` sets the number of complete Cartesian passes. The RF phase
  train continues between passes, and the simulator averages corresponding
  complex samples before the inverse FFT. Nominal acquisition time includes
  all passes and excludes the shared dummy preparation. The Scenario 2 protocol
  criterion uses at least two pixels across the lesion and requires the
  phase-encode extent to fit within the acquisition FOV.

## Separate proposal comparisons

Run these commands from the repository root. Each configuration inherits the
baseline inputs and writes to its own directory.

```bash
python run_project.py --config configs/validation_baseline.yaml
python run_project.py --config configs/shepp_logan.yaml
python run_project.py --config configs/mrzero_native.yaml
```

- The default remains the MRzero numerical brain with Table 2 material values.
  If its source or grid is unusable, the pipeline logs the reason and puts the
  automatic Shepp–Logan run under `shepp_logan_fallback/`. The fallback uses
  the modified Shepp–Logan geometry on a 0.25 mm grid. Within the outer
  ellipse, the constructed intensities below 0.15, from 0.15 to below
  0.25, and at least 0.25 form the synthetic CSF, WM and GM compartments.
  These names identify material assignments for ROI and disk-placement
  experiments. [Modified Shepp–Logan model](https://octave.sourceforge.io/image/function/phantom.html)
- The separate native-material comparison uses the native pixel medians of
  PD, T1 and T2 in the same nearest-Table-2-T1 classes. The MAT channels are
  relative PD, T1 and T2 in seconds, B0 offset in Hz, and relative B1. The
  simulation retains uniform fields and zero diffusion. It derives T2*
  by adding the T2 and T2′ rates. The explicit 30 ms T2′ is the MRzero Core
  1.6.1 MAT loader's modeling default. The MAT file contains no measured T2*
  channel. Lesion values stay fixed, so the intrinsic contrast can become
  weak and normalized recovery sensitive to small signal differences.
  [MRzero example phantom](https://github.com/MRsources/MRzero-Core/blob/main/documentation/playground_mr0/numerical_brain_cropped.mat)
- `run_manifest.json` records the effective configuration, phantom origin,
  assigned materials, disk positions, package versions and measurements
  taken from the serialized acquisitions. The ADC duration remains 2.56 ms
  at all matrices, holding the readout decay interval approximately fixed.
  Measured central-sample TE is 9.995 ms at 256 × 256 and 10.000 ms at the
  other proposal settings. The timing check allows half a block raster
  (5 µs here) from the nominal TE.
