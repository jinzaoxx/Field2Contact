"""Exploratory score targets, with exactly the same 200 candidate outcomes and fixed proposals."""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "reproduction"))
from policy_controls import donor_permutation
from contacts import load_inputs, SEEDS, BACKENDS, choose, fit_scores, distances


def commands():
    cases, features, proposals = load_inputs()
    updates = dict(
        np.load(ROOT.parent / "recalibration" / "recalibration.npz", allow_pickle=False)
    )
    ix = np.flatnonzero(cases.alt.to_numpy() == 0)
    for key in ("S", "W"):
        features[key][40 + ix] = updates[key]
    for key in proposals:
        if key in updates:
            proposals[key][ix] = updates[key]
    donors = donor_permutation(cases)
    q = features["q"][40:]
    y = pd.read_csv(ROOT / "dev_outcomes.csv")
    assert len(y) == 200
    np.testing.assert_array_equal(y.local, features["y"].ravel())
    rows = []
    x = np.concatenate([features[k] for k in "GDWS"], axis=2)
    for target in ("local", "complete"):
        z = {**features, "y": y[target].to_numpy().reshape(40, 5)}
        reg = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=2000))
        reg.fit(x[:40].reshape(200, -1), z["y"].ravel())
        logit = reg.predict_proba(x[40:].reshape(1200, -1))[:, 1].reshape(-1, 5)
        for seed in SEEDS:
            for model, s in [("tree", fit_scores(z, "GDWS", seed)), ("logit", logit)]:
                name = f"goal_{model}_{target}"
                rows.append(
                    cases.assign(seed=seed, arm=name, method="decoder", j=choose(s))
                )
                for backend in BACKENDS:
                    d = distances(
                        features["q"][40:], proposals[f"GDWS_{backend}_{seed}"]
                    )
                    rows.append(
                        cases.assign(
                            seed=seed,
                            arm=name,
                            method=backend + "_project",
                            j=choose(s - d),
                        )
                    )
                    if target == "local" and model == "tree":
                        for tag, xyz in [
                            ("center", q[:, 2]),
                            ("shuffled", proposals[f"GDWS_{backend}_{seed}"][donors]),
                            ("nohint", proposals[f"F_{backend}_{seed}"]),
                        ]:
                            rows.append(
                                cases.assign(
                                    seed=seed,
                                    arm="check_" + tag,
                                    method=backend + "_project",
                                    j=choose(s - distances(q, xyz)),
                                )
                            )
    for seed in SEEDS:
        for arm in ("G", "GD", "GA", "GF", "GS", "GDS", "GDW"):
            outputs = fit_scores(
                {**features, "y": y.complete.to_numpy().reshape(40, 5)}, arm, seed
            )
            label = "terminal_" + arm
            rows.append(
                cases.assign(seed=seed, arm=label, method="decoder", j=choose(outputs))
            )
            for backend in BACKENDS:
                d = distances(q, proposals[f"{arm}_{backend}_{seed}"])
                rows.append(
                    cases.assign(
                        seed=seed,
                        arm=label,
                        method=backend + "_project",
                        j=choose(outputs - d),
                    )
                )
    return pd.concat(rows, ignore_index=True).query("alt==0")


if __name__ == "__main__":
    commands().to_csv(ROOT / "goal_commands.csv", index=False)
