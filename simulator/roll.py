"""Bounded geometric roll compensation, using only registered surface motion."""

import numpy as np
from scipy.spatial.transform import Rotation


def roll_offset(reference, current):
    # Estimate tilt relative to the settled pose. Integrate the no-slip
    # translation needed to undo this tilt about the changing support point.
    x = reference - reference.mean(0)
    y = current - current.mean(0)
    u, _, vh = np.linalg.svd(x.T @ y)
    rot = vh.T @ np.diag([1.0, 1.0, np.linalg.det(vh.T @ u.T)]) @ u.T
    axis = np.cross(rot[:, 2], [0.0, 0.0, 1.0])
    norm = np.linalg.norm(axis)
    if norm < 1e-6:
        return np.zeros(2)
    step = axis / norm * min(np.arctan2(norm, rot[2, 2]), 1.5) / 24.0
    turn = Rotation.from_rotvec(step).as_matrix()
    cloud = x @ rot.T
    shift = np.zeros(2)
    for _ in range(24):
        contact = cloud[cloud[:, 2].argmin()]
        shift -= (turn @ contact - contact)[:2]
        cloud = cloud @ turn.T
    return shift * min(1.0, 0.085 / max(1e-8, np.linalg.norm(shift)))
