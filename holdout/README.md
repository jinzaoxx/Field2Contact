# C1 · A reserved category-transfer set

C1 contains 67 scans in 13 produce categories. No policies were run on C1 during construction. These scans contribute zero episodes to the paper's current results. All assets are from the same Squash collection as the prior splits. The independent unit is a physical scan, with correlation possible within categories.

### Rebuild the collection

Run from this directory. The metadata check and original-file download work with Python 3.11 and the standard library. Mesh conversion uses the pinned versions in `requirements.txt`. Use a separate data directory outside the repository.

```sh
python holdout.py check
python holdout.py fetch --data ../../c1-data
python -m pip install -r requirements.txt
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python holdout.py freeze --data ../../c1-data --workers 3
python holdout.py verify --data ../../c1-data
```

The example data path is relative to this directory. Choose a different path when working in a clone to keep all downloads outside version control. The download command contacts Columbia directly and checks each GLB against the original SHA-256. The freeze command reconstructs all 69 inputs, including the two documented exclusions. It writes a final lock only if the cohort, meshes, textures, metadata and audit match the original archive. Point loaders at `source.json` or `allowlist.csv` exclusively. Do not enumerate the object directory. Only those 67 source IDs are eligible for future evaluation. Rebuilding with alternate geometry-library versions, CPU math libraries or architectures may change floating-point or compressed-file hashes. A mismatch stops verification and must be investigated before using the files.

### How the split was defined

* We excluded the 16 previous categories, banana, and four closely related categories (plantain, pepper, guava and peach). We retained all scans from other classes with a class mass of at most 210 g. This prespecified screening rule limits the scope of the benchmark to relatively light produce.
* We compared the source identifiers, GLB hashes and canonical vertex fingerprints with all 81 prior scans. The fingerprint sorts absolute centered principal-coordinate vertices quantized to 10 µm. It detects exact geometric duplicates up to rounding and axis signs. It cannot rule out every remeshed near-duplicate. We also checked the five earlier banana GLB hashes.
* Source texture and a complete contact grid are required. We projected five opposing contact pairs and six probe pairs onto a reduced surface. At least two grasp widths must lie between 5 and 78 mm. Sampling 10,000 visual surface points with seed 812 gave a one-way distance from visual to collision geometry. Its 95th percentile must be at most 5 mm. Two artichokes (9.27 and 5.85 mm) failed. The largest accepted 95th percentile was 3.97 mm. Geometric admissibility does not guarantee robot reachability or stability under deformation.
* The simulator uses metric source geometry and class summaries from the [Squash property table](https://cave.cs.columbia.edu/old/databases/squash/downloads/class_properties.csv). Nominal stiffness scales are heuristics. Neither the spring constants nor any spatial support intervention are measured local material properties of the individual scans.
* Future users should lock policies, calibration budgets, controller, evaluation seeds and analysis before viewing outcomes. Evaluate every registered condition. Count executed failures, report missing simulations separately and cluster uncertainty by scan. After tuning on a C1 outcome the collection can no longer serve as an untouched confirmation set for that model.

### Records

`preregister.json` retains the selection rules and all candidate IDs. Internal path labels were replaced with descriptive names. The file records the SHA-256 of the original plan. `prior_scans.json` contains the old identifiers and hashes only. `freeze.json` and `freeze.sha256` preserve the original archive record, including provenance hashes of the build scripts used on the server. The portable scripts here are a separate implementation of the same conversion. `release_hashes.json` pins the portable files. The verifier checks 419 data files and the archive record. The original plan, the 420th file, is referenced by its hash.

### Data rights and citation

The project code uses the repository license. Third-party meshes and textures remain subject to the dataset authors' terms. This directory contains no GLBs, rendered images, raw texture maps or converted meshes. We could not confirm a separate redistribution license for the source scans. Obtain permission from the data owners before republishing them. Refer to [Beveridge et al., *How Firm Should a Grasp Be?*, §4](https://cave.cs.columbia.edu/Statics/publications/pdfs/Beveridge_Preprint26.pdf#page=4) and the [official model catalogue](https://cave.cs.columbia.edu/old/databases/squash/explore/models.json).

### Geometry update

A later [static integrity audit](../mesh_audit/README.md) found 15 collision proxies requiring repair. C1-v2 retains exactly the same 67 physical scans, including those 15. Use the revised geometry for any future prospective evaluation and recompute the probes and grasp registration. The initial C1 split and hashes remain available for auditing.
