# Paired material benchmark

The experimental unit is one of 30 registered scans. Both material layouts and the three training seeds share a scan. Each scan has one assigned pose (603 or 637). The manipulator executes five sites per layout at 5 N command per finger and at stiffness ratios 10 and 4. Each command is run with both release variants. A model decision selects one of these trajectories.

## Files

| Record | Meaning |
|---|---|
| `executions.csv` | 1,200 simulated motions. SHA-256 of the mesh, archived trace and paired prefix, controller mode, per-stage outcomes, shortening and geometry checks. |
| `actions.csv.gz` | Frozen and recalibrated decision indices before matching to the two controllers. Code indices 0–4 correspond to sites 1–5 in the paper. |
| `dev_outcomes.csv` | The same 200 original development executions with both labels. |
| `goal_commands.csv` | Choices when the prediction target or the proposal source changes. Regenerate with `python benchmark/placement.py`. |
| `inspection_clean.csv` | 72 decisions, 38 distinct trajectories in a separate ±30 degree rotation and return task. |
| `tables/` | Summary, per-scan and per-seed results, paired contrasts and physical sensitivities. |

Run `report.py` for the primary measurements and `secondary.py` for exploratory terminal targets and stability checks. Counts in the tables divide by column `n`. The paired analyses use whole-scan sign flips and 20,000 whole-scan bootstrap resamples. The effects CSV gives raw two-sided probabilities. Post-audit controls are exploratory. Do not pool seeds as independent objects.

## Select the right rows

* `contact` enables BVH self-contact. `servo` additionally compensates for roll before the jaws open. Both use verified surfaces. The main comparison uses `servo`.
* `fresh_` prefixes the final models using six measurements on the actual repaired geometry. The same arms without this prefix replay commands issued before the 13 mesh changes. `ctl_` replays the historical proposal controls on the corrected dynamics.
* Letters G, D, A, F, W and S denote geometry, DINOv2, A2A region, Afford-VLA region, an invariant calibrated field descriptor and a four-component absolute/relative response. `fresh_GDWS` is the main configuration.
* `decoder` selects the highest score. `dp3_hint` and `act_hint` select the nearest candidate to the policy output. The two `_project` variants balance scores and normalized squared distance. `fresh_score_swap` exchanges only the final scores. `fresh_swap` exchanges the mechanical inputs.
* `check_center`, `check_shuffled` and `check_nohint` replace the proposal while keeping the scores. `goal_tree_local` reproduces the calibrated full rule. `goal_tree_complete` changes the target to gentle delivery without changing the policy proposal. `terminal_` gives corresponding controls trained on delivery. The two `goal_logit_` arms use logistic regression.

## Measurements

`hit` requires bilateral contact and a tracked rest midpoint closest to the requested site. `held` requires bilateral loading above 0.12 N for at least 50 ms of the final 100 ms of closure, lift above 40 mm during transfer, at least 95% table clearance and 90% bilateral contact during transfer. `local` also requires at most 15% peak shortening of the force-weighted material pair through transfer and whole-trace validity. `complete` extends the shortening window through release and requires unloading, support, final error at most 25 mm and drift at most 3 mm over the final 200 ms. Conditional shortening medians use measurable grips. All requests remain in success denominators.

The active screen checks all 2,520 recorded frames per run for proper intersections, degeneracy and signed-volume orientation, plus topology, sampled edge stretch and numerical warnings. Geometric validity does not imply material fidelity. The separate physical sensitivity table applies additional 20% volume and 25 mm initial horizontal displacement limits.
