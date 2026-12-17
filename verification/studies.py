"""Independent checks of the reproduced scenario outputs and scientific controls."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from scipy import ndimage, optimize

import audit
import reference as ref
import phantom


OUT = audit.OUT
RUN = OUT / "reproduction"


def compare_archived(name, magnitude):
    """Measure reproducibility against the pre-verification archive."""
    with np.load(audit.ROOT/"results"/name) as old:
        return float(np.linalg.norm(magnitude-old["magnitude"])/np.linalg.norm(old["magnitude"]))


def check_flip_angle():
    folder = RUN/"scenario1"
    cfg = audit.configuration()
    brain = audit.prepare_brain(cfg)
    source = np.load(folder/"images.npz")
    angles, kspace, images = (source[k] for k in ("angles_deg","kspace","magnitude"))
    assert tuple(angles) == audit.ANGLES and kspace.shape == images.shape == (7,128,128)
    assert np.iscomplexobj(kspace) and np.isfinite(kspace).all()
    recovered = np.asarray([np.abs(ref.inverse_dft(k)) for k in kspace])
    np.testing.assert_allclose(recovered, images, atol=1e-12)
    saved = {(r["tissue"],float(r["flip_deg"])):r for r in audit.read_csv(folder/"signals.csv")}
    saved_fits = {r["tissue"]:r for r in audit.read_csv(folder/"vfa_t1.csv")}

    curves, rows, fits = {}, [], []
    ideal = []
    for angle in audit.ANGLES:
        path = RUN/"seq"/f"gre_fa{angle}_fov240_N128.seq"
        seq, tr_blocks, _ = audit.exported_timeline(path)
        dummies = int(seq.get_definition("Dummies"))
        echo_ms = audit.adc_clock(tr_blocks, dummies, 128)*1000
        k = ref.ideal_brain_kspace(brain, angle, 100, echo_ms, dummies, 240,128)
        ideal.append(np.abs(ref.inverse_dft(k)))
    ideal = np.asarray(ideal)
    np.savez_compressed(OUT/"ideal_spoiled_brain.npz", angles_deg=angles, magnitude=ideal)
    for name, tissue in brain.tissues.items():
        fractions = ref.area_overlap(brain.mask(name), brain.axis, 240, 128)
        roi = fractions >= .9
        np.testing.assert_array_equal(roi, source[name])
        measured = recovered[:,roi].mean(axis=1)
        curves[name] = measured
        roi_ideal = ideal[:,roi].mean(axis=1)
        core = fractions >= .999999
        core_signal = recovered[:,core].mean(axis=1)
        for angle, observed, predicted_image, clean in zip(angles, measured, roi_ideal, core_signal):
            expected = ref.signal(tissue, angle, 100,10)
            np.testing.assert_allclose(observed, float(saved[name,angle]["simulated"]), atol=1e-13)
            np.testing.assert_allclose(expected, float(saved[name,angle]["analytical"]), atol=1e-13)
            rows.append(dict(tissue=name, angle_deg=angle, pure_analytical=expected,
                             mrzero=observed, ideal_spoiled_imaged_roi=predicted_image,
                             roi_mrzero_rel_error=observed/expected-1, pixels_90pct=int(roi.sum()),
                             mrzero_100pct_footprint=clean, pixels_100pct=int(core.sum())))
        vfa = ref.vfa(measured, angles, 100)
        np.testing.assert_allclose(vfa, [float(saved_fits[name][key]) for key in
                                       ("fitted_t1_ms","slope","intercept")], atol=1e-10)
        fits.append(dict(tissue=name, target_ms=tissue["T1"], mrzero_vfa_ms=vfa[0],
                         rel_error=vfa[0]/tissue["T1"]-1,
                         ideal_spoiled_image_vfa_ms=ref.vfa(roi_ideal, angles,100)[0],
                         wholly_contained_roi_vfa_ms=ref.vfa(core_signal, angles,100)[0]))
    wm, gm = curves["WM"], curves["GM"]
    contrast = wm-gm
    relative = contrast/(wm+gm)
    original_contrast = audit.read_csv(folder/"contrast.csv")
    np.testing.assert_allclose(contrast,[float(r["difference"]) for r in original_contrast],atol=1e-13)
    np.testing.assert_allclose(relative,[float(r["relative_contrast"]) for r in original_contrast],atol=1e-13)
    idx = np.flatnonzero(contrast[1:]*contrast[:-1]<0)[0]
    cross = angles[idx]-contrast[idx]*(angles[idx+1]-angles[idx])/(contrast[idx+1]-contrast[idx])
    sampled = float(angles[np.abs(contrast).argmax()])
    audit.save_json("scenario1_independent_summary.json", {
        "sampled_wm_gm_separation_max_deg": sampled, "crossover_linear_deg": cross,
        "sampled_relative_contrast_max_deg": float(angles[relative.argmax()]),
        "sampled_peaks_deg": {t: float(angles[v.argmax()]) for t,v in curves.items()},
        "archived_magnitude_rel_l2": compare_archived(Path("scenario1/images.npz"),images),
    })
    audit.save_csv("scenario1_independent_signals.csv",rows)
    audit.save_csv("scenario1_independent_vfa.csv",fits)
    plot_flip_angles(angles, rows, contrast, relative)


def plot_flip_angles(angles, rows, contrast, relative):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(10,7), layout="constrained")
    for ax, name in zip(axes.flat, ("WM","GM","CSF")):
        entries = [r for r in rows if r["tissue"] == name]
        ax.plot(angles, [r["pure_analytical"] for r in entries], "--", label="Pure ideal")
        ax.plot(angles, [r["ideal_spoiled_imaged_roi"] for r in entries], "s:", label="Ideal with imaging")
        ax.plot(angles, [r["mrzero"] for r in entries], "o-", label="MRzero")
        ax.set(title=name, xlabel="Flip angle (°)", ylabel="ROI signal (a.u.)")
    axes[0,0].legend()
    axes[1,1].plot(angles, contrast, "o-", label="WM − GM")
    axes[1,1].set(xlabel="Flip angle (°)", ylabel="Difference (a.u.)")
    right = axes[1,1].twinx()
    right.plot(angles, relative, "s--", color="C1")
    right.set_ylabel("Relative contrast", color="C1")
    axes[1,1].axhline(0, color="0.6", lw=.7)
    fig.savefig(OUT/"scenario1_independent.png",dpi=160)
    plt.close(fig)


def lesion_disks(before, after, cfg):
    grid = before.axis
    changed = after.labels != before.labels
    components, count = ndimage.label(changed)
    assert count == 3 and np.all(before.mask("WM")[changed])
    masks, rows = {}, []
    outside = ndimage.distance_transform_edt(before.mask("WM"), sampling=before.spacing_mm)
    for d in after.lesions:
        ix = np.argmin(abs(grid-d.x_mm))
        iy = np.argmin(abs(grid-d.y_mm))
        mask = components == components[iy,ix]
        y,x = np.where(mask)
        area = len(y)*before.spacing_mm**2
        assert mask[iy,ix] and before.labels[iy,ix] != after.labels[iy,ix]
        np.testing.assert_allclose([grid[x].mean(),grid[y].mean()],[d.x_mm,d.y_mm],atol=1e-14)
        area_equivalent_d = 2*np.sqrt(area/np.pi)
        assert abs(area_equivalent_d/d.diameter_mm-1)<.03
        masks[d.diameter_mm] = mask
        rows.append(dict(nominal_mm=d.diameter_mm, cells=len(y), area_sq_mm=area,
                         area_equivalent_mm=area_equivalent_d, cell_bbox_width_mm=(np.ptp(x)+1)*before.spacing_mm,
                         x_mm=d.x_mm,y_mm=d.y_mm, wm_clearance_at_center_mm=outside[iy,ix]))
    np.testing.assert_array_equal(np.logical_or.reduce(list(masks.values())),changed)
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            assert np.hypot(a["x_mm"]-b["x_mm"],a["y_mm"]-b["y_mm"]) >= cfg["lesions"]["min_separation_mm"]
    return masks, rows


def check_lesions():
    folder = RUN/"scenario2"
    cfg = audit.configuration()
    brain = audit.prepare_brain(cfg)
    lesioned = phantom.insert_lesions(brain,cfg)
    masks, lesion_geometry = lesion_disks(brain,lesioned,cfg)
    audit.save_csv("lesion_geometry.csv",lesion_geometry)
    recorded = {(float(r["fov_mm"]),int(r["matrix"]),float(r["lesion_mm"])):r
                for r in audit.read_csv(folder/"lesion_recovery.csv")}
    batches = {(240,64):"A",(240,128):"A/B",(240,256):"A",(180,128):"B",(300,128):"B"}
    protocols, rows = [], []
    fwhm_px = 2*optimize.brentq(lambda x: np.sinc(x)-.5,.1,.99)
    occupied = brain.labels>0
    coords = brain.axis
    width = brain.spacing_mm
    ax_support = {}
    for name, indices in (("phase", np.where(occupied.any(axis=1))[0]),
                          ("readout", np.where(occupied.any(axis=0))[0])):
        ax_support[name] = [float(coords[indices[0]]-width/2),float(coords[indices[-1]]+width/2)]
    assert len(recorded) == len(batches)*3
    material_contrast = ref.signal(cfg["lesions"],45,100,10)/ref.signal(cfg["tissues"]["WM"],45,100,10)-1
    for (fov,n), group in batches.items():
        name = f"gre_fa45_fov{fov}_N{n}.npz"
        with np.load(folder/name) as sample:
            image, control, difference, k = (sample[key] for key in
                                                   ("magnitude","healthy_magnitude","difference","kspace"))
            assert sample["fov_mm"] == fov
        assert k.shape == image.shape == (n,n) and np.iscomplexobj(k)
        np.testing.assert_allclose(abs(ref.inverse_dft(k)),image,atol=1e-12)
        np.testing.assert_allclose(image-control,difference,atol=1e-14)
        if (fov,n) == (240,128):
            with np.load(RUN/"scenario1/images.npz") as shared:
                np.testing.assert_allclose(control,shared["magnitude"][4],atol=1e-10)
        pixel = fov/n
        axis = (np.arange(n)-n//2)*pixel
        wm_fraction = ref.area_overlap(lesioned.mask("WM"), coords, fov, n)
        edges_lo, edges_hi = coords-width/2, coords+width/2
        fraction_inside = np.maximum(0, np.minimum(edges_hi,fov/2)-np.maximum(edges_lo,-fov/2))/width
        phase_out = 1-(occupied.sum(axis=1)@fraction_inside)/occupied.sum()
        readout_out = 1-(occupied.sum(axis=0)@fraction_inside)/occupied.sum()
        phase_wrap, readout_wrap = phase_out > 1e-10, readout_out > 1e-10
        for lesion in lesion_geometry:
            d = lesion["nominal_mm"]
            record = recorded[fov,n,d]
            mask = masks[d]
            weights = ref.area_overlap(mask,coords,fov,n)
            assert abs(weights.sum()*pixel**2-lesion["area_sq_mm"]) < 1e-10
            distance = np.hypot(axis[None,:]-lesion["x_mm"],axis[:,None]-lesion["y_mm"])
            ring = (distance>=d/2+pixel)&(distance<=d/2+3*pixel)&(wm_fraction>=.9)
            assert ring.sum() == int(record["background_pixels"])
            disk = float(np.average(image,weights=weights))
            bg = float(control[ring].mean())
            actual_ring = float(image[ring].mean())
            paired = float(np.average(control,weights=weights))
            recovery = (disk/bg-1)/material_contrast
            paired_recovery = (disk/paired-1)/material_contrast
            same_image_recovery = (disk/actual_ring-1)/material_contrast
            np.testing.assert_allclose(
                [pixel,n*.1,d/pixel,disk,bg,paired,recovery,paired_recovery,material_contrast],
                [float(record[x]) for x in ("pixel_mm","scan_s","diameter_pixels","lesion_signal",
                     "background_signal","control_signal","contrast_recovery","paired_contrast_recovery","true_contrast")],
                rtol=1e-9,atol=1e-12)
            assert record["experiment"] == group and (record["phase_wrap"]=="True") == phase_wrap
            local_sd = float(np.std(control[ring],ddof=1))
            rows.append(dict(experiment=group,fov_mm=fov,matrix=n,lesion_mm=d,
                             diameter_pixels=d/pixel,control_ring_recovery=recovery,
                             paired_pixel_recovery=paired_recovery,
                             same_image_ring_recovery=same_image_recovery,
                             local_background_sd_a_u=local_sd,
                             matched_lesion_change_a_u=disk-paired))
        protocols.append(dict(experiment=group,fov_mm=fov,matrix=n,nominal_pixel_mm=pixel,
                              ideal_sinc_magnitude_fwhm_mm=fwhm_px*pixel,nominal_scan_s=n*.1,
                              phase_wrap=phase_wrap,readout_wrap=readout_wrap,
                              exact_phase_outside_fraction=phase_out,exact_readout_outside_fraction=readout_out,
                              archived_magnitude_rel_l2=compare_archived(Path("scenario2")/name,image)))
    audit.save_csv("scenario2_independent_protocols.csv",protocols)
    audit.save_csv("scenario2_independent_lesions.csv",rows)
    audit.save_json("phantom_axis_support.json",ax_support)
    plot_lesions(rows)


def plot_lesions(rows):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1,2,figsize=(10,4),layout="constrained",sharey=True)
    for ax,experiment,key,axis_label in ((axes[0],"A","matrix","Matrix size at 240 mm"),
                                         (axes[1],"B","fov_mm","FOV at 128 × 128 (mm)")):
        for d in (1,2,3):
            group = sorted((r for r in rows if experiment in r["experiment"] and r["lesion_mm"]==d),
                           key=lambda r: r[key])
            ax.plot([r[key] for r in group],[100*r["paired_pixel_recovery"] for r in group],
                    "o-",label=f"{d} mm")
        ax.set_xlabel(axis_label)
    axes[0].set_ylabel("Matched-location contrast recovery (%)")
    axes[1].legend(title="Synthetic disk")
    fig.savefig(OUT/"scenario2_independent.png",dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",choices=("scenario1","scenario2"))
    args = parser.parse_args()
    (check_flip_angle if args.study=="scenario1" else check_lesions)()
