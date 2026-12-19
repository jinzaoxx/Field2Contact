"""Reconstruct C1 from public files. No policy evaluation occurs in this module."""

import argparse
import csv
import hashlib
import json
import struct
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
BASE = "https://cave.cs.columbia.edu/old/databases/squash/explore/models/"
ARCHIVE_SHA = "d7244227b8e2c531f090b7a2a7ca1090eb0b8bf509fa9d3c2ed268d29a99f236"


def require(condition, context):
    if not condition:
        raise ValueError(context)


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, obj):
    payload = (
        json.dumps(
            obj,
            indent=2,
            allow_nan=False,
            ensure_ascii=False,
            default=lambda x: x.tolist(),
        )
        + "\n"
    )
    if path.exists():
        require(path.read_text() == payload, f"Refusing to overwrite {path}")
    else:
        path.write_text(payload)


def table(name):
    with (HERE / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def check_metadata():
    require(sha(HERE / "freeze.json") == ARCHIVE_SHA, "archive hash")
    archive = read(HERE / "freeze.json")
    hashes = archive["files"]
    for name in ["source.json", "allowlist.csv", "exclusions.csv"]:
        require(sha(HERE / name) == hashes[name], name)
    for name, digest in read(HERE / "release_hashes.json").items():
        require(sha(HERE / name) == digest, name)
    spec = read(HERE / "preregister.json")
    require(
        spec["original_plan_sha256"] == hashes["preregister.json"], "plan reference"
    )
    eligible = table("allowlist.csv")
    excluded = table("exclusions.csv")
    all_rows = eligible + excluded
    prior = read(HERE / "prior_scans.json")
    require(
        len(prior) == 81
        and len(eligible) == archive["n_eligible"] == 67
        and len(excluded) == 2,
        "cohort size",
    )
    for key in ["name", "sha", "geometry_sha", "category"]:
        current = {r[key] for r in all_rows}
        require(
            not current.intersection(s[key] for s in prior),
            f"old scan or category: {key}",
        )
        if key != "category":
            require(len(current) == len(all_rows), f"duplicates: {key}")
    require(
        not set(archive["history_extra_sha"].values()).intersection(
            s["sha"] for s in all_rows
        ),
        "prior source",
    )
    require(
        Counter(r["category"] for r in eligible) == archive["categories"],
        "category counts",
    )
    index = {r["name"]: r for r in all_rows}
    accepted = read(HERE / "source.json")
    require(
        [r["name"] for r in accepted] == [r["name"] for r in eligible],
        "eligibility order",
    )
    candidates = []
    for r in spec["candidates"]:
        name = r["name"]
        rec = index[name]
        require(
            name.replace("-", "").isalnum() and r["url"] == BASE + name + ".glb", name
        )
        require(
            r["category"] not in spec["exclude"] and r["mass_g"] <= spec["mass_g_max"],
            name,
        )
        require(
            rec["sha"] == hashes["sources/" + name + ".glb"]
            and rec["category"] == r["category"],
            name,
        )
        ok = float(rec["projection_p95_mm"]) <= spec["rules"]["projection_p95_mm_max"]
        require(ok == (rec in eligible), name)
        candidates.append(dict(**r, sha=rec["sha"]))
    require(
        len(candidates) == len(index) == len({r["name"] for r in candidates}) == 69,
        "candidate IDs",
    )
    return candidates, archive


def download(r, root):
    f = root / "sources" / (r["name"] + ".glb")
    if not f.exists():
        for attempt in range(3):
            try:
                with urlopen(r["url"], timeout=40) as reader:
                    data = reader.read(30_000_001)
                require(
                    len(data) <= 30_000_000
                    and struct.unpack("<4sII", data[:12]) == (b"glTF", 2, len(data)),
                    r["name"],
                )
                require(hashlib.sha256(data).hexdigest() == r["sha"], r["name"])
                with f.open("xb") as stream:
                    stream.write(data)
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(attempt + 1)
    require(sha(f) == r["sha"], str(f))


def rebuild(args):
    from convert import convert

    r, root = args
    return convert(r, root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=["check", "fetch", "freeze", "verify"],
        nargs="?",
        default="check",
    )
    parser.add_argument("--data", type=Path)
    parser.add_argument("--workers", type=int, default=2, choices=range(1, 5))
    opt = parser.parse_args()
    candidates, archive = check_metadata()
    print(
        "C1 metadata verified: 69 candidates, 67 eligible, 13 categories, 2 excluded."
    )
    if opt.command == "check":
        return
    root = opt.data
    if not root:
        parser.error("--data is required")
    if opt.command == "fetch":
        (root / "sources").mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(opt.workers) as pool:
            list(pool.map(lambda r: download(r, root), candidates))
        print("69 original GLBs verified.")
        return
    for r in candidates:
        f = root / "sources" / (r["name"] + ".glb")
        require(sha(f) == r["sha"], str(f))
        r["size"] = f.stat().st_size
    if opt.command == "freeze":
        require(not (root / "freeze.json").exists(), "C1 already frozen. Use verify.")
        with ProcessPoolExecutor(opt.workers) as pool:
            rows = list(pool.map(rebuild, [(r, root) for r in candidates]))
        accepted = [
            r for r, d in zip(candidates, rows, strict=True) if d["status"] == "pass"
        ]
        require(accepted == read(HERE / "source.json"), "eligibility differs from C1")
        dump(root / "audit.json", rows)
        dump(root / "candidates.json", candidates)
        for name in ("allowlist.csv", "exclusions.csv", "source.json"):
            p = root / name
            if not p.exists():
                p.write_bytes((HERE / name).read_bytes())
    entries = {k: v for k, v in archive["files"].items() if k != "preregister.json"}
    for key, digest in entries.items():
        require(sha(root / key) == digest, "C1 digest differs: " + key)
    if opt.command == "freeze":
        (root / "freeze.json").write_bytes((HERE / "freeze.json").read_bytes())
    require(sha(root / "freeze.json") == ARCHIVE_SHA, "freeze record")
    print(f"Verified {len(entries)} data files and the original freeze record.")


if __name__ == "__main__":
    main()
