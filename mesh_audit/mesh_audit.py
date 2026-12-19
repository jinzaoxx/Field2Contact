"""Read-only audit of recorded surface meshes, in metres."""

import ctypes as ct
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
lib = ct.CDLL(str(HERE / "libscreen.so"))
dense = lib.screen_mesh
dense.argtypes = [ct.c_void_p, ct.c_int, ct.c_int, ct.c_void_p, ct.c_int, ct.c_void_p]
dense.restype = None


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def screen(v, f):
    v = np.ascontiguousarray(v, dtype=np.float64)
    f = np.ascontiguousarray(f, dtype=np.int32)
    if (
        v.ndim != 3
        or v.shape[2] != 3
        or not np.isfinite(v).all()
        or f.ndim != 2
        or f.shape[1] != 3
        or f.min() < 0
        or f.max() >= v.shape[1]
    ):
        raise ValueError("invalid mesh")
    out = np.zeros((len(v), 6))
    dense(v.ctypes.data, len(v), v.shape[1], f.ctypes.data, len(f), out.ctypes.data)
    return out


def topology(f, nv):
    directed = Counter()
    link = defaultdict(lambda: defaultdict(set))
    for a, b, c in f:
        for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
            directed[i, j] += 1
            link[i][j].add(k)
            link[i][k].add(j)
    edges = {tuple(sorted(pair)) for pair in directed}
    incidence = Counter(directed[i, j] + directed[j, i] for i, j in edges)
    winding = sum(
        directed[i, j] + directed[j, i] == 2 and directed[i, j] != 1 for i, j in edges
    )
    bad_vertex = 0
    for adj in link.values():
        todo = [next(iter(adj))]
        seen = set()
        while todo:
            it = todo.pop()
            if it in seen:
                continue
            seen.add(it)
            todo.extend(adj[it] - seen)
        bad_vertex += len(seen) != len(adj) or any(len(a) > 2 for a in adj.values())
    todo = set(link)
    components = 0
    while todo:
        components += 1
        stack = [todo.pop()]
        while stack:
            item = stack.pop()
            new = todo.intersection(link[item].keys())
            stack.extend(new)
            todo.difference_update(new)
    out = dict(
        boundary_edges=incidence[1],
        nonmanifold_edges=sum(v for k, v in incidence.items() if k > 2),
        winding_conflicts=winding,
        nonmanifold_vertices=bad_vertex,
        isolated_vertices=nv - len(link),
        components=components,
        euler=len(link) - len(edges) + len(f),
        duplicate_faces=len(f) - len({tuple(sorted(t)) for t in f}),
    )
    out["closed"] = int(
        components == 1
        and all(
            out[k] == 0
            for k in [
                "nonmanifold_edges",
                "boundary_edges",
                "nonmanifold_vertices",
                "isolated_vertices",
                "winding_conflicts",
                "duplicate_faces",
            ]
        )
    )
    return out


def inspect(g, path, rec):
    with np.load(path, allow_pickle=False) as a:
        v = a["vertices"]
        ph = a["phases"]
        ref = a["reference_vertices"]
        times = a["times"]
    if (
        len(v) != len(ph)
        or len(ph) != len(times)
        or not np.allclose(np.diff(times), 0.003, atol=1e-8)
    ):
        raise ValueError("Unexpected time grid " + str(path))
    data = np.concatenate(([g["vertices"], ref], v), axis=0)
    f = g["faces"]
    topo = topology(f, data.shape[1])
    out = screen(data, f)
    raw, settled = out[:2]
    x = out[2:]
    sampled = np.r_[0 : len(x) : 32, len(x) - 1]
    old = x[sampled, 2]
    crossing = x[:, 0] > 0
    new = x[:, 1] > 0
    volume_valid = bool(
        topo["closed"]
        and not out[:, 0].any()
        and not out[:, 5].any()
        and abs(settled[4]) > 1e-12
        and (out[:, 4] * settled[4] > 0).all()
    )
    dv = (x[:, 4] / settled[4] - 1) * 100 if volume_valid else None
    return dict(
        **topo,
        frames=len(v),
        raw_pairs=int(raw[0]),
        settled_pairs=int(settled[0]),
        degenerate_frames=int(np.count_nonzero(out[:, 5])),
        old_saved=int(rec["new_surface_cross_frames"]),
        old_reproduction=int(np.count_nonzero(old)),
        old_max=int(old.max()),
        old_saved_max=int(rec["max_new_surface_cross_pairs"]),
        legacy_all_frames=int(np.count_nonzero(x[:, 2])),
        no_gap_sampled=int(np.count_nonzero(x[sampled, 3])),
        no_gap_all_frames=int(np.count_nonzero(x[:, 3])),
        cross_frames=int(crossing.sum()),
        cross_max=int(x[:, 0].max()),
        new_frames=int(new.sum()),
        new_max=int(x[:, 1].max()),
        first_phase=str(ph[new.argmax()]) if new.any() else "",
        last_pairs=int(x[-1, 0]),
        volume_valid=int(volume_valid),
        volume_min_pct=float(dv.min()) if volume_valid else None,
        volume_max_pct=float(dv.max()) if volume_valid else None,
        volume_end_pct=float(dv[-1]) if volume_valid else None,
        volume_abs_max_pct=float(np.abs(dv).max()) if volume_valid else None,
        rest_to_settled_pct=float((settled[4] / raw[4] - 1) * 100)
        if volume_valid
        else None,
    )
