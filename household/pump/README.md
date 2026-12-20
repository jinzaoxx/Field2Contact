# Press and release a dispenser

We sample five downward press sites across the upper surface. Each virtual probe applies a total of 1 N downward at two nearby points. A spring returns the head when the finger lifts. A pass requires a head load above 0.5 N, at least 70% of available stroke, residual displacement below 15% of travel and final load below 0.1 N. The nominal control setting of 3.2 N does not cap instantaneous contact force. The short-stroke example reaches 34 N. These results measure actuation and release only.

The development dispenser 101539 provides 25 execution labels at five poses and five demonstrations. The two test objects 101490 and 101566 each have three poses. We executed 30 physical test commands. The nearest-site comparison and combined score share the enhanced proposal. Even an edge grip can touch the head when the fingertip overlaps the moving surface.

| Contact adapter | Raw | Enhanced proposal, nearest | Field2Contact | Decoder only |
|---|---:|---:|---:|---:|
| DP3 | 15/18 | 16/18 | 17/18 | 18/18 |
| ACT | 16/18 | 16/18 | 18/18 | 18/18 |

The MuJoCo simulation uses a Panda arm, a fixed bottle base and a shared task controller. The adapters select a contact site. Task setup specifies the motion and candidate band. The object has a passive joint. We adapt the six mechanical probes to measure part mobility under 20 ms task-aligned loads. A 0.001 mm floor precedes the log transform. These responses describe the fixture and joint, so the results address manipulation of moving parts. They do not measure damage or soft-body stiffness.

We fit a 2,500-step Simplicits field and use six registered DINOv2 views, geometry and direct probe features. Feature reduction and the outcome scorer use only development data. Each task has its own model fit. Each compact DP3-style or ACT-style adapter trains for 800 updates with seeds 101, 202 and 303. Both versions see the same successful demonstrations. The enhanced version also uses decoder scores from development action labels. The raw adapter projects to its nearest site. The enhanced adapter uses a decoder hint, then either the nearest site or the combined score and proposal distance. The decoder-only comparison chooses by predicted outcome. Identical requests share a single simulation.

[Decisions](choices.csv) lists each test proposal and its outcome. [Execution bank](outcomes.csv) covers all five contacts per condition, including development. [Per-object results](summary.csv) and the [video index](manifest.csv) link outcomes and replay hashes. Condition `i` and site `j` are zero-based. The player numbers sites from 1. The renderer reads the recorded robot and object state for each sample. The two views use one clock. The source geometry comes from [PartNet-Mobility via PartInstruct](https://huggingface.co/datasets/SCAI-JHU/PartInstruct/tree/e519e93dc5882cdaadad45bd7c26be6986b0a436). The kitchen uses RoboCasa assets. The archive contains derived measurements and rendered simulations. Upstream assets remain subject to their authors’ terms.
