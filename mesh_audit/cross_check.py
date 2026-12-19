"""Validate the crossing flags on a fixed, outcome-independent subset of old B traces."""

import argparse
import json
from pathlib import Path

import numpy as np
import open3d as o3d

from mesh_audit import screen, sha

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("objects", type=Path)
    parser.add_argument("rollouts", type=Path)
    args = parser.parse_args()
    findings = []
    for r in json.loads((HERE / "B_sources.json").read_text()):
        k = r["name"]
        pose = 603 if r["index"] % 2 else 637
        tr = args.rollouts / f"{k}_L_{pose}_0.npz"
        physics = args.objects / k / "physics.npz"
        record = json.loads(tr.with_suffix(".json").read_text())
        if record["mesh"] != sha(physics) or record["trace"] != sha(tr):
            raise ValueError(f"Archive mismatch: {k}")
        with (
            np.load(physics, allow_pickle=False) as m,
            np.load(tr, allow_pickle=False) as z,
        ):
            v = np.concatenate(
                ([m["vertices"], z["reference_vertices"]], z["vertices"][::126])
            )
            faces = m["faces"]
        hits = screen(v, faces)[:, 0]
        external = []
        for frame in v:
            mesh = o3d.geometry.TriangleMesh(
                o3d.utility.Vector3dVector(frame), o3d.utility.Vector3iVector(faces)
            )
            external.append(len(mesh.get_self_intersecting_triangles()))
        findings.append(
            dict(
                k=k,
                n=len(hits),
                our=hits.astype(int).tolist(),
                open3d=external,
                n_flag_differences=int(np.sum((hits > 0) != (np.array(external) > 0))),
                n_count_differences=int(np.sum(hits != np.array(external))),
            )
        )
    if findings != json.loads((HERE / "detector_check.json").read_text()):
        raise ValueError("Audit differs from reference")
    print("Open3D check matches the archived comparison.")


if __name__ == "__main__":
    main()
