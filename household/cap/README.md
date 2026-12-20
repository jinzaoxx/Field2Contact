# Turn a threaded cap

We vary the jaw height from the neck to the cap in five steps. Opposing tangential loads of 1 N at each probe pair measure the response. The horizontal mark on the cap makes rotation visible. Both actions command a 70° wrist turn. Loosening and tightening use opposite signs. Success requires at least 50° of cap motion and 0.9 mm of axial travel in the intended direction, with bilateral cap contact for at least 70% of the turn. This test stops before removal.

Model 3822 is shared between training poses C, D and E and test poses A and B. Each pose combines three grip settings and two directions. There are 90 development labels, 10 demonstrations and 60 held-out physical commands. Zero in the force column denotes the fixed position-controlled gripper configuration. The split measures transfer across poses on one bottle.

| Contact adapter | Raw | Enhanced proposal, nearest | Field2Contact | Decoder only |
|---|---:|---:|---:|---:|
| DP3 | 14/36 | 18/36 | 18/36 | 18/36 |
| ACT | 18/36 | 18/36 | 18/36 | 18/36 |

The MuJoCo simulation uses a Panda arm, a fixed bottle base and a shared task controller. The adapters select a contact site. Task setup specifies the motion and candidate band. The object has a passive joint. We adapt the six mechanical probes to measure part mobility under 20 ms task-aligned loads. A 0.001 mm floor precedes the log transform. These responses describe the fixture and joint, so the results address manipulation of moving parts. They do not measure damage or soft-body stiffness.

We fit a 2,500-step Simplicits field and use six registered DINOv2 views, geometry and direct probe features. Feature reduction and the outcome scorer use only development data. Each task has its own model fit. Each compact DP3-style or ACT-style adapter trains for 800 updates with seeds 101, 202 and 303. Both versions see the same successful demonstrations. The enhanced version also uses decoder scores from development action labels. The raw adapter projects to its nearest site. The enhanced adapter uses a decoder hint, then either the nearest site or the combined score and proposal distance. The decoder-only comparison chooses by predicted outcome. Identical requests share a single simulation.

[Decisions](choices.csv) lists each test proposal and its outcome. [Execution bank](outcomes.csv) covers all five contacts per condition, including development. [Per-object results](summary.csv) and the [video index](manifest.csv) link outcomes and replay hashes. Condition `i` and site `j` are zero-based. The player numbers sites from 1. The renderer reads the recorded robot and object state for each sample. The two views use one clock. The source geometry comes from [PartNet-Mobility via PartInstruct](https://huggingface.co/datasets/SCAI-JHU/PartInstruct/tree/e519e93dc5882cdaadad45bd7c26be6986b0a436). The kitchen uses RoboCasa assets. The archive contains derived measurements and rendered simulations. Upstream assets remain subject to their authors’ terms.
