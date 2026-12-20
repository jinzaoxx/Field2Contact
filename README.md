# Which Part, Which Point? Learning Where to Grasp with Calibrated Elastic Skinning Fields

[Project page](https://jinzaoxx.github.io/Field2Contact/) · [Paired examples](studies/README.md) · [Task results and demos](household/README.md) · [Controlled study](benchmark/README.md) · [Film records](films/manifest.csv)

**Field2Contact** asks where a robot should place its fingers. Recognizing a bag handle narrows the search, but two points on that handle can deform very differently under the same load. We align multiview DINOv2 features, geometry and a calibrated elastic skinning field on the object surface. A contact decoder converts those features into a grasp choice.

## Three questions

| Study | What we measure |
|---|---|
| [Which part?](https://jinzaoxx.github.io/Field2Contact/#part) | A pointwise model can choose anywhere on the visible surface. We track the requested point, actual finger loads, grip retention and gentle turning on four bananas. |
| [Which point?](https://jinzaoxx.github.io/Field2Contact/#point) | On 20 handbags we prescribe both grips and move the support inside the handle. This isolates the effect of position on compression and delivery. |
| [Does it help the task?](https://jinzaoxx.github.io/Field2Contact/#results) | A separate outcome decoder scores candidates within a given region for single-contact DP3 and ACT adapters. We compare task completion with and without this guidance. |

All measurements are from simulation. Each study has its own selection protocol. The task comparisons use matched demonstrations and a shared controller. Field2Contact also receives mechanical features and development outcomes. See the [task-by-task results](household/comparison.csv) and [paired handbag results](household/bags/paired.csv).

## Replaying the contact tasks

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

For the controlled produce study, use the corrected benchmark. The earlier study used a sparse mesh check and disabled self-contact. Its labels were retained for training. The corrected evaluation reruns the physics on the same 30 objects. C1-v2 has separate geometry records and no policy scores.

## Read the results

The pointwise model with DINOv2 and the elastic field targeted the stem in all 48 decisions. The fingers actually gripped it in 30, and five passed the gentle turn criterion. In the handle intervention the reinforced side yielded 22 gentle deliveries in 80 attempts, compared with six on the opposite side. In the separate task comparison on 19 familiar bags, gentle delivery changed from 38 to 41 successes for DP3 and from 42 to 43 for ACT in 228 decisions each. Each adapter gained one marker stroke and lost one brush stroke.

## Controlled contact scoring

The [30-scan study](https://jinzaoxx.github.io/Field2Contact/#controls) holds the enhanced policy proposal fixed. It tests the final choice between five sites. Two simulated stiffness layouts, two material contrasts, five commands and two release controllers yield 1,200 motions. Many policy decisions can reuse one motion.

At 10:1 contrast, retaining all five scores changes gentle carriage from 75.0% to 81.7% for the DP3 adapter and from 78.3% to 81.1% for ACT. The corresponding delivery changes are +1.1 and −2.2 percentage points. At 4:1, predicting final delivery improves delivery for both adapters, and region baselines trained on that target perform similarly. The results support measuring both contact quality and landing accuracy. They leave the independent advantage of the field over direct compliance unresolved.

## Site and scope

Open `index.html` directly or run `python -m http.server 8000 --bind 127.0.0.1` in the repository root. The site has no remote JS dependencies. The paired videos use recorded trajectories. Their provenance and conditions are in the [paired studies](studies), [household recordings](household), [task index](tasks/films.csv) and [film ledger](films/manifest.csv).

The release includes derived numeric observations, scripts, contact proposals, model controls, trajectory-level results and selected rendered replays. Obtain original scans, simulator robot assets, upstream policy libraries, Kaolin routines and model weights separately under their respective terms. The cached region descriptors are the starting point for the visual comparison. This release does not reproduce the upstream vision models' complete training or their native robot controllers. The repository license covers our code. Dataset and robot assets retain their original terms.
