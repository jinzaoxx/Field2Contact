"""Copy the 67 frozen C1 IDs into an independently checked geometry release."""

import argparse
import csv
import json
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from repair import HERE, inspect_static, jaw, read, repair, require, sha


def copy_checked(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copyfile(src, dst)
    require(sha(src) == sha(dst), str(dst))


def process(args):
    root, out, r, flags, action = args
    k = r["name"]
    a = root / "objects" / k
    b = out / "objects" / k
    p = a / "physics.npz"
    q = b / "physics.npz"
    require(sha(p) == flags["sha256"], k)
    require(sha(root / "sources" / (k + ".glb")) == r["sha"], k)
    with np.load(p, allow_pickle=False) as old:
        g = dict(old)
    if action == "build":
        copy_checked(root / "sources" / (k + ".glb"), out / "sources" / (k + ".glb"))
        for f in [
            a / "visual.npz",
            a / "materials.json",
            *sorted(a.glob("texture_*.png")),
        ]:
            copy_checked(f, b / f.name)
        if not q.exists():
            try:
                repair(g, p, r, out)
            except ValueError as exc:
                if "No eligible geometry" not in str(exc):
                    raise
                return dict(
                    name=k, category=r["category"], status="unresolved", reason=str(exc)
                )
    meta = read(b / "meta.json")
    require(meta["mesh_sha"] == sha(q) and meta["original_sha"] == sha(p), k)
    require(sha(b / "visual.npz") == meta["visual_sha"], k)
    require(sha(out / "sources" / (k + ".glb")) == r["sha"], k)
    checks = inspect_static(q)
    reasons = [] if checks["flag"] == "pass" else [checks["flag"]]
    if meta["new_p95_mm"] > 5.0:
        reasons.append("projection_over_5mm")
    if (flags["flag"] == "pass") != (sha(q) == sha(p)):
        reasons.append("unexpected_change")
    with np.load(q, allow_pickle=False) as z:
        require(
            np.array_equal(z["cand"], g["cand"])
            and np.array_equal(z["mass"], g["mass"]),
            k,
        )
        for j, cmd in enumerate(g["cand"]):
            _, tips, *_ = jaw(z["vertices"], z["faces"], cmd)
            if not np.allclose(tips, z["tips"][j]):
                reasons.append(f"contact_{j}")
        probe = np.einsum("ijk,ijkl->ijl", z["bary"], z["vertices"][z["probe_ids"]])
        require(probe.shape == (6, 2, 3) and np.allclose(probe, z["probes"]), k)
    return dict(
        name=k,
        category=r["category"],
        status="unresolved" if reasons else "pass",
        reason="|".join(reasons),
        operator=meta["operator"],
        source_sha=r["sha"],
        original_sha=sha(p),
        mesh_sha=sha(q),
        visual_sha=meta["visual_sha"],
        new_cross=checks["proper_cross_pairs"],
        euler=checks["euler"],
        edge_min_mm=checks["edge_min_mm"],
        old_p95_mm=meta["old_p95_mm"],
        new_p95_mm=meta["new_p95_mm"],
        center_max_mm=meta["center_max_mm"],
        tip_max_mm=meta["tip_max_mm"],
        probe_max_mm=meta["probe_max_mm"],
    )


def inventory(out):
    return {
        str(p.relative_to(out)): sha(p)
        for p in sorted(out.rglob("*"))
        if p.is_file() and p != out / "freeze.json"
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["build", "verify"])
    p.add_argument("original", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=1, choices=range(1, 5))
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Use standard nonoptimized Python")
    root, out = args.original, args.out
    require(
        not out.resolve().is_relative_to(root.resolve())
        and not root.resolve().is_relative_to(out.resolve()),
        "separate input and output roots required",
    )
    src = read(root / "source.json")
    require(
        sha(root / "source.json") == sha(HERE.parent / "holdout/source.json")
        and sha(root / "freeze.json") == sha(HERE.parent / "holdout/freeze.json"),
        "C1 source reference",
    )
    with (HERE / "C1_static.csv").open() as f:
        flags = {row["name"]: row for row in csv.DictReader(f)}
    require(
        len(src) == 67 and {r["name"] for r in src} == set(flags), "C1 cohort mismatch"
    )
    lock = out / "freeze.json"
    if args.action == "build":
        require(not lock.exists(), "Version already frozen. Use verify.")
    jobs = [(root, out, r, flags[r["name"]], args.action) for r in src]
    with ProcessPoolExecutor(args.workers) as pool:
        rows = list(pool.map(process, jobs))
    bad = [r for r in rows if r["status"] != "pass"]
    if args.action == "build":
        copy_checked(root / "source.json", out / "source.json")
        with (out / "audit.csv").open("w", newline="") as f:
            w = csv.DictWriter(
                f, fieldnames=list(dict.fromkeys(k for r in rows for k in r))
            )
            w.writeheader()
            w.writerows(rows)
    if bad:
        print("Unresolved IDs:", [(r["name"], r["reason"]) for r in bad])
        raise RuntimeError("Incomplete geometry, no seal created")
    if args.action == "build":
        record = dict(
            version="C1-v2",
            parent_sha256=sha(root / "freeze.json"),
            n_scans=len(rows),
            n_categories=len({r["category"] for r in rows}),
            n_changed=sum(r["mesh_sha"] != r["original_sha"] for r in rows),
            n_policy_rollouts_at_construction=0,
            files=inventory(out),
        )
        lock.write_text(json.dumps(record, indent=2) + "\n")
    require(read(lock)["files"] == inventory(out), "C1-v2 file hashes")
    if (HERE / "C1_v2.sha256").exists():
        require(
            sha(lock) == (HERE / "C1_v2.sha256").read_text().split()[0],
            "Published C1-v2 hash",
        )
    print(
        "C1-v2 verified",
        len(rows),
        "original IDs",
        read(lock)["n_changed"],
        "changed proxies",
        sha(lock),
    )


if __name__ == "__main__":
    main()
