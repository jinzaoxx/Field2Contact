"""Optional CPU retraining of the compact single-contact DP3 and ACT adapters."""
import argparse
import contextlib
from hashlib import sha256
import importlib.util
import io
import json
from pathlib import Path
import sys
from types import ModuleType

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
import torch
from torch import nn

from contacts import ARMS, BACKENDS, DATA, SEEDS, check_inputs, choose, distances, fit_scores

DP3_SHA = "ef6eb37146c92a839d632a91f01b501f4aa1ea32936f36575172592027c55e4d"
ACT_SHA = "53434065af8f38416d7a2563d23887c5add97722603fd9f1813d4f450597bf86"


def upstream_class(root):
    """Import the pinned DP3 module without editing the upstream checkout."""
    source = root / "diffusion_policy_3d/policy/dp3.py"
    if sha256(source.read_bytes()).hexdigest() != DP3_SHA:
        raise ValueError("Use the DP3 revision in TRAINING.md")
    sys.path.insert(0, str(root.resolve()))
    # The pinned module imports pytorch3d.ops once and never references it.
    # On CPU-only installations, leave a temporary empty module for that import.
    missing = importlib.util.find_spec("pytorch3d") is None
    if missing:
        placeholder = ModuleType("pytorch3d")
        placeholder.ops = ModuleType("pytorch3d.ops")
        sys.modules.update({"pytorch3d": placeholder, "pytorch3d.ops": placeholder.ops})
    try:
        from diffusion_policy_3d.policy.dp3 import DP3
    finally:
        if missing:
            del sys.modules["pytorch3d"], sys.modules["pytorch3d.ops"]
    return DP3


def build_actor(backend, seed, dp3_root, lerobot_root):
    from diffusers.schedulers.scheduling_ddpm import DDPMScheduler
    from omegaconf import OmegaConf

    dp3 = upstream_class(dp3_root)
    from diffusion_policy_3d.model.common.normalizer import LinearNormalizer, SingleFieldLinearNormalizer
    if backend == "act":
        source = lerobot_root / "lerobot/common/policies/act/modeling_act.py"
        if sha256(source.read_bytes()).hexdigest() != ACT_SHA:
            raise ValueError("Use the LeRobot checkout in TRAINING.md")
        sys.path.insert(0, str(lerobot_root.resolve()))
        from lerobot.common.policies.act.configuration_act import ACTConfig
        from lerobot.common.policies.act.modeling_act import ACT
        from lerobot.configs.types import FeatureType, PolicyFeature

    torch.manual_seed(seed)
    meta = OmegaConf.create({"action": {"shape": [3]}, "obs": {
        "point_cloud": {"shape": [256, 3]}, "agent_pos": {"shape": [5]}}})
    enc = OmegaConf.create(dict(in_channels=3, out_channels=48,
                                use_layernorm=True, final_norm="layernorm"))
    scheduler = DDPMScheduler(num_train_timesteps=50, beta_schedule="squaredcos_cap_v2",
                               clip_sample=True, prediction_type="epsilon")
    with contextlib.redirect_stdout(io.StringIO()):
        base = dp3(meta, scheduler, horizon=8, n_action_steps=8, n_obs_steps=1,
                   num_inference_steps=16, diffusion_step_embed_dim=32, down_dims=(32, 64),
                   kernel_size=3, n_groups=8, encoder_output_dim=48, use_pc_color=False,
                   pointcloud_encoder_cfg=enc)
    normalizer = LinearNormalizer()
    for field in ["point_cloud", "agent_pos", "action"]:
        normalizer[field] = SingleFieldLinearNormalizer.create_identity()
    base.set_normalizer(normalizer)
    # The point encoder accepts a variable number of points. The adapter uses
    # five candidates with 31 channels, preserving the original initialization.
    base.use_pc_color = True
    base.obs_encoder.extractor.mlp[0] = nn.Linear(31, 64)
    if backend == "dp3":
        return ContactActor(base)

    cfg = ACTConfig(
        device="cpu", input_features={
            "observation.state": PolicyFeature(FeatureType.STATE, (5,)),
            "observation.environment_state": PolicyFeature(FeatureType.ENV, (48,))},
        output_features={"action": PolicyFeature(FeatureType.ACTION, (3,))},
        chunk_size=8, n_action_steps=8, dim_model=64, n_heads=4, dim_feedforward=128,
        n_encoder_layers=2, n_decoder_layers=1, n_vae_encoder_layers=2, latent_dim=8,
        pretrained_backbone_weights=None)
    return ContactActor(ACT(cfg), base.obs_encoder.extractor)


class ContactActor(nn.Module):
    def __init__(self, policy, cloud=None):
        super().__init__()
        self.cloud = cloud
        self.policy = policy

    def observation(self, x, g):
        if self.cloud is None:
            return {"point_cloud": x[:, None], "agent_pos": g[:, None]}
        return {"observation.state": g, "observation.environment_state": self.cloud(x)}

    def loss(self, x, g, target):
        obs = self.observation(x, g)
        action = target[:, None].repeat(1, 8, 1)
        if self.cloud is None:
            return self.policy.compute_loss({"obs": obs, "action": action})[0]
        pad = torch.zeros(action.shape[:2], dtype=torch.bool)
        pred, (mu, lv) = self.policy(dict(obs, action=action, action_is_pad=pad))
        kl = -0.5 * (1 + lv - mu.square() - lv.exp()).sum(-1).mean()
        return (pred - action).abs().mean() + 10 * kl

    @torch.inference_mode()
    def xyz(self, x, g):
        obs = self.observation(x, g)
        if self.cloud is None:
            slots = self.policy.predict_action(obs)["action_pred"]
        else:
            slots = self.policy(obs)[0]
        return slots.mean(1).numpy() * 0.20


