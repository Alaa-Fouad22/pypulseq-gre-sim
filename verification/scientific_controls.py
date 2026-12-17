"""Targeted diagnostics for spoiling, convergence, resolution, and phase wrap."""
from copy import deepcopy
from dataclasses import replace

import numpy as np

import audit
import reference as ref
import sequence
import simulate


OUT = audit.OUT
RUN = OUT / "reproduction"


def homogeneous_controls(cfg):
    rows = []
    csf = cfg["tissues"]["CSF"]
    for angle in audit.ANGLES:
        path = RUN/"seq"/f"gre_fa{angle}_fov240_N128.seq"
        slab = audit.mr_phantom(csf,[[0.,0.,0.]], [.240,.240,.001])
        k = simulate.simulate_cartesian(path,slab,240**2,240,128,cfg)
        img = abs(ref.inverse_dft(k))
        reference = ref.signal(csf,angle,100,10)
        rows.append(dict(tissue="CSF", angle_deg=angle, ideal=reference, mrzero=float(img.mean()),
                         relative_error=float(img.mean()/reference-1),
                         image_nonuniformity=float(img.std()/img.mean())))
    audit.save_csv("homogeneous_csf.csv",rows)
    angle = 45
    path = RUN/"seq"/"gre_fa45_fov240_N128.seq"
    values = {}
    for name, material in (("WM", cfg["tissues"]["WM"]),("lesion",cfg["lesions"])):
        slab = audit.mr_phantom(material,[[0.,0.,0.]],[.240,.240,.001])
        k = simulate.simulate_cartesian(path,slab,240**2,240,128,cfg)
        values[name] = dict(mrzero=float(abs(ref.inverse_dft(k)).mean()),
                            analytic=ref.signal(material,angle,100,10))
    contrast = {key:vals-1 for key, vals in
                ((name,values["lesion"][name]/values["WM"][name]) for name in ("mrzero","analytic"))}
    points = []
    for factor_t1 in (.9,1.,1.1):
        for factor_pd in (.9,1.,1.1):
            altered = dict(cfg["lesions"])
            altered["T1"] *= factor_t1
            altered["PD"] *= factor_pd
            points.append(dict(T1_ms=altered["T1"],PD=altered["PD"],
                               ideal_contrast=ref.signal(altered,angle,100,10)/values["WM"]["analytic"]-1))
    audit.save_csv("lesion_inputs_sensitivity.csv",points)
    audit.save_json("intrinsic_lesion_simulation.json",dict(tissues=values,contrast=contrast))


def csf_spoiling_controls(cfg, brain):
    n, fov, angle = 128,240,60
    base_path = RUN/"seq"/"gre_fa60_fov240_N128.seq"
    with np.load(RUN/"scenario1/images.npz") as data:
        mask = data["CSF"]
        base = data["kspace"][5]
    base_image = abs(ref.inverse_dft(base))
    paths = OUT/"controls"
    paths.mkdir(exist_ok=True)
    _, base_trs, _ = audit.exported_timeline(base_path)
    dummies = len(base_trs)-n
    base_te = audit.adc_clock(base_trs,dummies,n)*1000
    ideal = ref.ideal_brain_kspace(brain,angle,100,base_te,dummies,fov,n)
    expected = ref.signal(cfg["tissues"]["CSF"],angle,100,10)
    more = paths/"extra_40_dummies.seq"
    sequence.build_gre(angle,fov,n,cfg,n_dummy=dummies+40).write(str(more))
    strict = deepcopy(cfg)
    strict["simulation"].update(max_states=400,min_state_magnitude=1e-6,signal_threshold=1e-4)
    # At a 117° phase increment, adding 40 TRs preserves the sequence of
    # phase increments, modulo 360°, in the imaging portion.
    rows = [dict(control="default MRzero",csf_roi=float(base_image[mask].mean()),
                 csf_relative_to_ideal=float(base_image[mask].mean()/expected-1),
                 magnitude_rel_l2_vs_default=0.)]
    for label, k in (
            ("ideal spoiled with spatial encoding",ideal),
            ("extra 40 dummy repetitions",simulate.simulate_brain(more,brain,fov,n,cfg)),
            ("stricter PDG pruning",simulate.simulate_brain(base_path,brain,fov,n,strict))):
        img = abs(ref.inverse_dft(k))
        roi = img[mask].mean()
        rows.append(dict(control=label,csf_roi=float(roi),csf_relative_to_ideal=float(roi/expected-1),
                         magnitude_rel_l2_vs_default=float(np.linalg.norm(img-base_image)
                                                           /np.linalg.norm(base_image))))
    audit.save_csv("csf_spoiling_controls.csv",rows)


