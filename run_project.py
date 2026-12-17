"""Run the proposal in order and write a report from the measured results."""
from __future__ import annotations

import argparse
from importlib.metadata import version
import json
from pathlib import Path
import sys

import analytic as A
import scenario1
import scenario2
from phantom import effective_config, insert_lesions, load_study_brains
from sequence import measure_acquisition, seq_name
from simulate import sanity_check


def _report(path, cfg, sanity, first, second, brain, selected):
    seq = cfg["sequence"]
    contrast = A.contrast_curve(cfg["tissues"]["WM"], cfg["tissues"]["GM"],
                                seq["TR"], seq["TE"])
    crossing = first["crossover_deg"]
    crossing_text = f"{crossing:.1f}°" if crossing is not None else "outside the sampled range"
    ideal_crossing = contrast["crossover_deg"]
    ideal_crossing_text = f"{ideal_crossing:.1f}°" if ideal_crossing is not None else "absent"
    lines = [
        "# Spoiled GRE simulation results",
        "",
        f"TR {seq['TR']:g} ms and nominal TE {seq['TE']:g} ms. The phantom is "
        f"{brain.provenance['kind']} with {brain.provenance['properties']} material values on a "
        f"{brain.labels.shape[0]} × {brain.labels.shape[1]} grid at {brain.spacing_mm:g} mm. "
        "The run manifest records measured timing and material provenance. [Run manifest](run_manifest.json)",
        "",
        "## Uniform-phantom verification",
        "",
        f"At {sanity['angle_deg']:g}° and after {sanity['dummies']} dummy repetitions, "
        f"the mean CSF signal was {sanity['simulated']:.5f} versus the predicted "
        f"{sanity['analytical']:.5f}. Absolute relative error was {sanity['relative_error']:.2%} "
        f"and image nonuniformity was {sanity['nonuniformity']:.2%}.",
        "",
        "## Scenario 1 and hypothesis H1",
        "",
        f"The largest sampled WM–GM separation occurred at {first['best_flip_deg']:g}°. "
        f"Local interpolation estimated the peak at {first['estimated_optimum_deg']:.1f}° "
        f"(analytical {contrast['optimum_deg']:.1f}°). The interpolated crossover was "
        f"{crossing_text} (analytical {ideal_crossing_text}). The largest sampled relative "
        f"WM–GM contrast occurred at {first['peak_relative_contrast_deg']:g}°.",
        "",
        "The simulated peak estimates use local quadratic interpolation between sampled angles.",
        "",
        "| Tissue | Analytical Ernst angle | Estimated simulated peak | True T1 (ms) | Fitted T1 (ms) | Error |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, fit in first["fits"].items():
        lines.append(f"| {name} | {fit['analytical_ernst_deg']:.1f}° | "
                     f"{fit['estimated_ernst_deg']:.1f}° | {fit['true_t1_ms']:.0f} | "
                     f"{fit['fitted_t1_ms']:.0f} | {fit['relative_error']:+.1%} |")
    lines += [
        "",
        f"The largest absolute ROI signal error across all angles and tissues was "
        f"{first['max_signal_error']:.1%}. The VFA errors report how closely each tissue "
        "followed the ideal spoiled-GRE model.",
        "",
        "[Signal curves](scenario1/signal_vs_flip.png) · "
        "[Contrast curves](scenario1/wm_gm_contrast.png) · "
        "[Flip-angle images](scenario1/flip_angle_images.png) · "
        "[ROI measurements](scenario1/signals.csv)",
        "",
        "## Scenario 2 and hypothesis H2",
        "",
        f"The sweep used {second['angle_deg']:g}°, "
        f"{'selected from Scenario 1' if selected else 'fixed for the proposal comparison'}. "
        f"The predicted WM-relative contrast of a pure lesion was {second['true_contrast']:+.1%}. "
        "Recovery divides the measured lesion-to-local-WM contrast by that prediction.",
        "",
        "| Experiment | FOV (mm) | Matrix | Pixel (mm) | Nominal time (s) | Phase wrap | "
        + " | ".join(f"{d:g} mm recovery" for d in cfg["lesions"]["diameters_mm"]) + " |",
        "| --- | ---: | ---: | ---: | ---: | --- | "
        + " | ".join("---:" for _ in cfg["lesions"]["diameters_mm"]) + " |",
    ]
    grouped = {}
    for row in second["lesions"]:
        grouped.setdefault((row["fov_mm"], row["matrix"]), {})[row["lesion_mm"]] = row
    for row in second["protocols"]:
        recovery = grouped[(row["fov_mm"], row["matrix"])]
        rates = " | ".join(f"{recovery[d]['contrast_recovery']:.0%}"
                           for d in cfg["lesions"]["diameters_mm"])
        lines.append(f"| {row['experiment']} | {row['fov_mm']:g} | {row['matrix']}² | "
                     f"{row['pixel_mm']:.3f} | {row['scan_s']:.1f} | "
                     f"{'Yes' if row['phase_wrap'] else 'No'} | {rates} |")
    matrix_sweep = sorted((row for row in second["protocols"] if "A" in row["experiment"]),
                          key=lambda row: row["matrix"])
    low_matrix, high_matrix = matrix_sweep[0], matrix_sweep[-1]
    first_lesion = min(cfg["lesions"]["diameters_mm"])
    low_recovery = grouped[(low_matrix["fov_mm"], low_matrix["matrix"])][first_lesion]
    high_recovery = grouped[(high_matrix["fov_mm"], high_matrix["matrix"])][first_lesion]
    lo, hi = brain.phase_support()
    lines += [
        "",
        f"At fixed FOV, increasing the matrix from {low_matrix['matrix']}² to "
        f"{high_matrix['matrix']}² reduced pixel size from {low_matrix['pixel_mm']:.3f} to "
        f"{high_matrix['pixel_mm']:.3f} mm and raised nominal time from "
        f"{low_matrix['scan_s']:g} to {high_matrix['scan_s']:g} s. "
        f"The {first_lesion:g} mm lesion's matched-control recovery rose from "
        f"{low_recovery['paired_contrast_recovery']:.0%} to "
        f"{high_recovery['paired_contrast_recovery']:.0%}.",
        "",
        f"Object support along phase encoding spans {lo:.2f} to {hi:.2f} mm. "
        "The phase-wrap check compares this interval with each centered FOV. "
        "Nominal scan times exclude dummy repetitions.",
        "",
        f"Fastest tested settings meeting the {second['target_px']:g}-pixel and no-phase-wrap criteria",
        "",
    ]
    for diameter, row in second["best"].items():
        if row:
            lines.append(f"- {diameter:g} mm lesion — {row['fov_mm']:g} mm, {row['matrix']}², "
                         f"{row['scan_s']:.1f} s and {row['diameter_pixels']:.2f} pixels across.")
        else:
            lines.append(f"- {diameter:g} mm lesion — no tested setting met both criteria.")
    lines += [
        "",
        "[Protocol images and difference maps](scenario2/protocol_images.png) · "
        "[Lesion close-ups](scenario2/lesion_closeups.png) · "
        "[Protocol measurements](scenario2/protocols.csv) · "
        "[Lesion measurements](scenario2/lesion_recovery.csv)",
        "",
        "The resolution criterion is evaluated in a noise-free numerical phantom.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main(cfg: dict) -> None:
    brain, lesioned = load_study_brains(cfg)
    cfg = effective_config(cfg, brain)
    print("1. Analytical predictions", flush=True)
    A.main(cfg)
    print("\n2. PyPulseq and uniform-phantom verification", flush=True)
    sanity = sanity_check(cfg)
    print(f"Uniform CSF signal error {sanity['relative_error']:.2%}", flush=True)
    print("\n3. Scenario 1 flip-angle sweep", flush=True)
    first = scenario1.main(cfg, brain)
    selected = cfg["scenario2"].get("select_from_scenario1", brain.provenance["kind"] == "mrzero")
    angle = first["best_flip_deg"] if selected else cfg["scenario2"]["flip_angle"]
    print(f"\n4. Scenario 2 flip angle {angle:g} deg", flush=True)
    print("\n5. Scenario 2 matrix and FOV sweeps", flush=True)
    second = scenario2.main(cfg, angle=angle, brain=brain, lesioned=lesioned)
    print("\n6. Results and hypothesis comparison", flush=True)
    path = Path(cfg["output"]["dir"]) / "report.md"
    _write_manifest(path.parent, cfg, brain, second, lesioned=lesioned)
    _report(path, cfg, sanity, first, second, brain, selected)
    print(f"Report written to {path}")


def _write_manifest(folder, cfg, brain, second, *, lesioned=None):
    s1 = cfg["scenario1"]
    settings = [(a, s1["FOV"], s1["matrix"]) for a in s1["flip_angles"]]
    settings.extend((second["angle_deg"], row["fov_mm"], row["matrix"]) for row in second["protocols"])
    acquisitions = [measure_acquisition(folder/"seq"/f"{seq_name(*setting)}.seq", cfg)
                    for setting in dict.fromkeys(settings)]
    if lesioned is None:
        lesioned = insert_lesions(brain, cfg)
    manifest = dict(
        configuration=cfg, phantom={**brain.provenance, "grid_shape": list(brain.labels.shape),
                                   "spacing_mm": brain.spacing_mm,
                                   "phase_support_mm": brain.phase_support()},
        lesions=[vars(lesion) for lesion in lesioned.lesions],
        acquisition_assumptions=dict(noise=False, B0_offset_hz=0, B1_relative=1, diffusion=0),
        acquisitions=acquisitions, software={"python": sys.version.split()[0], **{
            package: version(package) for package in (
                "pypulseq", "MRzeroCore", "torch", "numpy", "scipy", "finufft", "matplotlib", "PyYAML")
        }},
    )
    (folder/"run_manifest.json").write_text(json.dumps(manifest, indent=2, default=str) + "\n",
                                          encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=A.CONFIG_PATH)
    args = parser.parse_args()
    main(A.load_config(args.config))
