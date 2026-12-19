"""MuJoCo headless Panda workcell with two support primitives."""

import xml.etree.ElementTree as ET
from pathlib import Path
from functools import lru_cache
import numpy as np
import mujoco as mj
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares

TABLE = 0.18
START = np.array([0.48, -0.065, TABLE])
MOVE = np.array([0, 0.18, 0])
LIFT = np.array([0, 0, 0.190])
STEP = 0.000375


def geometry(key):
    with np.load(key, allow_pickle=False) as z:
        return dict(z)


def material(g, layout, ratio):
    v = g["vertices"][:, 0]
    left = v[g["edge_ids"]].mean(1) < (v.min() + v.max()) / 2
    base = np.array(
        [
            dict(wall=720.0, curvature=260.0, lining=300.0, gusset=220.0)[s]
            for s in g["edge_types"]
        ]
    )
    return base * np.where(left == (layout == "L"), 1.5, 1.5 / ratio)


def nums(x):
    return " ".join(str(float(q)) for q in np.ravel(x))


def pose(start):
    return {
        13: (-0.012, 0.009, -19.0),
        37: (0.010, -0.007, 17.0),
        603: (-0.015, -0.008, -24.0),
        637: (0.014, 0.010, 23.0),
    }[start]


def panda_xml(PANDA):
    robot = ET.parse(PANDA / "panda.xml").getroot()
    robot.find("compiler").set("meshdir", str(PANDA / "assets"))
    robot.remove(robot.find("keyframe"))
    ET.SubElement(
        robot.find(".//body[@name='hand']"),
        "site",
        name="pinch_tcp",
        pos="0 0 .1029",
        size=".001",
        rgba="0 0 0 0",
    )
    return robot


def strip_visual(robot):
    # Small collision-only model for batch tests. Visual geometry has no collision mask.
    meshes_used = set()
    for body in robot.findall(".//worldbody//body"):
        for g in list(body.findall("geom")):
            if g.get("class") == "visual":
                body.remove(g)
            elif g.get("mesh"):
                meshes_used.add(g.get("mesh"))
    asset = robot.find("asset")
    for mesh in list(asset.findall("mesh")):
        if mesh.get("name", Path(mesh.get("file")).stem) not in meshes_used:
            asset.remove(mesh)


def ik(model, data, target, seed, target_orientation):
    def residual(q):
        data.qpos[:7] = q
        mj.mj_kinematics(model, data)
        site = data.site("pinch_tcp")
        angle = Rotation.from_matrix(
            site.xmat.reshape(3, 3) @ target_orientation.T
        ).as_rotvec()
        return np.r_[site.xpos - target, 0.20 * angle, 0.0004 * (q - seed)]

    result = least_squares(
        residual,
        seed,
        bounds=(model.jnt_range[:7, 0] + 0.001, model.jnt_range[:7, 1] - 0.001),
        max_nfev=120,
        ftol=1.0e-9,
        xtol=1.0e-9,
        gtol=1.0e-9,
    )
    err = residual(result.x)
    if np.linalg.norm(err[:3]) > 0.001 or np.linalg.norm(err[3:6]) > 0.005:
        raise ValueError(f"Unreachable target {target}, residual {err[:6]}")
    return result.x


def robust_ik(model, data, pose, seed, rotation):

    try:
        return ik(model, data, pose, seed, target_orientation=rotation)
    except ValueError as original:
        for trial in (
            [0, -0.5, 0, -2.2, 0, 1.8, 0.7],
            [0, -0.5, 0, -2.2, 0, 1.8, -2.2],
            [0.2, 0.8, 0, -1.7, 0, 2.4, 0.8],
            [-0.6, -0.4, 1.0, -2.0, -1.0, 1.9, 1.8],
            [0.6, -0.4, -1.0, -2.0, 1.0, 1.9, -1.8],
        ):
            try:
                return ik(
                    model,
                    data,
                    pose,
                    np.asarray(trial, dtype=float),
                    target_orientation=rotation,
                )
            except ValueError:
                pass
        raise original


