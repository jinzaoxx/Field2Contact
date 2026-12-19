"""Rebuild the mesh-audited B tables from paired command and execution ledgers."""

from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
KEY = ["k", "layout", "pose", "j", "ratio"]
GROUP = ["ratio", "mode", "method", "arm"]


def signflip(x):
    distribution = Counter({0: 1})
    for item in x:
        updated = Counter()
        for value, n in distribution.items():
            updated[value + int(item)] += n
            updated[value - int(item)] += n
        distribution = updated
    return sum(n for value, n in distribution.items() if abs(value) >= abs(sum(x))) / (
        2 ** len(x)
    )


def effect(v):
    x = v.groupby("k").sum().to_numpy()
    assert len(x) == 30
    ci = (
        np.random.default_rng(20261219).choice(x, (20000, len(x))).sum(1) / len(v) * 100
    )
    return dict(
        delta=100 * v.mean(),
        low=np.quantile(ci, 0.025),
        high=np.quantile(ci, 0.975),
        p=signflip(x),
        gains=(v == 1).sum(),
        losses=(v == -1).sum(),
    )


def summary(z, keys):
    return (
        z.groupby(keys)
        .agg(
            n=("name", "size"),
            n_traces=("trace", "nunique"),
            valid=("strict", "sum"),
            hits=("hit", "sum"),
            held=("held", "sum"),
            carry=("local", "sum"),
            place=("complete", "sum"),
            measured=("local_pct", "count"),
            median_pct=("local_pct", "median"),
            median_mm=("local_mm", "median"),
            median_offset=("placement_mm", "median"),
        )
        .reset_index()
    )


def generate(rollouts, actions, destination):
    destination.mkdir(exist_ok=True, parents=True)
    assert len(rollouts) == 1200 and not rollouts.duplicated(KEY + ["mode"]).any()
    assert rollouts.groupby(KEY).prefix.nunique().eq(1).all()
    assert rollouts.groupby(["ratio", "mode"]).size().eq(300).all()
    assert (
        rollouts.strict == (rollouts.volume_valid.astype(bool) & rollouts.valid)
    ).all()
    assert (rollouts.complete <= rollouts.local).all() and (
        rollouts.local <= rollouts.strict
    ).all()
    assert not actions.duplicated(
        ["k", "layout", "pose", "seed", "ratio", "method", "arm"]
    ).any()
    z = actions.merge(rollouts, on=KEY, how="left", validate="many_to_many")
    assert len(z) == len(actions) * 2 and z["trace"].notna().all()
    assert z.groupby(GROUP).size().eq(180).all()
    out = summary(z, GROUP)
    out.to_csv(destination / "all_methods.csv", index=False)
    summary(z, GROUP + ["k"]).to_csv(destination / "by_scan.csv", index=False)
    summary(z, GROUP + ["seed"]).to_csv(destination / "by_seed.csv", index=False)
    summary(rollouts, ["ratio", "mode"]).to_csv(destination / "grid.csv", index=False)
    effects = []
    for (ratio, mode), d in z.groupby(["ratio", "mode"]):

        def arm(method, label):
            t = (
                d[(d.method == method) & (d.arm == label)]
                .set_index(["k", "layout", "seed"])
                .sort_index()
            )
            assert len(t) == 180 and t.index.is_unique, (method, label)
            return t

        for prefix in ["", "fresh_"]:
            for method in ["decoder", "dp3_project", "act_project"]:
                a = arm(method, prefix + "GDWS")
                refs = [
                    (method, prefix + r) for r in ["G", "GD", "GA", "GF", "GDS", "swap"]
                ]
                if method != "decoder":
                    refs.append((method.replace("project", "hint"), prefix + "GDWS"))
                for m, ref in refs:
                    other = arm(m, ref)
                    for outcome in ["local", "complete"]:
                        delta = a[outcome].astype(int) - other[outcome].astype(int)
                        effects.append(
                            dict(
                                ratio=ratio,
                                mode=mode,
                                method=method,
                                arm=prefix + "GDWS",
                                ref_method=m,
                                ref=ref,
                                outcome=outcome,
                                **effect(delta),
                            )
                        )
    pd.DataFrame(effects).to_csv(destination / "effects.csv", index=False)
    results = []
    for ratio, grid in rollouts.groupby("ratio"):
        a, b = [
            grid[grid["mode"] == x].set_index(["k", "layout", "j"]).sort_index()
            for x in ["contact", "servo"]
        ]
        assert a.index.equals(b.index) and (a.prefix == b.prefix).all()
        safe = a.local & b.local
        for subset, mask in [("all", a.index == a.index), ("retained", safe)]:
            x, y = a[mask], b[mask]
            delta = y.complete.astype(int) - x.complete.astype(int)
            results.append(
                dict(
                    ratio=ratio,
                    subset=subset,
                    n=len(delta),
                    base=x.complete.sum(),
                    servo=y.complete.sum(),
                    offset_before=x.placement_mm.median(),
                    offset_after=y.placement_mm.median(),
                    **(
                        effect(delta)
                        if subset == "all"
                        else {"gains": (delta > 0).sum(), "losses": (delta < 0).sum()}
                    ),
                )
            )
    pd.DataFrame(results).to_csv(destination / "controllers.csv", index=False)
    return out


if __name__ == "__main__":
    generate(
        pd.read_csv(HERE / "executions.csv"),
        pd.read_csv(HERE / "actions.csv.gz"),
        HERE / "tables",
    )
