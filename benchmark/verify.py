"""Verify released controls against the action ledger, then check film and trajectory counts."""

import csv
from pathlib import Path
import sys
import numpy as np
import pandas as pd

from placement import commands
from report import HERE, KEY
from contacts import load_inputs

sys.path.insert(0, str(HERE.parent / "recalibration"))
from recalibrate_commands import reconstruct

cases, features, proposals = load_inputs()
updates = dict(
    np.load(HERE.parent / "recalibration/recalibration.npz", allow_pickle=False)
)
recal = reconstruct(cases, features, proposals, updates)
recal.arm = "fresh_" + recal.arm
all_rows = pd.read_csv(HERE / "actions.csv.gz")
keys = ["k", "pose", "ratio", "layout", "seed", "method", "arm"]
for selection in [commands(), recal]:
    recorded = all_rows[all_rows.arm.isin(selection.arm.unique())]
    pd.testing.assert_series_equal(
        recorded.set_index(keys).j.sort_index(),
        selection.set_index(keys).j.sort_index(),
    )
    print("Matched choices", len(selection))
a = pd.read_csv(HERE / "executions.csv")
assert a.groupby(KEY).size().eq(2).all() and len(a) == 1200
assert a.strict.all() and a.frames.sum() == 3024000
assert not a.cross_frames.sum() and a.groupby(KEY).prefix.nunique().eq(1).all()
tr = pd.read_csv(HERE / "inspection_clean.csv")
assert len(tr) == 72 and tr.trace.nunique() == 38 and tr.valid.all()
with (HERE.parent / "films/manifest.csv").open() as stream:
    films = list(csv.DictReader(stream))
assert {x["video"] for x in films} == {
    x.name for x in (HERE.parent / "films").glob("*.mp4")
}
for film in films:
    if film["simulator"] == "R21":
        assert film["trace_sha256"] in set(a.trace)
    if film["simulator"] == "R21 inspection":
        assert film["trace_sha256"] in set(tr.trace)
print("Verified", len(a), "executions and", len(films), "video panels")
