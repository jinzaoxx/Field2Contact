"""Refit the same contact trees and recompute primary-pose choices on repaired surfaces."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd


def reconstruct(cases, features, proposals, updates):
    from contacts import ARMS, BACKENDS, SEEDS, choose, distances, fit_scores

    # The two assigned-pose batches use original 30-scan order, with L/R interleaved.
    rows = np.flatnonzero(cases.alt.to_numpy() == 0)
    base = cases.iloc[rows].reset_index(drop=True)
    assert len(rows) == 120 and base.layout.tolist() == ["L", "R"] * 60
    assert base.ratio.tolist() == [10] * 60 + [4] * 60
    q = features["q"][40:][rows]
    twin = np.arange(len(q)) ^ 1
    z = dict(features)
    for name in ("W", "S"):
        z[name] = z[name].copy()
        z[name][40 + rows] = updates[name]
    commands = []

    def emit(arm, method, seed, j):
        commands.append(base.assign(arm=arm, seed=seed, method=method, j=j))

    for seed in SEEDS:
        emit("center", "decoder", seed, np.full(len(q), 2))
        for arm in ARMS:
            s = fit_scores(z, arm, seed)[rows]
            emit(arm, "decoder", seed, choose(s))
            if arm == "GDWS":
                emit("swap", "decoder", seed, choose(s[twin]))
            for b in BACKENDS:
                name = f"{arm}_{b}_{seed}"
                xyz = updates.get(name, proposals[name][rows])
                d = distances(q, xyz)
                near, project = b + "_hint", b + "_project"
                emit(arm, near, seed, d.argmin(1))
                emit(arm, project, seed, choose(s - d))
                if arm == "GDWS":
                    f = distances(q, updates[f"F_{b}_{seed}"])
                    emit("concat", near, seed, f.argmin(1))
                    emit("swap", near, seed, d[twin].argmin(1))
                    emit("swap", project, seed, choose(s[twin] - d[twin]))
                    emit("score_swap", project, seed, choose(s[twin] - d))
    result = pd.concat(commands, ignore_index=True)
    assert len(result) == 25200
    return result


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reproduction", type=Path, default=folder.parent / "reproduction")
    parser.add_argument("--output", type=Path, default=Path("commands.csv"))
    args = parser.parse_args()
    sys.path.insert(0, str(args.reproduction.resolve()))
    from contacts import load_inputs, main_commands

    cases, features, props = load_inputs()
    ref, _ = main_commands(cases, features, props)
    updates = dict(np.load(folder / "recalibration.npz", allow_pickle=False))
    result = reconstruct(cases, features, props, updates)
    original = ref[ref.alt == 0].reset_index(drop=True)[result.columns]
    pd.testing.assert_frame_equal(result.drop(columns="j"), original.drop(columns="j"))
    changed = result.k.isin(updates["repaired"])
    assert result.k[~changed].nunique() == 17 and result.k[changed].nunique() == 13
    assert (result.j[~changed] == original.j[~changed]).all()
    digest = sha256(result.j.to_numpy("u1").tobytes()).hexdigest()
    if digest != str(updates["command_sha256"]):
        raise ValueError("Recalibrated command checksum mismatch")
    args.output.parent.mkdir(exist_ok=True, parents=True)
    result.to_csv(args.output, index=False)
    print(f"Verified {len(result):,} choices. Changed commands: {(result.j != original.j).sum()}.")


if __name__ == "__main__":
    main()
