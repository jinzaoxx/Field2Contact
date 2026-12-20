# Transferring a brush contact policy to four markers

[Decisions](decisions.csv) · [Executed sites](outcomes.csv) · [Paired comparisons](paired.csv) · [Overall](overall.csv) · [Per object](by_object.csv) · [By seed](by_seed.csv) · [Per object and seed](by_object_seed.csv) · [Clips](manifest.csv) · [Sources](sources.csv) · [Model checks](model_audit.csv)

The contact adapters were trained on RoboTwin-OD brush pens 0, 1 and 2 using 22 demonstrations, with 120 development outcomes available to the decoder. We froze all 12 DP3 and ACT policy checkpoints from the brush rerun. We reconstructed the deterministic scoring trees from the same development data and checked that the original brush test scores and policy proposals were reproduced before evaluating the marker outputs. No marker outcomes entered fitting.

Each marker received six simulated clamp probes and six DINOv2 views per pose, using the original brush training PCA. We executed all five shaft sites at two starting orientations, −24° and 156°, with a nominal 5 N target. Sites run from the back toward the tip at 24%, 37%, 50%, 63% and 76% of length. The simulator executed 40 unique commands. Each row in the main table represents 24 decisions across four markers, two poses and three training seeds. Multiple decisions can use the same command. The two diagnostic projections are included in the data tables.

| Contact adapter | Raw success | Field2Contact success | Paired changes |
|---|---:|---:|---|
| DP3 | 16/24 | 17/24 | One gain, no loss |
| ACT | 15/24 | 16/24 | One gain, no loss |

Both gains come from the **same pair of physical actions** on marker 3 at pose 913. Site 3 gives 39.75 mm of continuous progress and site 2 gives 71.55 mm. DP3 seed 101 and ACT seed 202 make that same change. Four related models and one favorable condition provide limited evidence of transfer. The clips select one matched comparison per marker, prioritizing a changed success outcome and then the largest absolute change in continuous progress among changed sites. This includes two pairs where both fail and one where both pass.

The arm approaches, grips, lifts, reorients and follows a curve before lifting the tip. A pass requires ≥65 mm total span, ≥55 mm continuous progress, ≥90% on-path and bilateral fractions, 95th-percentile tracking error ≤4 mm, median tip force 0.08–0.7 N, 99th-percentile force ≤1.2 N, median tip deformation ≥0.2 mm, 99th-percentile deformation ≤10 mm and finger contact with the paper for ≤5% of the stroke. Marks show simulated tip contact above 0.02 N. Teal dashes trace the target. Each clip uses the archived joints and flexible tip state. The close and wide cameras replay the same command.

## Asset credits

Tianxing Chen and the [RoboTwin team](https://robotwin-platform.github.io/), [RoboTwin-OD](https://robotwin-platform.github.io/doc/objects/) and [RoboTwin2.0 assets](https://huggingface.co/datasets/TianxingChen/RoboTwin2.0), category 058_markpen, models 0, 1, 3 and 4. The source SHA-256 digests appear in the source table. We retained the original textures and registered the active end along the positive x axis. Models 0, 1 and 3 share similar barrel designs. Model 4 has a broad tip. These objects appeared in an earlier study and were held out of this brush fit. The compliant tip and ink visualization use the same simulation assumptions as the brush task. Material parameters and ink flow were not measured on physical markers. Kitchen scene assets come from [RoboCasa](https://robocasa.ai/). The simulations use [MuJoCo](https://mujoco.org/).
