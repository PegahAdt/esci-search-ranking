"""A small training loop that checkpoints and resumes. Batch order depends only on seed and step."""

import json
import os
import time
from collections.abc import Callable
from pathlib import Path

import torch
from transformers import get_linear_schedule_with_warmup

from . import nn


def optimizer(model, lr: float) -> torch.optim.Optimizer:
    decay = [p for n, p in model.named_parameters() if p.ndim >= 2]
    rest = [p for n, p in model.named_parameters() if p.ndim < 2]
    groups = [{"params": decay, "weight_decay": 0.01}, {"params": rest, "weight_decay": 0.0}]
    return torch.optim.AdamW(groups, lr=lr, fused=nn.DEVICE == "cuda")


def fit(
    model,
    loss_at: Callable[[int], torch.Tensor],
    *,
    steps: int,
    lr: float,
    seed: int,
    out: Path,
    key: str = "",
    checkpoint_every: int = 500,
    warmup: float = 0.1,
) -> None:
    out.mkdir(parents=True, exist_ok=True)
    opt = optimizer(model, lr)
    schedule = get_linear_schedule_with_warmup(opt, int(warmup * steps), steps)
    path, first = out / "resume.pt", 0
    if path.exists():
        state = torch.load(path, map_location=nn.DEVICE, weights_only=True)
        if state["key"] != key:
            raise ValueError(f"{path} belongs to a different config; remove it to start again")
        model.load_state_dict(state["model"])
        opt.load_state_dict(state["opt"])
        schedule.load_state_dict(state["schedule"])
        first = state["step"]
        print(f"resumed at step {first}", flush=True)
    model.train()
    start, total = time.time(), 0.0
    for step in range(first, steps):
        torch.manual_seed(1_000_003 * (step + 1) + seed)  # so dropout repeats after a resume
        with nn.autocast():
            loss = loss_at(step)
        if not torch.isfinite(loss):
            raise FloatingPointError(f"loss is {loss.item()} at step {step}")
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        schedule.step()
        total += loss.item()
        if (step + 1) % 50 == 0:
            rate = (step + 1 - first) / (time.time() - start)
            print(f"step {step + 1}/{steps} loss {total / 50:.4f} {rate:.2f} steps/s", flush=True)
            total = 0.0
        if (step + 1) % checkpoint_every == 0 and step + 1 < steps:
            state = {"model": model.state_dict(), "opt": opt.state_dict()}
            state |= {"schedule": schedule.state_dict(), "step": step + 1, "key": key}
            torch.save(state, out / "resume.tmp")
            os.replace(out / "resume.tmp", path)


def save(model, tok, out: Path, config: dict) -> None:
    """`config` includes the commit and job that started the run."""
    model.save_pretrained(out)
    tok.save_pretrained(out)
    (out / "run.json").write_text(json.dumps(config, indent=1))
    (out / "resume.pt").unlink(missing_ok=True)
