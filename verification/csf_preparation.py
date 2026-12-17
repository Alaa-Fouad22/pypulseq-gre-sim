"""Replay baseline CSF ROIs with phase-matched dummy and RF-cycle controls."""
from fractions import Fraction
import json

import numpy as np

import audit
from bloch_control import uniform_center_echo
from reference import inverse_dft
from spoiling_followup import slab_pathways
from sequence import build_gre, default_dummies, seq_name
from simulate import simulate_brain


def preparation_controls(increment):
    period = (Fraction(str(increment)) / 360).denominator
    return [(period, 0), (2*period, 0), (2*period, 1)]


def run():
    out = audit.OUT / "post_implementation" / "csf_diagnostics"
    out.mkdir(parents=True, exist_ok=True)
    baseline = out.parent / "baseline"
    cfg = audit.configuration(baseline)
    brain = audit.prepare_brain(cfg)
    s, settings = cfg["scenario1"], cfg["sequence"]
    fov, n = s["FOV"], s["matrix"]
    csf = brain.tissues["CSF"]
    controls = preparation_controls(settings["rf_spoil_increment"])
    signals = {float(row["flip_deg"]): row for row in
               audit.read_csv(baseline/"scenario1/signals.csv") if row["tissue"] == "CSF"}
    rows, pathway_rows = [], []
    with np.load(baseline/"scenario1/images.npz") as data:
        roi = data["CSF"]
    for angle in s["flip_angles"]:
        count = default_dummies(cfg, angle)
        baseline_roi = float(signals[angle]["simulated"])
        ideal = float(signals[angle]["analytical"])
        for extra, start in [(0, 0), *controls]:
            if extra:
                path = out/f"csf_{angle:g}deg_extra{extra}_phase{start}.seq"
                build_gre(angle, fov, n, cfg, n_dummy=count+extra, rf_cycle_start=start).write(str(path))
                print(f"CSF {angle:g}° | {extra} extra dummies, RF offset {start}", flush=True)
                measured = float(abs(inverse_dft(simulate_brain(path, brain, fov, n, cfg)))[roi].mean())
            else:
                measured = baseline_roi
            q = np.exp(-settings["TR"]/csf["T1"]) * np.cos(np.deg2rad(angle))
            mss = -np.expm1(-settings["TR"]/csf["T1"]) / (1-q)
            rows.append(dict(angle_deg=angle, dummies=count+extra, extra_dummies=extra,
                             rf_cycle_start=start, ideal_longitudinal_relative_transient=
                             (1/mss-1)*q**(count+extra),
                             ideal_signal=ideal, csf_roi=measured,
                             roi_relative_to_ideal=measured/ideal-1,
                             roi_change_from_baseline=measured/baseline_roi-1))
        if angle in (60, 90):
            path = baseline/"seq"/f"{seq_name(angle, fov, n)}.seq"
            row = slab_pathways(path, csf, cfg)
            reference = uniform_center_echo(path, angle, csf, 256, 512)
            pathway_rows.append(dict(angle_deg=angle, **row, independent_bloch=reference,
                                     rel_difference=reference/row["pdg_center"]-1))
    audit.save_csv("post_implementation/csf_diagnostics/roi_preparation.csv", rows)
    audit.save_csv("post_implementation/csf_diagnostics/coherent_slab_echoes.csv", pathway_rows)
    by_control = [[r["csf_roi"] for r in rows if (r["extra_dummies"], r["rf_cycle_start"]) == case]
                  for case in controls]
    short, long, shifted = map(np.asarray, by_control)
    summary = dict(controls=controls, max_relative_extra_cycle_change=float(np.max(abs(long/short-1))),
                   max_relative_single_step_rf_cycle_change=float(np.max(abs(shifted/long-1))),
                   audit_scope="Diagnostic measurements; no T1 pass threshold is applied")
    (out/"summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    run()
