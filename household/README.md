# Household manipulation replays

[Open the player](https://jinzaoxx.github.io/Field2Contact/#household) · [Clip index](clips.csv) · [Controlled produce study](../benchmark)

The player contains 54 examples and 127 MP4 files including camera views. These are simulations from newly executed actions. Select an object and use the case menu to browse the episodes. The slider controls both panels, and the camera switch preserves elapsed time. Some films already combine the two views or decisions. Open a caption link for the original MP4. The [clip index](clips.csv) maps each panel to a file digest. The individual task folders link each film to physical runs, choices, thresholds and mesh credits.

| Study | What varies | Example |
|---|---|---|
| [Tool inspection](tools) | Five locations, fixed enhanced proposal | [Comb](https://jinzaoxx.github.io/Field2Contact/#case-comb) |
| [Handle, banana and brush](trio) | Task-specific fits, baseline and enhanced adapters | [Turn and press](https://jinzaoxx.github.io/Field2Contact/#case-banana) |
| [Additional handbags](bags) | Support layout, pose and grip | [Grip and landing](https://jinzaoxx.github.io/Field2Contact/#case-sling) |
| [Marker transfer](markers) | Four other writing tools, frozen stroke adapters | [Continuous tracing](https://jinzaoxx.github.io/Field2Contact/#case-marker3) |
| [Drawer](drawer) | Two support layouts under identical grip geometry | [Swap the support](https://jinzaoxx.github.io/Field2Contact/#case-support) |
| [Bottle transfer](bottles) | Measured stiffness maps, simulated panel closure | [W5](https://jinzaoxx.github.io/Field2Contact/#case-w5) and [Mustard](https://jinzaoxx.github.io/Field2Contact/#case-mustard) |
| [Cap rotation](cap) and [removal](uncap) | Grip height on passive joints | [Turn](https://jinzaoxx.github.io/Field2Contact/#case-cap) and [lift](https://jinzaoxx.github.io/Field2Contact/#case-uncap) |
| [Dispenser](pump) | Press location and head travel | [Pump](https://jinzaoxx.github.io/Field2Contact/#case-pump) |
| [Wiping](sponge) | Approach angle or grip, varied separately | [Contact change](https://jinzaoxx.github.io/Field2Contact/#case-wipe) |

## Matched outcomes

The [full comparison table](comparison.csv) lists gains, losses, contact changes and the number of distinct starts with a gain or loss. Each row gives a task-specific pass rate over decisions at three training seeds. A decision repeats the outcome of the associated physical action. The two panels of a video may illustrate a different contrast, such as an approach change or a force change. Examples were selected after evaluation. These descriptive rates concern known simulation assets and do not estimate performance in a new population.

### Baseline contact adapter → Field2Contact

| Task | Decisions per adapter per rule | DP3 | ACT |
|---|---:|---:|---:|
| Handbags, original two meshes | 24 | 4.2% → 4.2% | 0.0% → 0.0% |
| Handbags, 19 additional meshes | 228 | 16.7% → 18.0% | 18.4% → 18.9% |
| Banana stem turn | 48 | 12.5% → 12.5% | 12.5% → 12.5% |
| Brush tracing | 18 | 44.4% → 38.9% | 50.0% → 44.4% |
| Marker tracing | 24 | 66.7% → 70.8% | 62.5% → 66.7% |
| Drawer opening | 48 | 100.0% → 100.0% | 100.0% → 100.0% |
| Bottle transfer | 48 | 25.0% → 25.0% | 25.0% → 25.0% |
| Partial cap turn | 36 | 38.9% → 50.0% | 50.0% → 50.0% |
| Cap removal | 90 | 86.7% → 80.0% | 80.0% → 80.0% |
| Press and release | 18 | 83.3% → 94.4% | 88.9% → 100.0% |

### Nearest site → score and distance at the same enhanced proposal

| Task | Decisions per adapter per rule | DP3 | ACT |
|---|---:|---:|---:|
| Comb inspection and return | 12 | 0.0% → 41.7% | 0.0% → 33.3% |
| Handbags, 19 additional meshes | 228 | 18.9% → 18.0% | 18.9% → 18.9% |
| Marker tracing | 24 | 70.8% → 70.8% | 62.5% → 66.7% |
| Sponge wipe, PartInstruct | 12 | 100.0% → 100.0% | 100.0% → 100.0% |
| Press and release | 18 | 88.9% → 94.4% | 88.9% → 100.0% |
| Cap removal | 90 | 80.0% → 80.0% | 80.0% → 80.0% |

The 19 additional bags account for 150 distinct commands and 1,368 decisions. Of the commands, 129 pass the mesh checks, 12 produce a trajectory that fails the checks, five fail motion planning and four stop during initialization. All remain in the denominator. Against the raw adapters, the enhanced system gains five deliveries and loses two with DP3, and gains two and loses one with ACT. At a fixed enhanced proposal, final scoring loses two deliveries with DP3 and trades one gain for one loss with ACT. The full rates here concern contact adapters and include task-specific supervision.

The comb is one mesh with four starts. Both marker gains refer to one pair of physical actions. The grip on the drawer compresses less even though the opening rate is saturated. The pen return audit is reported separately in [tools](tools). The comparisons are descriptive and do not isolate the effect of any single input feature.

## Interpreting a comparison

The decoder combines geometry, visual features, a calibrated field and direct probe responses. Its highest-rated site conditions a contact adapter. The final rule trades off the five predicted outcomes against distance to a proposed contact. A shared controller within each task converts a contact into motion. Sites are predefined for each object. The DP3 and ACT labels refer to single-contact adapters. These experiments test contact selection with a given task, candidate set and controller.

“Nearest site” keeps the same enhanced proposal and removes the score term from the final choice. “DP3” and “ACT” alone denote separately trained baseline adapters. A baseline versus full comparison also changes conditioning and access to training outcomes. The task folders document extra labels, calibration and any adaptation to the mechanical signal. Some clips compare two tasks, two objects, two backbones or different controllers. Only the indicated factor is being illustrated. The sample gallery includes improvements, ties and regressions. The same physical command can be chosen by several seeds. Camera views, training seeds and duplicate commands do not count as independent objects. We report each task separately from the controlled produce benchmark.

The matched bag clips cover [CYFORM delivery](bags/cyform19b-dp3.csv), [a missed handle](bags/pradareplica-act.csv) and [an off-target landing](bags/stylizedsling-dp3.csv). All rendered derivatives retain the upstream asset terms listed in their task folders. In particular, the [bottle assets](bottles/ASSET_LICENSE.txt) are for noncommercial use under CC BY-NC 4.0. The repository software license does not replace asset licenses.
