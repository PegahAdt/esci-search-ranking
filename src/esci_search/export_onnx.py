"""Export a PyTorch model to ONNX and quantise its weights to INT8 (dynamic quantisation)."""

import argparse
import shutil
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
from onnxruntime.quantization import QuantType, quantize_dynamic
from onnxruntime.quantization.shape_inference import quant_pre_process

from . import nn
from .config import model_path


class Pooled(torch.nn.Module):
    """Wraps a model so the graph returns exactly what serving needs."""

    def __init__(self, model, kind: str) -> None:
        super().__init__()
        self.model, self.kind = model, kind

    def forward(self, input_ids, attention_mask, token_type_ids):
        out = self.model(
            input_ids=input_ids, attention_mask=attention_mask, token_type_ids=token_type_ids
        )
        if self.kind == "cross":
            return out.logits.squeeze(-1)
        return torch.nn.functional.normalize(out.last_hidden_state[:, 0], dim=-1)


def export(source: Path, out: Path, kind: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    model = (nn.load_cross if kind == "cross" else nn.load_bi)(source).to("cpu").eval()
    wrapped = Pooled(model, kind).eval()
    names = ["input_ids", "attention_mask", "token_type_ids"]
    example = tuple(torch.ones(2, 7, dtype=torch.long) for _ in names)
    axes = {0: torch.export.Dim("batch", max=4096), 1: torch.export.Dim("tokens", max=512)}
    # Served files are hard links to these. Unlink first, or an export would rewrite old artifacts.
    for old in ("model.fp32.onnx", "model.int8.onnx", "tokenizer.json"):
        (out / old).unlink(missing_ok=True)
    fp32 = out / "model.fp32.onnx"
    torch.onnx.export(
        wrapped,
        example,
        str(fp32),
        input_names=names,
        output_names=["out"],
        dynamic_shapes=[axes, axes, axes],
        dynamo=True,
        external_data=False,
        opset_version=20,
    )
    prepared = out / "prepared.onnx"
    quant_pre_process(str(fp32), str(prepared), skip_symbolic_shape=True)
    quantize_dynamic(
        prepared, out / "model.int8.onnx", weight_type=QuantType.QInt8, per_channel=True
    )
    prepared.unlink()
    shutil.copy(source / "tokenizer.json", out / "tokenizer.json")
    rng = np.random.default_rng(0)
    feed = {
        n: rng.integers(1000, 20000, (5, 33)) if n == "input_ids" else np.ones((5, 33), np.int64)
        for n in names
    }
    feed["token_type_ids"][:, :9] = 0
    with torch.inference_mode():
        want = wrapped(**{k: torch.from_numpy(v) for k, v in feed.items()}).numpy()
    for file in ("model.fp32.onnx", "model.int8.onnx"):
        got = ort.InferenceSession(str(out / file)).run(None, feed)[0]
        size = (out / file).stat().st_size / 1e6
        print(
            f"{out.name} {file} {size:.0f} MB, largest output difference {np.abs(got - want).max():.5f}"
        )
        if file == "model.fp32.onnx" and np.abs(got - want).max() > 1e-3:
            raise SystemExit("float32 export does not match PyTorch")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["bi", "cross"])
    parser.add_argument("model")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    export(model_path(args.model), args.out, args.kind)


if __name__ == "__main__":
    main()
