# Bottle transfer

A Panda moves a spring-panel bottle 120 mm across a table. The benchmark uses the original bottle task in MuJoCo's dm_control Manipulation arena. The robot and virtual material are simulated. All three meshes and their source grip stiffness maps come from [Xu et al., Minimal Work, ICRA 2020](https://github.com/martinajingyixu/stiffness-visualizer/tree/3a9330d1869425524af9e23bd7e6c46ff04c3cee), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The videos show a new simulation adaptation with a moving shell derived from the released OBJ and measurement data. The mustard design is a TPU print. These are separate objects, with one instance per design.

Five candidate grips lie along the centerline. Six other measured pairs along the two outer columns supply the direct response S and the 2,500-step Simplicits field W. The collision model retains all measured body stations. Six rendered views feed DINOv2. PCA fits only visible development points. Each 96-tree contact decoder predicts gentle delivery. The raw contact adapter and Field2Contact train on the same eight successful Shampoo demonstrations. Only the enhanced system uses all 40 execution labels. The eight least-compressed successful demonstrations all occur at site 5. Both model variants train for 800 updates at seeds 101, 202 and 303. The original and enhanced DP3/ACT interfaces predict one contact. A shared scripted controller executes it.

The test includes W5 and Mustard at 3 and 6 N per jaw, with four small XY perturbations at each force. This makes 80 distinct test executions covering all five sites and 24 decisions per bottle for each method and backbone. Controller starts and decisions are paired. The same physical trajectory is reused for identical choices. This is a task-specific study of familiar assets.

Gentle delivery follows the historical bottle protocol. The minimum carried height exceeds 45 mm, both fingers carry the object for at least 90% of the transfer, and the bottle remains off the table in transit. At rest it is unloaded, supported, upright, within 20 mm of the target and stable to 2 mm. The largest simulated panel-pair closure relative to its original width throughout the episode must be at most 5%. This metric differs from the 15% contact-span measure used for the produce study.

| Bottle | DP3 | DP3 + Field2Contact | ACT | ACT + Field2Contact |
|---|---:|---:|---:|---:|
| W5 | 0/24 | 1/24 | 0/24 | 0/24 |
| TPU Mustard | 12/24 | 11/24 | 12/24 | 12/24 |
| Overall | 12/48 | 12/48 | 12/48 | 12/48 |

The two paired films show the sole DP3 gain and the sole DP3 loss. Both are at model seed 303, pose seed 101 and 3 N. The enhanced proposals already favor the displayed site before final scoring. Swapping in the full score rule at fixed proposals does not change any success in these runs. Shampoo shows a prescribed failed action alongside one of the development demonstrations at 6 N. No checkpoint was evaluated on Shampoo for this film.

The manifest links each panel to a policy or prescribed action and the original uncompressed trace digest. Decision index j is zero-based. Source site is the original source row index. Every displayed motion was executed again for rendering and checked against its headless measurements. All published metrics remained identical.
