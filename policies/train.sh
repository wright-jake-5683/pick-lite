#!/usr/bin/env bash
# Trains a very small ACT policy on the recorded demonstrations: ./train.sh <folder for the run> [more settings]
# About a minute on a processor. On an NVIDIA card add --policy.device=cuda, on a Mac --policy.device=mps
run=${1:?where should the run go, for example outputs/first}
shift
uv run --extra "${EXTRA:-cpu}" lerobot-train \
  --dataset.repo_id=local/lift-a-part --dataset.root=data/lift-a-part \
  --policy.type=act --policy.device=cpu --policy.push_to_hub=false \
  --policy.dim_model=64 --policy.dim_feedforward=256 --policy.use_vae=false \
  --policy.chunk_size=10 --policy.n_action_steps=5 --policy.optimizer_lr=0.001 \
  --batch_size=64 --steps=1500 --log_freq=500 --num_workers=2 \
  --trackio.enable=false --output_dir="$run" "$@"
