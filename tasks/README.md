# Contact selection on three tasks

[Matched replays](https://jinzaoxx.github.io/Field2Contact/#trials) · [Summary](overall.csv) · [Per object](by_object.csv) · [Per training seed](by_seed.csv) · [Paired changes](paired.csv) · [Replay index](films.csv)

Run `python tasks/report.py` at the repository root to reconstruct the task table and verify the paired outcomes, rendered commands and video hashes. It uses the Python standard library. The [30-scan material study](../benchmark/README.md) uses different conditions, controls and endpoints. Its observations are excluded here.

## What changes between columns?

We fit a contact policy separately for each task. The original DP3 point encoder takes 256 XYZ samples. LeRobot ACT takes the same spatially ordered samples flattened into an environment vector. Both receive a pose angle and the requested gripping force. Eight predicted slots represent a single 3D point in the registered object frame. The closest of five candidate sites is executed. These baselines test the upstream networks in a single-contact interface. They do not train RGB ACT or an entire end-to-end manipulation trajectory.

Field2Contact pools visual descriptors (DINOv2) and calibrated deformation features (W) at opposing finger patches. The decoder uses geometry, these two descriptors and direct compliance features from the same six virtual probes. It predicts outcomes on the five candidates. An out-of-fold top site conditions the policy in training. At test time the selected site maximizes the decoder score minus squared distance from the policy proposal, normalized by the squared distance between outer sites. All methods share candidates, controller, demonstrations, training seeds 101, 202 and 303, and 800 optimizer updates. Only the score-based variants use the complete development outcome labels. The comparison tests the system with this extra supervision. It does not isolate W.

| Task | Development objects | Evaluation objects | Settings per test object | Development action labels |
|---|---|---|---|---:|
| Stem turn | Squash banana 1 | Bananas 2–5 | Two poses at 3 and 6 N | 70 |
| Bag delivery | Sac à Anses, H53032 | Gucci Purse, ATOM Shopping Handbag | Two poses and two internal supports at 3 N | 40 |
| Curved stroke | RoboTwin-OD brush pens 0–2 | Brush pens 3–5 | Two poses at 5 N | 120 |

The object splits apply to this fit. These assets appeared in earlier experiments. The two additional bag meshes were selected knowing prior fixed-site results. Treat this as a diagnostic study on known task families. Material and support parameters are simulated.

## How to read the tables

Every row in [outcomes.csv](outcomes.csv) is a distinct attempted command on a held-out asset in MuJoCo. There are 150 test commands from 30 conditions with five sites each. Repeated choices reuse the recorded physical outcome. A training seed adds a decision, not an independent test object. [choices.csv](choices.csv) joins on `task, i, j`. Code indices 0–4 correspond to sites 1–5 in the videos. Coordinates are in meters. The main table compares `raw` to `full`. Other rows give matched five-site XYZ only (`xyz`), XYZ with DINOv2 and W concatenated (`concat`), policy with the top-site hint and nearest-site projection (`hint_nearest`), score maximization alone (`decoder`), and for bags only the opposite support layout's scores with the current proposal (`swapped_scores`). The score-only row is identical across the two policy labels. Do not count it twice.

- **Turn.** Contact requires both fingers on the stem. A gentle hold requires stem carriage, lift above 40 mm, at least 95% off the support and 90% bilateral carriage, valid geometry and peak compression at most 15%. Success also requires a 30° turn within 12° and planar drift at most 35 mm. Return is separate. Banana 3 has intersecting faces in the original mesh. All four of its test conditions remain in the denominator as invalid. Its measurements are excluded from the compression median. The stem is consistently on one end of the registered frame.
- **Deliver.** All sites lie on a preselected handle. Contact requires at least 90% of the closure load on the same handle for each jaw. The hold measure uses continuous bilateral transport. Success uses bilateral transport for at least 90% of the interval, handle load fraction at least 90% on each side, lift above 40 mm, off-table fraction at least 95%, stable unloaded release, final error at most 25 mm, drift at most 3 mm, a valid mesh and peak shortening at most 15%. The hold measure uses a stricter temporal gate than the delivery measure. Contact with the fixture can prevent closure.
- **Trace.** The five sites are on the shaft. The tip bends. Contact measures bilateral retention through at least 90% of the stroke. The intermediate measure checks retention, load, deformation, finger clearance and path tracking. Success additionally requires at least 65 mm total span and 55 mm continuous progress. The spring model for calibration approximates a shaft and articulated tip in execution. [ACT force trace](brush_i28_j2_j0_samples.csv) and [DP3 force trace](brush_i28_j1_j0_samples.csv) show the same interruption at 250 Hz.

`median` is the median over measured decisions. The units are peak local shortening (%) for the fruit and bags, and longest continuous progress (mm) for brushes. `measured` gives the denominator. Empty cells indicate missing measurements. [Coverage](coverage.csv) reports whether any of the five attempted commands can succeed. It is a property of the candidate set and the controller.

## Replay provenance

Matched comparisons keep the object, pose, support, requested force and training seed fixed. `shared` indicates a single action selected by both backbones with and without the method. `tie` shows an action shared by one backbone and its augmented version. `cross` compares different backbones under the same condition. `fixed` compares prescribed sites. Only `policy` compares different actions of one backbone with and without Field2Contact. [Preview records](previews.csv) identify the original shot behind each thumbnail video. Simulated traces are replayed in a RoboCasa kitchen. Bag mesh credits, license URLs and geometry hashes are listed in [credits.csv](credits.csv). Produce scans come from [Squash](https://cave.cs.columbia.edu/repository/Squash) and brushes from [RoboTwin-OD](https://robotwin-platform.github.io/doc/objects/).

## Fixture and force checks

All 20 original Gucci commands collided with a guide during entry or closure. We first tested lowering the two initial guides by 50 mm on ten fixed commands. We then extended this intervention to the other 30 held-out bag commands. The initial geometry, tray and requested grasp were unchanged. The number of successful actions went from 2 to 17 of 40. These are [prescribed commands](fixture_summary.csv). Replaying the frozen policy choices on this second set gives [25% delivery](lowered_guides.csv) in all four main columns. The [fixture video](../films/tasks/bag-fixture.mp4) shows one prescribed site before and after this change. [Trajectory records](fixture.csv) identify both interventions. With the original guides and a [6 N request](force6.csv), no test site delivered gently. Both interventions are diagnostic and excluded from the main table.
