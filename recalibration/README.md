# Recalibration on repaired collision surfaces

This sensitivity analysis keeps the original development data, contact models and object appearance features. The execution study supplies geometry-only repairs to 13 of the 30 evaluation meshes. On each changed surface we reproject the six probe pairs, solve the compression measurement and refit the ten-channel field for both layouts and both stiffness contrasts. The other 17 surfaces keep their original calibration. Candidate target coordinates stay fixed.

The compact cache `recalibration.npz` stores 120 primary-pose rows in the order of `reproduction/data/cases.csv` after selecting `alt == 0`. It contains the revised `S` and `W` tensors, the affected adapters' XYZ proposals, the 13 scan keys in `repaired` and a command digest. It contains no model weights, mesh files or experiment outcomes.

The replay fits the same trees on the original 200 labels and combines the revised scores with the corresponding continuous proposals. It verifies that the 17 unchanged scans retain every original command. The reference inference also verified every continuous proposal on those scans with the original batch order, seeds and diffusion noise.

Use the [replay dependencies](../reproduction/requirements.txt) and run from this directory. Set `--reproduction` to the location of the numerical replay if the two folders are elsewhere.

```bash
python recalibrate_commands.py --reproduction ../reproduction --output commands.csv
```

Each of 70 decision rules has 180 decisions per contrast over the same 30 scans, two layouts and three seeds. The file contains 25,200 rows. Join the selected site `j` with the appropriate recorded trajectory by scan, pose, layout, stiffness contrast and controller. Use the physical validity checks for those trajectories. This analysis measures sensitivity to calibration after remeshing on a previously studied cohort.
