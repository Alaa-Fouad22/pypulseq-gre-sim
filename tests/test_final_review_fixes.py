"""Reproduce the fallback and serialized RF defects found in final review."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pypulseq as pp
import pytest
from scipy.io import savemat

import analytic
import phantom
from sequence import measure_acquisition
from simulate import export_sequence


SOURCE = Path(__file__).parent/"fixtures/numerical_brain_cropped.mat"


@pytest.mark.parametrize("payload", [None, b"", b"plain text", 127, 128, 180, 500, "valid"],
                         ids=["missing", "empty", "text", "127", "128", "180", "500", "valid"])
def test_malformed_mat_fallback_and_native_error(payload, tmp_path, caplog):
    cfg = analytic.load_config()
    path = tmp_path/"brain.mat"
    if payload == "valid":
        path = SOURCE
    elif isinstance(payload, int):
        path.write_bytes(SOURCE.read_bytes()[:payload])
    elif payload is not None:
        path.write_bytes(payload)
    cfg["phantom"]["source_file"] = str(path)
    baseline = phantom.load_brain(cfg)
    native = analytic.load_config("configs/mrzero_native.yaml")
    native["phantom"]["source_file"] = str(path)
    if payload == "valid":
        assert baseline.provenance["kind"] == "mrzero"
        assert baseline.provenance["sha256"] == (
            "f32dcc37838e973caae1fc75deb0a803f4bee2bff29fb12589ae0ef5ec63f381")
        assert baseline.provenance["sha256"] == sha256(SOURCE.read_bytes()).hexdigest()
        assert phantom.load_brain(native).provenance["properties"] == "native"
        assert "fallback activated" not in caplog.text
    else:
        assert baseline.provenance["kind"] == "shepp_logan"
        reason = baseline.provenance["fallback_reason"]
        assert f"Cannot read cropped_brain from {path}" in reason
        assert reason in caplog.text
        with pytest.raises(phantom.PhantomInputError) as caught:
            phantom.load_brain(native)
        assert str(caught.value) == reason
        assert str(caught.value.__cause__) in reason


def test_an_unrelated_loader_type_error_is_not_hidden(monkeypatch):
    def broken_loader(path):
        raise TypeError("invalid internal argument")

    monkeypatch.setattr(phantom, "loadmat", broken_loader)
    cfg = analytic.load_config()
    cfg["phantom"]["source_file"] = str(SOURCE)
    with pytest.raises(TypeError, match="invalid internal argument"):
        phantom.load_study_brains(cfg)


def test_edge_only_wm_falls_back_before_scenario2(tmp_path, caplog):
    maps = np.zeros((141,161,5), dtype=np.float64)
    for roi, t1, t2 in [
        ((slice(50,90), slice(8,28)), .832, .080),
        ((slice(24,62), slice(55,95)), 1.331, .110),
        ((slice(75,115), slice(70,110)), 4.3, 1.886),
    ]:
        maps[roi] = [1., t1, t2, 0., 1.]
    source = tmp_path/"edge_wm.mat"
    savemat(source, {"cropped_brain": maps})
    cfg = analytic.load_config()
    cfg["phantom"]["source_file"] = str(source)
    assert phantom.load_brain(cfg).provenance["kind"] == "mrzero"

    brain, lesioned = phantom.load_study_brains(cfg)
    assert brain.provenance["kind"] == "shepp_logan"
    assert "No interior WM location for the 3 mm lesion" in caplog.text
    assert brain.provenance["fallback_reason"] in caplog.text
    assert [lesion.diameter_mm for lesion in lesioned.lesions] == [1, 2, 3]
    assert brain.mask("WM")[brain.labels != lesioned.labels].all()
    centers = np.array([(lesion.x_mm, lesion.y_mm) for lesion in lesioned.lesions])
    distances = np.linalg.norm(centers[:, None] - centers, axis=2)
    assert np.min(distances[np.triu_indices(3, 1)]) >= cfg["lesions"]["min_separation_mm"]
    radii = np.array([lesion.diameter_mm / 2 for lesion in lesioned.lesions])
    assert np.all(np.abs(centers) + radii[:, None] < 90)

    cfg["phantom"]["allow_fallback"] = False
    with pytest.raises(phantom.PhantomInputError, match="No interior WM location"):
        phantom.load_study_brains(cfg)


def test_integrated_eligibility_preserves_valid_baseline_geometry(caplog):
    cfg = analytic.load_config()
    cfg["phantom"]["source_file"] = str(SOURCE)
    brain, lesioned = phantom.load_study_brains(cfg)
    assert brain.provenance["kind"] == "mrzero"
    assert "fallback activated" not in caplog.text
    assert [(item.diameter_mm,item.x_mm,item.y_mm) for item in lesioned.lesions] == [
        (1,35,65.25), (2,28.75,8.75), (3,-25,14.25)]
    np.testing.assert_array_equal(lesioned.labels,phantom.insert_lesions(brain,cfg).labels)


@pytest.mark.parametrize("increment", [117.0, 169.0])
def test_rf_increment_measured_from_serialized_phase_train(increment, tmp_path):
    cfg = analytic.load_config()
    cfg["output"]["dir"] = tmp_path
    cfg["sequence"]["rf_spoil_increment"] = increment
    path = export_sequence(cfg, 45, 240, 64)
    row = measure_acquisition(path,cfg)
    assert row["configured_rf_spoil_increment_deg"] == increment
    assert row["measured_rf_spoil_increment_deg"] == pytest.approx(increment,abs=1e-5)
    assert row["rf_spoil_validation"] == "passed"


def test_rejects_rf_increment_mismatch(tmp_path):
    cfg = analytic.load_config()
    cfg["output"]["dir"] = tmp_path
    path = export_sequence(cfg,45,240,64)
    cfg["sequence"]["rf_spoil_increment"] = 169
    with pytest.raises(ValueError, match=r"RF spoiling mismatch .*configured 169.*measured 117"):
        measure_acquisition(path,cfg)


@pytest.mark.parametrize(("section", "error"), [
    ("[ADC]", "ADC receiver phase does not match"),
    ("[RF]", "do not follow a quadratic phase train"),
])
def test_rejects_corrupted_serialized_phase(tmp_path, section, error):
    cfg = analytic.load_config()
    cfg["output"]["dir"] = tmp_path
    path = export_sequence(cfg,45,240,64)
    lines = path.read_text().splitlines()
    index = lines.index(section) + 1
    fields = lines[index].split()
    fields[-2] = f"{float(fields[-2]) + .01:.6f}"
    lines[index] = " ".join(fields)
    path.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match=error):
        measure_acquisition(path,cfg)


def test_accepts_pulseq_rounding_in_rf_measurement(tmp_path):
    cfg = analytic.load_config()
    cfg["output"]["dir"] = tmp_path
    path = export_sequence(cfg,5,240,128)
    sequence = pp.Sequence()
    sequence.read(str(path))
    phases = [event.rf.phase_offset for event in
              (sequence.get_block(index) for index in sequence.block_events) if event.rf is not None]
    errors = np.angle(np.exp(1j * (np.diff(phases,n=2) - np.deg2rad(117))))
    assert 1e-6 < np.max(abs(errors)) < 2.01e-5
    assert measure_acquisition(path,cfg)["rf_spoil_validation"] == "passed"
