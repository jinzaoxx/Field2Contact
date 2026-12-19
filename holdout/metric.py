"""Metric surface conversion. Selected Field2Contact geometry utilities from R17, no task code."""

import json

import numpy as np
import open3d as o3d
import trimesh
from scipy.spatial import cKDTree

_component_cache = {}


def writej(p, x):
    p.write_text(json.dumps(x, indent=2, ensure_ascii=False, allow_nan=False))


def load_scene(src, dest):
    sc = trimesh.load(src, force="scene", process=False)
    verts = []
    faces = []
    uv = []
    fm = []
    colors = []
    mats = []
    offset = 0
    for node in sorted(sc.graph.nodes_geometry):
        transform, gm = sc.graph[node]
        m = sc.geometry[gm].copy()
        if not isinstance(m, trimesh.Trimesh):
            continue
        m.apply_transform(transform)
        v = np.array(m.vertices)
        f = np.array(m.faces)
        mat = getattr(m.visual, "material", None)
        factor = getattr(mat, "baseColorFactor", None)
        factor = np.array(
            [255, 255, 255, 255] if factor is None else factor, dtype=float
        )
        if max(factor) > 1:
            factor /= 255
        im = getattr(mat, "baseColorTexture", None)
        tex = None
        if im is not None:
            tex = f"texture_{len(mats)}.png"
            im = im.convert("RGB")
            im.save(dest / tex)
        xy = getattr(m.visual, "uv", None)
        xy = np.zeros((len(v), 2)) if xy is None else xy
        if im is None:
            col = np.broadcast_to((255 * factor[:3]).astype("u1"), (len(v), 3))
        else:
            ar = np.asarray(im)
            u = np.rint((xy[:, 0] % 1) * (ar.shape[1] - 1)).astype(int)
            t = np.rint((1 - xy[:, 1] % 1) * (ar.shape[0] - 1)).astype(int)
            col = np.round(ar[t, u, :3] * factor[:3]).astype("u1")
        mats.append(
            dict(
                name=getattr(mat, "name", None) or str(gm),
                image=tex,
                base_color_factor=factor.tolist(),
                source_node=str(node),
            )
        )
        verts.append(v)
        faces.append(f + offset)
        uv.append(xy)
        colors.append(col)
        fm.append(np.full(len(f), len(mats) - 1))
        offset += len(v)
    writej(dest / "materials.json", mats)
    return [np.concatenate(a) for a in (verts, faces, uv, fm, colors)]


def conn_meshes(v, f):
    mm = trimesh.Trimesh(v, f, process=False)
    mm.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=7)
    mm.update_faces(mm.unique_faces())
    mm.update_faces(mm.nondegenerate_faces(height=1e-7))
    mm.remove_unreferenced_vertices()
    return sorted(mm.split(only_watertight=False), key=lambda m: -m.area)


def reduce_mesh(m, vertices):
    mesh = o3d.geometry.TriangleMesh(
        o3d.utility.Vector3dVector(np.asarray(m.vertices)),
        o3d.utility.Vector3iVector(np.asarray(m.faces)),
    )
    red = mesh.simplify_quadric_decimation(int(2 * vertices), boundary_weight=8)
    red.remove_duplicated_vertices()
    red.remove_degenerate_triangles()
    red.remove_duplicated_triangles()
    red.remove_unreferenced_vertices()
    return np.asarray(red.vertices), np.asarray(red.triangles)


def project(v, f, q):
    sc = o3d.t.geometry.RaycastingScene(nthreads=1)
    sc.add_triangles(
        o3d.core.Tensor(v.astype("f")), o3d.core.Tensor(f.astype("uint32"))
    )
    out = sc.compute_closest_points(o3d.core.Tensor(q.astype("f")), nthreads=1)
    idx = out["primitive_ids"].numpy().astype(int)
    uv = out["primitive_uvs"].numpy()
    return idx, np.column_stack((1 - uv.sum(axis=1), uv)), out["points"].numpy()


