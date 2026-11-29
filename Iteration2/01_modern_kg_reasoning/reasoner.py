from __future__ import annotations

import sys
import re
from pathlib import Path
from urllib.parse import unquote

from rdflib import Graph, Literal, RDF, RDFS, URIRef

PHASE2_DIR = Path(__file__).resolve().parents[1]
MODULE_DIR = Path(__file__).resolve().parent
for directory in (PHASE2_DIR, MODULE_DIR):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

from embedding_model import TransEModel, Triple, graph_to_triples
from kg_assets.kg_loader import KnowledgeGraph, load_knowledge_graph


def node_label(graph: Graph, node: URIRef | Literal) -> str:
    if isinstance(node, Literal):
        return str(node)
    label = graph.value(node, RDFS.label)
    if label is not None:
        return str(label)
    return unquote(str(node).rstrip("/").rsplit("/", 1)[-1]).replace("-", " ")


class HybridReasoner:
    def __init__(self, knowledge_graph: KnowledgeGraph, model: TransEModel) -> None:
        self.knowledge_graph = knowledge_graph
        self.model = model
        self.explicit = set(knowledge_graph.explicit)
        self.inferred = set(knowledge_graph.inferred)
        self.known_uri_triples = set(graph_to_triples(knowledge_graph.closure))

    @classmethod
    def from_graph(cls, checkpoint: Path | None = None, epochs: int = 20) -> "HybridReasoner":
        knowledge_graph = load_knowledge_graph()
        if checkpoint is not None and checkpoint.exists():
            model = TransEModel.load(checkpoint)
        else:
            model = TransEModel.train(graph_to_triples(knowledge_graph.instances), epochs=epochs)
        return cls(knowledge_graph, model)

    def classify(self, triple: tuple[URIRef, URIRef, URIRef | Literal]) -> str | None:
        if triple in self.explicit:
            return "[EXPLICIT FACT]"
        if triple in self.inferred:
            return "[SYMBOLICALLY INFERRED]"
        return None

    def search_entities(self, text: str, limit: int = 6) -> list[tuple[URIRef, float]]:
        terms = set(re.findall(r"[a-z0-9]+", text.casefold()))
        terms.update(term[:-1] for term in tuple(terms) if len(term) > 4 and term.endswith("s"))
        resources = {
            term
            for triple in self.knowledge_graph.instances
            for term in (triple[0], triple[2])
            if isinstance(term, URIRef)
        }
        matches: list[tuple[URIRef, float]] = []
        for resource in resources:
            fragments = [node_label(self.knowledge_graph.closure, resource)]
            fragments.extend(str(value) for value in self.knowledge_graph.closure.objects(resource, RDFS.label))
            fragments.extend(str(value) for value in self.knowledge_graph.closure.objects(resource, URIRef("https://w3id.org/skycause/ntsbId")))
            haystack = set(re.findall(r"[a-z0-9]+", " ".join(fragments).casefold()))
            score = float(len(terms & haystack))
            if score:
                matches.append((resource, score))
        matches.sort(key=lambda item: (-item[1], str(item[0])))
        return matches[:limit]

    def predict_tails(self, subject: URIRef, predicate: URIRef, limit: int = 5) -> list[dict[str, str | float]]:
        predictions = self.model.predict_tails(
            str(subject), str(predicate), self.known_uri_triples, limit=limit
        )
        return [
            {
                "subject": str(subject),
                "predicate": str(predicate),
                "object": candidate,
                "score": score,
                "label": node_label(self.knowledge_graph.closure, URIRef(candidate)),
                "provenance": f"[EMBEDDING PREDICTION (Score: {score:.2f})]",
            }
            for candidate, score in predictions
        ]

    def similar_entities(self, entity: URIRef, limit: int = 5) -> list[dict[str, str | float]]:
        return [
            {"uri": uri, "label": node_label(self.knowledge_graph.closure, URIRef(uri)), "score": score}
            for uri, score in self.model.similar_entities(str(entity), limit)
        ]

    def render_triple(self, triple: tuple[URIRef, URIRef, URIRef | Literal]) -> str:
        subject, predicate, obj = triple
        return f"{subject.n3()} {predicate.n3()} {obj.n3()} ."


def load_reasoner(checkpoint: Path | None = None, epochs: int = 20) -> HybridReasoner:
    return HybridReasoner.from_graph(checkpoint=checkpoint, epochs=epochs)