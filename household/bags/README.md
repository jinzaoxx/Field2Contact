# Handbag transfer · 19 additional meshes

A simulated Panda moves a bag in a RoboCasa kitchen. Each clip shows a new DP3 + Field2Contact rollout from two synchronized cameras, sampled from the saved robot and deformable-surface states at 12 Hz. The object names, creators, source pages and CC BY 4.0 licenses are in [sources.csv](sources.csv). The registered visual meshes follow a reduced deformable model. Geometry, bindings, simulated supports, motion and rendering were adapted for this study. These 19 familiar meshes come from 18 creators.

## Experiment

The R22 DP3 and ACT adapters were trained on Sac à Anses and H53032. Their checkpoints stay fixed. The contact decoder is reconstructed from the same 40 development outcomes with the original seeds. It predicts gentle holding. All five candidate sites are on a designated handle. Both policies propose one contact, and the same scripted controller executes each selected site. The two backbones and their associated contact adapters share the task and the condition set.

There are two poses (841 at +32°, 842 at −31°), two simulated support layouts (L, R), 3 N per jaw and three model seeds (101, 202, 303). Each layout uses six simulated probe responses. Six rendered views supply DINOv2 features. The earlier 16 assets reuse registered features. Nine use different visual and mechanical surface samples, pooled by location in the same coordinate frame. The largest measured distance from those samples to the registration surface was 0.123 mm or less. Wooden Sling, Stylized Sling and Tuili use freshly computed fields and visual features. The calibration descriptors coincide across the two support layouts for Palshop.

The raw adapter uses the nearest contact to its prediction. The enhanced adapter has two readouts. The nearest-contact readout is called `hint_nearest`, and `full` combines its distance term with the learned contact score. There are 1,368 decisions and 150 distinct physical commands. Identical choices within the same physical condition reuse the same execution. Different seeds can therefore have identical outcomes. This is a revisit of earlier simulation assets and uses the existing contact and motion interface.

## Metrics and videos

The physical screen tests the simulated mesh. Same-handle contact requires the two jaws to load a shared handle. Gentle delivery requires same-handle contact, a valid screen and at most 15% local span loss. In transit both jaws must load the handle for at least 90% of carry, with at least 90% of each jaw’s force on it, lift above 40 mm and at least 95% of the transit off the table. The bag must be released within 25 mm of the goal, with at most 3 mm drift during the final 0.2 seconds. Shortening is reported only for screened same-handle grasps with a measurable contact span. A blank value is unmeasured.

The one-film-per-object gallery uses model seed 101 and the first rendered valid condition for each object in the execution schedule. The selection is independent of delivery success. Each video has a companion JPEG. [manifest.csv](manifest.csv) identifies the pose, layout, force, raw and enhanced site, outcome and trajectory hash. Site numbers in the manifest are one-based. State playback is checked against the recorded bag nodes and gripper TCP. The gallery excludes numerical aborts, failed plans and mesh-invalid traces. The evaluation retains them as unsuccessful requests. When raw and full choose the same site, the video represents the same physical action for both.

## Reading the records

- [coverage.csv](coverage.csv) counts attempted commands per mesh. [commands.csv](commands.csv) gives each site in local metres. [outcomes.csv](outcomes.csv) reports the unique executions, with failure reasons, status and hashes.
- [decisions.csv](decisions.csv) records all requested sites and model seeds. [scored_decisions.csv](scored_decisions.csv) joins these decisions to available outcomes. The decision index `j` is zero-based. Values in `cost` are percentages and `error_mm` is final horizontal target error.
- [counts.csv](counts.csv) separates objects, backbones and policies. [totals.csv](totals.csv) covers all objects. [paired.csv](paired.csv) compares raw and nearest against full on matching seeds, layouts and poses. Wins and losses refer to gentle delivery. The columns ending in `both_valid` restrict the comparison to pairs with two screened trajectories.
- Each object has 12 decisions per backbone and rule. Rates are blank while a group has pending requests. An unexecuted request has no outcome. Counts of unique commands and counts of policy decisions have different denominators.

## Matched comparisons

The separate paired films use matched starts and display the baseline on the left and Field2Contact on the right. We selected these contrasts after evaluation to illustrate the difference between holding and landing. They are drawn from the same decisions as the tables. The last scoring step cannot explain a site change when the enhanced nearest and full readouts agree. Per-panel records are available for [CYFORM 19B](cyform19b-dp3.csv), [Stylized Sling](stylizedsling-dp3.csv), [Prada replica](pradareplica-act.csv).
