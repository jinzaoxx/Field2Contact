"""Recompute candidate-level S and optional W descriptors from a spring mesh."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from probes import calibrate, load_surface

DATA = Path(__file__).resolve().parents[1] / "reproduction/data"


def reference_row(name, layout, ratio):
    with (DATA / "development.csv").open() as f:
        dev = list(csv.DictReader(f))
    with (DATA / "cases.csv").open() as f:
        test = list(csv.DictReader(f))
    matches = [i for i, row in enumerate(dev + test)
               if row["k"] == name and row["layout"] == layout
               and int(row.get("ratio", 10)) == ratio and int(row.get("alt", 0)) == 0]
    if len(matches) != 1:
        raise ValueError("No unique feature reference for this scan, layout and ratio")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry", type=Path, help="physics.npz for one object")
    parser.add_argument("--layout", choices=["L", "R"], required=True)
    parser.add_argument("--ratio", type=int, choices=[4, 10], default=10)
    parser.add_argument("--output", type=Path, required=True, help="output .npz file")
    parser.add_argument("--kaolin-physics", type=Path, help="fit W with a pinned Kaolin source checkout")
    parser.add_argument("--updates", type=int, default=2500)
    parser.add_argument("--verify", metavar="SCAN", help="compare with a cached scan key")
    args = parser.parse_args()
    if args.output.suffix != ".npz" or args.geometry.resolve() == args.output.resolve():
        parser.error("Choose a separate output .npz")
    if args.updates <= 0 or (args.verify and args.kaolin_physics and args.updates != 2500):
        parser.error("Use positive updates and 2500 for W verification")
    g = load_surface(args.geometry)
    direct, c, residual, changes = calibrate(g, args.layout, args.ratio)
    arrays = dict(S=direct, compliance_mm_per_N=c, residual_N=residual, probes=g["probes"],
                  layout=args.layout, ratio=args.ratio)
    report = dict(layout=args.layout, ratio=args.ratio, corrections=changes,
                  probes_mm_per_N=c.tolist(), max_residual_N=float(residual.max()))
    if args.kaolin_physics:
        from field import field_features
        arrays.update(field_features(g, c, args.kaolin_physics, args.updates))
        report["updates"] = args.updates
    if args.verify:
        row = reference_row(args.verify, args.layout, args.ratio)
        report.update(scan=args.verify, cache_row=row)
        with np.load(DATA / "features.npz", allow_pickle=False) as z:
            np.testing.assert_allclose(g["cand"], z["q"][row], atol=1e-10, rtol=0)
            for key in ("S", "W") if "W" in arrays else ("S",):
                ref = z[key][row]
                report[key + "_max_abs_error"] = float(np.max(np.abs(arrays[key] - ref)))
                np.testing.assert_allclose(arrays[key], ref, atol=1e-8, rtol=1e-7)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(args.output, **arrays)
    args.output.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
