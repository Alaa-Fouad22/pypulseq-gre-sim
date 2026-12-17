"""Verify repeated GRE acquisition and complex averaging using actual ADC data."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import analytic
from phantom import Brain
from recon import reconstruct
from sequence import build_gre
from simulate import export_sequence, simulate_brain, simulate_cartesian, t2dash_seconds


@pytest.mark.parametrize("averages", [1, 2])
def test_repeated_scan_round_trip_and_complex_mean(tmp_path, averages):
    import MRzeroCore as mr0
    import pypulseq as pp

    cfg = analytic.load_config()
    cfg["sequence"]["NEX"] = averages
    cfg["output"]["dir"] = tmp_path
    n, fov, angle = 16, 64, 45
    path = export_sequence(cfg, angle, fov, n)
    seq = pp.Sequence()
    seq.read(str(path))
    assert seq.check_timing()[0]
    dummies = int(seq.get_definition("Dummies"))
    if averages > 1:
        assert seq.get_definition("NEX") == averages
    assert (dummies + averages * n) * .1 == pytest.approx(seq.duration()[0], abs=1e-9)
    assert seq.duration()[0] - dummies * .1 == pytest.approx(analytic.scan_time(100, n, averages))
    time = 0.
    rf_centers, rf_phases, adc_phases, adc_centers, samples = [], [], [], [], []
    for block_id in seq.block_events:
        block = seq.get_block(block_id)
        if block.rf:
            rf_centers.append(time + block.rf.delay + (block.rf.t[0] + block.rf.t[-1]) / 2)
            rf_phases.append(block.rf.phase_offset)
        if block.adc:
            adc_phases.append(block.adc.phase_offset)
            adc_centers.append(time + block.adc.delay + (n // 2 + .5) * block.adc.dwell)
            samples.append(block.adc.num_samples)
        time += block.block_duration
    assert samples == [n] * (averages * n)
    np.testing.assert_allclose(np.diff(rf_centers), .1, rtol=0, atol=1e-9)
    np.testing.assert_allclose(np.asarray(adc_centers) - rf_centers[dummies:], .01,
                               rtol=0, atol=5.001e-6)
    rep = np.arange(len(rf_phases))
    expected_phase = np.deg2rad(117 * rep * (rep + 1) / 2)
    np.testing.assert_allclose(np.exp(1j * np.asarray(rf_phases)), np.exp(1j * expected_phase), atol=6e-6)
    np.testing.assert_allclose(adc_phases, rf_phases[dummies:], atol=6e-6)

    mr_seq = mr0.Sequence.import_file(str(path))
    ks = mr_seq.get_kspace().numpy().reshape(averages, n, n, 4)
    grid = (np.arange(n) - n // 2) / (fov * .001)
    np.testing.assert_allclose(ks[..., 0], np.broadcast_to(grid, (averages, n, n)), atol=.01)
    np.testing.assert_allclose(ks[..., 1], np.broadcast_to(grid[:, None], (averages, n, n)), atol=.01)
    tissue = cfg["tissues"]["WM"]
    axis = np.arange(32) - 16
    labels = np.zeros((32, 32), np.uint8)
    labels[7:12, 19:24] = 1
    y, x = np.nonzero(labels)
    pos = np.column_stack((axis[x], axis[y], np.zeros_like(x))).astype(np.float32) * .001
    obj = mr0.CustomVoxelPhantom(
        pos, PD=tissue["PD"], T1=tissue["T1"] * .001, T2=tissue["T2"] * .001,
        T2dash=t2dash_seconds(tissue), D=0., voxel_size=.001, voxel_shape="box",
    )
    # Invoke MRzero directly and compute an independent complex mean after
    # reading each pass from the flat samples in acquisition order.
    data = obj.build()
    s = cfg["simulation"]
    graph = mr0.compute_graph(mr_seq, data, s["max_states"], s["min_state_magnitude"])
    raw = mr0.execute_graph(graph, mr_seq, data, s["signal_threshold"], s["signal_threshold"],
                            print_progress=False).numpy()
    per_pass = raw.reshape(averages, n, n)
    if averages == 2:
        assert np.linalg.norm(per_pass[1] - per_pass[0]) > 1e-5
    expected = sum(per_pass) / (averages * fov**2)
    direct = simulate_cartesian(path, obj, 1., fov, n, cfg)
    fast = simulate_brain(path, Brain(labels, axis, 1., {"WM": tissue}), fov, n, cfg)
    np.testing.assert_allclose(direct, expected, rtol=2e-6, atol=1e-10)
    np.testing.assert_allclose(fast, expected, rtol=2e-4, atol=1e-9)
    np.testing.assert_allclose(abs(reconstruct(fast)), abs(reconstruct(expected)), atol=1e-6)
    if averages == 2:
        cfg["sequence"]["NEX"] = 1
        with pytest.raises(ValueError, match="trajectory.*NEX=1"):
            simulate_cartesian(path, obj, 1., fov, n, cfg)


@pytest.mark.parametrize("invalid", [0, -1, 1.5, True])
def test_invalid_nex_rejected_by_export_and_scan_time(invalid):
    cfg = analytic.load_config()
    cfg["sequence"]["NEX"] = invalid
    with pytest.raises(ValueError, match="NEX must be a positive integer"):
        build_gre(45, 240, 16, cfg)
    with pytest.raises(ValueError, match="NEX must be a positive integer"):
        analytic.scan_time(100, 16, invalid)