def edges_for(v, f, part, comps):
    links = {}

    def add(a, b, k):
        if a != b:
            pair = tuple(sorted((int(a), int(b))))
            links.setdefault(pair, k)

    for ci, (_, ii, tr) in enumerate(comps):
        mesh = trimesh.Trimesh(v[ii], tr - ii[0], process=False)
        for a, b in mesh.edges_unique:
            add(ii[a], ii[b], "wall")
        for a, b in mesh.face_adjacency_unshared:
            add(ii[a], ii[b], "curvature")
    body = comps[0][1]
    bv = v[body]
    mid = np.median(bv[:, 1])
    bl = body[bv[:, 1] < mid]
    br = body[bv[:, 1] >= mid]
    for ka, kb in [(bl, br), (br, bl)]:
        tree = cKDTree(v[kb][:, [0, 2]])
        for ia in ka:
            ds, js = tree.query(v[ia, [0, 2]], k=min(3, len(kb)))
            for d, j in zip(np.atleast_1d(ds), np.atleast_1d(js)):
                ib = kb[j]
                if d < 0.018 and np.abs(v[ib, 1] - v[ia, 1]) > 0.002:
                    add(ia, ib, "lining")
    return np.array(list(links)), np.array(list(links.values()))


def canonical(v, faces, key):
    mesh = trimesh.Trimesh(v, faces, process=False)
    pts, _ = trimesh.sample.sample_surface(mesh, 50000, seed=20261209)
    _, axes = np.linalg.eigh(np.cov(pts.T))
    axes = axes[:, ::-1]
    if np.linalg.det(axes) < 0:
        axes[:, 2] *= -1
    r = v @ axes
    # The shortest principal axis is vertical.
    shift = -np.array(
        [
            r[:, 0].min() + np.ptp(r[:, 0]) / 2,
            r[:, 1].min() + np.ptp(r[:, 1]) / 2,
            r[:, 2].min(),
        ]
    ) + np.array([0.0, 0.0, 0.003])
    return r + shift, axes, shift


def interior_edges(v, edges, types):
    from scipy.spatial import Delaunay

    pairs = {tuple(map(int, pair)): str(val) for pair, val in zip(edges, types)}
    tet = Delaunay(v).simplices
    local_limit = 0.066
    for t in tet:
        for i in range(len(t)):
            for j in range(i):
                pair = tuple(sorted((int(t[i]), int(t[j]))))
                length = np.linalg.norm(np.diff(v[list(pair)], axis=0))
                if length < local_limit and pair not in pairs:
                    pairs[pair] = "gusset"
    return np.asarray(list(pairs)), np.asarray(list(pairs.values()))


def nearest_on_triangles(p, triangles):
    """Closest points on all triangles in two or three dimensions, with their barycentric coordinates."""
    p = np.asarray(p)
    a, b, c = triangles.transpose(1, 0, 2)
    ab, ac, ap = b - a, c - a, p - a
    dot = lambda x, y: np.einsum("ij,ij->i", x, y)
    aa, bb, cc = dot(ab, ab), dot(ab, ac), dot(ac, ac)
    det = aa * cc - bb * bb
    abp, acp = dot(ab, ap), dot(ac, ap)
    u = np.divide(cc * abp - bb * acp, det, out=np.zeros_like(det), where=det > 1.0e-23)
    v = np.divide(aa * acp - bb * abp, det, out=np.zeros_like(det), where=det > 1.0e-23)
    bary = np.column_stack((1 - u - v, u, v))
    d2 = dot(
        np.einsum("ij,ijk->ik", bary, triangles) - p,
        np.einsum("ij,ijk->ik", bary, triangles) - p,
    )
    d2[(det < 1.0e-23) | (bary.min(1) < -1.0e-10)] = np.inf
    for i, j in ((0, 1), (1, 2), (2, 0)):
        edge = triangles[:, j] - triangles[:, i]
        denom = dot(edge, edge)
        t = np.clip(
            np.divide(
                dot(p - triangles[:, i], edge),
                denom,
                out=np.zeros_like(denom),
                where=denom > 1.0e-20,
            ),
            0,
            1,
        )
        diff = triangles[:, i] + t[:, None] * edge - p
        err = dot(diff, diff)
        improve = err < d2
        bary[improve] = 0
        bary[improve, i] = 1 - t[improve]
        bary[improve, j] = t[improve]
        d2[improve] = err[improve]
    return bary, d2


