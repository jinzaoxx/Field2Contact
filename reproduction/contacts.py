"""Candidate scoring, action projection and matched, scan-level inference."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import LogisticRegression

DATA = Path(__file__).resolve().parent / "data"
SEEDS = (101, 202, 303)
BACKENDS = ("dp3", "act")
ARMS = ("G", "GA", "GF", "GD", "GS", "GW", "GWS", "GDS", "GDW", "GAWS", "GFWS", "GDWS")
KEYS = ["k", "layout", "pose", "alt", "ratio", "category"]
INDEX = KEYS + ["seed"]


def check_inputs():
    """Catch missing, corrupt or accidentally edited cache files before fitting."""
    for name, expected in json.loads((DATA / "checksums.json").read_text()).items():
        if sha256((DATA / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Cache checksum mismatch for {name}")


def load_inputs():
    check_inputs()
    cases = pd.read_csv(DATA / "cases.csv")
    features = dict(np.load(DATA / "features.npz", allow_pickle=False))
    proposals = dict(np.load(DATA / "proposals.npz", allow_pickle=False))
    assert len(cases) == 240 and cases.k.nunique() == 30 and cases.category.nunique() == 6
    assert cases.layout.tolist() == ["L", "R"] * 120
    assert cases.iloc[::2].k.tolist() == cases.iloc[1::2].k.tolist()
    assert features["y"].shape == (40, 5)
    assert len(proposals) == 90 and all(p.shape == (240, 3) for p in proposals.values())
    for key in ("G", "D", "A", "F", "q"):
        np.testing.assert_array_equal(features[key][::2], features[key][1::2])
    for key in ("W", "S"):
        assert np.all(np.any(features[key][::2] != features[key][1::2], axis=(1, 2)))
    return cases, features, proposals


def choose(scores):
    """Maximize score. Break ties by centrality, then smaller index."""
    order = np.array([2, 1, 3, 0, 4])
    return order[scores[:, order].argmax(1)]


def distances(q, proposal):
    """Squared distance to each station divided by squared outer-station span."""
    span2 = ((q[:, 0] - q[:, 4]) ** 2).sum(1)
    assert np.all(span2 > 0)
    return ((q - proposal[:, None]) ** 2).sum(2) / span2[:, None]


def fit_scores(features, arm, seed):
    x = np.concatenate([features[k] for k in arm], axis=2)
    model = ExtraTreesRegressor(n_estimators=96, min_samples_leaf=4,
                                max_features=0.60, random_state=seed, n_jobs=1)
    model.fit(x[:40].reshape(200, -1), features["y"].ravel().astype(float))
    return model.predict(x[40:].reshape(1200, -1)).reshape(-1, 5)


def logistic(features):
    x = np.concatenate([features[k] for k in "GDWS"], axis=2)
    mu, sd = x[:40].mean((0, 1)), x[:40].std((0, 1))
    x = np.clip((x - mu) / np.maximum(1e-6, sd), -6, 6)
    model = LogisticRegression(C=1.0, max_iter=2000)
    model.fit(x[:40].reshape(200, -1), features["y"].ravel())
    assert model.n_iter_.max() < 2000
    return model.predict_proba(x[40:].reshape(1200, -1))[:, 1].reshape(-1, 5)


def main_commands(cases, features, proposals):
    """Reconstruct every archived choice. Only development outcomes are available here."""
    q = features["q"][40:]
    twin = np.arange(len(q)) ^ 1
    hashes = json.loads((DATA / "command_hashes.json").read_text())
    rows, full_scores = [], {}

    def emit(arm, method, seed, ids):
        key = f"{arm}_{method}_{seed}"
        if sha256(np.asarray(ids, dtype="u1").tobytes()).hexdigest() != hashes.pop(key):
            raise ValueError(f"Recomputed choices differ for {key}")
        rows.append(cases.assign(arm=arm, method=method, seed=seed, j=ids))

    for seed in SEEDS:
        emit("center", "decoder", seed, np.full(len(q), 2))
        for arm in ARMS:
            scores = fit_scores(features, arm, seed)
            emit(arm, "decoder", seed, choose(scores))
            if arm == "GDWS":
                full_scores[seed] = scores
                emit("swap", "decoder", seed, choose(scores[twin]))
            for backend in BACKENDS:
                d = distances(q, proposals[f"{arm}_{backend}_{seed}"])
                near, project = f"{backend}_hint", f"{backend}_project"
                emit(arm, near, seed, d.argmin(1))
                emit(arm, project, seed, choose(scores - d))
                if arm == "GDWS":
                    direct = distances(q, proposals[f"F_{backend}_{seed}"])
                    emit("concat", near, seed, direct.argmin(1))
                    emit("swap", near, seed, d[twin].argmin(1))
                    emit("swap", project, seed, choose(scores[twin] - d[twin]))
                    emit("score_swap", project, seed, choose(scores[twin] - d))

    assert not hashes and len(rows) == 210
    return pd.concat(rows, ignore_index=True), full_scores


def evaluate(commands, outcomes, methods):
    assert not commands.duplicated(INDEX + methods).any()
    assert len(outcomes) == outcomes.trace.nunique() == 1200
    joined = commands.merge(outcomes, on=KEYS + ["j"], how="left", validate="many_to_one")
    assert joined.trace.notna().all() and (joined.complete <= joined.local).all()
    assert joined.groupby(methods).size().eq(720).all()
    return joined


def datasets(df):
    yield "primary", df[(df.ratio == 10) & (df.alt == 0)]
    yield "10x_both", df[df.ratio == 10]
    yield "4x_both", df[df.ratio == 4]


def signflip(diff):
    """Exact two-sided test over all sign choices for the integer scan sums."""
    counts = Counter({0: 1})
    for value in map(int, diff):
        step = Counter()
        for subtotal, count in counts.items():
            step[subtotal - value] += count
            step[subtotal + value] += count
        counts = step
    observed = abs(sum(diff))
    return sum(v for k, v in counts.items() if abs(k) >= observed) / 2 ** len(diff)


def holm(ps):
    ordered = ps.sort_values()
    return (ordered * np.arange(len(ordered), 0, -1)).cummax().clip(upper=1.0)


def summarize(frame, keys):
    rows = []
    for batch, data in datasets(frame):
        summary = data.groupby(keys).agg(
            n=("j", "size"), scans=("k", "nunique"), unique_trajectories=("trace", "nunique"),
            hits=("hit", "sum"), carries=("local", "sum"), deliveries=("complete", "sum"),
            compressions=("local_pct", "count"), median_shortening_pct=("local_pct", "median"),
            median_shortening_mm=("local_mm", "median"), no_screen_carries=("no_screen", "sum"),
            invalid=("valid", lambda v: (~v).sum())).reset_index()
        for name in ("hits", "carries", "deliveries", "no_screen_carries"):
            summary[name + "_pct"] = 100 * summary[name] / summary.n
        rows.append(summary.assign(batch=batch))
    return pd.concat(rows, ignore_index=True)


def paired_visual(frame):
    """Compare the calibrated input with both region controls on the primary batch."""
    primary = next(datasets(frame))[1]
    rows = []
    for method in ("decoder", "dp3_project", "act_project"):
        block = primary[primary.method == method]
        for endpoint in ("local", "complete", "no_screen"):
            values = block.pivot(index=INDEX, columns="arm", values=endpoint).astype(int)
            for reference in ("GA", "GF"):
                paired = values.GDWS - values[reference]
                groups = paired.groupby(level="k")
                assert groups.size().eq(6).all() and len(groups) == 30
                scan = groups.mean().to_numpy()
                rng = np.random.default_rng(1912)
                samples = rng.choice(scan, (20000, 30)).mean(1) * 100
                lo, hi = np.quantile(samples, [0.025, 0.975])
                rows.append(dict(method=method, endpoint=endpoint, reference=reference,
                                 n=len(paired), gained=(paired > 0).sum(), lost=(paired < 0).sum(),
                                 pp=100 * scan.mean(), lo=lo, hi=hi, p=signflip(groups.sum())))
    out = pd.DataFrame(rows)
    for family in (["decoder"], ["dp3_project", "act_project"]):
        idx = out.method.isin(family) & out.endpoint.eq("local")
        out.loc[idx, "holm"] = holm(out.loc[idx, "p"])
    return out
