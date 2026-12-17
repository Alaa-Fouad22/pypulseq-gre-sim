"""Record NEX acquisition counts and scaling against raw MRzero passes."""
import json

import MRzeroCore as mr0
import numpy as np
import torch

import audit
import reference as ref
from simulate import export_sequence, simulate_cartesian


def measure(averages):
    n, fov, angle = 16, 64, 45
    cfg = audit.configuration(audit.OUT / "followup" / f"nex{averages}")
    cfg["sequence"]["NEX"] = averages
    path = export_sequence(cfg, angle, fov, n)
    pp, groups, total = audit.exported_timeline(path)
    dummies = int(pp.get_definition("Dummies"))
    adc_events = [block.adc for group in groups for _, block in group if block.adc is not None]
    assert len(adc_events) == averages * n and sum(a.num_samples for a in adc_events) == averages * n**2
    tr_gap = np.diff([group[0][0] for group in groups])
    np.testing.assert_allclose(tr_gap,.1,rtol=0,atol=1e-12)
    seq = mr0.Sequence.import_file(str(path))
    tissue = cfg["tissues"]["WM"]
    settings = cfg["simulation"]
    slab = audit.mr_phantom(tissue,[[0.,0.,0.]],[.064,.064,.001])
    data = slab.build()
    graph = mr0.compute_graph(seq,data,settings["max_states"],settings["min_state_magnitude"])
    threshold = settings["signal_threshold"]
    raw = mr0.execute_graph(graph,seq,data,threshold,threshold,print_progress=False).numpy()
    passes = raw.reshape(averages,n,n)
    expected = sum(passes)/averages
    actual = simulate_cartesian(path,slab,fov**2,fov,n,cfg)
    np.testing.assert_allclose(expected,actual,rtol=1e-6,atol=1e-9)
    return dict(nex=averages, n=n, dummies=dummies, acquired_lines=len(adc_events),
                adc_samples=raw.size, nominal_scan_s=audit.analytic.scan_time(100,n,averages),
                total_s=total, rf_spacing_min_ms=tr_gap.min()*1000, rf_spacing_max_ms=tr_gap.max()*1000,
                raw_center_abs=[float(x) for x in abs(passes[:,n//2,n//2])],
                averaged_center_abs=float(abs(actual[n//2,n//2])),
                image_mean_abs=float(abs(ref.inverse_dft(actual)).mean()),
                primary_ideal_signal=ref.signal(tissue,angle,100,10),
                max_complex_mean_error=float(abs(expected-actual).max()))


def archives():
    root = audit.OUT / "followup"
    initial = json.loads((root / "archived_sha256.json").read_text(encoding="utf-8"))
    untouched = all(audit.digest(audit.ROOT / name) == expected for name,expected in initial.items())
    assert untouched
    saved = audit.ROOT / "results"
    rerun = root / "baseline"
    sequences = sorted((saved/"seq").glob("*.seq"))
    assert len(sequences) == 11
    assert all(file.read_bytes() == (rerun/"seq"/file.name).read_bytes() for file in sequences)
    counts = {}
    for experiment in ("scenario1","scenario2"):
        files = [p for p in (saved/experiment).iterdir() if p.suffix in (".npz",".csv")]
        for file in files:
            counterpart = rerun/experiment/file.name
            if file.suffix == ".csv":
                assert file.read_bytes() == counterpart.read_bytes(),file
            else:
                with np.load(file) as original, np.load(counterpart) as fresh:
                    assert original.files == fresh.files
                    for key in original.files:
                        np.testing.assert_array_equal(original[key],fresh[key],err_msg=str(file))
        counts[experiment] = len(files)
    audit.save_json("followup/archive_comparison.json",dict(
        archived_files_unchanged=len(initial), byte_identical_sequence_files=len(sequences),
        identical_study_tables_and_arrays=counts))


if __name__ == "__main__":
    torch.set_num_threads(4)
    audit.save_json("followup/nex_measurements.json",[measure(i) for i in (1,2)])
    archives()
