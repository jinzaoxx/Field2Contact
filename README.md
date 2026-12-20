# Field2Contact

**Learning where to grasp deformable objects with visual features and mechanical probes**

[Project page](https://jinzaoxx.github.io/Field2Contact/) · [Household demos and data](household/README.md) · [Film records](films/manifest.csv) · [Audited results](benchmark/tables/all_methods.csv) · [Independent split](holdout/README.md)

Field2Contact scores five pairs of opposing surface patches. The top site conditions a compact DP3 or ACT adapter. At execution we combine the five outcome scores with the distance to the continuous proposal. The resulting contact is executed by a shared Panda controller.

The current evaluation uses 30 produce scans, two simulated stiffness layouts, two material contrasts, five commands and two release controllers. The 1,200 motions are distinct from the much larger number of model decisions that reuse them. All figures are simulated. The region comparisons use A2A and Afford-VLA as visual inputs to a shared selection system.

## Three contact tasks

[Banana turning, handbag delivery and brush tracing](tasks/README.md) use new task-specific fits of the same contact interface. The [recordings](tasks/films.csv) distinguish paired policy outcomes, shared actions and prescribed contacts. Run `python tasks/report.py` to check the published summaries and video hashes. The three tasks are reported separately from the 30-scan material benchmark.

## Reproduce the measurements

Use Python 3.11. The first three analysis commands use the numerical records shipped here. They need no external models or GPU.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r reproduction/requirements.txt
python benchmark/report.py
python benchmark/secondary.py
python benchmark/verify.py
```

| Question | Entry point |
|---|---|
| Which actions succeeded, by object and seed? | [Current benchmark and metric definitions](benchmark/README.md) |
| Does predicting the landing change the grasp? | [Re-fit the outcome targets](benchmark/placement.py) |
| How were the scans checked and repaired? | [Geometry, C++ trajectory screen and reconstruction](mesh_audit/README.md) |
| Can I rerun a physical trajectory? | [Headless MuJoCo replay](simulator/README.md) |
| How are the clamp probes, field and absolute response computed? | [Calibration](calibration/README.md) |
| How were changed meshes recalibrated? | [Updated scores and proposals](recalibration/README.md) |
| How did the earlier study obtain its numbers? | [Historical experiments](reproduction/README.md) and [adapter training](reproduction/TRAINING.md) |
| What is reserved for future evaluation? | [C1](holdout/README.md) and [C1-v2](mesh_audit/README.md) |

The corrected benchmark is the current source of results. The earlier study used a sparse mesh check and disabled self-contact. Its labels were retained for training. The corrected evaluation reruns the physics on the same 30 objects. C1-v2 has separate geometry records and no policy scores.

## Read the results

At 10:1 contrast, retaining all five scores changes gentle carriage from 75.0% to 81.7% for the DP3 adapter and from 78.3% to 81.1% for ACT. The corresponding delivery changes are +1.1 and −2.2 percentage points. At 4:1, predicting final delivery improves delivery for both adapters, and region baselines trained on that target perform similarly. The results support measuring both contact quality and landing accuracy. They leave the independent advantage of the field over direct compliance unresolved.

## Site and scope

Open `index.html` directly or run `python -m http.server 8000 --bind 127.0.0.1` in the repository root. The site has no remote JS dependencies. The paired videos use recorded trajectories. Their provenance and conditions are in [the film ledger](films/manifest.csv).

The release includes derived numeric observations, scripts, contact proposals, model controls, trajectory-level results and selected rendered replays. Obtain original scans, simulator robot assets, upstream policy libraries, Kaolin routines and model weights separately under their respective terms. The cached region descriptors are the starting point for the visual comparison. This release does not reproduce the upstream vision models' complete training or their native robot controllers. The repository license covers our code. Dataset and robot assets retain their original terms.
