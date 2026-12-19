# Calibrate the two opposing contacts

[calibrate.py](calibrate.py) computes six virtual compression measurements on a prepared object mesh. It exports the direct response `S` and, optionally, the 14-channel descriptors `W` used by the contact decoder. The outputs have one row for each of five grasp stations.

## 1. Compute the direct response

Use the environment from [the numerical replay](../reproduction/README.md). Run the following from `calibration/` with an independently obtained `physics.npz`. Replace the example geometry path with the prepared scan archive.

```bash
python -m unittest -v
python calibrate.py assets/endive-1/physics.npz --layout L --ratio 10 \
  --verify endive-1 --output results/endive-1-L.npz
```

The optional `--verify` argument identifies a scan in the [reference cache](../reproduction/data/README.md). For a new mesh, omit this argument. The code uses the local object coordinates and the spring families in the prepared archive. A raw triangle mesh requires preprocessing before this step.

| Required array | Shape | Definition |
| --- | --- | --- |
| `vertices`, `faces` | V × 3, T × 3 | Object-frame positions in meters, triangle vertex indices |
| `edge_ids`, `edge_types` | E × 2, E | Vertex pairs and spring family strings |
| `probes`, `probe_ids` | 6 × 2 × 3 each | The two surface points per station and the three mesh indices of each loaded face |
| `cand`, `tips` | 5 × 3, 5 × 2 × 3 | Grasp midpoints and opposing fingertip locations |

The object long axis is x and closing direction is y. Each edge takes its side from the x-coordinate of its midpoint relative to the bounding-box center. Reference constants in N/m are 720 for `wall`, 260 for `curvature`, 300 for `lining` and 220 for `gusset`. The reinforced half uses multiplier 1.5 and the other half 0.15 or 0.375. These are synthetic material assignments.

The probe displaces each loaded face by 0.25 mm towards the opposite face. Vertices outside both 22 mm neighborhoods stay fixed. If the two triangles share a vertex, we search a 0.5 mm grid for the closest disjoint pair using the [same surface registration](../simulator/surface.py) as the controller. L-BFGS-B solves the local spring equilibrium. We require positive reaction and a maximum free-vertex force residual below 0.0001 N.

For each station the compliance is 0.5 mm divided by the mean opposing reaction in newtons. At each candidate fingertip we interpolate log compliance from all six stations with inverse squared distance weights regularized by 4 mm. Distance uses the closer of the station's two surface points. The candidate averages the two fingertips. Its four features are the interpolated log response, its difference from the six-station mean, the mean and the standard deviation.

## 2. Fit the field

The optional field fit calls three pure PyTorch modules from [Kaolin 0.16.0](https://github.com/NVIDIAGameWorks/kaolin/tree/b4292355fdb268791860729bfdcefe0093bacc5f/kaolin/physics). [field.py](field.py) checks their individual digests. The checkout remains separate and retains its upstream license.

```bash
python -m pip install torch==2.7.1
mkdir -p .deps
git clone https://github.com/NVIDIAGameWorks/kaolin.git .deps/kaolin
git -C .deps/kaolin checkout --detach b4292355fdb268791860729bfdcefe0093bacc5f
python calibrate.py assets/endive-1/physics.npz --layout L --ratio 10 \
  --kaolin-physics .deps/kaolin/kaolin/physics \
  --verify endive-1 --output results/endive-1-L-field.npz
```

We form a relative modulus from the median compliance divided by local compliance, clipped to [0.1, 10], then interpolate in log space using the three closest stations. The field trains on 4,096 near-surface samples for 2,500 Adam updates with seed 17. The loss blends linear and stable Neo-Hookean energy under random affine displacements and penalizes correlations between the ten field channels. The stable energy uses the shifted Lamé parameter to match the linear tangent.

The first 1,024 rows of `xyz` contain area-weighted surface samples. The last 12 are the opposing probe points. `raw` stores ten field values per point. `phi` stores the field norm, Jacobian norm, three Jacobian singular values and the mean, standard deviation and maximum of field-space distances within each 15, 35 and 60 mm neighborhood. We pool the ten closest samples at each fingertip and average the two sides to obtain `W`. The compressed file also contains `S`, `compliance_mm_per_N`, `residual_N` and the corrected probe locations. A companion JSON records any patch corrections and verification errors.

## Reference checks

All 160 unique scan and material conditions in the reference cache reproduced `S` exactly on the reference CPU. The check covers 20 development scans at tenfold contrast and 30 evaluation scans at both contrasts, each with two layouts. Both views of one construction share a calibration. We also refitted three complete fields from scratch.

| Scan | Layout | Contrast | Maximum absolute error in S | Maximum absolute error in W |
| --- | --- | ---: | ---: | ---: |
| apricot-1 | R | 10 | 0 | 0 |
| endive-1 | L | 10 | 0 | 0 |
| endive-2 | R | 4 | 0 | 0 |

The comparison checks candidate coordinates and pooled features. It tests numerical reproducibility of the model. Physical validation of the assigned spring properties requires independent real measurements. Floating-point variation under a different CPU or PyTorch build may change an optimization trajectory.
