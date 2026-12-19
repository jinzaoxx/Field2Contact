"""Repair a coarse metric proxy without changing source scans or policy commands."""

import argparse
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "holdout"))
from convert import convert
from holdout import BASE, download, read, require
from metric import edges_for, interior_edges, jaw
from metric import project as closest
from scipy.spatial import cKDTree

from mesh_audit import screen, sha, topology
from static_check import static as inspect_static
from water import water


def radial(v, c):
    u = v - c
    h = ConvexHull(u / np.linalg.norm(u, axis=1, keepdims=True))
    if h.equations[:, 3].max() >= 0 or len(h.vertices) != len(v):
        return None
    f = h.simplices.copy()
    t = u[f]
    neg = (
        np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
        < 0
    )
    f[neg] = f[neg, ::-1]
    return f


def sample(v, f):
    return trimesh.sample.sample_surface(
        trimesh.Trimesh(v, f, process=False), 10000, seed=812
    )[0]


def error(v, f, q):
    return np.linalg.norm(closest(v, f, q)[2] - q, axis=1) * 1000


def eval_mesh(g, v, f, pts):
    topo = topology(f, len(v))
    sc = screen(v[None], f)[0]
    if not (
        topo["closed"]
        and topo["euler"] == 2
        and sc[0] == 0
        and sc[4] > 0
        and sc[5] == 0
    ):
        return None
    try:
        pairs = [jaw(v, f, q) for q in g["cand"]]
        probes = [jaw(v, f, q.mean(axis=0)) for q in g["probes"]]
    except ValueError:
        return None
    center = np.linalg.norm(np.array([r[0] for r in pairs]) - g["cand"], axis=1) * 1000
    tips = np.linalg.norm(np.array([r[1] for r in pairs]) - g["tips"], axis=-1) * 1000
    probe = (
        np.linalg.norm(np.array([r[1] for r in probes]) - g["probes"], axis=-1) * 1000
    )
    err = error(v, f, pts)
    es = np.linalg.norm(v[f] - v[f[:, [1, 2, 0]]], axis=2) * 1000
    if es.min() < 3.0:
        return None
    p95 = np.percentile(err, 95)
    score = (
        p95
        + np.mean(tips) * 0.2
        + np.mean(probe) * 0.1
        + center.max() * 0.1
        + max(0.0, 3.0 - es.min())
    )
    report = dict(
        score=float(score),
        new_p95_mm=float(p95),
        visual_max_mm=float(err.max()),
        center_max_mm=float(center.max()),
        tip_max_mm=float(tips.max()),
        probe_max_mm=float(probe.max()),
        edge_min_mm=float(es.min()),
        edge_max_mm=float(es.max()),
        min_width_mm=float(
            min(np.linalg.norm(r[1][1] - r[1][0]) * 1000 for r in pairs)
        ),
        max_width_mm=float(
            max(np.linalg.norm(r[1][1] - r[1][0]) * 1000 for r in pairs)
        ),
        signed_volume_cm3=float(sc[4] * 1e6),
    )
    return report, pairs, probes


