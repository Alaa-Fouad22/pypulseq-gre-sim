"""Run read-only verification stages. All writes are relative to verification/."""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from importlib import import_module, metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.io import loadmat

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
sys.path.insert(0, str(ROOT))

import analytic
import phantom
import recon
import sequence
import simulate
import reference as ref

ANGLES = (5, 10, 20, 30, 45, 60, 90)
SETTINGS = [(a, 240, 128) for a in ANGLES] + [
    (45, 240, 64), (45, 240, 256), (45, 180, 128), (45, 300, 128)
]
SOURCE = ROOT / "results/phantom/numerical_brain_cropped.mat"
PULSE = ROOT / "results/seq"


def configuration(output=OUT / "reproduction"):
    cfg = analytic.load_config()
    cfg["output"]["dir"] = str(output)
    return cfg


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    paths = [ROOT / name for name in tracked if name]
    paths += sorted(file for file in (ROOT / "results").rglob("*") if file.is_file())
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}


def save_json(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def save_csv(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def inventory():
    save_json("original_sha256.json", manifest())
    modules = {
        "numpy": "numpy", "scipy": "scipy", "yaml": "PyYAML", "matplotlib": "matplotlib",
        "pypulseq": "pypulseq", "MRzeroCore": "MRzeroCore", "torch": "torch",
        "finufft": "finufft", "pytest": "pytest",
    }
    versions = {}
    for module, distribution in modules.items():
        import_module(module)
        versions[distribution] = metadata.version(distribution)
    for mod in ("analytic", "sequence", "phantom", "recon", "simulate", "study",
                "scenario1", "scenario2", "run_project"):
        import_module(mod)
    cfg = configuration()
    assert tuple(cfg["scenario1"]["flip_angles"]) == ANGLES
    assert [cfg["sequence"][x] for x in ("TR", "TE", "NEX")] == [100, 10, 1]
    assert cfg["scenario1"]["FOV"] == 240 and cfg["scenario1"]["matrix"] == 128
    assert cfg["scenario2"]["experiment_A"] == {"FOV": 240, "matrices": [64, 128, 256]}
    assert cfg["scenario2"]["experiment_B"] == {"matrix": 128, "FOVs": [180, 240, 300]}
    assert cfg["lesions"]["diameters_mm"] == [1, 2, 3]
    mat = loadmat(SOURCE)["cropped_brain"]
    assert np.isfinite(mat).all() and mat.shape == (141, 161, 5)
    result = {
        "python": sys.version, "executable": sys.executable, "versions": versions,
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip(),
        "source_shape": mat.shape, "source_sha256": digest(SOURCE),
        "source_native_spacing_mm_at_study_width": 240 / 161,
        "source_foreground_by_channel_min_max": [
            [float(np.min(channel[mat[..., 0] > 0])), float(np.max(channel[mat[..., 0] > 0]))]
            for channel in mat.transpose(2, 0, 1)
        ],
    }
    save_json("inventory.json", result)
    print(json.dumps(result, indent=2))


def check_analytic():
    cfg = configuration()
    tr, te = (cfg["sequence"][key] for key in ("TR", "TE"))
    rows = []
    max_signal_difference = 0.0
    results = {}
    for tissue_name, tissue in cfg["tissues"].items():
        results[tissue_name] = {}
        signals = []
        for angle in ANGLES:
            expected = ref.signal(tissue, angle, tr, te)
            obtained = float(analytic.tissue_signal(tissue, angle, tr, te))
            max_signal_difference = max(max_signal_difference, abs(obtained - expected))
            signals.append(expected)
            steady = ref.longitudinal(tissue["T1"], tr, angle, 5000)
            rel = np.abs(steady / steady[-1] - 1)
            dummies = int(np.flatnonzero(rel <= cfg["sequence"]["dummy_tolerance"])[0])
            assert dummies == analytic.dummy_scans(tissue["T1"], angle, tr)
            rows.append(dict(tissue=tissue_name, flip_deg=angle, independent_signal=expected,
                             project_signal=obtained, ideal_dummy_count=dummies,
                             first_acquired_mz_rel_error=rel[dummies]))
        peak = minimize_scalar(lambda a: -ref.signal(tissue, a, tr, te),
                               bounds=(0, 90), method="bounded").x
        independent_fit = ref.vfa(signals, ANGLES, tr)
        np.testing.assert_allclose(independent_fit, analytic.vfa_fit(signals, ANGLES, tr))
        assert abs(peak - analytic.ernst_angle(tissue["T1"], tr)) < 1e-4
        assert abs(independent_fit[0] - tissue["T1"]) < 1e-6
        results[tissue_name].update(ernst_deg=peak, vfa_t1_ms=independent_fit[0])
    assert max_signal_difference < 1e-13
    wm, gm = cfg["tissues"]["WM"], cfg["tissues"]["GM"]
    def contrast(angle):
        return ref.signal(wm, angle, tr, te) - ref.signal(gm, angle, tr, te)
    crossover = brentq(contrast, 5, 30)
    peak = minimize_scalar(lambda a: -abs(contrast(a)), bounds=(16, 90), method="bounded").x
    cur = analytic.contrast_curve(wm, gm, tr, te)
    assert abs(cur["optimum_deg"] - peak) < 0.05 and abs(cur["crossover_deg"] - crossover) < 0.01
    for i, angle in enumerate(cur["angles"][::75]):
        ws, gs = ref.signal(wm, angle, tr, te), ref.signal(gm, angle, tr, te)
        assert abs(cur["rel"][i * 75] - (ws - gs) / (ws + gs)) < 1e-12
    loss = ref.signal(cfg["lesions"], 45, tr, te) / ref.signal(wm, 45, tr, te) - 1
    assert abs(loss - analytic.lesion_contrast(cfg["lesions"], wm, 45, tr, te)["contrast"]) < 1e-12
    acq = []
    for fov, n in sorted({(f, m) for _, f, m in SETTINGS}):
        grid = np.fft.fftshift(np.fft.fftfreq(n, d=fov / n))
        pixel = 1 / (n * (grid[1] - grid[0]))
        bw = n / (cfg["sequence"]["readout_duration"] / 1000)
        grad = bw / (fov / 1000 * cfg["physics"]["gamma_bar"]) * 1000
        np.testing.assert_allclose(list(analytic.kspace_params(fov, n).values()),
                                   [grid[1] - grid[0], abs(grid[0]), pixel])
        assert abs(analytic.readout_gradient(bw, fov, cfg["physics"]["gamma_bar"]) - grad) < 1e-10
        assert abs(analytic.scan_time(tr, n) - tr / 1000 * n) < 1e-10
        assert abs(analytic.adc_duration(n, bw) - cfg["sequence"]["readout_duration"]) < 1e-14
        acq.append(dict(fov_mm=fov, matrix=n, dk_per_mm=grid[1] - grid[0], kmax_per_mm=-grid[0],
                        pixel_mm=pixel, bandwidth_hz=bw, readout_mt_m=grad, nominal_sec=tr/1000*n))
    save_csv("analytical_signals.csv", rows)
    save_csv("analytical_sampling.csv", acq)
    save_json("analytical_summary.json", {
        "max_signal_difference": max_signal_difference, "tissues": results,
        "contrast_crossover_deg": crossover, "contrast_maximum_deg": peak,
        "max_absolute_difference": contrast(peak), "intrinsic_lesion_contrast": loss,
    })


def trapezoid_area(grad, time):
    """Integrate an exported linear ramp, flat interval, and fall ramp in Hz/m."""
    t = np.maximum(0, np.asarray(time) - grad.delay)
    r, f, down = grad.rise_time, grad.flat_time, grad.fall_time
    up = np.minimum(t, r)
    plateau = np.clip(t - r, 0, f)
    fall = np.clip(t - r - f, 0, down)
    return grad.amplitude * (up**2 / (2*r) + plateau + fall - fall**2 / (2*down))


def exported_timeline(path):
    import pypulseq as pp

    seq = pp.Sequence()
    seq.read(str(path))
    tr_blocks = []
    time = 0.0
    for b in seq.block_events:
        event = seq.get_block(b)
        if event.rf is not None:
            tr_blocks.append([])
        tr_blocks[-1].append((time, event))
        time += event.block_duration
    return seq, tr_blocks, time


def adc_clock(tr_blocks, dummies, n):
    """ADC times relative to the center of the exported hard pulse."""
    echo = []
    for tr in tr_blocks[dummies:]:
        origin, rf_block = tr[0]
        rf = rf_block.rf
        center = origin + rf.delay + (rf.t[0] + rf.t[-1]) / 2
        start, block = next((t, b) for t, b in tr if b.adc is not None)
        adc = block.adc
        echo.append(start - center + adc.delay + (np.arange(n)+0.5)*adc.dwell)
    return np.asarray(echo)


def check_export(path, angle, fov, n, cfg, plots=False):
    import MRzeroCore as mr0

    seq, trs, duration = exported_timeline(path)
    dummies = int(seq.get_definition("Dummies"))
    assert seq.check_timing()[0]
    assert int(seq.get_definition("FlipAngle")) == angle
    np.testing.assert_allclose(seq.get_definition("FOV")[:2], [fov/1000]*2)
    assert list(seq.get_definition("Matrix")) == [n, n, 1]
    assert len(trs) == n + dummies and abs(duration - len(trs)*0.1) < 1e-8
    longitudinal_errors = []
    needed = []
    for material in cfg["tissues"].values():
        mz = ref.longitudinal(material["T1"], 100, angle, 1500)
        err = np.abs(mz/mz[-1]-1)
        longitudinal_errors.append(err[dummies])
        needed.append(int(np.flatnonzero(err <= cfg["sequence"]["dummy_tolerance"])[0]))
    assert dummies == max(needed)
    assert abs(seq.get_definition("TR") - .1) < 1e-12 and abs(seq.get_definition("TE") - .01) < 1e-12
    dly = adc_clock(trs, dummies, n)
    assert np.max(np.abs(dly[:, n//2] - .01)) <= 5.001e-6
    gamma = cfg["physics"]["gamma_bar"]
    grid = (np.arange(n) - n//2) / (fov/1000)
    axes = []
    slew, amplitude = 0.0, 0.0
    vector_slew, vector_amplitude = 0.0, 0.0
    tr_centers = []
    spoiler = []
    bw = None
    for i, tr in enumerate(trs):
        origin, rf_block = tr[0]
        rf = rf_block.rf
        tr_centers.append(origin + rf.delay + (rf.t[0] + rf.t[-1])/2)
        assert len(tr) == 5 and all(getattr(rf_block, "g"+a) is None for a in "xyz")
        assert np.ptp(np.abs(rf.signal)) < 1e-9
        assert abs(np.trapezoid(np.abs(rf.signal), rf.t)*360 - angle) < 0.001
        # Quadratic phase is equivalent to a linear increase of phase increments.
        phase = np.deg2rad(117*i*(i+1)/2)
        assert abs(np.angle(np.exp(1j*(rf.phase_offset - phase)))) < 6e-5
        pre, ro, post = tr[1][1], tr[3][1], tr[4][1]
        assert pre.gx.amplitude < 0 < ro.gx.amplitude and post.gx.amplitude > 0
        assert not any(b.gz is not None or b.adc is not None for _, b in tr[:3] + tr[4:])
        assert rf.delay >= cfg["system"]["rf_dead_time"] / 1000 - 1e-10
        assert rf_block.block_duration >= rf.delay + rf.t[-1] + cfg["system"]["rf_ringdown_time"]/1000 - 1e-10
        for _, block in tr:
            gradients = [g for g in (block.gx, block.gy) if g is not None]
            if not gradients:
                continue
            knots = np.unique(np.round([t for g in gradients for t in
                                        (g.delay, g.delay+g.rise_time, g.delay+g.rise_time+g.flat_time,
                                         g.delay+g.rise_time+g.flat_time+g.fall_time)], 12))
            wave = np.stack([np.interp(knots, [g.delay, g.delay+g.rise_time,
                                             g.delay+g.rise_time+g.flat_time,
                                             g.delay+g.rise_time+g.flat_time+g.fall_time],
                                       [0, g.amplitude, g.amplitude, 0]) for g in gradients])
            rate = np.diff(wave, axis=1) / np.diff(knots)
            amplitude = max(amplitude, *(abs(g.amplitude)/gamma*1000 for g in gradients))
            slew = max(slew, *(abs(g.amplitude)/gamma/min(g.rise_time,g.fall_time) for g in gradients))
            vector_amplitude = max(vector_amplitude, np.linalg.norm(wave, axis=0).max()/gamma*1000)
            vector_slew = max(vector_slew, np.linalg.norm(rate, axis=0).max()/gamma)
        spoiler.append(float(trapezoid_area(post.gx, 1) * fov / 1000 / n))
        if i < dummies:
            assert ro.adc is None and pre.gy is None and post.gy is None
            continue
        adc = ro.adc
        assert adc.num_samples == n and abs(adc.dwell*n - .00256) < 1e-10
        assert abs(np.angle(np.exp(1j * (adc.phase_offset - rf.phase_offset)))) < 6e-5
        sample = adc.delay + (np.arange(n) + .5)*adc.dwell
        assert sample[0] >= ro.gx.rise_time and sample[-1] <= ro.gx.rise_time+ro.gx.flat_time
        kx = trapezoid_area(pre.gx, 1) + trapezoid_area(ro.gx, sample)
        ky = float(trapezoid_area(pre.gy, 1)) if pre.gy else 0.
        rewound = float(trapezoid_area(post.gy, 1)) if post.gy else 0.
        assert abs(ky + rewound) < .005
        axes.append(np.column_stack((kx, np.full(n, ky))))
        bw = 1 / adc.dwell
    np.testing.assert_allclose(np.diff(tr_centers), .1, rtol=0, atol=1e-9)
    amplitude_pass = amplitude <= cfg["system"]["max_grad"]
    slew_pass = slew <= cfg["system"]["max_slew"]
    np.testing.assert_allclose(spoiler, 2, atol=2e-5, rtol=0)
    k = np.array(axes)
    err = max(np.max(abs(k[..., 0] - grid[None, :])), np.max(abs(k[..., 1] - grid[:, None])))
    assert err < .005
    mr = mr0.Sequence.import_file(str(path)).get_kspace().numpy().reshape(n,n,4)
    pulseq = seq.calculate_kspace(output_as_dict=True)["k_traj_adc"].T.reshape(n,n,3)
    assert max(np.max(abs(mr[..., :2]-k)), np.max(abs(pulseq[..., :2]-k))) < .01
    assert np.max(abs(mr[..., 2])) < 1e-6 and np.max(abs(pulseq[..., 2])) < 1e-6
    if plots:
        plot_export(trs[dummies], k, gamma, path.stem)
    return dict(file=path.name, flip_deg=angle, fov_mm=fov, matrix=n, dummies=dummies,
                duration_s=duration, te_ms=dly[n//2,n//2]*1000, bw_hz=bw,
                max_g_mt_m=amplitude, max_slew_t_m_s=slew, amplitude_pass=amplitude_pass,
                slew_pass=slew_pass,
                max_vector_g_mt_m=vector_amplitude, max_vector_slew_t_m_s=vector_slew,
                spoiler_cycles_per_pixel=np.mean(spoiler), max_cartesian_error_per_m=err,
                ideal_first_adc_pre_rf_mz_max_relative_error=max(longitudinal_errors))


def plot_export(tr, k, gamma, name):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    origin = tr[0][0]
    for axis, color in (("x", "C0"), ("y", "C1")):
        first = True
        for time, block in tr:
            grad = getattr(block, "g"+axis)
            if grad:
                times = (time-origin + grad.delay + np.cumsum(
                    [0, grad.rise_time, grad.flat_time, grad.fall_time])) * 1000
                g = grad.amplitude/gamma*1000
                ax[0].plot(times, [0,g,g,0], color=color, label="G"+axis if first else None)
                first = False
    rf = tr[0][1].rf
    ax[0].axvspan(rf.delay*1000, (rf.delay+rf.t[-1])*1000, alpha=.3, color="C2", label="RF")
    for time, block in tr:
        if (adc := block.adc) is not None:
            t = (time-origin + adc.delay + (np.arange(adc.num_samples)+.5)*adc.dwell)*1000
            ax[0].plot(t, t*0, "|", color="k", ms=3, label="ADC")
    ax[0].set(xlabel="Time in TR (ms)", ylabel="Gradient (mT/m)", xlim=(0, 15))
    ax[0].legend()
    ax[1].scatter(k[::max(1,len(k)//32), ::max(1,len(k)//32),0]*1e-3,
                  k[::max(1,len(k)//32), ::max(1,len(k)//32),1]*1e-3, s=2)
    ax[1].set(xlabel="kx (cycles/mm)", ylabel="ky (cycles/mm)", aspect="equal")
    fig.savefig(OUT / f"{name}_waveform_and_trajectory.png", dpi=140)
    plt.close(fig)


def check_sequences():
    cfg = configuration()
    files = {p.name for p in PULSE.glob("*.seq")}
    expected = {f"gre_fa{a}_fov{f}_N{n}.seq" for a, f, n in SETTINGS}
    assert files == expected
    rows = [check_export(PULSE / f"gre_fa{a}_fov{f}_N{n}.seq", a, f, n, cfg,
                         (a,f,n) in ((45,240,256), (45,180,128))) for a, f, n in SETTINGS]
    save_csv("sequence_checks.csv", rows)
    print("Verified", len(rows), "exported sequences")


def prepare_brain(cfg, source=SOURCE):
    # Only copy the cached MAT file into the isolated verification run.
    path = Path(cfg["output"]["dir"]) / "phantom" / source.name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        shutil.copyfile(source, path)
    assert digest(path) == digest(source)
    return phantom.load_brain(cfg)


def mr_phantom(tissue, xyz_m, box_m):
    import MRzeroCore as mr0

    t2 = tissue["T2"] * .001
    tstar = tissue["T2s"] * .001
    dephasing = t2*tstar/(t2-tstar)
    assert abs(simulate.t2dash_seconds(tissue) - dephasing) < 1e-13
    return mr0.CustomVoxelPhantom(xyz_m, PD=tissue["PD"], T1=tissue["T1"]*.001,
                                 T2=t2, T2dash=dephasing, D=0., voxel_size=box_m,
                                 voxel_shape="box")


def check_phantom(cfg, brain, *, source=SOURCE, output=OUT):
    # Independent nearest-neighbor segmentation from MAT channel order and thresholds.
    raw = loadmat(source)["cropped_brain"]
    iy = np.rint(brain.axis/(240/raw.shape[1])+(raw.shape[1]-1)/2).astype(int)
    ix = np.rint(brain.axis/(240/raw.shape[1])+(raw.shape[0]-1)/2).astype(int)
    inbounds = np.ix_((iy >= 0)&(iy<raw.shape[1]), (ix >= 0)&(ix<raw.shape[0]))
    indices_x, indices_y = np.meshgrid(np.clip(ix, 0, raw.shape[0]-1), np.clip(iy, 0, raw.shape[1]-1))
    selected = raw[indices_x, indices_y]
    expected = np.digitize(selected[..., 1]*1000, [(832+1331)/2,(1331+4300)/2])+1
    covered = np.zeros(brain.labels.shape, bool)
    covered[inbounds] = True
    expected[(selected[..., 0] <= 0) | ~covered] = 0
    np.testing.assert_array_equal(brain.labels, expected)
    assert brain.labels.shape == (960,960) and brain.spacing_mm == .25
    assert brain.tissues == cfg["tissues"]
    rows = []
    for name, tissue in brain.tissues.items():
        vo = mr_phantom(tissue, [[0.,0.,0.]], [.00025,.00025,.001])
        np.testing.assert_allclose([float(vo.PD[0]),float(vo.T1[0])*1e3,float(vo.T2[0])*1e3],
                                   [tissue["PD"],tissue["T1"],tissue["T2"]], rtol=1e-6)
        effective = 1000 / (1/float(vo.T2[0]) + 1/float(vo.T2dash[0]))
        assert abs(effective - tissue["T2s"]) < 1e-4
        rows.append(dict(tissue=name, cells=int(brain.mask(name).sum()), **tissue,
                         effective_t2star_from_mrzero_ms=effective))
    save_csv(output/"phantom_properties.csv", rows)


def smoke(output=OUT, source=SOURCE):
    start = perf_counter()
    cfg = configuration(output / "smoke")
    n, fov, angle = 16, 240, 5
    path = simulate.export_sequence(cfg, angle, fov, n)
    tissue = cfg["tissues"]["CSF"]
    uniform = mr_phantom(tissue, [[0.,0.,0.]], [fov/1000,fov/1000,.001])
    raw = simulate.simulate_cartesian(path, uniform, fov*fov, fov, n, cfg)
    time_of_smoke = perf_counter() - start
    assert raw.shape == (n,n) and np.iscomplexobj(raw)
    expected = ref.signal(tissue, angle, 100, 10)
    image = np.abs(ref.inverse_dft(raw))
    rel = float(image.mean()/expected - 1)
    assert abs(rel) < .02 and image.std()/image.mean() < .002
    n, fov, angle = 16, 64, 45
    path = simulate.export_sequence(cfg, angle, fov, n)
    # Single unequal-axis, off-center, pixel-sized tissue box at (12, -8) mm.
    tissue = cfg["tissues"]["WM"]
    pos = [[.012,-.008,0.]]
    box_mm = fov/n
    obj = mr_phantom(tissue, pos, [box_mm/1000,box_mm/1000,.001])
    acquired = simulate.simulate_cartesian(path, obj, box_mm**2, fov, n, cfg)
    assert np.unravel_index(abs(ref.inverse_dft(acquired)).argmax(), acquired.shape) == (6,11)
    # Independently instantiate each explicit point of a second, positive-valued,
    # asymmetric object and compare direct MRzero acquisition with FINUFFT encoding.
    fine = np.arange(-16,16)
    labels = np.zeros((32,32), np.uint8)
    labels[6:9,19:25] = 1
    labels[20:24,4:11] = 2
    materials = {"WM": cfg["tissues"]["WM"], "CSF": cfg["tissues"]["CSF"]}
    obj_brain = phantom.Brain(labels, fine, 1., materials)
    direct = np.zeros((n,n), np.complex128)
    for code, material in enumerate(materials.values(),1):
        y,x = np.where(labels == code)
        explicit = np.column_stack((fine[x], fine[y], np.zeros_like(x))).astype(np.float32) * 1e-3
        direct += simulate.simulate_cartesian(path, mr_phantom(material, explicit, [.001]*3), 1, fov, n, cfg)
    fast = simulate.simulate_brain(path, obj_brain, fov, n, cfg)
    relative_l2 = float(np.linalg.norm(fast-direct)/np.linalg.norm(direct))
    assert relative_l2 < 5e-5
    brain = prepare_brain(cfg, source)
    check_phantom(cfg, brain, source=source, output=output)
    pilot_start = perf_counter()
    path = simulate.export_sequence(cfg, 45, 240, 64)
    brain_k = simulate.simulate_brain(path, brain, 240, 64, cfg)
    pilot_seconds = perf_counter()-pilot_start
    np.savez_compressed(output/"smoke_acquisitions.npz", uniform_kspace=raw, object_kspace=acquired,
                        uniform_reference=expected, brain_kspace=brain_k)
    result = dict(small_uniform_wall_s=time_of_smoke, actual_uniform_mean=float(image.mean()),
                  ideal_uniform_signal=expected, uniform_rel_error=rel,
                  uniform_nonuniformity=float(image.std()/image.mean()), asymmetric_peak_yx=[6,11],
                  direct_vs_fast_relative_complex_l2=relative_l2, n64_real_brain_wall_s=pilot_seconds,
                  total_smoke_wall_s=perf_counter()-start)
    save_json(output/"smoke_summary.json", result)
    print(json.dumps(result, indent=2))


def check_reconstruction(output=OUT):
    with np.load(output/"smoke_acquisitions.npz") as data:
        actual = {key:data[key] for key in ("uniform_kspace","object_kspace","brain_kspace")}
    n = 16
    p = np.arange(n)-n//2
    known = np.zeros((n,n), complex)
    known[4,11], known[10,6], known[8,8] = 2-3j, -7+0.5j, .25
    dft = np.exp(-2j*np.pi*p[:,None]*p[None,:]/n)
    synthetic = dft @ known @ dft.T / n**2
    np.testing.assert_allclose(recon.reconstruct(synthetic), known, atol=1e-13)
    results = {}
    for key, k in actual.items():
        recovered = recon.reconstruct(k)
        independent = ref.inverse_dft(k)
        roundoff = 4*np.finfo(k.real.dtype).eps*abs(independent).max()
        np.testing.assert_allclose(recovered, independent, atol=max(1e-12,roundoff), rtol=0)
        results[key] = dict(shape=list(recovered.shape),
                            complex_error=float(np.abs(recovered-independent).max()),
                            signal_peak=float(abs(recovered).max()))
    assert (6,11) == np.unravel_index(abs(recon.reconstruct(actual["object_kspace"])).argmax(),(16,16))
    save_json(output/"reconstruction.json", results)


def preserve():
    initial = json.loads((OUT/"original_sha256.json").read_text(encoding="utf-8"))
    after = manifest()
    diff = sorted(p for p in initial.keys() | after.keys() if initial.get(p) != after.get(p))
    save_json("preservation.json", dict(files_checked=len(initial), differing_paths=diff))
    assert not diff, diff
    print(f"Original file hashes match for {len(initial)} files")


STAGES = dict(inventory=inventory, analytic=check_analytic, sequence=check_sequences,
              smoke=smoke, reconstruction=check_reconstruction, preservation=preserve)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stages", nargs="+", choices=STAGES)
    for stage in parser.parse_args().stages:
        print(f"=== {stage} ===", flush=True)
        STAGES[stage]()
