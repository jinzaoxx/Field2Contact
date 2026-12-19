> **Historical protocol.** The corrected surface and placement results are in [benchmark](../benchmark/README.md). This directory preserves the earlier study and supplies its development features and adapters.

# Reproduce the contact decisions

**CPU only · 20 development scans · 30 evaluation scans · 1,200 evaluation trajectories**

This package rebuilds the paired-material tables from candidate descriptors, continuous policy proposals and a complete table of executed contacts. It fits the outcome models locally, selects a contact for every condition and matches each choice to the simulator trajectory for that command.

> **Scope.** The replay starts after visual feature extraction, material calibration and policy training. The compact DP3 and ACT adapters supply cached XYZ proposals. This directory contains derived numerical observations and outcomes. Running the replay requires neither a GPU nor a robotics simulator.

## Quick start

Use Python 3.11. Run these commands from the repository root.

```bash
cd reproduction
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py --decisions
python -m unittest -v
```

`run.py` checks the input digests, fits 12 feature combinations with three seeds, verifies **50,400 archived choices** against 210 hashes and evaluates the additional policy controls. Omit `--decisions` for just the ten summary tables. Select a different output location with `--output my_results`. The tests run the full numerical replay.

To retrain either compact policy from the 32 demonstrations, follow the [optional training guide](TRAINING.md). The guide includes dependency revisions and exact prediction checks.

## Reading the result

The primary condition uses a tenfold stiffness contrast and one assigned pose per scan. Each scan contributes two layouts and three training seeds, yielding 180 decisions per method. Matching commands share a trajectory. The 30 scans are the sampling units.

| Input to the contact decoder | Gentle carriage ↑ | Median shortening ↓ | Gentle delivery ↑ |
| --- | ---: | ---: | ---: |
| A2A region | 65.6% | 8.1% | 53.9% |
| Afford-VLA region | 63.9% | 8.4% | 51.7% |
| Direct response with geometry | 83.9% | 6.4% | 58.9% |
| Field2Contact | 78.9% | 6.5% | 56.1% |

A2A and Afford-VLA supply region features to the same contact decision model. This comparison evaluates the information available at contact selection. The visual models' native action systems are outside this experiment.

All proposals use five candidate contacts. Each score is a learned estimate of gentle carriage. The policy rule selects the largest score minus the squared distance to its proposed XYZ, divided by the squared distance between the two outermost candidates. The nearest-point control uses the same XYZ and removes the scores.

| Policy input and decision rule | DP3 carry / deliver | ACT carry / deliver |
| --- | ---: | ---: |
| Feature concatenation, nearest | 62.2% / 48.9% | 64.4% / 52.2% |
| Features and hint, nearest | 61.1% / 47.8% | 65.0% / 52.8% |
| Fixed center and scores | 76.7% / 56.7% | 76.7% / 56.7% |
| Shuffled proposal and scores | 77.2% / 57.8% | 77.8% / 58.3% |
| Full proposal and scores | 77.8% / 59.4% | 78.3% / 58.9% |

The score vector accounts for most of the carriage gain in this condition. A fixed center with scores recovers much of it. The lower-contrast transfer test gives a different ordering. At fourfold contrast the standalone tree model delivers in 63.9% of decisions and a logistic model fitted to the same features and outcomes reaches 79.2%. See `diagnostics.csv` for paired differences.

## Output guide

| File in `results/` | Question |
| --- | --- |
| `main.csv` | How do the 13 primary rows compare across the decoder and both adapters? |
| `all_conditions.csv` | What changes across contrasts, features, nearest-point readout and input swaps? |
| `visual_paired.csv` | How large are the scan-level differences against the region inputs? |
| `policy.csv` | How do hints, proposals, score models and fixed priors affect the decision? |
| `policy_paired.csv` | Which commands and outcomes change, within the same scan, pose, layout and seed? |
| `policy_by_scan.csv` and `policy_by_seed.csv` | How much do outcomes vary by object and training seed? |
| `diagnostics.csv` | What changes with logistic regression, the mesh validity check or a hint? |
| `donors.csv` and `donor_expectation.csv` | Which scans supplied shuffled proposals and what happens across all eligible donors? |
| `*_decisions.csv.gz` | With `--decisions`, which candidate and trajectory contributed to each entry? |

The [data guide](data/README.md) defines the cache fields, intervention, metrics, method names and statistical comparisons. [contacts.py](contacts.py) contains the fitting and projection rules. [policy_controls.py](policy_controls.py) implements the matched controls and [test_reproduction.py](test_reproduction.py) checks the results.
