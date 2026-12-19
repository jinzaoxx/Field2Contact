"""Label-blind continuous jaw registration and triangle-coordinate material metrology."""

import numpy as np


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


_component_cache = {}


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


def project(vertices, faces, xyz):
    """Pinch across the object's short object axis using all triangle interiors. Jaw centre is continuous."""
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


def read_material_contacts(m, data, body, face_sets, finger):
    """Rest-material interpolation kernels of each jaw's force centroid in a single simulation step."""
    import mujoco as mj

    contact = data.contact
    wr = np.zeros(6)
    weights = np.zeros((2, len(body)))
    active = (contact.flex[: data.ncon] >= 0).any(1) & (
        contact.geom[: data.ncon] >= 0
    ).any(1)
    for ci in np.flatnonzero(active):
        geom = contact.geom[ci]
        side = int(np.argmax(contact.flex[ci]))
        flex_id = int(contact.flex[ci, side])
        jaw = finger.get(int(m.geom_bodyid[int(geom.max())]))
        if jaw is None or flex_id not in (0, 1, 2):
            continue
        mj.mj_contactForce(m, data, int(ci), wr)
        if wr[0] <= 0:
            continue
        faces = face_sets[flex_id]
        vi = int(contact.vert[ci, side])
        ei = int(contact.elem[ci, side])
        if vi >= 0:
            # MuJoCo contact vertex IDs are local to the flex.
            vertex_body = m.flex_vertbodyid[int(m.flex_vertadr[flex_id]) + vi]
            vid = int(np.flatnonzero(body == vertex_body)[0])
            weights[jaw, vid] += wr[0]
            continue
        fs = faces[ei : ei + 1] if 0 <= ei < len(faces) else faces
        bary, dist = nearest_on_triangles(contact.pos[ci], data.xpos[body[fs]])
        i = int(np.argmin(dist))
        weights[jaw, fs[i]] += wr[0] * bary[i]
    return weights


def measured_closure(vertices, reference, weights, active):
    """Track the same two material points throughout, including rotation and deformation."""
    p0 = weights @ reference
    points = np.einsum("jn,tnc->tjc", weights, vertices)
    span = np.linalg.norm(points[:, 0] - points[:, 1], axis=1)
    reference_span = np.linalg.norm(p0[0] - p0[1])
    if reference_span < 0.002:
        return None
    closure = np.maximum(0, reference_span - span)
    return dict(
        points=points,
        reference_points=p0,
        reference_span=reference_span,
        span=span,
        closure=closure,
        peak=closure[active].max(),
        p95=np.quantile(closure[active], 0.95),
    )
