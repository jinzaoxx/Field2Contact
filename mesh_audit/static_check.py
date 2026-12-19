"""Inspect initial collision geometry without policy evaluation, selection or asset changes."""

import argparse
import csv
from collections import Counter
from pathlib import Path

import numpy as np
import open3d as o3d

from mesh_audit import screen, sha, topology


def static(p):
    with np.load(p, allow_pickle=False) as z:
        v = z["vertices"]
        f = z["faces"]
    topo = topology(f, len(v))
    count, _, _, _, vol, degenerate = screen(v[None], f)[0]
    edge = np.linalg.norm(v[f] - v[f[:, [1, 2, 0]]], axis=2)
    m = o3d.geometry.TriangleMesh(
        o3d.utility.Vector3dVector(v), o3d.utility.Vector3iVector(f)
    )
    integrity = bool(
        m.is_watertight()
        and m.is_orientable()
        and m.is_edge_manifold(False)
        and m.is_vertex_manifold()
        and not m.is_self_intersecting()
    )
    reasons = []
    if not topo["closed"]:
        reasons.append("open_or_nonmanifold_or_winding")
    if topo["euler"] != 2:
        reasons.append("euler_not_two")
    if count:
        reasons.append("proper_crossing")
    if degenerate:
        reasons.append("degenerate")
    if vol <= 0:
        reasons.append("orientation")
    if not integrity:
        reasons.append("open3d_integrity")
    if edge.min() < 0.003:
        reasons.append("short_edge")
    return dict(
        sha256=sha(p),
        vertices=len(v),
        faces=len(f),
        **topo,
        proper_cross_pairs=int(count),
        degenerate_faces=int(degenerate),
        open3d_pass=int(integrity),
        outward=int(vol > 0),
        edge_min_mm=float(edge.min() * 1000),
        flag="|".join(reasons) or "pass",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Verified C1 input directory")
    parser.add_argument(
        "output", type=Path, help="New CSV outside the frozen directory"
    )
    opt = parser.parse_args()
    if opt.output.resolve().is_relative_to(opt.root.resolve()):
        raise ValueError("output must be outside frozen root")
    with (opt.root / "allowlist.csv").open() as f:
        source = list(csv.DictReader(f))
    if len({r["name"] for r in source}) != 67:
        raise ValueError("unexpected set")
    rows = []
    for r in source:
        name = r["name"]
        if not name.replace("-", "").isalnum():
            raise ValueError("invalid scan name")
        report = static(opt.root / "objects" / name / "physics.npz")
        if report["sha256"] != r["mesh_sha"]:
            raise ValueError("wrong mesh: " + name)
        rows.append(dict(name=name, category=r["category"], **report))
    with opt.output.open("x", newline="") as out:
        w = csv.DictWriter(out, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(
        "N", len(rows), "FLAGS", Counter(v for r in rows for v in r["flag"].split("|"))
    )


if __name__ == "__main__":
    main()
