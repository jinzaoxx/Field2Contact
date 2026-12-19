"""Opposing patch calibration on an object-frame spring surface in meters."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.distance import cdist

SPRINGS = {"wall": 720.0, "curvature": 260.0, "lining": 300.0, "gusset": 220.0}


def load_surface(path):
    fields = ("vertices", "faces", "edge_ids", "edge_types", "cand", "tips", "probes", "probe_ids")
    with np.load(path, allow_pickle=False) as archive:
        g = {k: archive[k] for k in fields}
    for key, shape in [("probes", (6, 2, 3)), ("probe_ids", (6, 2, 3)),
                       ("cand", (5, 3)), ("tips", (5, 2, 3))]:
        if g[key].shape != shape:
            raise ValueError(f"Expected {key} shape {shape}")
    for key, size in [("vertices", 3), ("faces", 3), ("edge_ids", 2)]:
        if g[key].ndim != 2 or g[key].shape[1] != size:
            raise ValueError(f"Invalid {key} array")
    if len(g["edge_types"]) != len(g["edge_ids"]):
        raise ValueError("Every spring needs one family label")
    for key in ("vertices", "cand", "tips", "probes"):
        if not np.isfinite(g[key]).all():
            raise ValueError(f"Non-finite {key}")
    for key in ("faces", "edge_ids", "probe_ids"):
        ids = g[key]
        if ids.dtype.kind not in "iu" or ids.min() < 0 or ids.max() >= len(g["vertices"]):
            raise ValueError(f"Invalid vertex indices in {key}")
    return g


def separate_patches(g):
    """Move a shared-vertex probe to the nearest disjoint closing line on a 0.5 mm grid."""
    changed = []
    for i, ids in enumerate(g["probe_ids"]):
        if not np.intersect1d(*ids).size:
            continue
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulator"))
        try:
            from surface import project
        finally:
            sys.path.pop(0)
        midpoint = g["probes"][i].mean(0)
        candidates = []
        for a in range(-5, 6):
            for b in range(-5, 6):
                try:
                    hit = project(g["vertices"], g["faces"], midpoint + 0.0005 * np.array([a, 0, b]))
                except ValueError:
                    continue
                if not np.intersect1d(*hit[2]).size:
                    distance = float(np.linalg.norm((midpoint - hit[0])[[0, 2]]))
                    candidates.append((distance, hit))
        if not candidates:
            raise ValueError(f"No disjoint patches near station {i + 1}")
        distance, hit = min(candidates, key=lambda p: p[0])
        g["probe_ids"][i], g["probes"][i] = hit[2], hit[1]
        changed.append(dict(station=i + 1, shift_mm=1000 * distance))
    return changed


def spring_constants(g, layout, ratio):
    """Synthetic stiffness assignment by long-axis midpoint of each edge."""
    if layout not in ("L", "R") or ratio not in (4, 10):
        raise ValueError("Expected layout L or R and contrast 4 or 10")
    x = g["vertices"][:, 0]
    left = x[g["edge_ids"]].mean(1) < (x.min() + x.max()) / 2
    base = np.asarray([SPRINGS[family] for family in g["edge_types"]])
    return base * np.where(left if layout == "L" else ~left, 1.5, 1.5 / ratio)


def probe(vertices, edges, stiffness, ids, tips):
    """Impose a total 0.5 mm closure and solve for the free vertices."""
    if np.intersect1d(*ids).size:
        raise ValueError("The two clamped faces share a vertex")
    axis = tips[1] - tips[0]
    span = np.linalg.norm(axis)
    if span <= 0.0005:
        raise ValueError("Probe opening is too narrow")
    axis /= span
    rest = np.linalg.norm(vertices[edges[:, 1]] - vertices[edges[:, 0]], axis=1)
    free = np.min(np.linalg.norm(vertices[:, None] - tips, axis=-1), axis=1) < 0.022
    free[ids.ravel()] = False
    fixed = vertices.copy()
    fixed[ids[0]] += 0.00025 * axis
    fixed[ids[1]] -= 0.00025 * axis

    def energy(q, details=False):
        v = fixed.copy()
        v[free] += q.reshape(-1, 3)
        delta = v[edges[:, 1]] - v[edges[:, 0]]
        length = np.linalg.norm(delta, axis=1)
        extension = length - rest
        tension = stiffness * extension
        force = tension[:, None] * delta / np.maximum(length[:, None], 1e-12)
        grad = np.zeros_like(vertices)
        np.add.at(grad, edges[:, 1], force)
        np.add.at(grad, edges[:, 0], -force)
        if details:
            return grad
        return 0.5 * np.sum(tension * extension), grad[free].ravel()

    q = np.zeros(3 * free.sum())
    if len(q):
        solution = minimize(energy, q, jac=True, method="L-BFGS-B",
                            options=dict(maxiter=800, ftol=1e-15, gtol=1e-7))
        q = solution.x
    grad = energy(q, details=True)
    residual = float(np.abs(grad[free]).max(initial=0))
    f = grad[ids].sum(1)
    reaction = 0.5 * np.dot(f[0] - f[1], axis)
    if (not np.isfinite(grad).all() or residual >= 1e-4 or
            np.abs(grad.sum(0)).max() >= 1e-9 or reaction <= 0):
        raise RuntimeError("Invalid force balance or nonpositive reaction at probe")
    return 0.5 / reaction, residual


def weights(points, probes):
    d = cdist(points, probes.reshape(12, 3)).reshape(len(points), 6, 2).min(2)
    w = 1.0 / (d ** 2 + 0.004 ** 2)
    return w / w.sum(axis=1, keepdims=True)


def calibrate(g, layout, ratio):
    corrections = separate_patches(g)
    stiffness = spring_constants(g, layout, ratio)
    results = [probe(g["vertices"], g["edge_ids"], stiffness, ids, tips)
               for ids, tips in zip(g["probe_ids"], g["probes"])]
    compliance, residual = np.asarray(results).T
    w = weights(g["tips"].reshape(10, 3), g["probes"]).reshape(5, 2, 6).mean(1)
    y = np.log(compliance)
    direct = np.column_stack([w @ y, w @ (y - y.mean()), np.full(5, y.mean()), np.full(5, y.std())])
    return direct, compliance, residual, corrections
