"""Disentangle outcome supervision, hint coordinates and score projection."""
import numpy as np
import pandas as pd

from contacts import (
    BACKENDS, INDEX, KEYS, SEEDS, choose, datasets, distances, holm, logistic, signflip,
)

MAIN = ("H", "center_score", "shuffled_score", "F_score")
EXTRA = ("head", "X", "F", "Honly", "logistic", "logistic_H", "X_score", "Honly_score")


def donor_permutation(cases):
    """Shuffle entire scans within the assigned pose, keeping layouts paired."""
    base = cases.iloc[:60:2]
    donor = np.empty(30, dtype=int)
    rng = np.random.default_rng(2121)
    for pose in sorted(base.pose.unique()):
        ids = rng.permutation(np.flatnonzero(base.pose.to_numpy() == pose))
        donor[ids] = np.roll(ids, 1)
    pair = (2 * donor[:, None] + np.arange(2)).ravel()
    inds = np.tile(pair, 4) + np.repeat(np.arange(4) * 60, 60)
    cols = ["pose", "alt", "ratio", "layout"]
    pd.testing.assert_frame_equal(cases[cols], cases.iloc[inds][cols].reset_index(drop=True))
    assert np.all(cases.k.to_numpy() != cases.k.to_numpy()[inds])
    assert len(np.unique(inds)) == len(cases)
    return inds


def controls(cases, features, proposals, full_scores):
    """Fix the score model while substituting proposals, then vary the score model."""
    q = features["q"][40:]
    perm = donor_permutation(cases)
    log = logistic(features)
    center = distances(q, q[:, 2])
    rows = []
    for seed in SEEDS:
        scores = full_scores[seed]
        shared = dict(center=np.full(len(q), 2), head=choose(scores), logistic=choose(log),
                      center_score=choose(scores - center), center_logistic=choose(log - center))
        for b in BACKENDS:
            original = proposals[f"GDWS_{b}_{seed}"]
            inputs = {a: proposals[f"{a}_{b}_{seed}"] for a in ("X", "F", "Honly")}
            inputs["H"] = original
            shuffled = distances(q, original[perm])
            choices = {**shared, "shuffled_score": choose(scores - shuffled),
                       "logistic_H": choose(log - distances(q, original))}
            for label, xyz in inputs.items():
                d = distances(q, xyz)
                choices[label] = d.argmin(1)
                choices[label + "_score"] = choose(scores - d)
            for label, j in choices.items():
                rows.append(cases.assign(backend=b, seed=seed, method=label, j=j))
    donors = cases[["k", "pose"]].iloc[:60:2].assign(donor=cases.k.to_numpy()[perm[:60:2]])
    return pd.concat(rows, ignore_index=True), donors


def analyze(frame, target="H_score", references=MAIN + EXTRA, endpoints=("local", "complete")):
    """The resampling unit is a scan, including all its seeds, poses and layouts."""
    rng = np.random.default_rng(2121)
    boot = rng.multinomial(30, np.full(30, 1 / 30), size=20000)
    rows = []
    for batch, f in datasets(frame):
        for b in BACKENDS:
            g = f[f.backend == b]
            val = g.pivot(index=INDEX, columns="method", values=[*endpoints, "j"]).astype(int)
            assert len(val) in (180, 360)
            for ref in references:
                changed = int((val["j"][target] != val["j"][ref]).sum())
                for endpoint in endpoints:
                    diff = val[endpoint][target] - val[endpoint][ref]
                    grouped = diff.groupby(level="k")
                    scan = grouped.sum().to_numpy()
                    assert len(scan) == 30 and grouped.size().nunique() == 1
                    lo, hi = np.percentile(boot @ scan * 100 / len(diff), [2.5, 97.5])
                    rows.append(dict(batch=batch, backend=b, target=target, reference=ref,
                                     endpoint=endpoint, n=len(diff), changed=changed,
                                     gained=(diff > 0).sum(), lost=(diff < 0).sum(), net=diff.sum(),
                                     scan_wins=(scan > 0).sum(), scan_losses=(scan < 0).sum(),
                                     scan_ties=(scan == 0).sum(), pp=diff.mean() * 100,
                                     lo=lo, hi=hi, p=signflip(scan)))
    out = pd.DataFrame(rows)
    if target == "H_score" and endpoints == ("local", "complete"):
        ids = out.batch.eq("primary") & out.reference.isin(MAIN)
        assert ids.sum() == 16
        out.loc[ids, "holm16"] = holm(out.loc[ids, "p"])
    return out


def diagnostics(frame):
    heads = analyze(frame, "logistic", ("head",))
    heads = heads[heads.backend == "dp3"].assign(backend="shared")
    return pd.concat([heads, analyze(frame, "H_score", ("H", "F"), ("no_screen",)),
                      analyze(frame, "H", ("F",)), analyze(frame, "F_score", ("F",))],
                     ignore_index=True)


def donor_expectation(cases, features, proposals, full_scores, outcomes):
    """Uniformly average eligible donors for each recipient before averaging scans."""
    loc = outcomes.set_index(KEYS + ["j"]).sort_index()
    pairs = []
    for _, block in cases.groupby(["pose", "alt", "ratio", "layout"]):
        ids = block.index.to_numpy()
        u, v = np.where(~np.eye(len(ids), dtype=bool))
        pairs.append(np.column_stack((ids[u], ids[v])))
    recipient, donor = np.vstack(pairs).T
    q = features["q"][40:][recipient]
    result = []
    for seed in SEEDS:
        for b in BACKENDS:
            d = distances(q, proposals[f"GDWS_{b}_{seed}"][donor])
            j = choose(full_scores[seed][recipient] - d)
            c = cases.iloc[recipient].assign(j=j)
            joined = loc.loc[pd.MultiIndex.from_frame(c[KEYS + ["j"]])].reset_index()
            avg = joined.groupby(KEYS)[["local", "complete"]].mean().reset_index()
            assert len(avg) == 240
            result.append(avg.assign(backend=b, seed=seed))
    data = pd.concat(result)
    return pd.concat([a.groupby("backend")[["local", "complete"]].mean().reset_index().assign(batch=n)
                      for n, a in datasets(data)], ignore_index=True)
