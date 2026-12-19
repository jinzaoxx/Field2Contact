# Surface integrity audit and collision mesh repair

This package checks what the simulator's *collision triangles* do. The textured visual scan and the lower-resolution mechanical proxy are separate. The main inputs are metric Squash models. Scripts run independently of the robot policy, without changing the source GLBs.

## Build and test

Run from this directory in a Python 3.11 environment with a C++17 compiler. The Python dependencies pin the versions used during mesh construction. Keep data outside this repository.

```sh
python -m pip install -r requirements.txt
g++ -std=c++17 -O3 -fPIC -shared -fno-strict-aliasing -Wall -Wextra screen.cpp -o libscreen.so
python test_screen.py
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1
```

## Reconstruct the existing 30-scan B split

```sh
python repair.py fetch --data ../../b-geometry
python repair.py build --data ../../b-geometry --workers 2
python repair.py verify --data ../../b-geometry
```

The fetch step retrieves the original scans listed in `B_sources.json` from Columbia. The build step first recreates the original visual and mechanical meshes. It compares their SHA-256 values with those in the released `audit.csv`, then writes the repaired mechanical proxies to a separate directory. The loader checks the archived hash for each rebuilt mesh, including the 17 unchanged proxies. Existing outputs are verified in place. Use a fresh output directory for each build. Floating-point, compression and mesh-library differences can change file hashes and stop verification.

Thirteen proxies required repair. Eleven had proper self-crossings before simulation. One had nonmanifold connectivity. Twelve repaired proxies derive from voxelized visual surfaces and one keeps its original vertices with radial retriangulation. Voxelization uses metric pitch, narrow-gap closure, hole filling, the largest component, a smoothed isosurface and quadric decimation. The primary pitch candidates are 1.0 and 1.4 mm. If none passes, or if the best candidate shift exceeds 2 mm or the best surface P95 exceeds 3 mm, the search also tests 1.2, 1.6, 1.8 and 2.0 mm. Radial repair connects the original vertices using their unit directions from the coordinate median, centroid or bounding-box centre. The score combines visual P95, 0.2 times average fingertip displacement, 0.1 times average probe displacement and 0.1 times peak contact-centre shift in millimetres. Outcomes never enter this choice.

Every accepted object must have a single closed and consistently wound component, positive signed volume, Euler characteristic two, no detected proper crossings, no effective zero-area faces, and a minimum surface-edge length of 3 mm. A separate Open3D check verifies watertightness, orientability, edge and vertex manifoldness and self-intersections. The adapter checks all five grasp requests and six paired probe projections. Visual error is the 95th percentile of distances from 10,000 metric surface samples (seed 812) to the reduced mesh. The supplementary reverse distance uses an independently sampled proxy surface.

The 150 requested commands on B are identical before and after repair. Registered contact-centre drift has P95 1.04 mm and maximum 7.04 mm. Per-finger drift reaches 16.91 mm. See `contacts.csv` for all values. The worst visual P95 is 3.86 mm. The spring graph and probe locations may change. A replay of a frozen decision on the repaired geometry measures execution sensitivity. Any fresh model comparison requires matched recalibration on that geometry.

## Inspect an archived rollout

```sh
python trace.py path/to/physics.npz path/to/trajectory.npz path/to/record.json
```

The physics archive contains `vertices` and `faces`. The trajectory must contain `reference_vertices`, `vertices` of shape (time, vertex, 3), `phases` and `times` sampled every 0.003 seconds. Positions are in metres. The JSON carries archived `mesh` and `trace` SHA-256 digests and the original screen's `new_surface_cross_frames` and `max_new_surface_cross_pairs`. The command verifies the archive hashes first. Use `mesh_audit.screen` directly for bare mesh sequences.

The first two frames supplied to the kernel are the undeformed source proxy and the gravity-settled reference. A sweep over current-frame bounding boxes keeps all potential intersections. Triangles sharing any vertex are excluded. For each remaining pair six segment–triangle tests check transverse penetrations of triangle interiors. Open-edge and barycentric margins are greater than 1e−9 with absolute determinant above 1e−18. Boundary touches, pure coplanar overlap, adjacent-face folding and between-sample motion are outside this test.

