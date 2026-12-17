"""Validate full proposal outputs and the original archive without regenerating it."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

import audit
from reference import inverse_dft, signal, vfa


OUT = audit.OUT/"post_implementation"
ANGLES = (5,10,20,30,45,60,90)
PROTOCOLS = {(240,64),(240,128),(240,256),(180,128),(300,128)}


def verify(run, output=OUT):
    root = output/run
    manifest = json.loads((root/"run_manifest.json").read_text(encoding="utf-8"))
    cfg = manifest["configuration"]
    assert manifest["phantom"]["kind"] == ("shepp_logan" if run == "shepp_logan" else "mrzero")
    assert manifest["phantom"]["properties"] == ("native" if run == "native" else "table2")
    acquisitions = manifest["acquisitions"]
    assert len(acquisitions) == 11
    for row in acquisitions:
        assert row["nominal_te_ms"] == 10. and abs(row["measured_te_ms"]-10) <= .00500001
        assert abs(row["measured_tr_ms"]-100) < 1e-8
        assert row["rf_spoil_increment_deg"] == 117 and row["NEX"] == 1
        if output != OUT:
            measured = audit.sequence.measure_acquisition(root/"seq"/row["file"], cfg)
            assert row["rf_spoil_validation"] == measured["rf_spoil_validation"] == "passed"
            assert row["configured_rf_spoil_increment_deg"] == measured["configured_rf_spoil_increment_deg"] == 117
            assert abs(row["measured_rf_spoil_increment_deg"]-measured["measured_rf_spoil_increment_deg"]) < 1e-10
        assert abs(row["gradient_spoiler_cycles_per_pixel"]-2) < 2e-5
        assert abs(row["adc_duration_ms"]-2.56) < 1e-8

    s1 = root/"scenario1"
    observed = {(r["tissue"],float(r["flip_deg"])): r for r in audit.read_csv(s1/"signals.csv")}
    fits = {r["tissue"]:r for r in audit.read_csv(s1/"vfa_t1.csv")}
    contrast = audit.read_csv(s1/"contrast.csv")
    assert len(observed) == 21 and len(contrast) == 7 and len(fits) == 3
    with np.load(s1/"images.npz") as data:
        assert tuple(data["angles_deg"]) == ANGLES
        assert data["kspace"].shape == (7,128,128) and np.iscomplexobj(data["kspace"])
        means = {}
        for name, tissue in cfg["tissues"].items():
            assert data[name].sum() > 0
            means[name] = np.array([abs(inverse_dft(k))[data[name]].mean() for k in data["kspace"]])
            for angle, value in zip(ANGLES,means[name],strict=True):
                row = observed[name,angle]
                np.testing.assert_allclose([float(row["simulated"]),float(row["analytical"])],
                                           [value,signal(tissue,angle,100,10)],atol=1e-12)
            fitted = vfa(means[name],ANGLES,100)[0]
            np.testing.assert_allclose(fitted,float(fits[name]["fitted_t1_ms"]),rtol=1e-10)
            np.testing.assert_allclose(fitted/tissue["T1"]-1,float(fits[name]["relative_error"]),atol=1e-10)
            np.testing.assert_allclose(np.rad2deg(np.arccos(np.exp(-100/tissue["T1"]))),
                                       float(fits[name]["analytical_ernst_deg"]))
    expected_diff = means["WM"]-means["GM"]
    np.testing.assert_allclose(expected_diff,[float(r["difference"]) for r in contrast],atol=1e-12)
    np.testing.assert_allclose(expected_diff/(means["WM"]+means["GM"]),
                               [float(r["relative_contrast"]) for r in contrast],atol=1e-12)

    s2 = root/"scenario2"
    protocols = {(float(r["fov_mm"]),int(r["matrix"])):r for r in audit.read_csv(s2/"protocols.csv")}
    assert set(protocols) == PROTOCOLS
    lesions = audit.read_csv(s2/"lesion_recovery.csv")
    assert len(lesions) == 15
    intrinsic = signal(cfg["lesions"],45,100,10)/signal(cfg["tissues"]["WM"],45,100,10)-1
    for (fov,n), row in protocols.items():
        assert float(row["flip_deg"]) == 45
        np.testing.assert_allclose([float(row[key]) for key in ("pixel_mm","dk_per_mm","kmax_per_mm","scan_s")],
                                   [fov/n,1/fov,n/(2*fov),.1*n])
        phase = manifest["phantom"]["phase_support_mm"]
        assert (row["phase_wrap"] == "True") == (phase[0] < -fov/2 or phase[1] > fov/2)
        with np.load(s2/f"gre_fa45_fov{fov:g}_N{n}.npz") as data:
            assert data["kspace"].shape == (n,n) and np.iscomplexobj(data["kspace"])
            np.testing.assert_allclose(abs(inverse_dft(data["kspace"])),data["magnitude"],atol=1e-12)
            np.testing.assert_array_equal(data["magnitude"]-data["healthy_magnitude"],data["difference"])
        rows = [r for r in lesions if (float(r["fov_mm"]),int(r["matrix"])) == (fov,n)]
        assert {float(r["lesion_mm"]) for r in rows} == {1.,2.,3.}
        for r in rows:
            measured = float(r["lesion_signal"])/float(r["background_signal"])-1
            np.testing.assert_allclose([float(r["true_contrast"]),float(r["contrast_recovery"])],
                                       [intrinsic,measured/intrinsic])

    images = sorted(root.rglob("*.png"))
    assert len(images) == 29
    for path in images:
        with Image.open(path) as image:
            image.verify()
    return dict(phantom=manifest["phantom"], WM_GM_CSF_fitted_ms={
        name:float(row["fitted_t1_ms"]) for name,row in fits.items()}, intrinsic_lesion_contrast=intrinsic,
        phase_wrap_fov_mm=sorted({fov for (fov,_),r in protocols.items() if r["phase_wrap"]=="True"}),
        acquisitions=len(acquisitions), plots=len(images), lesion_measurements=len(lesions))


def verify_baseline_archive(output=OUT):
    initial = json.loads((audit.OUT/"followup/archived_sha256.json").read_text(encoding="utf-8"))
    assert all(audit.digest(audit.ROOT/path)==digest for path,digest in initial.items())
    original, baseline = audit.ROOT/"results", output/"baseline"
    seqs = list((original/"seq").glob("*.seq"))
    assert len(seqs)==11
    for p in seqs:
        assert p.read_bytes()==(baseline/"seq"/p.name).read_bytes(), p.name
    compared = {}
    for scenario in ("scenario1","scenario2"):
        files = [p for p in (original/scenario).iterdir() if p.suffix in (".csv",".npz")]
        for p in files:
            reproduced = baseline/scenario/p.name
            if p.suffix == ".csv":
                assert p.read_bytes()==reproduced.read_bytes(), p.name
            else:
                with np.load(p) as old, np.load(reproduced) as new:
                    assert old.files == new.files
                    for field in old.files:
                        assert old[field].dtype == new[field].dtype, (p.name,field)
                        assert old[field].shape == new[field].shape, (p.name,field)
                        assert old[field].tobytes() == new[field].tobytes(), (p.name,field)
        compared[scenario] = len(files)
    return dict(protected_files=len(initial), byte_identical_pulseq=len(seqs),
                identical_tables_and_arrays=compared)


def verify_csf_diagnostics():
    folder = OUT/"csf_diagnostics"
    rows = audit.read_csv(folder/"roi_preparation.csv")
    summary = json.loads((folder/"summary.json").read_text(encoding="utf-8"))
    controls = [(0,0),*(tuple(case) for case in summary["controls"])]
    assert len(rows) == len(ANGLES)*len(controls)
    signal = {}
    for angle in ANGLES:
        selected = [r for r in rows if float(r["angle_deg"]) == angle]
        assert [(int(r["extra_dummies"]),int(r["rf_cycle_start"])) for r in selected] == controls
        values = np.array([float(r["csf_roi"]) for r in selected])
        np.testing.assert_allclose(values/values[0]-1,
                                   [float(r["roi_change_from_baseline"]) for r in selected],atol=1e-13)
        signal[angle] = values
    changes = np.array(list(signal.values()))
    np.testing.assert_allclose(summary["max_relative_extra_cycle_change"],
                               np.max(abs(changes[:,2]/changes[:,1]-1)))
    np.testing.assert_allclose(summary["max_relative_single_step_rf_cycle_change"],
                               np.max(abs(changes[:,3]/changes[:,2]-1)))
    echoes = audit.read_csv(folder/"coherent_slab_echoes.csv")
    assert [int(row["angle_deg"]) for row in echoes] == [60,90]
    assert max(abs(float(r["rel_difference"])) for r in echoes) < .002
    return {**summary,"measurements":len(rows)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-dir", type=Path, default=OUT)
    output = parser.parse_args().runs_dir.resolve()
    check = {run: verify(run, output) for run in ("baseline","shepp_logan","native")}
    check["archive"] = verify_baseline_archive(output)
    check["csf_diagnostics"] = verify_csf_diagnostics()
    (output/"full_run_validation.json").write_text(json.dumps(check,indent=2)+"\n", encoding="utf-8")
    print(json.dumps(check,indent=2))
