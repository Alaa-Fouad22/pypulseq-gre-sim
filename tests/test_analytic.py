"""Checks that analytic.py reproduces the numbers in the project proposal."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import analytic as A  # noqa: E402

CFG = A.load_config()
TIS = CFG["tissues"]
TR, TE = CFG["sequence"]["TR"], CFG["sequence"]["TE"]


@pytest.mark.parametrize("name, expected", [("WM", 27.5), ("GM", 21.9), ("CSF", 12.3)])
def test_ernst_angles_table4(name, expected):
    assert A.ernst_angle(TIS[name]["T1"], TR) == pytest.approx(expected, abs=0.05)


# Proposal Table 5. The proposal's values sit ~0.3% below ours in the 4th
# decimal (rounding in the original calculation), so compare at 0.5%.
TABLE5 = {
    5: (0.0478, 0.0537, 0.0707),
    10: (0.0876, 0.0939, 0.0995),
    20: (0.1312, 0.1246, 0.0905),
    30: (0.1378, 0.1188, 0.0704),
    45: (0.1212, 0.0961, 0.0496),
    60: (0.0995, 0.0755, 0.0367),
    90: (0.0639, 0.0467, 0.0217),
}


@pytest.mark.parametrize("angle", sorted(TABLE5))
def test_signal_table5(angle):
    for name, expected in zip(("WM", "GM", "CSF"), TABLE5[angle]):
        got = float(A.tissue_signal(TIS[name], angle, TR, TE))
        assert got == pytest.approx(expected, rel=5e-3), name


def test_contrast_crossover_and_optimum():
    cc = A.contrast_curve(TIS["WM"], TIS["GM"], TR, TE)
    assert cc["crossover_deg"] == pytest.approx(16, abs=0.6)
    assert cc["optimum_deg"] == pytest.approx(48, abs=0.5)
    # best contrast is above both Ernst angles
    assert cc["optimum_deg"] > A.ernst_angle(TIS["WM"]["T1"], TR)


@pytest.mark.parametrize("name", ["WM", "GM", "CSF"])
def test_vfa_recovers_t1_exactly(name):
    angles = np.array(CFG["scenario1"]["flip_angles"], dtype=float)
    S = A.tissue_signal(TIS[name], angles, TR, TE)
    T1_fit, slope, _ = A.vfa_fit(S, angles, TR)
    assert T1_fit == pytest.approx(TIS[name]["T1"], rel=1e-9)
    assert slope == pytest.approx(np.exp(-TR / TIS[name]["T1"]), rel=1e-12)


@pytest.mark.parametrize(
    "FOV, N, pixel, dk, kmax, t",
    [
        (240, 64, 3.75, 0.00417, 0.133, 6.4),
        (240, 128, 1.875, 0.00417, 0.267, 12.8),
        (240, 256, 0.9375, 0.00417, 0.533, 25.6),
        (180, 128, 1.406, 0.00556, 0.356, 12.8),
        (300, 128, 2.344, 0.00333, 0.213, 12.8),
    ],
)
def test_kspace_and_scan_time_table6(FOV, N, pixel, dk, kmax, t):
    k = A.kspace_params(FOV, N)
    assert k["pixel_mm"] == pytest.approx(pixel, abs=1e-3)
    assert k["dk"] == pytest.approx(dk, abs=1e-5)
    assert k["kmax"] == pytest.approx(kmax, abs=1e-3)
    assert A.scan_time(TR, N) == pytest.approx(t)


def test_readout_gradient_section6():
    # proposal: "Gx is about 4.9 mT/m" for 50 kHz over 240 mm
    assert A.readout_gradient(50e3, 240.0, CFG["physics"]["gamma_bar"]) == pytest.approx(4.9, abs=0.05)


@pytest.mark.parametrize("N, bw_khz, gx", [(64, 25.0, 2.45), (128, 50.0, 4.89), (256, 100.0, 9.79)])
def test_bandwidth_scales_with_matrix(N, bw_khz, gx):
    T_ro = CFG["sequence"]["readout_duration"]
    bw = A.readout_bandwidth(N, T_ro)
    assert bw / 1e3 == pytest.approx(bw_khz)
    assert A.readout_gradient(bw, 240.0, CFG["physics"]["gamma_bar"]) == pytest.approx(gx, abs=0.01)


def test_dummy_scans_worst_case_is_csf_low_angle():
    n = {a: A.dummy_scans(TIS["CSF"]["T1"], a, TR) for a in CFG["scenario1"]["flip_angles"]}
    assert max(n, key=n.get) in (5, 10)
    assert A.dummy_scans(TIS["WM"]["T1"], 90, TR) <= 1  # 90 deg reaches steady state at once


def test_configured_lesion_is_visible_at_scenario2_angle():
    lc = A.lesion_contrast(CFG["lesions"], TIS["WM"], CFG["scenario2"]["flip_angle"], TR, TE)
    assert lc["ok"], f"lesion contrast only {lc['contrast']:+.1%}"