def face_components(faces):
    cache = _component_cache.get(id(faces))
    if cache is not None and cache[0] is faces:
        return cache[1]
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    edge = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    mat = coo_matrix(
        (np.ones(len(edge)), (edge[:, 0], edge[:, 1])),
        shape=(int(faces.max()) + 1,) * 2,
    )
    _, labels = connected_components(mat, directed=False)
    groups = labels[faces[:, 0]]
    _component_cache[id(faces)] = (faces, groups)
    return groups


def jaw(vertices, faces, xyz):
    """Pinch across the short object axis using all triangle interiors. Jaw centre is continuous."""
    xyz = np.asarray(xyz, dtype=float)
    if xyz.shape != (3,) or not np.isfinite(xyz).all():
        raise ValueError("A finite 3D grasp point is required")
    tris = np.asarray(vertices)[faces]
    normal = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ids = np.flatnonzero(abs(normal[:, 1]) > 0.08 * np.linalg.norm(normal, axis=1))
    if not len(ids):
        raise ValueError("No opposing surface inside the jaw aperture")
    tri = tris[ids]
    xz = xyz[[0, 2]]
    w, d2 = nearest_on_triangles(xz, tri[:, :, [0, 2]])
    # Query the mechanical closing line through the requested point first. When it leaves the mesh,
    # test the nearest material patches; the shared projection has a strict 30 mm XZ reach budget.
    order = np.argsort(d2)
    anchors = [xz]
    for i in order[:16]:
        q = w[i] @ tri[i][:, [0, 2]]
        if d2[i] <= 0.030**2 and all(np.linalg.norm(q - u) > 1e-5 for u in anchors):
            anchors.append(q)
    # Moving a boundary hit slightly towards the source triangle interior avoids double-counted edge rays.
    for i in order[:12]:
        if d2[i] <= 0.028**2:
            q = 0.97 * (w[i] @ tri[i][:, [0, 2]]) + 0.03 * tri[i].mean(0)[[0, 2]]
            anchors.append(q)
    groups = face_components(faces)[ids]
    for a in anchors:
        weights, dist = nearest_on_triangles(a, tri[:, :, [0, 2]])
        hits = np.flatnonzero(dist < 1.0e-12)
        if len(hits) < 2:
            continue
        pts = np.einsum("ij,ijk->ik", weights[hits], tri[hits])
        options = []
        for c in np.unique(groups[hits]):
            members = np.flatnonzero(groups[hits] == c)
            members = members[np.argsort(pts[members, 1])]
            seq = [int(members[0])]
            for member in members[1:]:
                if pts[member, 1] - pts[seq[-1], 1] > 1e-5:
                    seq.append(int(member))
            # Parity pairs enter and leave the same material regardless of the source winding sign.
            for l, r in zip(seq[::2], seq[1::2]):
                width = pts[r, 1] - pts[l, 1]
                if 0.0025 <= width <= 0.078:
                    options.append((abs(0.5 * (pts[l, 1] + pts[r, 1]) - xyz[1]), l, r))
        if not options:
            continue
        _, i, j = min(options)
        selected = hits[[i, j]]
        points = pts[[i, j]]
        return (
            points.mean(0),
            points,
            faces[ids[selected]],
            weights[selected],
            ids[selected].tolist(),
        )
    raise ValueError("No opposing surface inside the jaw aperture")


def points(v, f, grid):
    result = []
    for u in grid:
        x = v[:, 0].min() + u * np.ptp(v[:, 0])
        tri = v[f].reshape(-1, 3)
        ix = np.argsort(abs(tri[:, 0] - x))[: max(18, len(tri) // 7)]
        patch = tri[ix]
        target = np.r_[x, patch[:, 1].mean(), np.quantile(patch[:, 2], 0.55)]
        target[2] = 0.45 * patch[:, 2].min() + 0.55 * patch[:, 2].max()
        try:
            r = jaw(v, f, target)
        except ValueError:
            r = None
            for d in [0.1, 0.2, -0.1, -0.2, 0.3]:
                try:
                    r = jaw(v, f, target + [0, 0, d * np.ptp(v[:, 2])])
                    break
                except ValueError:
                    pass
            if r is None:
                raise ValueError("no pair")
        result.append(r)
    return result
