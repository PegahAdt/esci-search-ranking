import math

import numpy as np
import pandas as pd
import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("transformers")

from esci_search import loop  # noqa: E402
from esci_search.config import BiConfig  # noqa: E402
from esci_search.mining import mine  # noqa: E402
from esci_search.train_bi import contrastive_loss, epoch_pairs  # noqa: E402
from esci_search.train_ce import combined_loss, keep_layers, ranking_loss, unlabelled  # noqa: E402

PAIRS = pd.DataFrame(
    {
        "query_id": ["1"],
        "query": ["q"],
        "exact": [["e1", "e2"]],
        "substitute": [["s1"]],
        "negative": [["c1"]],
    }
)
RUN = pd.DataFrame(
    {"query_id": "1", "product_id": ["e1", "s1", "u1", "u2", "u3", "u4"], "score": range(6, 0, -1)}
)


def test_mining_never_returns_a_relevant_or_high_ranked_unjudged_product():
    arguments = dict(per_query=10, unjudged_share=0.5, ranks=(3, 6), seed=0)
    out = mine(PAIRS, [RUN], substitute_negative=False, **arguments)
    assert set(out["product_id"]) == {"c1", "u2", "u3", "u4"}  # u1 is at rank 3, too high
    assert out.set_index("product_id")["origin"]["c1"] == "judged"
    with_s = mine(PAIRS, [RUN], substitute_negative=True, **arguments)
    assert "s1" in set(with_s["product_id"]) and "e1" not in set(with_s["product_id"])


def test_a_product_near_the_top_of_any_list_is_not_mined():
    other = RUN.iloc[[2, 3, 4, 5, 0, 1]]  # u1, u2, u3 are now its top 3; u4 is low in both
    out = mine(
        PAIRS,
        [RUN, other],
        substitute_negative=False,
        per_query=10,
        unjudged_share=0.5,
        ranks=(3, 6),
        seed=0,
    )
    assert set(out["product_id"]) == {"c1", "u4"}


def test_mining_caps_the_unjudged_share():
    out = mine(
        PAIRS,
        [RUN],
        substitute_negative=False,
        per_query=4,
        unjudged_share=0.5,
        ranks=(2, 6),
        seed=0,
    )
    assert (out["origin"] == "unjudged").sum() == 2


def test_substitute_arms_change_the_positives():
    excluded = epoch_pairs(PAIRS, BiConfig(name="x"), 0, 0)
    weak = epoch_pairs(PAIRS, BiConfig(name="x", substitute="weak_positive"), 0, 0)
    assert set(excluded["product_id"]) == {"e1", "e2"}
    assert dict(zip(weak["product_id"], weak["weight"], strict=True))["s1"] == 0.1


def test_contrastive_loss_by_hand_and_blocking():
    q, d = torch.tensor([[1.0, 0.0]]), torch.tensor([[1.0, 0.0], [0.0, 1.0], [1.0, 0.0]])
    one, no = torch.ones(1), torch.zeros(1, 3, dtype=torch.bool)
    loss = contrastive_loss(q, d, torch.tensor([0]), no, one, 1.0)
    assert loss.item() == pytest.approx(math.log((2 * math.e + 1) / math.e), rel=1e-5)
    blocked = torch.tensor([[False, False, True]])
    loss = contrastive_loss(q, d, torch.tensor([0]), blocked, one, 1.0)
    assert loss.item() == pytest.approx(math.log((math.e + 1) / math.e), rel=1e-5)


def test_distillation_losses():
    mask = torch.tensor([[True, True, False]])
    teacher = torch.tensor([[2.0, 0.0, 0.0]])
    assert ranking_loss(teacher + 5.0 * mask, teacher, mask).item() == pytest.approx(0, abs=1e-5)
    assert ranking_loss(-teacher, teacher, mask).item() > 0.5
    # Padding must not matter: the last column is masked out everywhere.
    student, target = torch.tensor([[1.0, 0.0, 9.0]]), torch.tensor([[1.0, 0.0, 1.0]])
    logits = combined_loss(student, target, teacher, mask, ["logits"])
    assert logits.item() == pytest.approx((1.0 + 0.0) / 2)


def test_keep_layers_copies_the_chosen_layers():
    from transformers import ElectraConfig, ElectraForSequenceClassification

    config = ElectraConfig(
        vocab_size=50,
        embedding_size=8,
        hidden_size=8,
        num_hidden_layers=4,
        num_attention_heads=2,
        intermediate_size=8,
        num_labels=1,
    )
    model = ElectraForSequenceClassification(config).eval()
    third = model.electra.encoder.layer[2].output.dense.weight.clone()
    keep_layers(model, [0, 2])
    assert model.config.num_hidden_layers == 2
    assert torch.equal(model.electra.encoder.layer[1].output.dense.weight, third)
    assert model(input_ids=torch.tensor([[1, 2, 3]])).logits.shape == (1, 1)


def test_resumed_training_equals_uninterrupted_training(tmp_path, monkeypatch):
    monkeypatch.setattr(loop.nn, "DEVICE", "cpu")

    def run(out, stop_after=None):
        torch.manual_seed(0)
        model = torch.nn.Sequential(
            torch.nn.Linear(4, 4), torch.nn.Dropout(0.5), torch.nn.Linear(4, 1)
        )

        def loss_at(step):
            if step == stop_after:
                raise KeyboardInterrupt
            x = torch.tensor(np.random.default_rng(step).normal(size=(8, 4)), dtype=torch.float32)
            return (model(x) - x.sum(1, keepdim=True)).square().mean()

        loop.fit(model, loss_at, steps=9, lr=0.01, seed=3, out=out, checkpoint_every=3)
        return model[0].weight.detach().clone()

    whole = run(tmp_path / "a")
    with pytest.raises(KeyboardInterrupt):
        run(tmp_path / "b", stop_after=5)
    assert torch.allclose(run(tmp_path / "b"), whole, atol=1e-6)


def test_unlabelled_candidates_are_unjudged_and_only_from_train_queries():
    train = pd.DataFrame({"query_id": ["1"], "query": ["q"], "product_id": ["e1"]})
    top = pd.concat([RUN, RUN.assign(query_id="2")])
    out = unlabelled(top, train, depth=4, per_query=2)
    assert set(out["query_id"]) == {"1"} and len(out) == 2
    assert set(out["product_id"]) <= {"s1", "u1", "u2"} and out["target"].isna().all()


def test_the_label_loss_skips_unlabelled_products():
    student, teacher = torch.tensor([[0.5, 3.0]]), torch.tensor([[0.5, 3.0]])
    mask = torch.ones(1, 2, dtype=torch.bool)
    with_extra = combined_loss(
        student, torch.tensor([[1.0, float("nan")]]), teacher, mask, ["labels", "logits", "ranking"]
    )
    alone = combined_loss(student[:, :1], torch.ones(1, 1), None, mask[:, :1], ["labels"])
    assert with_extra.item() == pytest.approx(alone.item())