* `cross_frames` counts all recorded frames containing proper crossings. `new_frames` excludes face pairs already crossing in either reference. A persistent baseline intersection still fails the strict screen.
* `volume_valid` requires coherent closed topology, no crossing or near-zero-area face in either reference or any recorded frame, and nonzero volume with consistent orientation. `volume_*_pct` compares signed tetrahedral volume with the settled state. This is a shape diagnostic and supplies no material-specific injury threshold.
* `old_reproduction` restores the previous 3 mm initial separation condition, legacy interior margin and 32-frame stride plus final frame. `legacy_all_frames` changes only time sampling. `no_gap_sampled` and `no_gap_all_frames` remove the initial separation requirement at the two sampling rates. The actual dense criterion has no initial separation threshold.

On the previous 300 B commands per stiffness contrast, the legacy count was reproduced exactly on all 600 records. At 10:1, the old detector flagged 101, full sampling with its gap filter flagged 104, and the dense screen found 214 recordings containing crossings, including 204 with new face pairs. The corresponding 4:1 counts were 16, 18, 167 and 159. Only 86 and 133 recordings respectively supported geometric volume analysis. The archived summaries `10-old.json` and `4-old.json` are historical geometry diagnostics. They cover the full candidate grid and are separate from policy performance.

## Reserved C1 scans

After constructing the original [C1 collection](../holdout/README.md), run the static check to a new path outside the input directory. It verifies each original collision mesh against the frozen allowlist and never runs a policy.

```sh
python static_check.py ../../c1-data ../../C1_static_check.csv
python c1_v2.py build ../../c1-data ../../c1-v2 --workers 2
python c1_v2.py verify ../../c1-data ../../c1-v2
```

The supplementary `C1_static.csv` records all 67 original C1 IDs. Fifty-two proxies passed. Fifteen triggered one or more flags, including 11 proper crossings, 14 non-spherical Euler characteristics, 14 short edges and two topology or winding problems. These are overlapping counts. The second release uses the same IDs, source files and commands, with the B repair procedure and a required visual P95 at most 5 mm. All files are written to a separate directory. The new lock requires complete verification of the whole collection. A failed case remains listed and prevents sealing. Neither release contains policy scores.

## Provenance

See [Beveridge et al., *How Firm Should a Grasp Be?*, §4](https://cave.cs.columbia.edu/Statics/publications/pdfs/Beveridge_Preprint26.pdf#page=4). The repository's license applies to our code. The source scans, textures and converted meshes are excluded. Use the authors' official downloads and follow their terms. Class summaries and simulated edge stiffness should not be presented as instance-level damage measurements.

### C1-v2 verification

The repaired release retains the same 67 scans. Fifty-two collision meshes are byte-identical to C1, and fifteen were rebuilt. A single small strawberry had no feasible mesh on the original pitch grid. We extended the fallback search to 2.2, 2.4 and 2.6 mm only when no candidate was feasible. The 2.6 mm candidate met the original thresholds. This extension is a geometry-only revision made after the initial audit. It changed no B geometry.

All 67 meshes passed the static checks. The smallest surface edge measures 3.06 mm. The maximum per-object 95th-percentile visual error is 3.65 mm. All 335 original request coordinates remain unchanged. The 95th percentile of registered centre displacement is 0.64 mm. One command on apple-3 shifted 20.08 mm, and the largest individual finger shift reached 40.48 mm. Recompute calibration and registration before any prospective evaluation. The audit measures initial geometry only. It cannot establish dynamic integrity, matched physical response or robot success.

The public release includes `C1_v2.csv`, the original static flags, a 404-file inventory in `C1_v2.freeze.json` and the lock digest in `C1_v2.sha256`. No robot trajectories or policy labels were generated for C1 or C1-v2.

### Independent detector check

We compared the C++ detector with Open3D on a fixed subset of the archived 10:1 data. Each B scan contributes the left-supported, first-command rollout in the primary pose. We checked the initial proxy, settled reference, and every 126th recorded frame. Across 660 meshes the two implementations agreed on all 660 binary crossing flags (272 positive). They agreed on the exact number of intersecting face pairs on 659 meshes. On one poblano-3 frame the C++ detector counted six pairs and Open3D counted seven. See `detector_check.json`. With access to the archived traces, run `python cross_check.py path/to/original/objects path/to/rollouts` to verify the comparison.