@lru_cache(3)
def build(key, layout, start, panda, ratio):
    g = geometry(key)
    V = g["vertices"]
    F = g["faces"]
    k = material(g, layout, ratio)
    e = g["edge_ids"]
    dx, dy, yaw = pose(start)
    origin = START + [dx, dy, 0]
    orient = Rotation.from_euler("z", yaw, degrees=True).as_matrix()
    robot = panda_xml(panda)
    servo = robot.find(".//general[@name='actuator8']")
    servo.set("gainprm", str(3600 * 0.04 / 255))
    servo.set("biasprm", "0 -3600 -19")
    strip_visual(robot)
    robot.find("option").attrib.update(
        timestep=str(STEP),
        integrator="implicit",
        jacobian="sparse",
        iterations="30",
        cone="elliptic",
        tolerance="1e-7",
    )

    world = robot.find("worldbody")
    # The same two tabletop dimensions, transformed into the base frame.
    for i, xy in enumerate([(0.9199421, 0.17509266), (0.91989577, -0.32490734)]):
        ET.SubElement(
            world,
            "geom",
            type="box",
            name="top" + str(i),
            pos=nums([*xy, 0.165]),
            size=".25 .7 .015",
            euler="0 0 1.5707036732051",
        )
    defo = ET.SubElement(robot, "deformable")
    names = []
    for i, p in enumerate(V):
        name = f"fabric_{i}"
        names.append(name)
        node = ET.SubElement(world, "body", name=name, pos=nums(origin + orient @ p))
        ET.SubElement(
            node,
            "inertial",
            pos="0 0 0",
            mass=str(float(g["mass"]) / len(V)),
            diaginertia="1e-8 1e-8 1e-8",
        )
        for j, axis in enumerate(np.eye(3)):
            ET.SubElement(
                node,
                "joint",
                name=f"v{i}_{j}",
                type="slide",
                axis=nums(axis),
                damping=".0025",
            )
    # Triangles deform continuously between the simulated vertices; these are actual contact, not attached visual mesh.
    # Material nodes translate in three axes. Tangential forces across the finite pad footprint still generate torque.
    # A scalar spin-friction row at a point with no local rotational degree of freedom is omitted.
    for part, col in [(0, ".72 .36 .19 1")]:
        tris = F[g["face_part"] == part]
        if not len(tris):
            continue
        ids, inv = np.unique(tris, return_inverse=True)
        flex = ET.SubElement(
            defo,
            "flex",
            name="skin",
            dim="2",
            body=" ".join(names[i] for i in ids),
            element=" ".join(map(str, inv.ravel())),
            radius=".0018",
            rgba=col,
            flatskin="true",
        )
        ET.SubElement(
            flex,
            "contact",
            contype="2",
            conaffinity="3",
            selfcollide="bvh",
            internal="false",
            priority="2",
            friction="1.35 .010 .0002",
            condim="3",
            solref=".004 1",
            solimp=".95 .995 .0008",
        )
    # Native axial flex-edge springs share the same freely moving material vertices with the collision triangles.
    for idx, stiff in enumerate(np.unique(k)):
        lines = e[k == stiff]
        ids, inv = np.unique(lines, return_inverse=True)
        flex = ET.SubElement(
            defo,
            "flex",
            name=f"elastic_{idx}",
            dim="1",
            group="5",
            body=" ".join(names[i] for i in ids),
            element=" ".join(map(str, inv.ravel())),
            radius=".0001",
            rgba="0 0 0 0",
        )
        ET.SubElement(
            flex,
            "contact",
            contype="0",
            conaffinity="0",
            selfcollide="none",
            internal="false",
        )
        ET.SubElement(flex, "edge", stiffness=str(stiff), damping=str(0.10))
    xml = ET.tostring(robot, encoding="unicode")
    m = mj.MjModel.from_xml_string(xml)
    body = np.array([m.body(x).id for x in names])
    qadr = np.array(
        [[m.joint(f"v{i}_{j}").qposadr[0] for j in range(3)] for i in range(len(names))]
    )
    return m, body, qadr
