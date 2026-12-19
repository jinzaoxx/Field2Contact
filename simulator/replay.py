"""Single-contact replay. Inputs use SI units and zero-based contact indices."""

import argparse, json
import numpy as np
import mujoco as mj
from functools import lru_cache
from pathlib import Path
from scipy.spatial.transform import Rotation
from surface import project, read_material_contacts
from workcell import START, MOVE, LIFT, STEP, TABLE, geometry, build, pose, robust_ik
from roll import roll_offset
from outcomes import score


def trajectory_for(xyz, start):
    dx, dy, yaw = pose(start)
    jitter = np.array([dx, dy, 0])
    Rot = Rotation.from_euler("z", yaw, degrees=True).as_matrix()
    return np.asarray(xyz) + np.stack(
        [np.zeros(3), LIFT, (LIFT + MOVE - jitter) @ Rot, (MOVE - jitter) @ Rot]
    )


def contacts(m, data, finger, support_geoms):
    P = np.zeros((2, 3))
    center = np.zeros((2, 3))
    table = 0.0
    wr = np.zeros(6)
    c = data.contact
    n = data.ncon
    flex = c.flex[:n]
    geom = c.geom[:n]
    ix = np.flatnonzero((flex >= 0).any(1))
    for z in ix:
        j = int(flex[z].max())
        if j > 2:
            continue
        gi = int(geom[z].max())
        if gi < 0:
            continue
        f = finger.get(int(m.geom_bodyid[gi]))
        is_table = gi in support_geoms
        if f is None and not is_table:
            continue
        mj.mj_contactForce(m, data, int(z), wr)
        val = max(0.0, wr[0])
        if f is not None:
            P[f, j] += val
            center[f] += val * c.pos[z]
        elif is_table and j in (0, 1):
            table += val
    total = P.sum(1)
    return (
        P,
        np.divide(
            center,
            total[:, None],
            out=np.full((2, 3), np.nan),
            where=total[:, None] > 0.01,
        ),
        table,
    )


@lru_cache(64)
def settled(key, layout, start, panda, ratio):
    m, body, ad = build(key, layout, start, panda, ratio)
    d = mj.MjData(m)
    # Open, regular Panda reference pose well clear of every object during initial gravitational settling.
    home = np.array([0.0, -0.45, 0.0, -2.2, 0.0, 1.85, 0.80])
    d.qpos[:7] = home
    d.qpos[7:9] = 0.039
    d.ctrl[:7] = home
    d.ctrl[7] = 0.039 * 255 / 0.04
    mj.mj_forward(m, d)
    for _ in range(round(1.5 / (STEP * 4))):
        d.qfrc_applied[:7] = d.qfrc_bias[:7]
        mj.mj_step(m, d, nstep=4)
    if np.any(d.warning.number):
        raise RuntimeError(f"Unstable gravity settle {key} {layout} {d.warning.number}")
    return d.qpos[ad].copy(), d.qvel[ad].copy()


def phases_plan(key, source, trajectory, origin, pre, rotation, grid, pl, m):
    qseed = np.array([0.0, -0.3, 0.0, -2.0, 0.0, 1.7, 0.78])
    pts = [
        pre,
        source,
        origin + trajectory[1],
        origin + trajectory[2],
        origin + trajectory[3] + [0, 0, 0.004],
        origin + trajectory[3] - rotation[:, 2] * 0.090 + [0, 0, 0.007],
    ]
    ang = []
    for pos in pts:
        qseed = robust_ik(m, pl, pos, qseed, rotation)
        ang.append(qseed.copy())
    return ang


