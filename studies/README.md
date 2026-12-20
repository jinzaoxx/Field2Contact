# From the intended point to the loaded contact

[Which part?](https://jinzaoxx.github.io/Field2Contact/#part) · [Which point?](https://jinzaoxx.github.io/Field2Contact/#point) · [Separate policy experiments](../household/README.md)

These two studies use recorded simulation trials. Each video keeps the two panels of an original comparison synchronized. We cropped the views and placed them side by side at the original frame rate. The [clip ledger](clips.csv) gives source and published SHA-256 hashes, crop dimensions and frame counts. Examples were chosen after evaluation.

## Turning by the stem

The pointwise contact head learns from 32 demonstration targets and scores 256 visible surface points. The [decision table](banana.csv) uses four Squash meshes, two poses, two force levels (3 and 6 N per jaw) and three seeds per method. The stem has a consistent orientation in the registered frame. Banana 3 has mesh intersections and remains in the denominator. These are existing meshes and repeated decisions.

| Input | Projected on stem | Stem grip | Retained | Gentle turn |
|---|---:|---:|---:|---:|
| Geometry | 24/48 | 18/48 | 16/48 | 3/48 |
| Geometry + DINOv2 | 48/48 | 32/48 | 20/48 | 6/48 |
| Geometry + field | 48/48 | 32/48 | 14/48 | 3/48 |
| Geometry + DINOv2 + field | 48/48 | 30/48 | 15/48 | 5/48 |

The projected point measures intention. A stem grip requires both fingers to contact the stem with at least 90% of each finger’s load there at closure. Retention checks whether the grip lasts through inspection. Gentle turning requires the turn and hold criteria with peak compression at most 15%. Success on the subsequent return is recorded separately. All five gentle turns for the combined model occurred on banana 4 at 3 N.

The [two illustrated comparisons](turns.csv) use regional features from a locally reconstructed [A2A](https://jingjinyu.com/a2a/) front end or [Afford-VLA](https://arxiv.org/abs/2605.24203) in the same pointwise selection protocol. The comparisons concern the input features. A shared execution controller performs the turn. In the CSV, `ours` denotes the pointwise DINOv2 + field model. The separate `dp3` rows are a historical control. The task adapter results on the project page come from [other evaluations](../tasks/README.md).

| Replay | Pose, seed, force per finger | Left | Right |
|---|---|---|---|
| [Banana 4](stem.mp4) | 801, 101, 3 N | A2A regions, flesh, turn fails | DINOv2 + field, stem, turn passes |
| [Banana 2](stem-slip.mp4) | 802, 101, 3 N | Afford-VLA regions, stem, turn passes | DINOv2 + field, stem, grip slips |

All four illustrated returns fail the combined return criterion. Scans by Matthew Beveridge and Shree K. Nayar, Columbia CAVE, [Squash](https://cave.cs.columbia.edu/repository/Squash).

## Moving the support in a handle

The [paired trials](handles.csv) prescribe a left and a right grasp for each of 20 bags, two poses and two internal support layouts. For each layout, one grip is on the reinforced side (`aligned=1`). The other grip is on the opposite side. The 160 requests include four incomplete attempts, counted as failures. Grip locations and supports are experimental controls. The result measures the effect of contact location.

| Pose 841, 3 N per jaw | Left grip | Right grip |
|---|---:|---:|
| [Left support](support-left.mp4) | 2.53% | 48.05% |
| [Right support](support-right.mp4) | 39.46% | 3.28% |

The values show peak local compression, measured by the largest fractional shortening between loaded patches. All four grasps place the bag within 25 mm. Only the reinforced grips stay under the 15% limit. Missing compression measurements are blank. In the full set, 22/80 aligned and 6/80 opposite grips achieve gentle delivery. Three bags favor the supported side for both layouts after summing over poses. The [stricter checks](handles-strict.csv) require the designated handle (20/80 vs 6/80) and then clean withdrawal (18/80 vs 5/80).

The recordings use [Bolsa](https://sketchfab.com/3d-models/bolsa-c0ab7ce091ca4f43be9dcd83eeba69da) by egoprint under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The geometry was adapted for simulated contact, motion and internal support. The [full credit list](handles-sources.csv) gives each source and license.
