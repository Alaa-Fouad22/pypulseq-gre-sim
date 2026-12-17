"""Independent regression checks using freshly acquired temporary data."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import audit
import reference as ref


SOURCE = audit.ROOT/"tests/fixtures/numerical_brain_cropped.mat"


@pytest.fixture(scope="module")
def smoke_data(tmp_path_factory):
    folder = tmp_path_factory.mktemp("independent_smoke")
    audit.smoke(folder, SOURCE)
    return folder


@pytest.fixture(scope="module")
def study_data(tmp_path_factory):
    import scenario1
    import scenario2

    folder = tmp_path_factory.mktemp("independent_studies")
    cfg = audit.configuration(folder)
    cfg["phantom"]["source_file"] = str(SOURCE)
    brain, lesioned = audit.phantom.load_study_brains(cfg)
    first = scenario1.main(cfg, brain)
    scenario2.main(cfg, angle=first["best_flip_deg"], brain=brain, lesioned=lesioned)
    return folder, brain, lesioned


@pytest.mark.parametrize("name",["WM","GM","CSF"])
def test_analytical_recurrence_and_independent_vfa(name):
    material = audit.configuration()["tissues"][name]
    generated = [ref.signal(material,a,100,10) for a in audit.ANGLES]
    np.testing.assert_allclose(generated, audit.analytic.tissue_signal(
        material,np.array(audit.ANGLES),100,10),atol=1e-13)
    assert ref.vfa(generated,audit.ANGLES,100)[0] == pytest.approx(material["T1"],rel=1e-10)


@pytest.mark.parametrize("angle,fov,matrix",audit.SETTINGS)
def test_serialized_waveforms_rf_te_tr_and_kspace(angle,fov,matrix,tmp_path):
    cfg = audit.configuration(tmp_path)
    path = audit.simulate.export_sequence(cfg,angle,fov,matrix)
    result = audit.check_export(path,angle,fov,matrix,cfg)
    assert result["amplitude_pass"] and result["slew_pass"]


def test_phantom_material_assignment_and_derived_t2star(tmp_path):
    cfg = audit.configuration(tmp_path)
    brain = audit.prepare_brain(cfg, SOURCE)
    audit.check_phantom(cfg,brain,source=SOURCE,output=tmp_path)


def test_uniform_mrzero_signal_and_fourier_normalization(smoke_data):
    with np.load(smoke_data/"smoke_acquisitions.npz") as sample:
        actual = sample["uniform_kspace"]
        image = abs(ref.inverse_dft(actual))
        target = sample["uniform_reference"]
    assert image.mean() == pytest.approx(target,rel=.02)
    assert image.std()/image.mean() < .001


def test_off_axis_complex_image_and_mrzero_orientation(smoke_data):
    audit.check_reconstruction(smoke_data)


def test_independent_roi_vfa_and_mrzero_signal_dimensions(study_data):
    folder, brain, _ = study_data
    path = folder/"scenario1/images.npz"
    expected = {r["tissue"]:r for r in audit.read_csv(path.with_name("vfa_t1.csv"))}
    with np.load(path) as sample:
        assert sample["kspace"].shape == (7,128,128)
        assert np.iscomplexobj(sample["kspace"])
        angles = sample["angles_deg"]
        for name in ("WM","GM","CSF"):
            roi = ref.area_overlap(brain.mask(name),brain.axis,240,128) >= .9
            np.testing.assert_array_equal(roi,sample[name])
            signals = sample["magnitude"][:,roi].mean(axis=1)
            assert ref.vfa(signals,angles,100)[0] == pytest.approx(float(expected[name]["fitted_t1_ms"]))
        wm = sample["magnitude"][:,sample["WM"]].mean(axis=1)
        gm = sample["magnitude"][:,sample["GM"]].mean(axis=1)
    assert angles[abs(wm-gm).argmax()] == 45


@pytest.mark.parametrize("fov,n",[(240,64),(240,128),(240,256),(180,128),(300,128)])
def test_scenario2_dimensions_magnitude_and_recovery(fov,n,study_data):
    folder, _, lesioned = study_data
    folder = folder/"scenario2"
    with np.load(folder/f"gre_fa45_fov{fov}_N{n}.npz") as sample:
        assert sample["kspace"].shape == (n,n)
        image = abs(ref.inverse_dft(sample["kspace"]))
        np.testing.assert_allclose(image,sample["magnitude"],atol=1e-12)
        healthy = sample["healthy_magnitude"]
    matching = [r for r in audit.read_csv(folder/"lesion_recovery.csv")
                if float(r["fov_mm"])==fov and int(r["matrix"])==n]
    assert [float(r["lesion_mm"]) for r in matching] == [1,2,3]
    recovery = []
    for r in matching:
        diameter = float(r["lesion_mm"])
        assert float(r["diameter_pixels"]) == pytest.approx(diameter*n/fov)
        lesion = next(item for item in lesioned.lesions if item.diameter_mm == diameter)
        x, y = lesioned.axis[None,:], lesioned.axis[:,None]
        disk = (lesioned.labels == lesion.label) & (np.hypot(x-lesion.x_mm,y-lesion.y_mm) <= diameter/2)
        weights = ref.area_overlap(disk,lesioned.axis,fov,n)
        paired = (np.average(image,weights=weights)/np.average(healthy,weights=weights)-1)
        recovery.append(paired/float(r["true_contrast"]))
        assert recovery[-1] == pytest.approx(float(r["paired_contrast_recovery"]),abs=1e-12)
    assert recovery[-1] > recovery[0]
