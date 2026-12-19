# Headless Panda replay

The portable workcell keeps the robot, jaw servo, the two contacted counter primitives, material mesh, self-contact, measured contact gauge and shared controller. It omits the decorative kitchen meshes and remote fixtures. The released films were rendered in the full RoboCasa scene. The portable simulator is intended for rerunning contact dynamics, not pixel-identical video generation.

Use Python 3.11 and `mujoco==3.8.1` with NumPy and SciPy from the numeric environment. First build the C++ screen and reconstruct the B meshes as described in [mesh_audit](../mesh_audit/README.md). Provide the articulated Panda XML and assets from [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/main/franka_emika_panda). The experiment uses its tendon-driven gripper model with actuator8 and left_finger/right_finger. The smoke test used the Menagerie XML packaged by Genesis. Different XML, MuJoCo builds or collision ordering may change trajectories.

Run from the repository root. Replace the two path variables with your asset directories.

```sh
export PANDA=/path/to/franka_emika_panda
export OBJECTS=/path/to/b-geometry/repaired/objects
python simulator/replay.py "$OBJECTS/endive-4/physics.npz" "$PANDA" before.npz --original-release
python simulator/replay.py "$OBJECTS/endive-4/physics.npz" "$PANDA" after.npz
python mesh_audit/trace.py "$OBJECTS/endive-4/physics.npz" after.npz after.json
```

The defaults select right reinforcement, contrast 10, pose 637 and contact index 3 (site 4). In our test the original release ended 41.71 mm from the target and the corrected release ended 22.22 mm away. Both shortened by 5.03% through carry. The program writes a time series and a JSON outcome with hashes. Supply a new output name for each run.

For inspection use `--ratio 4 --pose 603 --layout R --contact 2 --turn -30` with the nectarine-1 mesh. An inspection includes an in-place turn and return. Preserve the full experiment denominators when comparing methods. These commands run only in simulation and do not control hardware.
