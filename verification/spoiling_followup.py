"""Compare experimental GRE spoiling options without replacing original runs."""
from __future__ import annotations

import argparse
from fractions import Fraction

import numpy as np

import audit
from bloch_control import uniform_center_echo
import reference as ref
import scenario1
import scenario2
import sequence
import simulate


OUT = audit.OUT / "followup"
ARMS = {
    "baseline": (117., 2),
    "rf115p4": (115.4, 2),
    "rf169": (169., 2),
    "spoiler8": (117., 8),
    "rf169_spoiler8": (169., 8),
}
HIGH_ANGLES = (45, 60, 90)


def cfg_for(arm):
    cfg = audit.configuration(OUT / arm)
    increment, cycles = ARMS[arm]
    cfg["sequence"].update(rf_spoil_increment=increment, spoiler_cycles_per_pixel=cycles)
    return cfg


def scan_path(arm, angle):
    return OUT / arm / "seq" / f"gre_fa{angle:g}_fov240_N128.seq"


def write_rows(name, rows):
    audit.save_csv(f"followup/{name}.csv", rows)


def sweeps():
    brain = audit.prepare_brain(cfg_for("baseline"))
    for arm in list(ARMS)[1:]:
        print(f"Running {arm}", flush=True)
        scenario1.main(cfg_for(arm), brain=brain)
    measure_all()


def measure_all():
    with np.load(audit.OUT / "ideal_spoiled_brain.npz") as ideal:
        ideal_images = ideal["magnitude"]
    vfa_rows, signal_rows = [], []
    for arm, (increment, cycles) in ARMS.items():
        cfg = cfg_for(arm)
        path = OUT / arm / "scenario1"
        recorded = {r["tissue"]: r for r in audit.read_csv(path / "vfa_t1.csv")}
        with np.load(path / "images.npz") as saved:
            # Independent inverse DFT and regression on the unmodified ADC data.
            actual = np.asarray([abs(ref.inverse_dft(k)) for k in saved["kspace"]])
            np.testing.assert_allclose(actual, saved["magnitude"], rtol=0, atol=1e-12)
            for name, tissue in cfg["tissues"].items():
                roi = saved[name]
                angles = saved["angles_deg"]
                measured = actual[:, roi].mean(axis=1)
                imaged_ideal = ideal_images[:, roi].mean(axis=1)
                fitted, *_ = ref.vfa(measured, angles, 100)
                np.testing.assert_allclose(fitted, float(recorded[name]["fitted_t1_ms"]), rtol=1e-10)
                vfa_rows.append(dict(arm=arm, rf_increment_deg=increment, spoiler_cycles_per_pixel=cycles,
                                     tissue=name, truth_ms=tissue["T1"], fitted_ms=fitted,
                                     relative_error=fitted / tissue["T1"] - 1))
                for angle, signal, reference in zip(angles, measured, imaged_ideal):
                    pure = ref.signal(tissue, angle, 100, 10)
                    signal_rows.append(dict(arm=arm, tissue=name, angle_deg=angle, acquired=signal,
                                            pure_ideal=pure, ideal_imaged_roi=reference,
                                            relative_to_pure=signal / pure - 1,
                                            relative_to_ideal_imaged_roi=signal / reference - 1))
    write_rows("vfa_comparison", vfa_rows)
    write_rows("roi_comparison", signal_rows)
    plot_results(vfa_rows, signal_rows)


def inspect_spoiler(path, arm, angle):
    seq, reps, duration = audit.exported_timeline(path)
    assert seq.check_timing()[0]
    increment, cycles = ARMS[arm]
    rf = np.array([blocks[0][1].rf.phase_offset for blocks in reps])
    index = np.arange(len(rf))
    phase_error = np.angle(np.exp(1j * (rf - np.deg2rad(increment * index * (index + 1) / 2))))
    assert np.max(abs(phase_error)) < 6e-6
    adc_error, spoilers, net, tr_times, slew, peak = [], [], [], [], [], []
    gamma = audit.configuration()["physics"]["gamma_bar"]
    for phase, blocks in zip(rf, reps):
        tr_times.append(blocks[0][0])
        spoiler = blocks[-1][1].gx
        spoilers.append(float(audit.trapezoid_area(spoiler, 1)))
        net.append(sum(float(audit.trapezoid_area(b.gx, 1)) for _, b in blocks if b.gx is not None))
        for _, block in blocks:
            for grad in (block.gx, block.gy):
                if grad is not None:
                    peak.append(abs(grad.amplitude) / gamma * 1000)
                    slew.append(abs(grad.amplitude) / gamma / min(grad.rise_time, grad.fall_time))
            if block.adc is not None:
                adc_error.append(abs(np.angle(np.exp(1j * (block.adc.phase_offset - phase)))))
    np.testing.assert_allclose(np.diff(tr_times), .1, atol=1e-9, rtol=0)
    dummies = int(seq.get_definition("Dummies"))
    te = audit.adc_clock(reps, dummies, 128)[:, 64]
    np.testing.assert_allclose(te, .01, atol=5.001e-6, rtol=0)
    # Pulseq serializes gradient amplitudes to six significant figures.
    np.testing.assert_allclose(np.array(spoilers) * .24 / 128, cycles, atol=0, rtol=5e-6)
    assert max(adc_error) < 6e-6 and max(peak) <= 28 and max(slew) <= 150
    return dict(arm=arm, flip_deg=angle, dummies=dummies, duration_s=duration,
                initial_rf_phase_deg=" ".join(f"{x:.3f}" for x in np.rad2deg(rf[:6])),
                max_rf_error_deg=np.rad2deg(np.max(abs(phase_error))),
                max_adc_rf_error_deg=np.rad2deg(max(adc_error)),
                spoiler_cycles_per_mm=np.mean(spoilers) / 1000,
                net_gx_cycles_per_mm=np.mean(net) / 1000,
                max_axis_gradient_mt_m=max(peak), max_axis_slew_t_m_s=max(slew))


