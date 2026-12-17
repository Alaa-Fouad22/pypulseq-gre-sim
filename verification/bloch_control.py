"""Independent isochromat control for the center echo of uniform CSF."""
from time import perf_counter
import sys

import numpy as np
from scipy.special import roots_legendre

import audit


def uniform_center_echo(path, angle, tissue, spatial_nodes, frequency_nodes):
    """Instantaneous-RF Bloch rotations with Lorentzian static off-resonance.

    The x gradient area repeats between RF centers. The center echo has
    negligible net spatial phase within its TR, so the spatial quadrature
    integrates full gradient phase periods plus the fractional edge period.
    """
    seq, reps, _ = audit.exported_timeline(path)
    n = int(seq.get_definition("Matrix")[0])
    dummy = int(seq.get_definition("Dummies"))
    fov_m = float(seq.get_definition("FOV")[0])
    echo = dummy + n//2
    center_tr = reps[echo]
    tr_sec = center_tr[0][0] - reps[echo-1][0][0]
    ref_echo = audit.adc_clock(reps,dummy,n)[n//2,n//2]
    area = float(sum(audit.trapezoid_area(block.gx,1) for _,block in center_tr if block.gx))
    for rep in reps[:echo+1]:
        area_i = float(sum(audit.trapezoid_area(block.gx,1) for _,block in rep if block.gx))
        assert abs(area-area_i) < 1e-6
        y = sum(audit.trapezoid_area(block.gy,1) for _,block in rep if block.gy)
        assert abs(y*fov_m) < .001
    adc_block = center_tr[3][1]
    adc_time = adc_block.adc.delay + adc_block.adc.dwell*(n//2+.5)
    area_to_adc = (audit.trapezoid_area(center_tr[1][1].gx,1)
                   + audit.trapezoid_area(adc_block.gx,adc_time))
    assert abs(area_to_adc*fov_m) < .001

    cycles = abs(area)*fov_m
    ratio = cycles-np.floor(cycles)
    q = (np.arange(spatial_nodes)+.5)/spatial_nodes
    p = np.concatenate((2*np.pi*q, -np.pi*cycles+2*np.pi*ratio*q))
    edge_fraction = ratio/cycles
    weight_x = np.repeat([1-edge_fraction,edge_fraction],spatial_nodes)/spatial_nodes
    freq_x, weight_freq = roots_legendre(frequency_nodes)
    weight_freq = weight_freq*.5
    t1,t2,t2star = (tissue[k]*.001 for k in ("T1","T2","T2s"))
    rate = 1/t2star-1/t2
    off_res_rad_s = rate*np.tan(np.pi*freq_x/2)
    turn = np.exp(-1j*(p[:,None] + off_res_rad_s[None,:]*tr_sec) - tr_sec/t2)
    recovery = np.exp(-tr_sec/t1)
    transverse = np.zeros(turn.shape,complex)
    longitudinal = np.ones(turn.shape)
    sine, cosine = np.sin(np.deg2rad(angle)), np.cos(np.deg2rad(angle))
    for rep in reps[:echo+1]:
        rf = rep[0][1].rf
        axis = np.exp(1j*rf.phase_offset)
        local = transverse*axis.conjugate()
        new_y = cosine*local.imag - sine*longitudinal
        longitudinal = sine*local.imag + cosine*longitudinal
        transverse = (local.real+1j*new_y)*axis
        if rep is not center_tr:
            transverse *= turn
            longitudinal = 1+(longitudinal-1)*recovery
    refocus = np.exp(-1j*off_res_rad_s*ref_echo-ref_echo/t2)
    return float(abs(weight_x @ ((transverse*refocus) @ weight_freq))*tissue["PD"])


def main():
    cfg = audit.configuration()
    rows = []
    homogeneous = {int(r["angle_deg"]):r for r in audit.read_csv(audit.OUT/"homogeneous_csf.csv")}
    for angle in (60,90):
        path = audit.OUT/"reproduction"/"seq"/f"gre_fa{angle}_fov240_N128.seq"
        for mx,mf in ((128,128),(512,512),(512,1024)):
            start = perf_counter()
            result = uniform_center_echo(path,angle,cfg["tissues"]["CSF"],mx,mf)
            mrzero = float(homogeneous[angle]["mrzero"])
            rows.append(dict(flip_deg=angle,phase_nodes_per_interval=mx,lorentzian_nodes=mf,
                             independent_bloch_center=result,mrzero_center_proxy=mrzero,
                             ideal=float(homogeneous[angle]["ideal"]),
                             relative_difference_vs_mrzero=result/mrzero-1,
                             wall_s=perf_counter()-start))
    audit.save_csv("independent_bloch_csf.csv",rows)


def native_control():
    """Cross-check the quadrature with MRzero's explicit isochromat engine."""
    import MRzeroCore as mr0
    import torch

    torch.set_num_threads(4)
    tissue = audit.configuration()["tissues"]["CSF"]
    out = []
    for angle, ndummy in ((60,11),(90,1)):
        path = audit.OUT/"reproduction/seq"/f"gre_fa{angle}_fov240_N128.seq"
        base = mr0.Sequence.import_file(str(path))
        index = ndummy+64
        reduced = mr0.Sequence(normalized_grads=False)
        for i,rep in enumerate(base[:index+1]):
            event = reduced.new_rep(1)
            event.pulse = rep.pulse.clone()
            if i == index:
                j = int(torch.nonzero(rep.adc_usage>0).ravel()[64])
                event.adc_usage[0] = 1
                event.adc_phase[0] = rep.adc_phase[j]
                selected = slice(0,j+1)
            else:
                selected = slice(None)
            event.event_time[0] = rep.event_time[selected].sum()
            event.gradm[0] = rep.gradm[selected].sum(0)
        data = audit.mr_phantom(tissue,[[0.,0.,0.]],[.240,.240,.001]).build()
        start = perf_counter()
        graph = mr0.compute_graph(base,data,200,1e-5)
        main = mr0.execute_graph(graph,base,data,1e-3,1e-3,print_progress=False)
        main_center = abs(main.reshape(128,128)[64,64]).item()
        # The native isochromat engine reads the box width from this field.
        # The PDG runs above and below use the unchanged source model.
        iso_data = audit.mr_phantom(tissue,[[0.,0.,0.]],[.240,.240,.001]).build()
        iso_data.nyquist = .5/torch.tensor([.240,.240,.001])
        torch.manual_seed(146)
        for spins in (8192,65536,262144):
            random_state = torch.random.get_rng_state()
            positions = torch.rand(spins,3).numpy()[:,0] * .240 - .120
            omega = torch.tan(np.pi*.999*torch.linspace(-.5,.5,spins))
            omega = omega[torch.randperm(spins)].numpy()
            torch.random.set_rng_state(random_state)
            explicit = abs(mr0.isochromat_sim(reduced,iso_data,spins,print_progress=False,
                                             spin_dist="rand").item())
            independently_rotated = matched_random_bloch(reduced,tissue,positions,omega)
            out.append(dict(flip_deg=angle,spin_count=spins,mrzero_isochromat_center=explicit,
                            independent_matched_isochromat_center=independently_rotated,
                            mrzero_pdg_center=main_center,wall_s=perf_counter()-start))
    audit.save_csv("mrzero_native_isochromat_control.csv",out)


def matched_random_bloch(reduced,tissue,x,omega):
    t1,t2,t2star = (tissue[k]*.001 for k in ("T1","T2","T2s"))
    off = omega.astype(np.float64)*(1/t2star-1/t2)
    x = x.astype(np.float64)
    m = np.zeros(x.size,complex)
    z = np.ones(x.size)
    for step in reduced:
        angle,phase = float(step.pulse.angle),float(step.pulse.phase)
        sf,cf = np.sin(angle),np.cos(angle)
        axis = np.exp(1j*phase)
        q = m/axis
        rotated = (q.real+1j*(cf*q.imag-sf*z))*axis
        dt = float(step.event_time[0])
        kx = float(step.gradm[0,0])
        m = rotated*np.exp(1j*(off*dt-2*np.pi*x*kx)-dt/t2)
        z = 1+(sf*q.imag+cf*z-1)*np.exp(-dt/t1)
    return float(abs(m.mean())*tissue["PD"])


if __name__ == "__main__":
    (native_control if "--native" in sys.argv else main)()