def execute(key, layout, start, j, panda, ratio, compensate, path, turn):
    hstep = 8
    load_n = 5.0
    g = geometry(key)
    trajectory = trajectory_for(g["cand"][j], start)
    m, body, adr = build(key, layout, start, panda, ratio)
    d = mj.MjData(m)
    pl = mj.MjData(m)
    traj = np.array(trajectory, float, copy=True)
    assert traj.shape == (4, 3) and np.isfinite(traj).all()
    dx, dy, yaw = pose(start)
    shift = np.array([dx, dy, 0.0])
    origin = START + shift
    object_rot = Rotation.from_euler("z", yaw, degrees=True).as_matrix()
    q, v = settled(key, layout, start, panda, ratio)
    reference = origin + g["vertices"] @ object_rot.T + q
    surface = g["vertex_part"] == 0
    raw = traj[0].copy()
    center, surfaces, vertex_ids, bary, face_ids = project(
        g["vertices"], g["faces"], raw
    )
    proposal_to_center = center - raw
    # Gravity registration is interpolated from the exact two requested material points.
    settled_pair = np.einsum("jk,jkc->jc", bary, reference[vertex_ids])
    delta = settled_pair.mean(0) - origin - center @ object_rot.T
    traj = (traj + proposal_to_center) @ object_rot.T + delta
    if turn:
        traj[2] = traj[1].copy()
        traj[3] = traj[0].copy()
    source = origin + traj[0]
    tilts = [0.0]
    running = None
    for angle in tilts:
        base = (
            object_rot
            @ Rotation.from_euler("y", angle, degrees=True).as_matrix()
            @ np.diag([1.0, -1.0, -1.0])
        )
        for roll in (np.eye(3), np.diag([-1.0, -1.0, 1.0])):
            rot = base @ roll
            pre = source - rot[:, 2] * 0.065
            try:
                angles = phases_plan(key, source, traj, origin, pre, rot, None, pl, m)
            except ValueError as exc:
                running = exc
                continue
            break
        else:
            continue
        break
    else:
        raise running
    d.qpos[:7] = angles[0]
    d.qpos[7:9] = 0.039
    d.ctrl[:7] = angles[0]
    d.ctrl[7] = 0.039 * 255 / 0.04
    d.qpos[adr] = q
    d.qvel[adr] = v
    mj.mj_forward(m, d)
    reference = d.xpos[body].copy()
    goal = reference[surface].mean(0) + (0 if turn else MOVE - shift)
    finger = {m.body(n).id: i for i, n in enumerate(("left_finger", "right_finger"))}
    support_geoms = {m.geom("top0").id, m.geom("top1").id}
    names = [
        "approach",
        "grasp",
        "lift",
        "carry",
        "place",
        "release",
        "withdraw",
        "settle",
    ]
    stages = [
        (0, 1, 0.65),
        (1, 1, 0.68),
        (1, 2, 0.95),
        (2, 3, 1.02),
        (3, 4, 1.30),
        (4, 4, 1.40),
        (4, 5, 0.70),
        (5, 5, 0.85),
    ]
    dt = STEP * hstep
    vertices = []
    ph = []
    forces = []
    centers = []
    table = []
    times = []
    poses = []
    tcp = []
    command = 0.039
    last = np.zeros(2)
    face_sets = [g["faces"][g["face_part"] == part] for part in (0, 1, 2)]
    material_sum = np.zeros((2, len(body)))
    last_grasp_n = 0
    part_at_grasp = np.zeros((2, 3))
    for h, (a, b, duration) in enumerate(stages):
        if h in (3, 4):
            # Registered geometric feedback common to every policy. Observe centroid shift, not material/part.
            progress = np.zeros(3) if h == 3 or turn else MOVE - shift
            correction = np.clip(
                (reference[surface].mean(0) + progress - d.xpos[body[surface]].mean(0))[
                    :2
                ],
                -0.050,
                0.050,
            )
            if h == 3:
                shifted = np.r_[correction, 0.0]
                for j in (2, 3):
                    angles[j + 1] = robust_ik(
                        m,
                        pl,
                        origin + traj[j] + shifted + ([0, 0, 0.004] if j == 3 else 0.0),
                        angles[j + 1],
                        rot,
                    )
                if turn:
                    rotation = (
                        Rotation.from_euler("z", turn, degrees=True).as_matrix() @ rot
                    )
                    angles[3] = robust_ik(
                        m, pl, origin + traj[2] + shifted, angles[2], rotation
                    )
            else:
                landing = (
                    roll_offset(reference[surface], d.xpos[body[surface]])
                    if compensate
                    else np.zeros(2)
                )
                shifted[:2] += correction - landing
                # Use current free surface clearance to finish lowering to the common table, with 2 mm seating.
                nominal_drop = traj[3, 2] - traj[2, 2]
                dz = np.clip(
                    TABLE
                    + 0.005
                    - np.quantile(d.xpos[body[surface], 2], 0.03)
                    - nominal_drop,
                    -0.060,
                    0.125,
                )
                shifted[2] = dz
                angles[4] = robust_ik(m, pl, origin + traj[3] + shifted, angles[4], rot)
                angles[5] = robust_ik(
                    m,
                    pl,
                    origin + traj[3] + shifted - rot[:, 2] * 0.030 + [0, 0, 0.120],
                    angles[5],
                    rot,
                )
        if h == 5:
            # Use observed geometry once before jaw opening to correct placement and transfer the object's weight to the counter.
            correction = np.clip(
                (goal - d.xpos[body[surface]].mean(0))[:2] - landing, -0.055, 0.055
            )
            if compensate:
                ground_gap = max(0.0, np.min(d.xpos[body[surface], 2]) - TABLE - 0.0018)
                shifted[:2] += correction
                shifted[2] -= min(0.020, ground_gap)
            else:
                ground_gap = max(
                    0.0, np.quantile(d.xpos[body[surface], 2], 0.05) - TABLE - 0.002
                )
                shifted[:2] = 0.48 * (shifted[:2] + correction)
                shifted[2] -= min(0.010, ground_gap)
            target = origin + traj[3] + shifted
            previous = angles[4].copy()
            angles[4] = robust_ik(m, pl, target, angles[4], rot)
            angles[5] = robust_ik(
                m, pl, target - rot[:, 2] * 0.090 + [0, 0, 0.030], angles[5], rot
            )
        count = int(np.ceil(duration / dt))
        for it in range(count):
            t = min(
                1.0,
                (it + 1) / count * (1.3 if h == 4 else 1.6 if h == 3 and turn else 1.0),
            )
            u = t * t * (3 - 2 * t)
            d.ctrl[:7] = (1 - u) * angles[a] + u * angles[b]
            if h == 5:
                uu = min(1.0, (it + 1) * dt / 0.55)
                uu = uu * uu * (3 - 2 * uu)
                d.ctrl[:7] = (1 - uu) * previous + uu * angles[4]
            if h in (0, 6, 7):
                command = 0.039
            elif h == 5 and it * dt > 0.65:
                command = min(0.039, command + (0.042 if compensate else 0.060) * dt)
            else:
                command = np.clip(
                    command - np.clip(0.035 * (load_n - last.min()), -0.06, 0.085) * dt,
                    0.0,
                    0.039,
                )
            d.ctrl[7] = command * 255.0 / 0.04
            d.qfrc_applied[:7] = d.qfrc_bias[:7]
            mj.mj_step(m, d, nstep=hstep)
            if np.any(d.warning.number) or (times and d.time <= times[-1]):
                raise ValueError(
                    f"Numerical instability: stage={names[h]}, sample={it}, time={d.time}, warnings={d.warning.number.tolist()}"
                )
            f, c, ts = contacts(m, d, finger, support_geoms)
            last = f.sum(1)
            if h == 1 and (count - 1 - it) * dt <= 0.100 and np.all(last > 0.12):
                material_sum += read_material_contacts(m, d, body, face_sets, finger)
                part_at_grasp += f
                last_grasp_n += 1
            vertices.append(d.xpos[body].copy())
            ph.append(h)
            forces.append(f)
            centers.append(c)
            table.append(ts)
            times.append(d.time)
            tcp.append(d.site("pinch_tcp").xpos.copy())
            poses.append(d.qpos.copy())
    V = np.asarray(vertices)
    f = np.asarray(forces)
    contact = np.asarray(centers)
    table = np.asarray(table)
    ph = np.array(ph)
    times = np.array(times)

    np.savez_compressed(
        path,
        reference_vertices=reference,
        vertices=V.astype("f4"),
        phases=np.array(names)[ph],
        force_by_part=f.astype("f4"),
        finger_contact_xyz=contact.astype("f4"),
        times=times,
        tcp=np.asarray(tcp).astype("f4"),
        qpos=np.asarray(poses).astype("f4"),
        table_force=table,
    )
    weights = None
    if last_grasp_n * dt >= 0.05 and min(material_sum.sum(1)) > 0:
        weights = material_sum / material_sum.sum(1, keepdims=True)
    result = score(g, key, path, goal, weights, int(d.warning.number.sum()), turn)
    result.update(
        station=j,
        layout=layout,
        ratio=ratio,
        pose=start,
        compensated=compensate,
        turn=turn,
    )
    path.with_suffix(".json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mesh", type=Path)
    p.add_argument(
        "panda", type=Path, help="directory containing panda.xml and assets/"
    )
    p.add_argument("trace", type=Path)
    p.add_argument("--layout", choices=["L", "R"], default="R")
    p.add_argument("--pose", type=int, choices=[603, 637], default=637)
    p.add_argument("--contact", type=int, choices=range(5), default=3)
    p.add_argument("--ratio", type=int, choices=[4, 10], default=10)
    p.add_argument("--original-release", action="store_true")
    p.add_argument("--turn", type=int, choices=[-30, 0, 30], default=0)
    args = p.parse_args()
    if (
        args.trace.suffix != ".npz"
        or args.trace.exists()
        or args.trace.with_suffix(".json").exists()
    ):
        p.error("Provide an unused output name ending in .npz")
    print(
        json.dumps(
            execute(
                args.mesh,
                args.layout,
                args.pose,
                args.contact,
                args.panda.resolve(),
                args.ratio,
                not args.original_release,
                args.trace,
                args.turn,
            ),
            indent=2,
        )
    )