def slab_pathways(path, tissue, cfg):
    """Measure the center echo and its fresh z0-to-transverse contribution."""
    import MRzeroCore as mr0
    import torch

    torch.set_num_threads(cfg["simulation"]["cpu_threads"])
    seq = mr0.Sequence.import_file(str(path))
    data = audit.mr_phantom(tissue, [[0., 0., 0.]], [.240, .240, .001]).build()
    settings = cfg["simulation"]
    graph = mr0.compute_graph(seq, data, settings["max_states"], settings["min_state_magnitude"])
    threshold = settings["signal_threshold"]
    signal, emitted = mr0.execute_graph(graph, seq, data, threshold, threshold, print_progress=False,
                                       clear_state_mag=False, return_mag_adc=True)
    observed_reps = [i for i, rep in enumerate(seq) if (rep.adc_usage > 0).any()]
    i = observed_reps[64]
    rep = seq[i]
    j = int(torch.nonzero(rep.adc_usage > 0).ravel()[64])
    te = float(rep.event_time[:j+1].sum())
    k = rep.gradm[:j+1].sum(dim=0).numpy()
    z0 = next(state for state in graph[i] if state.dist_type == "z0").mag.item()
    fresh = (-1j * np.sin(float(rep.pulse.angle)) * z0 * tissue["PD"]
             * np.exp(-te / (tissue["T2s"] * 1e-3)) * np.prod(np.sinc(k * [.240, .240, .001]))
             * np.exp(1j * (float(rep.pulse.phase) + float(rep.adc_phase[j]))))
    total = signal[64 * 128 + 64].item()
    np.testing.assert_allclose(sum(state[64].item() for state in emitted[i]), total, atol=1e-6)
    interference = (total - fresh) / fresh
    return dict(pdg_center=abs(total), fresh_excitation=abs(fresh),
                coherent_remainder=abs(total - fresh), remainder_in_phase_over_fresh=interference.real,
                remainder_quadrature_over_fresh=interference.imag, emitted_states=len(emitted[i]))


def winner():
    fits = audit.read_csv(OUT / "vfa_comparison.csv")
    candidates = [r for r in fits if r["arm"] != "baseline" and r["tissue"] == "CSF"]
    return min(candidates, key=lambda r: abs(float(r["relative_error"])))["arm"]


def run_controls():
    timing, pathways = [], []
    for arm in ARMS:
        cfg = cfg_for(arm)
        csf = cfg["tissues"]["CSF"]
        for angle in audit.ANGLES:
            timing.append(inspect_spoiler(scan_path(arm, angle), arm, angle))
        for angle in (60, 90):
            print(f"Bloch cross-check {arm} {angle}°", flush=True)
            path = scan_path(arm, angle)
            row = slab_pathways(path, csf, cfg)
            independent = uniform_center_echo(path, angle, csf, 256, 512)
            pathways.append(dict(arm=arm, angle_deg=angle, **row, independent_bloch=independent,
                                 bloch_rel_difference=independent / row["pdg_center"] - 1,
                                 ideal_signal=ref.signal(csf, angle, 100, 10)))
    write_rows("rf_and_gradient_checks", timing)
    write_rows("csf_pathways", pathways)
    candidate = winner()
    run_convergence(candidate)
    brain = audit.prepare_brain(cfg_for("baseline"))
    # Use the same 45° as the archived experiment to isolate sequence changes.
    scenario2.main(cfg_for(candidate), angle=45, brain=brain)
    compare_scenario2(candidate)


