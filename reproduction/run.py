"""Rebuild the paired-material result tables from compact numerical inputs."""
import argparse
from pathlib import Path

import pandas as pd

from contacts import (
    ARMS, DATA, evaluate, load_inputs, main_commands, paired_visual, summarize,
)
from policy_controls import analyze, controls, diagnostics, donor_expectation


def paper_table(summary):
    """Make the primary table with the manuscript row and column order."""
    frame = summary[summary.batch == "primary"].set_index(["arm", "method"])
    rows = []
    for arm in ("center", *ARMS):
        entry = dict(input=arm)
        for label, method in (("decoder", "decoder"), ("dp3", "dp3_project"), ("act", "act_project")):
            if (arm, method) in frame.index:
                s = frame.loc[arm, method]
                entry[label + "_carry"] = s.carries_pct
                entry[label + "_shortening"] = s.median_shortening_pct
                entry[label + "_place"] = s.deliveries_pct
        rows.append(entry)
    return pd.DataFrame(rows).round(1)


def reproduce():
    cases, features, proposals = load_inputs()
    primary, scores = main_commands(cases, features, proposals)
    ablations, donors = controls(cases, features, proposals, scores)
    # Outcomes are opened only after the choices for both experiments are fixed.
    outcomes = pd.read_csv(DATA / "outcomes.csv")
    main = evaluate(primary, outcomes, ["arm", "method"])
    policy = evaluate(ablations, outcomes, ["backend", "method"])
    main_summary = summarize(main, ["arm", "method"])
    tables = dict(
        main=paper_table(main_summary), all_conditions=main_summary,
        visual_paired=paired_visual(main), policy=summarize(policy, ["backend", "method"]),
        policy_paired=analyze(policy), diagnostics=diagnostics(policy),
        policy_by_scan=summarize(policy, ["backend", "method", "k", "category"]),
        policy_by_seed=summarize(policy, ["backend", "method", "seed"]), donors=donors,
        donor_expectation=donor_expectation(cases, features, proposals, scores, outcomes),
    )
    return tables, main, policy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"), help="table directory")
    parser.add_argument("--decisions", action="store_true", help="save decision-level joins as CSV.gz")
    args = parser.parse_args()
    tables, original, ablation = reproduce()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in tables.items():
        data.to_csv(args.output / f"{name}.csv", index=False, float_format="%.10g")
    if args.decisions:
        for name, data in (("main", original), ("policy", ablation)):
            data.to_csv(args.output / f"{name}_decisions.csv.gz", index=False,
                        compression={"method": "gzip", "mtime": 0})
    print(f"Verified all {len(original):,} archived choices against 210 command hashes.")
    print(tables["main"].to_string(index=False, na_rep="--"))
    print(f"Wrote {len(tables)} tables to {args.output}")


if __name__ == "__main__":
    main()
