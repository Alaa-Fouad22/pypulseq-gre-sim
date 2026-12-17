"""Build the numerical brain label map and insert the three synthetic lesions."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from hashlib import sha256
import logging
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from shutil import copyfileobj
from zlib import error as ZlibError

import numpy as np
from scipy.io import loadmat
from scipy.io.matlab import MatReadError
from scipy.ndimage import distance_transform_edt, map_coordinates

from recon import coordinates, tissue_weights


class PhantomInputError(ValueError):
    """The requested phantom cannot supply a usable imaging grid."""


MAT_CHANNEL_UNITS = {"PD": "relative", "T1": "s", "T2": "s", "B0": "Hz", "B1": "relative"}

# Modified Shepp–Logan, with (level, semi-axes, center, angle in degrees).
# https://octave.sourceforge.io/image/function/phantom.html
ELLIPSES = (
    (1, .69, .92, 0, 0, 0),
    (-.8, .6624, .874, 0, -.0184, 0),
    (-.2, .11, .31, .22, 0, -18),
    (-.2, .16, .41, -.22, 0, 18),
    (.1, .21, .25, 0, .35, 0),
    (.1, .046, .046, 0, .1, 0),
    (.1, .046, .046, 0, -.1, 0),
    (.1, .046, .023, -.08, -.605, 0),
    (.1, .023, .023, 0, -.606, 0),
    (.1, .023, .046, .06, -.605, 0),
)


@dataclass(frozen=True)
class Lesion:
    label: int
    diameter_mm: float
    x_mm: float
    y_mm: float


@dataclass(frozen=True)
class Brain:
    labels: np.ndarray
    axis: np.ndarray
    spacing_mm: float
    tissues: dict
    lesions: tuple[Lesion, ...] = ()
    provenance: dict = field(default_factory=dict)

    def mask(self, name: str) -> np.ndarray:
        return self.labels == (list(self.tissues).index(name) + 1)

    def phase_support(self) -> tuple[float, float]:
        indices = np.flatnonzero(np.any(self.labels, axis=1))
        return (float(self.axis[indices[0]] - self.spacing_mm / 2),
                float(self.axis[indices[-1]] + self.spacing_mm / 2))


def _phantom_file(cfg: dict) -> Path:
    if source_file := cfg["phantom"].get("source_file"):
        return Path(source_file)
    source_url = cfg["phantom"]["source_url"]
    path = Path(cfg["output"]["dir"]) / "phantom" / source_url.rsplit("/", 1)[-1]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            temporary_path = Path(temp.name)
            try:
                with urlopen(source_url, timeout=30) as source:
                    copyfileobj(source, temp)
            except Exception:
                temp.close()
                temporary_path.unlink()
                raise
        temporary_path.replace(path)
    return path


def _grid(cfg: dict, settings: dict) -> np.ndarray:
    width, spacing = settings["width_mm"], settings["spacing_mm"]
    if not np.isfinite([width, spacing]).all() or min(width, spacing) <= 0:
        raise PhantomInputError("Phantom width and spacing must be finite and positive")
    size = round(width / spacing)
    if not np.isclose(size * spacing, width):
        raise PhantomInputError("Phantom width must be an integer multiple of grid spacing")
    largest_matrix = max(cfg["scenario1"]["matrix"], cfg["scenario2"]["experiment_B"]["matrix"],
                         *cfg["scenario2"]["experiment_A"]["matrices"])
    finest_pixel = min(cfg["scenario1"]["FOV"] / cfg["scenario1"]["matrix"],
                       cfg["scenario2"]["experiment_A"]["FOV"]
                       / max(cfg["scenario2"]["experiment_A"]["matrices"]),
                       min(cfg["scenario2"]["experiment_B"]["FOVs"])
                       / cfg["scenario2"]["experiment_B"]["matrix"])
    if (size <= largest_matrix or spacing >= finest_pixel
            or spacing > min(cfg["lesions"]["diameters_mm"]) / 4):
        raise PhantomInputError("Phantom grid must exceed the acquisition resolution and sample "
                                "the smallest lesion with at least four cells across")
    return coordinates(size, width)


def read_mrzero_maps(path: Path) -> dict[str, np.ndarray]:
    """Read MRzero's [x, y, channel] data into NumPy [y, x] maps."""
    try:
        array = loadmat(path)["cropped_brain"]
    except TypeError as error:
        # SciPy's Level-5 header reader raises this for a short final field.
        if str(error) != "buffer is too small for requested array":
            raise
        raise PhantomInputError(f"Cannot read cropped_brain from {path}: {error}") from error
    except (OSError, KeyError, ValueError, MatReadError, NotImplementedError, ZlibError) as error:
        raise PhantomInputError(f"Cannot read cropped_brain from {path}: {error}") from error
    if (array.ndim != 3 or array.shape[2] != len(MAT_CHANNEL_UNITS)
            or min(array.shape[:2]) < 2 or not np.issubdtype(array.dtype, np.number)
            or not np.isrealobj(array) or not np.isfinite(array).all()):
        raise PhantomInputError("MRzero MAT data must contain five finite real image channels")
    return dict(zip(MAT_CHANNEL_UNITS, array.transpose(2, 1, 0), strict=True))


