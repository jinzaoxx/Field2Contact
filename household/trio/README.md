# Replaying contact choices on four tasks

The videos replay newly simulated MuJoCo trajectories. One action can appear under several methods and seeds. View changes do not add trials. The index lists the camera views selected for the project page.

- [Video index](manifest.csv) maps each MP4 to its SHA-256 digest, trajectory digest, camera, condition, outcome, and all matching policy choices. The three components in each choice identify the backend, arm and training seed. An empty choice identifies a prescribed control. Code uses zero-based condition and site indices `i,j`. Public site numbers start at 1.
- [Decisions](decisions.csv) contains all 420 choices. [Outcomes](outcomes.csv) lists the 50 distinct selected commands. Join by task and both indices. [Overall](overall.csv), [per object](by_object.csv), [per seed](by_seed.csv), [per object and seed](by_object_seed.csv) and [model checks](model_audit.csv) give the accounting. Compression excludes invalid or missing measurements. Zero success still counts in the denominator. Brush progress is higher-is-better. The internal optimization cost is its negative.
- The two single-contact adapters use the DP3 point encoder or ACT with ordered XYZ. The raw arm projects onto the nearest of five sites. Field2Contact (`full`) adds an out-of-fold decoder hint during training. At test time it combines candidate scores with the normalized distance to the proposal. The decoder uses local geometry, DINOv2, calibrated W and six-probe compliance features, with extra development action labels. Each task has a separate fit, 800 updates and three seeds (101, 202, 303). Each pair shares demonstrations and a fixed low-level controller. This comparison includes extra supervision in the full system.
- The three original tasks reuse frozen inputs and training outcomes. Refitting reproduced all 36 weight hashes, and rerunning all 45 distinct selected commands reproduced the recorded trajectories. We also executed the remaining brush sites. These are repeated tests of known assets. The additional palpation fit uses its own 30 development commands and 25 test commands.

| Task | Development | Evaluation | Demonstrations / decoder labels |
|---|---|---|---|
| Stem turn | Squash 1 | Squash 2–5, two poses, 3 and 6 N | 2 / 70 |
| Handle delivery | Sac à Anses, H53032 | Gucci Purse and ATOM Shopping Handbag, two poses, two supports, 3 N | 5 / 40 |
| Stroke | Brush pens 0–2 | Pens 3–5, two poses, 5 N | 22 / 120 |
| Palpation | Squash 1, poses 11, 33, 44 | Same scan, poses 77 and 88 at 3 and 6 N. One separate Squash 4 example at pose 801 and 3 N | 6 / 30 |

## Reading the clips

**Turn.** Both jaws should carry the stem. Require a lift over 40 mm, at least 95% off the support, at least 90% bilateral carriage, peak local shortening at most 15%, a 30° turn within 12°, planar drift at most 35 mm and valid geometry. Return is separate. Squash 3 has intersecting faces. Its four test conditions count as failures and its deformation values are omitted. The invalid trajectory is excluded from the film gallery. On Squash 4 all arms pick site 1. At 3 N the turn reaches 30.59° with 12.61% shortening. At 6 N it reaches 13.30° with 23.78% shortening.

**Deliver.** Five choices are on a preselected handle. A successful delivery requires at least 90% handle load per jaw, at least 90% bilateral transport, lift above 40 mm, at least 95% off the table, stable unloaded release, final error at most 25 mm, drift at most 3 mm, valid geometry and peak shortening at most 15%. At pose 842 and support L, DP3 and DP3 + Field2Contact with seed 101 share site 1 on ATOM. Both ACT arms miss at site 3. This is a cross-backend comparison. Use the oblique `-view-` camera.

**Trace.** The tip bends as it follows the curve. The gates check bilateral retention, load, tip deformation, clearance and tracking, including total span ≥65 mm and continuous progress ≥55 mm. Ink indicates contact. On pen 5 at pose 603 and seed 101, ACT completes 72.00 mm at site 3. ACT + Field2Contact achieves 29.85 mm at site 1 and fails. Both pass on pen 4. The videos show an error as well as successes.

**Palpate.** The target is the supported flesh. It must sustain bilateral contact and surface support for at least 90% of the measurement window, drift at most 15 mm and shorten by 2–15%. The site 3 clips were chosen by all policies. Site 1 was prescribed for diagnosis. Only the single scan-4 condition matches the turn example by object, pose and requested load. The two actions use different controllers and separately trained policies. This is a task illustration, with no evidence of instruction following by one shared policy.

## Credits

Banana geometry comes from [Squash, Columbia CAVE](https://cave.cs.columbia.edu/repository/Squash). Brush pens come from [RoboTwin-OD](https://robotwin-platform.github.io/doc/objects/). Bag sources and original authors are listed in [credits.csv](credits.csv). Gucci Purse by Ziaraallman_3D, ATOM Shopping Handbag by ATOM, Sac à Anses by legenny and H53032 by A-LINK SERVICES are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Meshes were registered and adapted for simulation. Materials, supports and loads are simulated. Rendering uses [RoboCasa](https://robocasa.ai/) kitchen assets and [MuJoCo](https://mujoco.org/).
