"""Run geometry checks only. Never loads policy weights, demonstrations or rollouts."""

import hashlib

import numpy as np
import trimesh
from PIL import Image
from scipy.spatial import cKDTree

from holdout import HERE, dump, read, sha
from metric import (
    canonical,
    conn_meshes,
    edges_for,
    interior_edges,
    load_scene,
    points,
    project,
    reduce_mesh,
)


def fingerprint(vertices):
    # Translation-, order- and axis-sign-invariant check on canonical vertices.
    q = np.rint(np.abs(vertices - vertices.mean(0)) * 1e5).astype("<i4")
    return hashlib.sha256(q[np.lexsort(q.T)].tobytes()).hexdigest()


def convert(r, D):
    k = r["name"]
    o = D / "objects" / k
    o.mkdir(exist_ok=True, parents=True)
    p = D / "sources" / (k + ".glb")
    assert sha(p) == r["sha"]
    v0, f, uv, mat, col = load_scene(p, o)
    v, axes, shift = canonical(v0, f, k)
    geom_hash = fingerprint(v)
    pv, pf = reduce_mesh(conn_meshes(v, f)[0], 78)
    vp = np.zeros(len(pv), dtype="i4")
    fp = np.zeros(len(pf), dtype="i4")
    e, t = edges_for(pv, pf, vp, [(0, np.arange(len(pv)), pf)])
    e, t = interior_edges(pv, e, t)
    stiff = np.array(
        [dict(wall=720.0, curvature=260.0, lining=300.0, gusset=220.0)[x] for x in t]
    ) * np.clip(r["E_kPa"] / 100.0, 0.35, 2.0)
    pc = col[cKDTree(v).query(pv)[1]]
    try:
        pairs = points(pv, pf, np.linspace(0.24, 0.76, 5))
        probes = points(pv, pf, np.linspace(0.22, 0.78, 6))
    except ValueError as exc:
        if str(exc) != "no pair":
            raise
        return dict(
            **r,
            status="exclude",
            reason="incomplete_R17_pair_or_probe_grid",
            geometry_sha=geom_hash,
        )
    pts, _ = trimesh.sample.sample_surface(
        trimesh.Trimesh(v, f, process=False), 10000, seed=812
    )
    err = np.linalg.norm(pts - project(pv, pf, pts)[2], axis=1) * 1e3
    np.savez_compressed(
        o / "visual.npz",
        visual_vertices=v,
        visual_faces=f,
        visual_uv=uv,
        visual_vertex_colors=col,
        face_material_ids=mat,
    )
    np.savez_compressed(
        o / "physics.npz",
        vertices=pv,
        faces=pf,
        face_part=fp,
        vertex_part=vp,
        vertex_colors=pc,
        edge_ids=e,
        edge_types=t,
        stiff=stiff,
        mass=r["mass_g"] / 1000.0,
        cand=np.array([q[0] for q in pairs]),
        tips=np.array([q[1] for q in pairs]),
        probes=np.array([q[1] for q in probes]),
        probe_ids=np.array([q[2] for q in probes]),
        bary=np.array([q[3] for q in probes]),
    )
    widths = np.array([np.linalg.norm(q[1][0] - q[1][1]) * 1000 for q in pairs])
    rules = read(HERE / "preregister.json")["rules"]
    lo, hi = rules["tip_width_mm"]
    reasons = []
    if ((widths >= lo) & (widths <= hi)).sum() < rules["minimum_admissible_pairs"]:
        reasons.append("width")
    if np.percentile(err, 95) > rules["projection_p95_mm_max"]:
        reasons.append("projection_error")
    textures = sorted(o.glob("texture_*.png"))
    if rules["require_texture"] and not textures:
        reasons.append("no_texture")
    for texture in textures:
        with Image.open(texture) as im:
            im.verify()
    d = dict(
        **r,
        geometry_sha=geom_hash,
        axes=axes,
        translation=shift,
        extent_mm=np.ptp(v, axis=0) * 1000,
        mesh_sha=sha(o / "physics.npz"),
        visible_sha=sha(o / "visual.npz"),
        projection_p95_mm=np.percentile(err, 95),
        widths_mm=widths,
        status="exclude" if reasons else "pass",
        reason=",".join(reasons),
    )
    dump(o / "meta.json", d)
    return d