def training_data(arm, seed):
    """Fit hints using five object folds and recover the 32 demonstration sites."""
    z = dict(np.load(DATA / "features.npz", allow_pickle=False))
    dev = pd.read_csv(DATA / "development.csv")
    folds = np.repeat(np.random.default_rng(seed).permutation(20) % 5, 2)
    score_arm = "GDWS" if arm in ("X", "F", "Honly") else arm
    feat = np.concatenate([z[k][:40] for k in score_arm], axis=2)
    train_score = np.zeros((40, 5))
    for fold in range(5):
        tr, te = folds != fold, folds == fold
        assert set(dev.k[tr]).isdisjoint(dev.k[te])
        model = ExtraTreesRegressor(n_estimators=96, min_samples_leaf=4, max_features=0.60,
                                    random_state=seed, n_jobs=1)
        model.fit(feat[tr].reshape(-1, feat.shape[-1]), z["y"][tr].ravel().astype(float))
        train_score[te] = model.predict(feat[te].reshape(-1, feat.shape[-1])).reshape(-1, 5)
    scores = fit_scores(z, score_arm, seed)
    q = z["q"]
    top = choose(np.vstack((train_score, scores)))
    x = np.zeros((len(q), 5, 31))
    x[:, :, :3] = q / 0.20
    tokens = {"F": "GDW", "X": "", "Honly": ""}.get(arm, arm)
    for name, start in (("D", 3), ("A", 3), ("F", 3), ("W", 17)):
        if name in tokens:
            a = z[name]
            mu, sd = a[:40].mean((0, 1)), a[:40].std((0, 1))
            x[:, :, start:start + 14] = np.clip((a - mu) / np.maximum(1e-6, sd), -6, 6)
    g = np.column_stack([z["G"][:, 0, -2:] / [24, 5], q[np.arange(len(q)), top] / 0.20])
    if arm in ("X", "F"):
        g[:, 2:] = 0
    ids = np.flatnonzero(dev.demo_j.to_numpy() >= 0)
    assert len(ids) == 32
    target = q[ids, dev.demo_j.to_numpy()[ids]] / 0.20
    data = [torch.tensor(a, dtype=torch.float32) for a in (x, g, target)]
    return *data, ids, q[40:], scores


def train(actor, seed, updates, x, g, y, ids):
    actor.train()
    optimizer = torch.optim.AdamW(actor.parameters(), lr=0.0006, weight_decay=1e-6)
    sampler = np.random.default_rng(seed + 101)
    torch.manual_seed(seed + 1000)
    for _ in range(updates):
        i = sampler.integers(0, len(ids), 12)
        loss = actor.loss(x[ids[i]], g[ids[i]], y[i])
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(actor.parameters(), 1.0, error_if_nonfinite=True)
        optimizer.step()
    actor.eval()

    def predict(start):
        torch.manual_seed(seed + 70000)
        return actor.xyz(x[start:start + 60:2], g[start:start + 60:2])

    # Replay the same noise for the two layouts of each scan.
    return np.concatenate([np.stack((predict(i), predict(i + 1)), 1).reshape(-1, 3)
                           for i in range(40, 280, 60)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dp3-root", type=Path, required=True)
    parser.add_argument("--lerobot-root", type=Path)
    parser.add_argument("--backend", choices=BACKENDS, default="dp3")
    parser.add_argument("--arm", choices=(*ARMS, "X", "F", "Honly"), default="GDWS")
    parser.add_argument("--seed", choices=SEEDS, type=int, default=101)
    parser.add_argument("--updates", type=int, default=800)
    parser.add_argument("--output", type=Path, default=Path("results/adapters"))
    parser.add_argument("--verify", action="store_true", help="require exact agreement with stored XYZ")
    args = parser.parse_args()
    if args.backend == "act" and args.lerobot_root is None:
        parser.error("ACT requires --lerobot-root")
    if args.updates <= 0 or (args.verify and args.updates != 800):
        parser.error("Use positive updates and exactly 800 for verification")
    torch.set_num_threads(1)
    check_inputs()
    x, g, y, ids, q, scores = training_data(args.arm, args.seed)
    actor = build_actor(args.backend, args.seed, args.dp3_root, args.lerobot_root)
    xyz = train(actor, args.seed, args.updates, x, g, y, ids)
    key = f"{args.arm}_{args.backend}_{args.seed}"
    # Read the comparison target only after training and inference.
    ref = np.load(DATA / "proposals.npz", allow_pickle=False)[key]
    d, ref_d = distances(q, xyz), distances(q, ref)
    report = dict(model=key, updates=args.updates, parameters=sum(p.numel() for p in actor.parameters()),
                  xyz_sha256=sha256(xyz.tobytes()).hexdigest(), exact_xyz=bool(np.array_equal(xyz, ref)),
                  max_error_mm=float(np.max(np.linalg.norm(xyz - ref, axis=1)) * 1000),
                  nearest_matches=int((d.argmin(1) == ref_d.argmin(1)).sum()),
                  projection_matches=int((choose(scores - d) == choose(scores - ref_d)).sum()))
    args.output.mkdir(parents=True, exist_ok=True)
    dest = args.output / f"{key}_{args.updates}"
    np.savez_compressed(dest.with_suffix(".npz"), xyz=xyz, scores=scores,
                        nearest=d.argmin(1), projection=choose(scores - d))
    dest.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if args.verify:
        np.testing.assert_array_equal(xyz, ref)


if __name__ == "__main__":
    main()
