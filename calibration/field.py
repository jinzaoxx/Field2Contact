"""Fit a per-object ten-channel field and pool invariant descriptors to grasp sites."""
from hashlib import sha256
import importlib.util

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
import torch
import torch.nn.functional as F

K = 10
N_SURFACE = 1024
KERNELS = {
    "simplicits/network.py": "de72a6546f057a35b559d301462b8d23e7c08632eedb163b92fee1aef133f995",
    "materials/linear_elastic_material.py": "4873ac8f72fb0f006b8ac22ee31ab4aeb83e3b59702cd86bff20cc11b7866a75",
    "materials/neohookean_elastic_material.py": "d6a1c88c04e6f439a2cf303fa5d9fc7eaf2a1c4cbec0bbfaa8c62523897a038b",
}


def kaolin_kernels(root):
    """Load the three verified pure-Torch modules from the user's Kaolin checkout."""
    modules = []
    for name, digest in KERNELS.items():
        source = root / name
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Kaolin checksum mismatch for {name}. See the calibration README.")
        spec = importlib.util.spec_from_file_location(source.stem, source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        modules.append(module)
    return modules[0].SimplicitsMLP, modules[1].linear_elastic_energy, modules[2].unbatched_neohookean_energy


def draw(vertices, faces, count, seed):
    rng = np.random.default_rng(seed)
    tri = vertices[faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(n, axis=1)
    idx = rng.choice(len(tri), count, p=area / area.sum())
    xyz = np.einsum("ni,nij->nj", rng.dirichlet(np.ones(3), size=count), tri[idx])
    return xyz, n[idx] / area[idx, None]


def relative_modulus(x, probes, compliance):
    response = compliance * 0.001
    ratio = np.clip(np.median(response) / response, 0.1, 10.0)
    ds = cdist(x, probes.reshape(12, 3)).reshape(len(x), 6, 2).min(2)
    near = ds.argsort(axis=1)[:, :3]
    w = 1 / (np.take_along_axis(ds, near, axis=1) ** 2 + 0.004 ** 2)
    return np.exp((w * np.log(ratio[near])).sum(1) / w.sum(1))


def fit(g, compliance, root, updates=2500):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    network, linear, neo = kaolin_kernels(root)
    vertices, faces = g["vertices"], g["faces"]
    xyz, normals = draw(vertices, faces, 6144, 6351)
    xyz += normals * np.random.default_rng(95).uniform(-0.0005, 0.0005, (len(xyz), 1))
    center = (vertices.min(0) + vertices.max(0)) / 2
    scale = float(np.linalg.norm(np.ptp(vertices, axis=0)))
    xyz = xyz[:4096]
    points = torch.as_tensor((xyz - center) / scale, dtype=torch.float32)
    modulus = 1e5 * relative_modulus(xyz, g["probes"], compliance)
    e = torch.as_tensor(modulus / 1e5, dtype=torch.float32)
    nu = 0.2
    mu, lam = e / (2.0 * (1.0 + nu)), e * nu / ((1.0 + nu) * (1.0 - 2.0 * nu))
    with torch.random.fork_rng(devices=[]):
        torch.default_generator.manual_seed(17)
        model = network(3, 64, K, 4)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    rng = np.random.default_rng(260017)
    delta = float(np.sqrt(1e-7))
    axes = torch.eye(3) * delta
    stencil = torch.cat((axes, -axes))[:, None]
    identity = torch.eye(K)
    for step in range(updates):
        transforms = torch.from_numpy(rng.standard_normal((4, K, 3, 4), dtype=np.float32) * 0.1)
        ids = rng.integers(len(points), size=256)
        samples = points[ids]
        w = model(samples)
        gram = w.T @ w / (len(samples) / float(K))
        orthogonal = 50.0 * ((gram - identity) ** 2).mean()
        # Central differences of the affine skinning map under four random loads.
        x = (samples[None] + stencil).reshape(-1, 3)
        handles = model(x)[:, :, None] * F.pad(x[:, None], (0, 1), value=1.0)
        affine = transforms.permute(0, 2, 1, 3).reshape(-1, K * 4)
        displacement = handles.flatten(1) @ affine.T
        pos = displacement.reshape(6, len(samples), 4, 3) + x.reshape(6, len(samples), 1, 3)
        gradient = ((pos[:3] - pos[3:]) / (2.0 * delta)).permute(1, 2, 3, 0)
        m, l = mu[ids, None, None], lam[ids, None, None]
        small = linear(m, l, gradient).mean()
        # The stable energy uses lambda + mu to match the small-strain tangent.
        finite = neo(m.expand(-1, 4, -1).reshape(-1, 1),
                     (l + m).expand(-1, 4, -1).reshape(-1, 1), gradient).mean()
        mix = step / max(updates - 1, 1)
        elastic = (1.0 - mix) * small + mix * finite
        optimizer.zero_grad(set_to_none=True)
        (orthogonal + elastic).backward()
        optimizer.step()
    return model.eval().requires_grad_(False), center, scale


def invariant_features(xyz, raw, jac):
    raw, jac = raw.astype(np.float64), jac.astype(np.float64)
    out = np.zeros((len(xyz), 14))
    out[:, 0] = np.linalg.norm(raw, axis=1)
    out[:, 1] = np.linalg.norm(jac, axis=(1, 2))
    out[:, 2:5] = np.linalg.svd(jac, compute_uv=False)
    surface = xyz[:N_SURFACE]
    tree = cKDTree(surface)
    for start, radius in zip((5, 8, 11), (0.015, 0.035, 0.060)):
        for i, indices in enumerate(tree.query_ball_point(xyz, radius)):
            ix = np.asarray(indices, dtype=np.int64)
            ix = ix[np.any(surface[ix] != xyz[i], axis=1)]
            if len(ix):
                dist = np.linalg.norm(raw[ix] - raw[i], axis=1)
                out[i, start:start + 3] = dist.mean(), dist.std(), dist.max()
    return out


def field_features(g, compliance, root, updates):
    model, center, scale = fit(g, compliance, root, updates)
    surface, _ = draw(g["vertices"], g["faces"], N_SURFACE, 1549)
    coords = np.concatenate((surface, g["probes"].reshape(12, 3)))
    xyz = torch.tensor(coords, dtype=torch.float32, requires_grad=True)
    raw = model((xyz - torch.tensor(center, dtype=xyz.dtype)) / scale)
    jac = np.stack([torch.autograd.grad(raw[:, j].sum(), xyz, retain_graph=True)[0].numpy()
                    for j in range(K)], axis=1)
    raw = raw.detach().numpy()
    phi = invariant_features(coords, raw, jac)
    distance = cdist(g["tips"].reshape(10, 3), surface)
    ids = distance.argsort(axis=1)[:, :10]
    w = 1 / (0.004 ** 2 + np.take_along_axis(distance, ids, axis=1) ** 2)
    pooled = (phi[ids] * w[:, :, None]).sum(1) / w.sum(1)[:, None]
    return dict(W=pooled.reshape(5, 2, 14).mean(1), raw=raw, phi=phi, xyz=coords)
