"""Targeted regression checks for the proposal implementation."""
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import analytic
import phantom
from recon import reconstruct, tissue_weights
from sequence import build_gre, measure_acquisition
from simulate import export_sequence, simulate_brain, t2dash_seconds

SOURCE = ROOT/"tests/fixtures/numerical_brain_cropped.mat"


@pytest.fixture(scope="module")
def config_brains():
    configs = [analytic.load_config(path) for path in (
        ROOT/"config.yaml", ROOT/"configs/shepp_logan.yaml", ROOT/"configs/mrzero_native.yaml")]
    for cfg in configs:
        cfg["phantom"]["source_file"] = str(SOURCE)
    return [(cfg, phantom.load_brain(cfg)) for cfg in configs]


def test_mrzero_default_and_native_class_properties(config_brains):
    (base, brain), (synthetic, alternative), (native, materials) = config_brains
    assert brain.provenance["kind"] == "mrzero" and brain.provenance["properties"] == "table2"
    assert "fallback_reason" not in brain.provenance
    assert alternative.provenance["kind"] == "shepp_logan"
    assert materials.provenance["properties"] == "native"
    assert len({c["output"]["dir"] for c in (base,synthetic,native)}) == 3
    for brain_mode, suffix in ((alternative, "shepp_logan"), (materials, "mrzero_native")):
        assert Path(phantom.effective_config(base, brain_mode)["output"]["dir"]) == Path("results")/suffix
    np.testing.assert_array_equal(brain.labels, materials.labels)
    assert brain.tissues == base["tissues"] and materials.tissues != brain.tissues
    raw = phantom.read_mrzero_maps(SOURCE)
    assert phantom.MAT_CHANNEL_UNITS == {"PD":"relative","T1":"s","T2":"s","B0":"Hz","B1":"relative"}
    assert all(a.shape == (161,141) for a in raw.values())
    assert raw["B0"].max() > 10 and raw["B1"].max() < 2
    np.testing.assert_allclose([materials.tissues[n]["T1"] for n in ("WM","GM","CSF")],
                               [842.5267935, 1477.3757458, 3804.3649197], rtol=1e-8)
    for tissue in materials.tissues.values():
        prime = t2dash_seconds(tissue)
        assert prime == pytest.approx(.030)
        assert tissue["T2s"] == pytest.approx(1000 / (1000/tissue["T2"] + 1/prime))
    assert phantom.load_brain(native).tissues == materials.tissues


@pytest.mark.parametrize("cause", ["unavailable", "resolution", "invalid_mat"])
def test_automatic_fallback_is_logged_and_isolated(cause, tmp_path, caplog, config_brains):
    cfg = analytic.load_config(ROOT/"config.yaml")
    cfg["output"]["dir"] = tmp_path
    cfg["phantom"]["source_file"] = str(SOURCE)
    if cause == "unavailable":
        cfg["phantom"]["source_file"] = str(tmp_path/"missing.mat")
    elif cause == "resolution":
        cfg["phantom"]["spacing_mm"] = .5
    else:
        invalid = tmp_path/"bad.mat"
        invalid.write_bytes(b"not a MAT file")
        cfg["phantom"]["source_file"] = str(invalid)
    brain = phantom.load_brain(cfg)
    assert "Shepp" in caplog.text and brain.provenance["fallback_reason"]
    assert brain.provenance["kind"] == "shepp_logan"
    np.testing.assert_array_equal(brain.labels, config_brains[1][1].labels)
    effective = phantom.effective_config(cfg, brain)
    assert Path(effective["output"]["dir"]) == tmp_path/"shepp_logan_fallback"
    assert effective == phantom.effective_config(effective, brain)
    cfg["phantom"]["properties"] = "native"
    with pytest.raises(phantom.PhantomInputError):
        phantom.load_brain(cfg)


@pytest.mark.parametrize("index", [0, 1, 2])
def test_phantom_geometry_rois_lesions_and_mrzero_smoke(index, config_brains, tmp_path, monkeypatch):
    import simulate

    cfg, brain = config_brains[index]
    cfg = phantom.effective_config({**cfg, "output": {"dir": tmp_path}}, brain)
    assert brain.labels.shape == (960,960) and brain.spacing_mm == .25
    assert np.ptp(brain.axis) + brain.spacing_mm == 240.
    for name in brain.tissues:
        assert (tissue_weights(brain.mask(name),brain.axis,240,128) >= .90).any()
    disks = phantom.insert_lesions(brain,cfg)
    assert [item.diameter_mm for item in disks.lesions] == [1,2,3]
    y, x = np.meshgrid(brain.axis, brain.axis, indexing="ij")
    for lesion in disks.lesions:
        mask = np.hypot(x-lesion.x_mm,y-lesion.y_mm) <= lesion.diameter_mm/2
        assert brain.mask("WM")[mask].all() and (disks.labels[mask] == lesion.label).all()
    original = simulate._encode_tissue
    used = []

    def capture(seq, tissue, *args):
        used.append(tissue)
        return original(seq, tissue, *args)

    monkeypatch.setattr(simulate,"_encode_tissue",capture)
    k = simulate_brain(export_sequence(cfg,45,240,16),brain,240,16,cfg)
    assert np.iscomplexobj(k) and np.isfinite(k).all() and abs(reconstruct(k)).max() > 0
    assert used == list(cfg["tissues"].values())
    for name, material in zip(cfg["tissues"],used,strict=True):
        assert analytic.tissue_signal(cfg["tissues"][name],45,100,10) == analytic.tissue_signal(
            material,45,100,10)


