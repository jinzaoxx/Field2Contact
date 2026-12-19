# Retrain a compact contact adapter

The optional script [train_adapter.py](train_adapter.py) starts from the same five-site features as the table replay. It fits the decoder and generates development hints out of fold, trains a contact predictor from the 32 successful demonstrations, then computes 240 continuous test coordinates. It opens the archived proposal file for comparison after inference. The script never reads test outcomes for supervision.

## Set up the two dependency checkouts

Use Python 3.11 from the `reproduction` directory. The experiment calls the upstream [DP3 implementation](https://github.com/YanjieZe/3D-Diffusion-Policy) and the [LeRobot snapshot used by Real2Sim-Eval](https://github.com/shuosha/policy_training). ACT shares the DP3 point encoder. Both repositories stay in a local, ignored dependency directory and retain their upstream licenses.

```bash
python -m pip install -r requirements-training.txt
mkdir -p .deps
git clone https://github.com/YanjieZe/3D-Diffusion-Policy.git .deps/dp3
git -C .deps/dp3 checkout --detach 47385d9d6f5bde3f2ebdf2400ecb8261cc9e6b97
git clone https://github.com/shuosha/policy_training.git .deps/policy_training
git -C .deps/policy_training checkout --detach 32abb1a86ed73073c8e93fa8c484e75de2298933
```

DP3 alone needs only the first checkout. We verify the SHA-256 of each imported policy file. The pinned DP3 file has a single unused PyTorch3D import. On CPU installations without that package we provide an empty module during that import and immediately remove the temporary entries. All encoder, diffusion and transformer layers run through the original implementations.

## Train and check predictions

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python train_adapter.py --backend dp3 --arm GDWS --seed 101 \
  --dp3-root .deps/dp3/3D-Diffusion-Policy --verify
python train_adapter.py --backend act --arm GDWS --seed 101 \
  --dp3-root .deps/dp3/3D-Diffusion-Policy \
  --lerobot-root .deps/policy_training/third_party/lerobot --verify
```

In the reference CPU environment both commands reproduced all 240 continuous predictions exactly. DP3 has 323,333 parameters and ACT has 247,715. Each produced 240 matching nearest choices and 240 matching projected choices. The script saves the predictions, scores, choices and a comparison report under `results/adapters/`. Floating-point differences between platforms can change a learned trajectory. Omit `--verify` to inspect coordinate error and command agreement on another machine.

For a short integration check use `--updates 5` without `--verify`. The full experiment uses 800 updates with a minibatch of 12, AdamW at 0.0006, weight decay 0.000001 and a gradient norm limit of 1. Use seeds 101, 202 and 303 with any of the 12 feature codes in `main.csv`, or `X`, `F` and `Honly` as defined in the [data guide](data/README.md). The additional arms use the full decoder for their optional score projection. All arms keep the original controller fixed. The policies predict one object-frame contact by averaging eight slots trained on the same XYZ.