def repair(g, original, record, output):
    k = record["name"]
    v = g["vertices"]
    old = g["faces"]
    vp = original.with_name("visual.npz")
    assert sha(vp) == read(original.with_name("meta.json"))["visible_sha"]
    with np.load(vp, allow_pickle=False) as z:
        vv = z["visual_vertices"]
        vf = z["visual_faces"]
        pts = sample(vv, vf)
    oldv = v.copy()
    result = eval_mesh(g, v, old, pts)
    op = "original"
    f = old
    if not result:
        pool = []
        bb = (v.min(0) + v.max(0)) * 0.5
        anchors = {"median": np.median(v, axis=0), "mean": v.mean(0), "box": bb}
        for key, c in anchors.items():
            ff = radial(v, c)
            if ff is None:
                continue
            r = eval_mesh(g, v, ff, pts)
            if r is not None:
                pool.append((r[0]["score"], key, r, v, ff))
        for pitch in [0.001, 0.0014]:
            u, ff = water(vv, vf, pitch, v)
            r = eval_mesh(g, u, ff, pts)
            if r is not None:
                pool.append((r[0]["score"], f"water-{pitch * 1000:.1f}", r, u, ff))
        if (
            not pool
            or min(r[2][0]["center_max_mm"] for r in pool) > 2
            or min(r[2][0]["new_p95_mm"] for r in pool) > 3
        ):
            for pitch in [0.0012, 0.0016, 0.0018, 0.002]:
                u, ff = water(vv, vf, pitch, v)
                r = eval_mesh(g, u, ff, pts)
                if r is not None:
                    pool.append((r[0]["score"], f"water-{pitch * 1000:.1f}", r, u, ff))
        # The smallest held-out scans may need a coarser sampling lattice to
        # retain the same 3 mm minimum edge. No feasible B mesh uses this branch.
        if not pool:
            for pitch in [0.0022, 0.0024, 0.0026]:
                u, ff = water(vv, vf, pitch, v)
                r = eval_mesh(g, u, ff, pts)
                if r is not None:
                    pool.append((r[0]["score"], f"water-{pitch * 1000:.1f}", r, u, ff))
        if not pool:
            raise ValueError(f"No eligible geometry for {k}")
        _, op, result, v, f = min(pool, key=lambda q: q[0])
    rep, pairs, probes = result
    ng = {t: a for t, a in g.items() if t != "source_key"}
    if op != "original":
        e, t = edges_for(
            v, f, np.zeros(len(v), dtype="i4"), [(0, np.arange(len(v)), f)]
        )
        e, t = interior_edges(v, e, t)
        s = np.array(
            [
                dict(wall=720.0, curvature=260.0, lining=300.0, gusset=220.0)[x]
                for x in t
            ]
        ) * np.clip(record["E_kPa"] / 100.0, 0.35, 2.0)
        ng.update(
            vertices=v,
            vertex_part=np.zeros(len(v), dtype="i4"),
            vertex_colors=g["vertex_colors"][cKDTree(oldv).query(v)[1]],
            faces=f,
            face_part=np.zeros(len(f), dtype="i4"),
            edge_ids=e,
            edge_types=t,
            stiff=s,
            tips=np.array([x[1] for x in pairs]),
            probes=np.array([x[1] for x in probes]),
            probe_ids=np.array([x[2] for x in probes]),
            bary=np.array([x[3] for x in probes]),
        )
    assert np.array_equal(ng["cand"], g["cand"])
    oldtop = topology(old, len(oldv))
    olde = set(map(tuple, g["edge_ids"]))
    newe = set(map(tuple, ng["edge_ids"]))
    dst = output / "objects" / k
    dst.mkdir(parents=True, exist_ok=True)
    final = dst / "physics.npz"
    if final.exists():
        raise FileExistsError(final)
    if op == "original":
        if not final.exists():
            final.write_bytes(original.read_bytes())
        assert sha(final) == sha(original)
    else:
        np.savez_compressed(final, **ng)
    detail = dict(
        key=k,
        operator=op,
        original_sha=sha(original),
        mesh_sha=sha(final),
        visual_sha=sha(vp),
        source_vertices=len(oldv),
        vertices=len(v),
        old_faces=len(old),
        new_faces=len(f),
        old_euler=oldtop["euler"],
        old_cross=int(screen(oldv[None], old)[0, 0]),
        new_cross=int(screen(v[None], f)[0, 0]),
        old_p95_mm=float(np.percentile(error(oldv, old, pts), 95)),
        new_to_visual_p95_mm=float(np.percentile(error(vv, vf, sample(v, f)), 95)),
        removed_edges=len(olde - newe),
        added_edges=len(newe - olde),
        **rep,
    )
    center = np.linalg.norm(np.array([r[0] for r in pairs]) - g["cand"], axis=1) * 1000
    tips = np.linalg.norm(np.array([r[1] for r in pairs]) - g["tips"], axis=-1) * 1000
    (dst / "meta.json").write_text(
        json.dumps(
            dict(**detail, center_delta_mm=center.tolist(), jaw_delta_mm=tips.tolist()),
            indent=2,
        )
    )
    print(
        k,
        op,
        *[
            round(detail[t], 2)
            for t in (
                "old_p95_mm",
                "new_p95_mm",
                "center_max_mm",
                "tip_max_mm",
                "edge_min_mm",
            )
        ],
        flush=True,
    )
    return detail


def rebuild_one(args):
    record, root, expected, action = args
    key = record["name"]
    require(
        key.replace("-", "").isalnum() and record["url"] == BASE + key + ".glb",
        "Unexpected source",
    )
    src = root / "original"
    dst = root / "repaired"
    if action == "fetch":
        (src / "sources").mkdir(parents=True, exist_ok=True)
        download(record, src)
        return key
    original = src / "objects" / key / "physics.npz"
    final = dst / "objects" / key / "physics.npz"
    if action == "build" and not original.exists():
        convert(record, src)
    require(sha(original) == expected["original_sha"], "Original mesh differs: " + key)
    require(
        sha(original.with_name("visual.npz")) == expected["visual_sha"],
        "Scan geometry differs: " + key,
    )
    with np.load(original, allow_pickle=False) as z:
        g = dict(z)
    if action == "build" and not final.exists():
        repair(g, original, record, dst)
    require(sha(final) == expected["mesh_sha"], "Rebuilt mesh differs: " + key)
    require(
        inspect_static(final)["flag"] == "pass",
        "Mesh failed topology or crossing checks: " + key,
    )
    with np.load(final, allow_pickle=False) as z:
        require(
            np.array_equal(z["cand"], g["cand"])
            and np.array_equal(z["mass"], g["mass"]),
            key,
        )
        for j, q in enumerate(g["cand"]):
            _, pair, *_ = jaw(z["vertices"], z["faces"], q)
            require(np.allclose(z["tips"][j], pair), f"Projection mismatch {key}/{j}")
        points = np.einsum("ijk,ijkl->ijl", z["bary"], z["vertices"][z["probe_ids"]])
        require(np.allclose(points, z["probes"]), f"Probe mismatch {key}")
    return key


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["fetch", "build", "verify"])
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--workers", type=int, choices=range(1, 5), default=1)
    opt = p.parse_args()
    if not __debug__:
        raise RuntimeError("Do not run optimized Python")
    with (HERE / "audit.csv").open() as f:
        expected = {r["key"]: r for r in csv.DictReader(f)}
    records = read(HERE / "B_sources.json")
    require(
        {r["name"] for r in records} == set(expected)
        and len(records) == len(expected) == 30,
        "B split",
    )
    jobs = [(r, opt.data, expected[r["name"]], opt.action) for r in records]
    with ProcessPoolExecutor(opt.workers) as pool:
        keys = list(pool.map(rebuild_one, jobs))
    print(f"{opt.action} complete: {len(keys)} Squash scans in B")


if __name__ == "__main__":
    main()
