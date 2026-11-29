from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Dataset, Graph, Namespace, RDF, URIRef


ASSET_DIR = Path(__file__).resolve().parent
SOURCE_DIR = ASSET_DIR / "source"
SCHEMA_PATH = SOURCE_DIR / "skycause_schema.ttl"
DATA_PATH = SOURCE_DIR / "skycause_data.ttl"
BASE = Namespace("https://w3id.org/skycause/")
EXPLICIT_GRAPH = URIRef("https://w3id.org/skycause/graph/explicit")
INFERRED_GRAPH = URIRef("https://w3id.org/skycause/graph/inferred")


@dataclass
class KnowledgeGraph:
    explicit: Graph
    inferred: Graph
    closure: Graph
    instances: Graph

    def provenance_dataset(self) -> Dataset:
        dataset = Dataset()
        for triple in self.explicit:
            dataset.graph(EXPLICIT_GRAPH).add(triple)
        for triple in self.inferred:
            dataset.graph(INFERRED_GRAPH).add(triple)
        return dataset


def load_knowledge_graph(
    schema_path: Path = SCHEMA_PATH,
    data_path: Path = DATA_PATH,
    materialize: bool = True,
) -> KnowledgeGraph:
    schema = Graph().parse(schema_path, format="turtle")
    instances = Graph().parse(data_path, format="turtle")
    explicit = Graph()
    for source in (schema, instances):
        for triple in source:
            explicit.add(triple)

    closure = Graph()
    for prefix, namespace in explicit.namespaces():
        closure.bind(prefix, namespace)
    for triple in explicit:
        closure.add(triple)

    if materialize:
        DeductiveClosure(OWLRL_Semantics).expand(closure)

    explicit_triples = set(explicit)
    inferred = Graph()
    for prefix, namespace in closure.namespaces():
        inferred.bind(prefix, namespace)
    for triple in set(closure) - explicit_triples:
        inferred.add(triple)

    return KnowledgeGraph(explicit, inferred, closure, instances)


def graph_summary(knowledge_graph: KnowledgeGraph) -> dict[str, int]:
    named_classes = {
        subject
        for subject in knowledge_graph.explicit.subjects(RDF.type, URIRef("http://www.w3.org/2002/07/owl#Class"))
        if isinstance(subject, URIRef)
    }
    return {
        "explicit_triples": len(knowledge_graph.explicit),
        "instance_triples": len(knowledge_graph.instances),
        "inferred_triples": len(knowledge_graph.inferred),
        "closure_triples": len(knowledge_graph.closure),
        "named_ontology_classes": len(named_classes),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Load SkyCause and materialize OWL 2 RL inferences.")
    parser.add_argument("--output-dir", type=Path, default=ASSET_DIR.parent / "outputs")
    args = parser.parse_args()

    knowledge_graph = load_knowledge_graph()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    knowledge_graph.provenance_dataset().serialize(
        destination=args.output_dir / "skycause_provenance.trig",
        format="trig",
    )
    (args.output_dir / "kg_summary.json").write_text(
        json.dumps(graph_summary(knowledge_graph), indent=2), encoding="utf-8"
    )
    print(json.dumps(graph_summary(knowledge_graph), indent=2))


if __name__ == "__main__":
    main()