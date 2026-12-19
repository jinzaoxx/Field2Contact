"""Exploratory analysis of matched target changes after action prediction."""

from pathlib import Path
import pandas as pd
from report import effect, KEY

P = Path(__file__).resolve().parent
a = pd.read_csv(P / "actions.csv.gz")
r = pd.read_csv(P / "executions.csv")
d = a.merge(r, on=KEY, how="left")
rows = []
for (ratio, mode, method), g in d.groupby(["ratio", "mode", "method"]):
    if method not in ("decoder", "dp3_project", "act_project"):
        continue

    def get(label):
        v = g[g.arm == label].set_index(["k", "layout", "seed"]).sort_index()
        assert v.index.is_unique and len(v) == 180
        return v

    x = get("goal_tree_complete")
    y = get("goal_tree_local")
    assert (y.j == get("fresh_GDWS").j).all()
    for label in [
        "goal_tree_local",
        "fresh_GA",
        "fresh_GF",
        "fresh_GD",
        "terminal_G",
        "terminal_GA",
        "terminal_GF",
        "terminal_GS",
    ]:
        v = get(label)
        rows.append(
            dict(
                ratio=ratio,
                mode=mode,
                method=method,
                ref=label,
                placement=x.complete.sum(),
                ref_place=v.complete.sum(),
                changed=(x.j != v.j).sum(),
                center=(x.j == 2).sum(),
                ref_center=(v.j == 2).sum(),
                target_short=x.local_pct.median(),
                ref_short=v.local_pct.median(),
                **effect(x.complete.astype(int) - v.complete.astype(int)),
            )
        )
pd.DataFrame(rows).to_csv(P / "tables/target_change.csv", index=False)
q = d[
    (d["mode"] == "servo") & (d.method.isin(["decoder", "dp3_project", "act_project"]))
].copy()
q["conservative"] = q.complete & (q.volume_abs_max_pct <= 20) & (q.settle_xy_mm <= 25)
q.groupby(["ratio", "method", "arm"])[["complete", "conservative"]].sum().to_csv(
    P / "tables/physical_sensitivity.csv"
)
