from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
from rdflib import Graph, URIRef


Triple = tuple[str, str, str]


def graph_to_triples(graph: Graph) -> list[Triple]:
    """Return URI-to-URI triples; literals are excluded from KGE training."""
    return sorted(
        (str(subject), str(predicate), str(obj))
        for subject, predicate, obj in graph
        if isinstance(subject, URIRef) and isinstance(predicate, URIRef) and isinstance(obj, URIRef)
    )


@dataclass
class TransEModel:
    entities: list[str]
    relations: list[str]
    entity_vectors: np.ndarray
    relation_vectors: np.ndarray

    @classmethod
    def train(
        cls,
        triples: Iterable[Triple],
        dimension: int = 64,
        epochs: int = 20,
        learning_rate: float = 0.01,
        margin: float = 1.0,
        seed: int = 14,
    ) -> "TransEModel":
        rows = list(triples)
        if not rows:
            raise ValueError("TransE requires at least one URI-only triple.")
        entities = sorted({term for head, _, tail in rows for term in (head, tail)})
        relations = sorted({relation for _, relation, _ in rows})
        entity_ids = {term: index for index, term in enumerate(entities)}
        relation_ids = {term: index for index, term in enumerate(relations)}
        encoded = np.asarray(
            [(entity_ids[h], relation_ids[r], entity_ids[t]) for h, r, t in rows],
            dtype=np.int64,
        )
        rng = np.random.default_rng(seed)
        scale = 6.0 / np.sqrt(dimension)
        entity_vectors = rng.uniform(-scale, scale, (len(entities), dimension)).astype(np.float32)
        relation_vectors = rng.uniform(-scale, scale, (len(relations), dimension)).astype(np.float32)
        entity_vectors /= np.maximum(np.linalg.norm(entity_vectors, axis=1, keepdims=True), 1e-12)

        for _ in range(max(1, epochs)):
            for row_index in rng.permutation(len(encoded)):
                head_id, relation_id, tail_id = encoded[row_index]
                negative_head, negative_tail = int(head_id), int(tail_id)
                if rng.random() < 0.5:
                    negative_head = int(rng.integers(len(entities)))
                else:
                    negative_tail = int(rng.integers(len(entities)))

                positive_delta = entity_vectors[head_id] + relation_vectors[relation_id] - entity_vectors[tail_id]
                negative_delta = entity_vectors[negative_head] + relation_vectors[relation_id] - entity_vectors[negative_tail]
                positive_score = np.abs(positive_delta).sum()
                negative_score = np.abs(negative_delta).sum()
                if margin + positive_score - negative_score <= 0:
                    continue

                positive_gradient = np.sign(positive_delta)
                negative_gradient = np.sign(negative_delta)
                entity_vectors[head_id] -= learning_rate * positive_gradient
                relation_vectors[relation_id] -= learning_rate * positive_gradient
                entity_vectors[tail_id] += learning_rate * positive_gradient
                entity_vectors[negative_head] += learning_rate * negative_gradient
                relation_vectors[relation_id] += learning_rate * negative_gradient
                entity_vectors[negative_tail] -= learning_rate * negative_gradient
                for entity_id in {int(head_id), int(tail_id), negative_head, negative_tail}:
                    norm = np.linalg.norm(entity_vectors[entity_id])
                    if norm > 1.0:
                        entity_vectors[entity_id] /= norm

        return cls(entities, relations, entity_vectors, relation_vectors)

    @property
    def entity_ids(self) -> dict[str, int]:
        return {entity: index for index, entity in enumerate(self.entities)}

    @property
    def relation_ids(self) -> dict[str, int]:
        return {relation: index for index, relation in enumerate(self.relations)}

    def score_tails(self, head: str, relation: str) -> np.ndarray:
        entity_ids = self.entity_ids
        relation_ids = self.relation_ids
        if head not in entity_ids or relation not in relation_ids:
            return np.full(len(self.entities), np.inf)
        translated = self.entity_vectors[entity_ids[head]] + self.relation_vectors[relation_ids[relation]]
        return np.abs(self.entity_vectors - translated).sum(axis=1)

    def predict_tails(
        self,
        head: str,
        relation: str,
        known_triples: set[Triple] | None = None,
        limit: int = 5,
    ) -> list[tuple[str, float]]:
        distances = self.score_tails(head, relation)
        known = known_triples or set()
        head_id = self.entity_ids.get(head)
        for index, candidate in enumerate(self.entities):
            if head_id is not None and (head, relation, candidate) in known:
                distances[index] = np.inf
        order = np.argsort(distances)
        return [
            (self.entities[index], float(1.0 / (1.0 + distances[index])))
            for index in order[:limit]
            if np.isfinite(distances[index])
        ]

    def similar_entities(self, entity: str, limit: int = 5) -> list[tuple[str, float]]:
        entity_id = self.entity_ids.get(entity)
        if entity_id is None:
            return []
        vectors = self.entity_vectors
        norms = np.maximum(np.linalg.norm(vectors, axis=1), 1e-12)
        similarities = vectors @ vectors[entity_id] / (norms * norms[entity_id])
        similarities[entity_id] = -np.inf
        order = np.argsort(-similarities)[:limit]
        return [(self.entities[index], float(similarities[index])) for index in order]

    def filtered_rank(self, triple: Triple, all_true: set[Triple], predict_head: bool) -> int:
        head, relation, tail = triple
        if predict_head:
            reverse_distances = np.abs(
                self.entity_vectors
                + self.relation_vectors[self.relation_ids[relation]]
                - self.entity_vectors[self.entity_ids[tail]]
            ).sum(axis=1)
            target = self.entity_ids[head]
            for candidate in self.entities:
                if candidate != head and (candidate, relation, tail) in all_true:
                    reverse_distances[self.entity_ids[candidate]] = np.inf
        else:
            reverse_distances = self.score_tails(head, relation)
            target = self.entity_ids[tail]
            for candidate in self.entities:
                if candidate != tail and (head, relation, candidate) in all_true:
                    reverse_distances[self.entity_ids[candidate]] = np.inf
        return int(1 + np.count_nonzero(reverse_distances < reverse_distances[target]))

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(
            path,
            entities=np.asarray(self.entities, dtype=np.str_),
            relations=np.asarray(self.relations, dtype=np.str_),
            entity_vectors=self.entity_vectors,
            relation_vectors=self.relation_vectors,
        )

    @classmethod
    def load(cls, path: Path) -> "TransEModel":
        with np.load(path, allow_pickle=False) as checkpoint:
            return cls(
                checkpoint["entities"].tolist(),
                checkpoint["relations"].tolist(),
                checkpoint["entity_vectors"],
                checkpoint["relation_vectors"],
            )