def run_convergence(candidate):
    brain = audit.prepare_brain(cfg_for("baseline"))
    target = [("baseline", angle) for angle in HIGH_ANGLES]
    target += [(candidate, angle) for angle in HIGH_ANGLES]
    for arm in ARMS:
        if arm not in ("baseline", candidate):
            target.append((arm, 60))
    rows = []
    for arm, angle in target:
        cfg = cfg_for(arm)
        path = scan_path(arm, angle)
        with np.load(OUT / arm / "scenario1/images.npz") as archive:
            i = int(np.where(archive["angles_deg"] == angle)[0][0])
            base = archive["magnitude"][i]
            masks = {name: archive[name] for name in cfg["tissues"]}
        strict = dict(cfg, simulation=dict(cfg["simulation"], max_states=400,
                                           min_state_magnitude=1e-6, signal_threshold=1e-4))
        base_dummies = sequence.default_dummies(cfg, angle)
        tests = [("stricter PDG", path, strict, base_dummies)]
        if arm in ("baseline", candidate):
            cycle = (Fraction(str(ARMS[arm][0])) / 360).denominator
            for cycles in (1, 2):
                count = base_dummies + cycles * cycle
                recovery = OUT / "convergence" / f"{arm}_{angle}deg_extra{cycles*cycle}.seq"
                recovery.parent.mkdir(exist_ok=True)
                sequence.build_gre(angle, 240, 128, cfg, n_dummy=count).write(str(recovery))
                tests.append((f"{cycles} extra RF increments cycle(s)", recovery, cfg, count))
        for label, serialized, controls, dummies in tests:
            print(f"Convergence {arm} {angle}° {label}", flush=True)
            signal = simulate.simulate_brain(serialized, brain, 240, 128, controls)
            image = abs(ref.inverse_dft(signal))
            row = dict(arm=arm, angle_deg=angle, control=label, dummies=dummies,
                       relative_image_l2=np.linalg.norm(image-base) / np.linalg.norm(base))
            for name, roi in masks.items():
                row[f"{name}_signal"] = image[roi].mean()
                row[f"{name}_change"] = image[roi].mean() / base[roi].mean() - 1
            rows.append(row)
    write_rows("convergence_checks", rows)


def compare_scenario2(candidate):
    original = OUT / "baseline" / "scenario2"
    changed = OUT / candidate / "scenario2"
    measurements = {(r["fov_mm"], r["matrix"], r["lesion_mm"]): r for r in
                    audit.read_csv(original / "lesion_recovery.csv")}
    rows = []
    for r in audit.read_csv(changed / "lesion_recovery.csv"):
        fov, n, disk = (r[k] for k in ("fov_mm", "matrix", "lesion_mm"))
        old = measurements[fov,n,disk]
        for field in ("pixel_mm", "scan_s", "diameter_pixels", "phase_wrap"):
            assert r[field] == old[field]
        rows.append(dict(arm=candidate, fov_mm=fov, matrix=n, lesion_mm=disk,
                         original_recovery=float(old["paired_contrast_recovery"]),
                         experimental_recovery=float(r["paired_contrast_recovery"]),
                         change=float(r["paired_contrast_recovery"])-float(old["paired_contrast_recovery"]),
                         phase_wrap=r["phase_wrap"]))
    write_rows("experimental_scenario2_comparison", rows)


def plot_results(vfa, signals):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(10,4), layout="constrained")
    for arm, (phase, spoiler) in ARMS.items():
        series = [r for r in signals if r["arm"] == arm and r["tissue"] == "CSF"]
        fit = [r for r in vfa if r["arm"] == arm]
        name = f"{phase:g}° / {spoiler} cycles"
        style = (dict(marker="s", linestyle="--", markerfacecolor="none") if spoiler > 2
                 else dict(marker="o", linestyle="-"))
        axes[0].plot([r["angle_deg"] for r in series],
                     [100*r["relative_to_ideal_imaged_roi"] for r in series], label=name, **style)
        axes[1].plot([r["tissue"] for r in fit], [100*r["relative_error"] for r in fit],
                     label=name, **style)
    for ax in axes:
        ax.axhspan(-5,5,color=".92")
        ax.axhline(0,color=".5",lw=.75)
    axes[0].set(xlabel="Imaging flip angle (deg)", ylabel="CSF signal error vs ideal imaging (%)")
    axes[1].set(ylabel="VFA T1 error (%)")
    axes[1].legend(fontsize=8)
    fig.savefig(OUT / "spoiling_comparison.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("sweeps", "controls"))
    (sweeps if parser.parse_args().stage == "sweeps" else run_controls)()