def _native_materials(maps, labels, names, t2prime_ms):
    if t2prime_ms is None or not np.isfinite(t2prime_ms) or t2prime_ms <= 0:
        raise ValueError("Native properties require an explicit positive T2-prime in ms")
    materials = {}
    for label, name in enumerate(names, 1):
        mask = labels == label
        if not mask.any():
            raise PhantomInputError(f"MRzero maps have no {name} samples")
        pd = float(np.median(maps["PD"][mask]))
        t1, t2 = (float(np.median(maps[key][mask])) * 1e3 for key in ("T1", "T2"))
        materials[name] = dict(PD=pd, T1=t1, T2=t2, T2s=1 / (1 / t2 + 1 / t2prime_ms))
    return materials


def _mrzero_brain(cfg, properties):
    settings = cfg["phantom"]
    axis = _grid(cfg, settings)
    width, spacing = settings["width_mm"], settings["spacing_mm"]
    try:
        path = _phantom_file(cfg)
    except OSError as error:
        raise PhantomInputError(f"MRzero source unavailable: {error}") from error
    maps = read_mrzero_maps(path)
    foreground = maps["PD"] > 0
    if any(np.any(maps[key][foreground] <= 0) for key in ("T1", "T2")):
        raise PhantomInputError("MRzero foreground T1 and T2 must be positive")
    tissues = cfg["tissues"]
    # Keep the reference classification fixed across both material models.
    source_t1 = maps["T1"] * 1e3
    t1 = np.array([tissue["T1"] for tissue in tissues.values()])
    source_labels = (np.argmin(np.abs(source_t1[..., None] - t1), axis=-1) + 1).astype(np.uint8)
    source_labels[~foreground] = 0
    provenance = dict(kind="mrzero", properties=properties,
                      source=settings.get("source_file", settings.get("source_url")),
                      sha256=sha256(path.read_bytes()).hexdigest(),
                      native_shape=list(source_labels.T.shape), channels=MAT_CHANNEL_UNITS)
    if properties == "native":
        prime = settings.get("native_t2prime_ms")
        basis = settings.get("native_t2prime_provenance")
        if not basis:
            raise ValueError("Native properties require documented T2-prime provenance")
        tissues = _native_materials(maps, source_labels, tissues, prime)
        provenance.update(estimator="native pixel median per nearest-Table-2-T1 class",
                          t2prime_ms=prime, t2prime_provenance=basis,
                          t2star_model="1/T2* = 1/T2 + 1/T2prime",
                          field_maps_used=False)
    native_spacing = width / max(source_labels.shape)
    y = axis / native_spacing + (source_labels.shape[0] - 1) / 2
    x = axis / native_spacing + (source_labels.shape[1] - 1) / 2
    iy, ix = np.meshgrid(y, x, indexing="ij")
    labels = map_coordinates(source_labels, [iy, ix], order=0, mode="grid-constant")
    return Brain(labels, axis, spacing, tissues, provenance=provenance)


def _shepp_logan(cfg, settings, reason=None):
    axis = _grid(cfg, settings)
    x, y = axis[None, :] * (2 / settings["width_mm"]), axis[:, None] * (2 / settings["width_mm"])
    intensity = np.zeros((axis.size, axis.size))
    support = np.zeros_like(intensity, dtype=bool)
    for i, (level, a, b, x0, y0, angle) in enumerate(ELLIPSES):
        cosine, sine = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
        xx = (x-x0)*cosine + (y-y0)*sine
        yy = -(x-x0)*sine + (y-y0)*cosine
        inside = (xx/a)**2 + (yy/b)**2 <= 1
        if i == 0:
            support = inside
        intensity[inside] += level
    tissues = cfg["tissues"]
    labels = np.zeros(intensity.shape, dtype=np.uint8)
    # Map discrete mathematical intensity bands to experiment compartments.
    bands = {"CSF": intensity < .15, "WM": (intensity >= .15) & (intensity < .25),
             "GM": intensity >= .25}
    for label, name in enumerate(tissues, 1):
        labels[support & bands[name]] = label
    return Brain(labels, axis, settings["spacing_mm"], tissues, provenance=dict(
        kind="shepp_logan", properties="table2", source="modified Shepp–Logan ellipses",
        compartments="synthetic intensity bands: CSF <0.15; WM [0.15,0.25); GM >=0.25",
        fallback_reason=reason))