@pytest.mark.parametrize("n,fov", [(64,240),(128,240),(256,240),(128,180),(128,300)])
def test_measured_echo_adc_bandwidth_gradient_and_spoiler(n, fov, tmp_path):
    cfg = analytic.load_config(ROOT/"config.yaml")
    cfg["output"]["dir"] = tmp_path
    path = export_sequence(cfg,45,fov,n)
    row = measure_acquisition(path,cfg)
    assert row["measured_tr_ms"] == pytest.approx(100.)
    assert row["nominal_te_ms"] == 10.
    assert row["measured_te_ms"] == pytest.approx(9.995 if n == 256 else 10.)
    assert row["te_tolerance_us"] == pytest.approx(5.)
    assert row["adc_duration_ms"] == pytest.approx(2.56)
    assert row["adc_dwell_us"] == pytest.approx(2560/n)
    assert row["readout_bandwidth_hz"] == pytest.approx(n/.00256)
    assert row["readout_gradient_mtm"] == pytest.approx(
        analytic.readout_gradient(n/.00256, fov), rel=5e-6)
    assert row["gradient_spoiler_cycles_per_pixel"] == pytest.approx(2., rel=5e-6)
    assert row["gradient_spoiler_cycles_per_mm"] == pytest.approx(2*n/fov,rel=5e-6)
    assert row["rf_spoil_increment_deg"] == 117 and row["adc_lines"] == n and row["NEX"] == 1
    assert row["nominal_scan_s"] == pytest.approx(n*.1)
    cfg["sequence"]["TE"] -= .02
    with pytest.raises(ValueError, match="outside tolerance"):
        measure_acquisition(path,cfg)


def test_rf_phase_shift_diagnostic_preserves_quadratic_phase_and_timing():
    cfg = analytic.load_config(ROOT/"config.yaml")
    seq = build_gre(60,240,16,cfg,n_dummy=4,rf_cycle_start=1)
    phase = []
    for block_id in seq.block_events:
        block = seq.get_block(block_id)
        if block.rf is not None:
            phase.append(block.rf.phase_offset)
        if block.adc is not None:
            assert block.adc.phase_offset == phase[-1]
    idx = np.arange(1,21)
    np.testing.assert_allclose(np.exp(1j*np.array(phase)),
                               np.exp(1j*np.deg2rad(117*idx*(idx+1)/2)), atol=1e-12)
    assert seq.duration()[0] == pytest.approx(2.)


def test_manifest_records_resolved_acquisition_and_materials(config_brains, tmp_path):
    import json
    from run_project import _write_manifest

    source, brain = config_brains[2]
    cfg = phantom.effective_config({**source, "output": {"dir": tmp_path},
                                  "scenario1": {"flip_angles": [45], "FOV": 240, "matrix": 16}}, brain)
    export_sequence(cfg,45,240,16)
    _write_manifest(tmp_path,cfg,brain,{"angle_deg":45,"protocols":[]})
    data = json.loads((tmp_path/"run_manifest.json").read_text(encoding="utf-8"))
    assert data["configuration"]["tissues"] == brain.tissues
    assert data["phantom"]["t2prime_provenance"] and data["phantom"]["grid_shape"] == [960,960]
    assert [r["diameter_mm"] for r in data["lesions"]] == [1.,2.,3.]
    assert data["acquisitions"][0]["measured_te_ms"] == pytest.approx(10.)
    assert data["software"]["MRzeroCore"]


def test_scenario2_displays_common_window_and_signed_differences(tmp_path, monkeypatch):
    from matplotlib.axes import Axes
    from scenario2 import _plots

    recorded = []
    imshow = Axes.imshow

    def observe(self, data, **kwargs):
        recorded.append((data, kwargs))
        return imshow(self, data, **kwargs)

    monkeypatch.setattr(Axes, "imshow", observe)
    first = np.ones((4,4))
    last = np.full((4,4),2.)
    panels = [(dict(experiment="A",matrix=4,fov_mm=4,pixel_mm=1,phase_wrap=False),
               image, image.astype(complex), image-1.5) for image in (first,last)]
    _plots(tmp_path,panels,[phantom.Lesion(4,1.,0.,0.)])
    magnitude = [opts for _,opts in recorded if opts["cmap"]=="gray"]
    assert all(opts["vmin"]==0 and opts["vmax"]==2 for opts in magnitude)
    differences = [(data,opts) for data,opts in recorded if opts["cmap"]=="RdBu_r"]
    np.testing.assert_array_equal(differences[0][0],first-1.5)
    np.testing.assert_array_equal(differences[1][0],last-1.5)
    assert all(opts["vmin"]==-.5 and opts["vmax"]==.5 for _,opts in differences)