def alias_control(brain):
    n, fov = 128,180
    path = RUN/"seq"/"gre_fa45_fov180_N128.seq"
    seq, trs, _ = audit.exported_timeline(path)
    dummies = int(seq.get_definition("Dummies"))
    echo = audit.adc_clock(trs,dummies,n)*1000
    full = abs(ref.inverse_dft(ref.ideal_brain_kspace(brain,45,100,echo,dummies,fov,n)))
    inside = abs(brain.axis) < fov/2
    clipped = replace(brain, labels=np.where(inside[:,None] & inside[None,:],brain.labels,0))
    crop = abs(ref.inverse_dft(ref.ideal_brain_kspace(clipped,45,100,echo,dummies,fov,n)))
    with np.load(RUN/"scenario2"/"gre_fa45_fov180_N128.npz") as data:
        measured = data["healthy_magnitude"]
    audit.save_json("aliasing_control.json",dict(
        measured_vs_ideal_folded_relative_l2=float(np.linalg.norm(measured-full)/np.linalg.norm(measured)),
        measured_vs_outside_fov_removed_relative_l2=float(np.linalg.norm(measured-crop)/np.linalg.norm(measured)),
        measured_peak=float(measured.max()),ideal_folded_peak=float(full.max()),clipped_peak=float(crop.max())))
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1,3,figsize=(9,3),layout="constrained")
    for ax,img,title in zip(axes,(measured,full,crop),
                            ("MRzero","Independent periodic model","Outside-FOV tissue removed")):
        ax.imshow(img,origin="lower",cmap="gray",vmin=0,vmax=measured.max())
        ax.set_title(title)
        ax.axis("off")
    fig.savefig(OUT/"phase_wrap_control.png",dpi=150)
    plt.close(fig)


def spatial_resolution(cfg):
    """Measure point response on a continuous axis from MRzero-acquired coefficients."""
    material = cfg["tissues"]["WM"]
    obj = audit.mr_phantom(material,[[0.,0.,0.]],[.00025,.00025,.001])
    rows = []
    for fov,n in ((240,64),(240,128),(240,256),(180,128),(300,128)):
        path = RUN/"seq"/f"gre_fa45_fov{fov}_N{n}.seq"
        k = simulate.simulate_cartesian(path,obj,.25**2,fov,n,cfg)
        locations = np.linspace(-3*fov/n,3*fov/n,601)
        phase = np.exp(2j*np.pi*(np.arange(n)-n//2)*locations[:,None]/fov)
        widths = []
        for dimension in (0,1):
            amplitude = abs(phase@np.sum(k,axis=dimension))
            peak = amplitude.argmax()
            # Keep the two central half-height crossings, excluding side lobes.
            crossings = np.flatnonzero(np.diff(np.sign(amplitude-amplitude[peak]/2)))
            left = crossings[crossings<peak][-1]
            right = crossings[crossings>=peak][0]
            half = amplitude[peak]/2
            def cross(i):
                return locations[i] + (half-amplitude[i])*(locations[i+1]-locations[i])/(amplitude[i+1]-amplitude[i])
            widths.append(cross(right)-cross(left))
        rows.append(dict(fov_mm=fov,matrix=n,nominal_pixel_mm=fov/n,
                         mrzero_point_fwhm_x_mm=widths[0],mrzero_point_fwhm_y_mm=widths[1]))
    audit.save_csv("measured_point_spread.csv",rows)


if __name__ == "__main__":
    cfg = audit.configuration()
    brain = audit.prepare_brain(cfg)
    homogeneous_controls(cfg)
    csf_spoiling_controls(cfg,brain)
    alias_control(brain)
    spatial_resolution(cfg)
