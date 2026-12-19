"""Metrics on the full simulated time series. Build mesh_audit/libscreen.so first."""

from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mesh_audit"))
from mesh_audit import screen, topology
from surface import measured_closure


def signed_turn(x, y):
    a, b = x - x.mean(0), y - y.mean(0)
    u, _, vt = np.linalg.svd(a.T @ b)
    r = (u @ np.diag([1.0, 1.0, np.linalg.det(u @ vt)]) @ vt).T
    return np.rad2deg(np.arctan2(r[1, 0], r[0, 0]))


def score(g, mesh, path, goal, weights, warnings, turn):
    with np.load(path, allow_pickle=False) as z:
        v = z["vertices"].astype(float)
        t = z["times"]
        ref = z["reference_vertices"]
        ph = z["phases"]
        forces = z["force_by_part"].sum(2)
        table = z["table_force"]
    assert np.isfinite(v).all() and np.allclose(np.diff(t), 0.003)
    f = g["faces"]
    audit = screen(np.concatenate(([g["vertices"], ref], v)), f)
    old = audit[2:, 2]
    sampled = old[np.r_[0 : len(old) : 32, len(old) - 1]]
    e = g["edge_ids"]

    def lengths(x):
        return np.linalg.norm(x[..., e[:, 0], :] - x[..., e[:, 1], :], axis=-1)

    l0 = lengths(ref)
    valid = l0 > 0.0005
    ratio = lengths(v[::16])[:, valid] / l0[valid]
    closed = topology(f, v.shape[1])["closed"]
    strict = bool(
        closed
        and not warnings
        and np.quantile(ratio, 0.99) < 2
        and ratio.max() < 4
        and not audit[:, 0].any()
        and not audit[:, 5].any()
        and (audit[:, 4] * audit[1, 4] > 0).all()
    )
    g0 = ph == "grasp"
    carry = ph == "carry"
    settle = ph == "settle"
    com = v.mean(1)
    bilateral = forces.min(1) > 0.12
    grip = bool(
        weights is not None
        and ((t >= t[g0][-1] - 0.1) & g0 & bilateral).sum() * 0.003 >= 0.05
    )
    lift = 1000 * (com[carry, 2].min() - ref.mean(0)[2])
    held = bool(
        grip
        and lift > 40
        and bilateral[carry].mean() >= 0.90
        and (table[carry] < 0.10).mean() >= 0.95
    )
    offset = np.linalg.norm(com[-1, :2] - goal[:2]) * 1000
    tail = com[t > t[-1] - 0.2]
    drift = np.linalg.norm(tail - tail[0], axis=1).max() * 1000
    landing = bool(
        (forces[settle].sum(1) < 0.10).mean() > 0.90
        and (table[settle] > 0.20).mean() > 0.90
        and offset <= 25
        and drift <= 3
    )
    short = full = None
    if grip:
        mask = np.isin(ph, ["grasp", "lift", "carry"])
        gauge = measured_closure(v, ref, weights, mask)
        if gauge is not None:
            short = 100 * gauge["peak"] / gauge["reference_span"]
            full = (
                100
                * gauge["closure"][mask | np.isin(ph, ["place", "release"])].max()
                / gauge["reference_span"]
            )
    local = bool(held and strict and short is not None and short <= 15)
    turn_ok = True
    extra = {}
    if turn:
        lift_window = v[(ph == "lift") & (t >= t[ph == "lift"][-1] - 0.12)].mean(0)
        end = v[carry & (t >= t[carry][-1] - 0.2)]
        observed = np.array([signed_turn(lift_window, x) for x in end])
        err = abs(observed - turn).max()
        motion = np.linalg.norm((end.mean((0, 1)) - lift_window.mean(0))[:2]) * 1000
        turn_ok = bool(err <= 12 and motion <= 35)
        extra = dict(
            yaw_deg=observed.mean(),
            max_error_deg=err,
            translation_mm=motion,
            inspection=local and turn_ok,
        )
    return dict(
        mesh=sha256(mesh.read_bytes()).hexdigest(),
        trace=sha256(path.read_bytes()).hexdigest(),
        new_surface_cross_frames=int(np.count_nonzero(sampled)),
        max_new_surface_cross_pairs=int(sampled.max()),
        strict=strict,
        grip=grip,
        held=held,
        min_lift_mm=lift,
        peak_shortening_pct=short,
        peak_through_release_pct=full,
        placement_mm=offset,
        drift_mm=drift,
        stable_place=landing,
        local=local,
        complete=bool(local and turn_ok and landing and full <= 15),
        warnings=warnings,
        **extra,
    )
