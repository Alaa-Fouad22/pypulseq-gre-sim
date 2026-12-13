# pypulseq-gre-sim

Medical Imaging course project (Team 16): design a Cartesian spoiled gradient-echo (GRE)
sequence in [PyPulseq](https://github.com/imr-framework/pypulseq), simulate it with the
[MRzero](https://mrsources.github.io/MRzero-Core/) Bloch simulator, reconstruct by inverse FFT,
and compare the results with the analytical spoiled GRE model.

- **Scenario 1:** flip-angle sweep (5°–90°) for GM/WM T1 contrast and variable-flip-angle T1 mapping.
- **Scenario 2:** matrix and FOV sweep for a small-lesion protocol (1, 2, 3 mm lesions).

## Setup (Ubuntu)

```bash
python3 -m venv ~/mri-env
source ~/mri-env/bin/activate
pip install -r requirements.txt
```

## Layout

| File | Purpose | Status |
|---|---|---|
| `config.yaml` | Every parameter (sequence, tissues, lesions, scenarios). Change numbers here only. | done |
| `analytic.py` | Analytical model: signal equation, Ernst angle, contrast, VFA fit, k-space, scan time, dummy scans, lesion check | done |
| `tests/` | Checks that the code reproduces the proposal's tables | done |
| `sequence.py` | Build the spoiled GRE sequence in PyPulseq (block pulse, quadratic RF spoiling, Gx spoiler, dummy TRs), write all 11 `.seq` files plus waveform and k-space plots | done |
| `simulate.py` | Run MRzero on a `.seq` file and the phantom | next |
| `recon.py` | Inverse FFT reconstruction and ROI measurements | planned |
| `scenario1.py`, `scenario2.py` | Run the two studies | planned |

## Usage

```bash
python analytic.py        # prints Tables 4–7 and extra checks, saves plots to results/analytic/
python sequence.py        # writes results/seq/*.seq and results/seq/plots/
python -m pytest -q       # runs the checks
```

## Design choices

- **Readout duration is fixed at 2.56 ms** for every matrix, so the bandwidth scales with N
  (25 / 50 / 100 kHz for N = 64 / 128 / 256). T2* blur during the readout is then the same for
  every matrix, and only the resolution changes between the Scenario 2 settings. In a real scanner
  the higher bandwidth would add noise; the simulation is noise-free.
- **Dummy TRs** are computed per flip angle from the slowest tissue (CSF), so each file is as long
  as it needs to be (from 1 dummy at 90° to 109 at 10°).
- **k = 0 sits exactly on sample N/2** (the readout prephaser is shifted by half a k-space step),
  which is the convention the FFT reconstruction expects.

## Open items for the team

- **GM/WM T2:** taken from the abstract of Wansapura et al. (1999), which lists GM = 80 ms and
  WM = 110 ms. GM usually has the *longer* T2, so check the paper's table and fix `config.yaml`
  if the abstract ordering is wrong.
- **Lesion values** (`lesions` in `config.yaml`) are provisional: T1 1400 ms, PD 0.75, giving
  −25% contrast against WM at 45°. Agree on them before Scenario 2 and then leave them fixed.
