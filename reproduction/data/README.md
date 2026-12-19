# Numerical cache and protocol

The arrays contain candidate-level measurements and predictions from the paired-material simulation. They exclude raw object meshes, RGB images, model weights and original motion trajectories. The records link to their underlying trajectories by SHA-256 digest.

## Layout

| File | Contents |
| --- | --- |
| `development.csv` | 40 training conditions on 20 produce scans across ten categories, with the demonstration site `demo_j`. A value of −1 means no gentle delivery was available. |
| `cases.csv` | 240 test conditions on 30 scans across six additional categories, two poses, two material layouts and two stiffness contrasts. |
| `features.npz` | Seven arrays of candidate features and the binary development labels `y`. The leading 40 conditions follow `development.csv` and the remaining 240 follow `cases.csv`. |
| `proposals.npz` | 90 arrays of shape (240, 3) with continuous contact proposals in object-frame meters. Names combine the input code, backend and seed. |
| `outcomes.csv` | All five simulated candidate executions per test condition. A trajectory is shared whenever two choices request the same command. |
| `command_hashes.json` | SHA-256 of each set of 240 originally recorded choices, stored as unsigned 8-bit candidate indices in case order. |
| `checksums.json` | File integrity checks for all six inputs. |

The CAD-free numerical inputs derive from Squash produce scans. The experiment assigns a synthetic stiffness multiplier of 1.5 to one half of the spring mesh and 0.15 or 0.375 to the other. Swapping the two halves preserves geometry and visual descriptors. These ratios describe simulation settings. Each construction uses the same six simulated compression probes, five candidate sites and 5 N command per finger.

The case key `k` identifies a scan, `layout` the reinforced half (L or R), `pose` the initial pose code, `alt` the assigned (0) or alternate (1) pose, and `ratio` the stiffness contrast (10 or 4). The four 60-row blocks of test cases follow (10, 0), (10, 1), (4, 0), (4, 1) in (ratio, alt) order. Each L row precedes its paired R row. `primary` selects (10, 0). The summaries `10x_both` and `4x_both` each include both poses. The first includes the primary observations.

## Feature and method names

Each feature array has shape (280, 5, channels). The labels `y` have shape (40, 5) and contain only development outcomes.

| Array | Channels | Meaning |
| --- | ---: | --- |
| `q` | 3 | Candidate midpoint in object-frame meters |
| `G` | 15 | Grasp geometry, position, yaw and force |
| `D` | 14 | Pooled DINOv2 appearance descriptors |
| `A` | 14 | Aggregated A2A region responses and visibility features |
| `F` | 14 | Aggregated Afford-VLA region responses and visibility features |
| `W` | 14 | Skinning-field descriptors pooled near the opposing finger contacts |
| `S` | 4 | Log compliance interpolated from the six probes, its centered value, mean and spread |

The main experiment concatenates the indicated channels, e.g. `GDWS`. A2A uses the available region weights with a reconstructed SAM3-I forward pass. The Afford-VLA 0420 snapshot uses registered external views. Both receive the same category-specific pick and place instruction. The decoder fits 96 extremely randomized trees on the 200 binary development labels. The minimum leaf size is four and each split considers 60% of feature dimensions. The logistic control standardizes on development data, clips to ±6 and uses L2 regularization with C = 1.

The original compact policies learned one XYZ contact from 32 successful demonstrations. Training used out-of-fold contact hints, 800 updates, batches of 12 and seeds 101, 202 and 303. The cached coordinate is the mean of eight output slots. The simulator executes the remaining grasp and transfer motion with a common controller.

For the policy controls, `X` uses coordinates with yaw and force. `Honly` adds the top-scoring location. `F` in a **proposal name** denotes direct concatenation of candidate coordinates, DINOv2 and field descriptors. `H` adds the top location to those features and maps to the `GDWS` proposal in the cache. The direct response enters through the decoder. The suffix `_score` adds the tree score vector to the selection rule. `logistic_H` keeps the full proposal and replaces the scores only at projection. Shared rules appear under both backends for convenient paired comparisons. Deterministic methods repeat across seeds and retain one scan-level statistical unit.

The shuffled control moves a donor's object-frame XYZ to another scan at the same pose, contrast, layout and seed. A random cycle within each assigned pose uses seed 2121. All layouts and pose repetitions of a scan use the same donor. `donor_expectation.csv` gives probabilities from a uniform average over all eligible other scans for each recipient.

## Outcomes and inference

- `j` is a zero-based candidate index. `hit` means the measured force-weighted contact midpoint maps back to that station.
- `held` requires bilateral grip for at least 50 ms in the final 100 ms of closing, elevation above 40 mm throughout transfer, table clearance for at least 95% of transfer samples and bilateral loading for at least 90%.
- `local_pct` and `local_mm` record peak shortening between the two loaded material patches through transfer. The median uses measurable contacts. `valid` records the full-trajectory mesh and simulator checks.
- `local` is gentle carriage. It requires `held`, `valid` and shortening of at most 15%. `prefix` ends the geometric check after transfer. `no_screen` keeps the retention and shortening conditions while omitting the validity screen.
- `complete` is gentle delivery. It extends the shortening criterion through release and requires stable table support, finger unloading, final horizontal error at most 25 mm and drift at most 3 mm over the last 200 ms.
- All success rates include failures. Every eligible selected command maps to a recorded trajectory. Multiple decisions can reference one physical execution.

The primary visual comparisons use a two-sided exact sign-flip test on scan sums and 20,000 scan-level percentile bootstrap draws. Holm correction covers the two decoder comparisons together and the four projected-policy comparisons together for carriage. The additional policy analysis has a separate family of 16 tests. These compare tree projection of the full proposal with nearest selection, center plus scores, shuffled proposal plus scores and feature-only proposal plus scores, for both adapters and outcomes on the primary set. Additional analyses and both-pose summaries are exploratory.
