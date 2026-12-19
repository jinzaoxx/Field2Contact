"""Score one archived 3 ms trajectory against its collision geometry."""

import argparse
import json
from pathlib import Path

import numpy as np

from mesh_audit import inspect, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("physics", type=Path)
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    record = json.loads(args.record.read_text())
    if record["mesh"] != sha(args.physics) or record["trace"] != sha(args.trajectory):
        raise ValueError("Record hash mismatch")
    with np.load(args.physics, allow_pickle=False) as z:
        print(
            json.dumps(
                inspect(dict(z), args.trajectory, record), indent=2, allow_nan=False
            )
        )


if __name__ == "__main__":
    main()
