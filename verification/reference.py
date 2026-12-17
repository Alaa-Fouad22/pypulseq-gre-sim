"""Independent numerical reference calculations for the MRI audit."""
from math import exp, radians, sin, cos, log

import numpy as np


def longitudinal(t1_ms, tr_ms, angle_deg, repetitions):
    """Integrate ideal spoiled longitudinal recurrence from thermal equilibrium."""
    recovery = exp(-tr_ms / t1_ms)
    rotation = cos(radians(angle_deg))
    before = np.empty(repetitions + 1)
    before[0] = 1
    for i in range(repetitions):
        before[i + 1] = 1 + (before[i] * rotation - 1) * recovery
    return before


def signal(tissue, angle, tr, te):
    mz = longitudinal(tissue["T1"], tr, angle, 5000)[-1]
    return tissue["PD"] * mz * sin(radians(angle)) * exp(-te / tissue["T2s"])


def vfa(measured, angles, tr):
    a = np.pi / 180 * np.asarray(angles)
    y = np.asarray(measured) / np.sin(a)
    x = y * np.cos(a)
    centered = x - x.mean()
    slope = np.dot(centered, y - y.mean()) / np.dot(centered, centered)
    return -tr / log(slope), slope, y.mean() - slope * x.mean()


def inverse_dft(kspace):
    """Direct separable inverse transform of the area-normalized Cartesian data."""
    n = kspace.shape[0]
    q = np.arange(n) - n // 2
    matrix = np.exp((2j * np.pi / n) * q[:, None] * q[None, :])
    return matrix @ kspace @ matrix.T


def area_overlap(mask, fine_axis, fov, n):
    """Intersection areas from explicit cell edges, in fractions of an image pixel."""
    cell = fine_axis[1] - fine_axis[0]
    pixel = fov / n
    centers = (np.arange(n) - n // 2) * pixel
    hi = np.minimum(centers[:, None] + pixel / 2, fine_axis + cell / 2)
    lo = np.maximum(centers[:, None] - pixel / 2, fine_axis - cell / 2)
    weight = np.maximum(0, hi - lo)
    return np.einsum("iy,yx,jx->ij", weight, mask, weight, optimize=True) / pixel**2


def ideal_brain_kspace(brain, angle, tr, echo_ms, dummies, fov, n):
    """Pure-primary spoiled signal with the same finite FOV, grid, timing and voxels."""
    k = (np.arange(n) - n // 2) / fov
    basis = np.exp(-2j * np.pi * k[:, None] * brain.axis)
    voxel = brain.spacing_mm
    box = np.sinc(k * voxel)
    result = np.zeros((n, n), complex)
    flip = sin(radians(angle))
    for i, tissue in enumerate(brain.tissues.values(), 1):
        density = brain.labels == i
        spatial = (basis @ density @ basis.T) * box[:, None] * box[None, :]
        mz = longitudinal(tissue["T1"], tr, angle, dummies + n)[dummies:dummies + n]
        decay = np.exp(-echo_ms / tissue["T2s"])
        result += spatial * (tissue["PD"] * flip * mz[:, None]) * decay
    return result * (voxel / fov)**2
