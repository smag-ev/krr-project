from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

PHASE2_DIR = Path(__file__).resolve().parents[1]
if str(PHASE2_DIR) not in sys.path:
    sys.path.insert(0, str(PHASE2_DIR))
MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from kg_assets.kg_loader import load_knowledge_graph
from embedding_model import TransEModel, graph_to_triples


OUTPUT_DIR = PHASE2_DIR / "outputs"


def evaluate_link_prediction(
    triples: list[tuple[str, str, str]],
    test_fraction: float = 0.1,
    epochs: int = 20,
    dimension: int = 64,
    seed: int = 14,
) -> tuple[dict[str, float | int], list[tuple[tuple[str, str, str], int, int]], TransEModel]:
    if len(triples) < 10:
        raise ValueError("At least 10 URI-only graph triples are required for a train/test split.")
    shuffled = list(triples)
    random.Random(seed).shuffle(shuffled)
    test_count = max(1, min(len(shuffled) - 1, round(len(shuffled) * test_fraction)))
    entity_counts = Counter(term for head, _, tail in shuffled for term in (head, tail))
    relation_counts = Counter(relation for _, relation, _ in shuffled)
    test_triples = []
    for triple in shuffled:
        head, relation, tail = triple
        if len(test_triples) >= test_count:
            break
        if entity_counts[head] > 1 and entity_counts[tail] > 1 and relation_counts[relation] > 1:
            test_triples.append(triple)
            entity_counts[head] -= 1
            entity_counts[tail] -= 1
            relation_counts[relation] -= 1
    held_out = set(test_triples)
    train_triples = [triple for triple in shuffled if triple not in held_out]
    model = TransEModel.train(train_triples, dimension=dimension, epochs=epochs, seed=seed)
    all_true = set(triples)
    ranks: list[int] = []
    examples = []
    for triple in test_triples:
        tail_rank = model.filtered_rank(triple, all_true, predict_head=False)
        head_rank = model.filtered_rank(triple, all_true, predict_head=True)
        ranks.extend((head_rank, tail_rank))
        examples.append((triple, head_rank, tail_rank))

    metrics: dict[str, float | int] = {
        "training_triples": len(train_triples),
        "test_triples": len(test_triples),
        "entities": len(model.entities),
        "relations": len(model.relations),
        "epochs": epochs,
        "dimension": dimension,
        "mrr": sum(1.0 / rank for rank in ranks) / len(ranks),
    }
    for hits_at in (1, 3, 10):
        metrics[f"hits_at_{hits_at}"] = sum(rank <= hits_at for rank in ranks) / len(ranks)
    return metrics, examples, model


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate SkyCause TransE link prediction with filtered ranks.")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--dimension", type=int, default=64)
    parser.add_argument("--test-fraction", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=14)
    args = parser.parse_args()

    graph = load_knowledge_graph()
    triples = graph_to_triples(graph.instances)
    metrics, examples, model = evaluate_link_prediction(
        triples, args.test_fraction, args.epochs, args.dimension, args.seed
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    model.save(OUTPUT_DIR / "skycause_transe.npz")
    (OUTPUT_DIR / "reasoning_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    example_lines = [
        "# SkyCause Link Prediction Evaluation",
        "",
        "TransE is trained on URI-to-URI instance triples only. A deterministic held-out split is evaluated with filtered head and tail ranks; ranking scores are not probabilities.",
        "",
        "## Metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
    ]
    example_lines.extend(f"| {name} | {value:.4f} |" if isinstance(value, float) else f"| {name} | {value} |" for name, value in metrics.items())
    example_lines.extend(("", "## Held-out examples", ""))
    for triple, head_rank, tail_rank in examples[:10]:
        example_lines.append(f"- `{triple[0]} {triple[1]} {triple[2]}`; head rank {head_rank}, tail rank {tail_rank}.")
    anchor = "https://w3id.org/skycause/accident/ANC18LA058"
    if anchor in model.entity_ids:
        example_lines.extend(("", "## Entity Similarity", "", f"Anchor entity: `{anchor}`", ""))
        for entity, score in model.similar_entities(anchor, limit=5):
            example_lines.append(f"- `{entity}`; cosine similarity {score:.4f}.")
        example_lines.extend(("", "## Predicted Links (Unverified)", ""))
        for entity, score in model.predict_tails(
            anchor,
            "https://w3id.org/skycause/hasRootCause",
            set(triples),
            limit=5,
        ):
            example_lines.append(
                f"- [EMBEDDING PREDICTION (Score: {score:.2f})] `({anchor}, "
                f"https://w3id.org/skycause/hasRootCause, {entity})`; not asserted as a fact."
            )
    (OUTPUT_DIR / "reasoning_examples.md").write_text("\n".join(example_lines) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()