def _validate_rois(brain, cfg):
    s = cfg["scenario1"]
    for name in brain.tissues:
        fractions = tissue_weights(brain.mask(name), brain.axis, s["FOV"], s["matrix"])
        if not (fractions >= cfg["phantom"]["roi_min_fraction"]).any():
            raise PhantomInputError(f"Phantom grid has no sufficiently pure {name} ROI")


def load_brain(cfg: dict) -> Brain:
    """Select a healthy phantom suitable for the Scenario 1 ROIs."""
    brain, _ = _select_brains(cfg, with_lesions=False)
    return brain


def load_study_brains(cfg: dict) -> tuple[Brain, Brain]:
    """Select a phantom suitable for both scenarios and prepare the lesions once."""
    return _select_brains(cfg, with_lesions=True)


def _select_brains(cfg: dict, *, with_lesions: bool) -> tuple[Brain, Brain | None]:
    def validate(brain):
        _validate_rois(brain, cfg)
        return brain, insert_lesions(brain, cfg) if with_lesions else None

    settings = cfg["phantom"]
    kind = settings.get("kind", "mrzero")
    properties = settings.get("properties", "table2")
    if kind not in ("mrzero", "shepp_logan") or properties not in ("table2", "native"):
        raise ValueError(f"Unsupported phantom selection: {kind}/{properties}")
    if kind == "shepp_logan":
        if properties == "native":
            raise ValueError("Native properties require the MRzero brain")
        return validate(_shepp_logan(cfg, settings))
    try:
        return validate(_mrzero_brain(cfg, properties))
    except PhantomInputError as error:
        if properties == "native" or not settings.get("allow_fallback", True):
            raise
        logging.getLogger(__name__).warning("Shepp–Logan fallback activated: %s", error)
        return validate(_shepp_logan(cfg, settings.get("fallback_grid", settings), str(error)))


def effective_config(cfg, brain):
    """Share phantom materials with predictions, acquisition and provenance."""
    cfg = {**cfg, "tissues": brain.tissues}
    output = Path(cfg["output"]["dir"])
    if brain.provenance.get("fallback_reason") and output.name != "shepp_logan_fallback":
        cfg["output"] = {**cfg["output"], "dir": str(output / "shepp_logan_fallback")}
    elif output.resolve() == Path("results").resolve():
        if brain.provenance.get("kind") == "shepp_logan":
            cfg["output"] = {**cfg["output"], "dir": str(output / "shepp_logan")}
        elif brain.provenance.get("properties") == "native":
            cfg["output"] = {**cfg["output"], "dir": str(output / "mrzero_native")}
    return cfg


def insert_lesions(brain: Brain, cfg: dict) -> Brain:
    """Place fixed disks in interior WM, far enough apart for local background ROIs."""
    settings = cfg["lesions"]
    diameters = settings["diameters_mm"]
    distance = distance_transform_edt(brain.mask("WM"), sampling=brain.spacing_mm)
    x, y = brain.axis[None, :], brain.axis[:, None]
    s2 = cfg["scenario2"]
    smallest_fov = min(s2["experiment_A"]["FOV"], *s2["experiment_B"]["FOVs"])
    separation = settings["min_separation_mm"]
    if not diameters or not np.isfinite([separation, *diameters]).all() or min(diameters) <= 0 or separation < 0:
        raise ValueError("Lesion diameters must be positive and separation must be nonnegative")
    labels = brain.labels.copy()
    lesion_label = len(brain.tissues) + 1
    lesions = []
    for diameter in sorted(diameters, reverse=True):
        radius = diameter / 2
        margin = max(separation / 2, radius + brain.spacing_mm)
        inside = (np.abs(x) < smallest_fov / 2 - margin) & (np.abs(y) < smallest_fov / 2 - margin)
        for placed in lesions:
            center_distance_sq = (x - placed.x_mm)**2 + (y - placed.y_mm)**2
            gap = max(separation, radius + placed.diameter_mm / 2 + brain.spacing_mm)
            inside &= center_distance_sq >= gap**2
        available = np.where(inside, distance, 0)
        row, col = np.unravel_index(np.argmax(available), available.shape)
        if available[row, col] < radius + brain.spacing_mm:
            raise PhantomInputError(f"No interior WM location for the {diameter:g} mm lesion")
        cx, cy = brain.axis[col], brain.axis[row]
        radius_squared = (x - cx)**2 + (y - cy)**2
        labels[radius_squared <= radius**2] = lesion_label
        lesions.append(Lesion(lesion_label, diameter, float(cx), float(cy)))
    tissues = {**brain.tissues, "lesion": settings}
    return replace(brain, labels=labels, tissues=tissues,
                   lesions=tuple(sorted(lesions, key=lambda lesion: lesion.diameter_mm)))
