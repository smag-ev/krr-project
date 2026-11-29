from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from rdflib import Literal, RDF, URIRef

PHASE2_DIR = Path(__file__).resolve().parents[1]
for directory in (PHASE2_DIR, PHASE2_DIR / "01_modern_kg_reasoning"):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

from kg_assets.kg_loader import BASE, load_knowledge_graph
from reasoner import HybridReasoner, load_reasoner, node_label


STOP_WORDS = {
    "a", "about", "and", "are", "at", "by", "for", "from", "how", "in", "is", "of", "on", "or",
    "the", "to", "what", "which", "with", "this", "that", "other", "each", "given", "specified",
    "root", "cause", "causes", "accident", "accidents", "landing", "imc", "weather", "precaution",
    "precautions", "sourced", "occur", "occurred", "apply", "phase", "flight",
}
PREDICATE_HINTS = {
    "cause": (BASE.hasRootCause, BASE.hasCauseCategory, BASE.accidentCategory),
    "category": (BASE.accidentCategory, BASE.hasCauseCategory),
    "precaution": (BASE.suggestsPrecaution, BASE.hasPrecaution),
    "report": (BASE.documentedIn, BASE.reportSourceUrl, BASE.sourceReportText),
    "finding": (BASE.hasFactor, BASE.findingText),
    "aircraft": (BASE.hasAircraft, BASE.make, BASE.model),
    "weather": (BASE.hasWeather, BASE.weatherCode),
    "phase": (BASE.hasFlightPhase, BASE.phaseName),
    "landing": (BASE.hasFlightPhase, BASE.hasWeather, BASE.hasRootCause),
    "fatal": (BASE.fatalityCount, BASE.hasRootCause, BASE.hasCauseCategory),
    "accident": (BASE.relatedTo, BASE.hasRootCause, BASE.hasFlightPhase),
}


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(PHASE2_DIR / ".env")


def backend_name() -> str:
    _load_dotenv()
    configured = os.getenv("LLM_BACKEND", "").strip().casefold()
    if configured == "openai":
        return "openai" if os.getenv("OPENAI_API_KEY") else "offline"
    if configured == "gemini":
        return "gemini" if os.getenv("GEMINI_API_KEY") else "offline"
    if configured == "ollama":
        return "ollama" if os.getenv("OLLAMA_MODEL") else "offline"
    if configured == "offline":
        return configured
    if configured:
        return "offline"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    if os.getenv("GEMINI_API_KEY"):
        return "gemini"
    if os.getenv("OLLAMA_MODEL"):
        return "ollama"
    return "offline"


def _chat_completion(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
    _load_dotenv()
    import requests

    backend = backend_name()
    if backend == "openai":
        api_key = os.getenv("OPENAI_API_KEY", "")
        response = requests.post(
            os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1/chat/completions"),
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                "temperature": temperature,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            timeout=90,
        )
        response.raise_for_status()
        return str(response.json()["choices"][0]["message"]["content"]).strip()
    if backend == "gemini":
        api_key = os.getenv("GEMINI_API_KEY", "")
        model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": api_key},
            json={
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"parts": [{"text": user_prompt}]}],
                "generationConfig": {"temperature": temperature},
            },
            timeout=90,
        )
        response.raise_for_status()
        return str(response.json()["candidates"][0]["content"]["parts"][0]["text"]).strip()
    if backend == "ollama":
        response = requests.post(
            os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat"),
            json={
                "model": os.getenv("OLLAMA_MODEL", "llama3.1"),
                "stream": False,
                "options": {"temperature": temperature},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            timeout=120,
        )
        response.raise_for_status()
        return str(response.json()["message"]["content"]).strip()
    raise RuntimeError("No LLM backend is configured. Set LLM_BACKEND and its credentials/model.")


def llm_only_answer(question: str, temperature: float = 0.0) -> str:
    if backend_name() == "offline":
        return "LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline."
    return _chat_completion(
        "Answer the user's question using only your pretrained knowledge. Do not claim to have queried SkyCause or its data. State uncertainty clearly.",
        question,
        temperature,
    )


def _tokens(text: str) -> list[str]:
    return [word.casefold().strip(".,?!:;()[]{}\"'") for word in text.split()]


def link_entities(reasoner: HybridReasoner, question: str) -> list[tuple[URIRef, float]]:
    event_ids = re.findall(r"\b[A-Z]{3}\d{2}[A-Z]{2}\d{3}\b", question.upper())
    if event_ids:
        linked: list[tuple[URIRef, float]] = []
        for event_id in event_ids:
            linked.extend(
                (subject, 100.0)
                for subject in reasoner.knowledge_graph.instances.subjects(BASE.ntsbId, Literal(event_id))
                if isinstance(subject, URIRef)
            )
        if linked:
            return linked[:6]

    terms = list(dict.fromkeys(term for term in _tokens(question) if len(term) > 1 and term not in STOP_WORDS))
    query = " ".join(terms)
    matches = reasoner.search_entities(query)
    if not terms:
        return []
    distinctive_id = any(len(term) >= 8 and any(character.isdigit() for character in term) for term in terms)
    minimum_score = 1.0 if len(terms) == 1 or distinctive_id else 2.0
    return [(entity, score) for entity, score in matches if score >= minimum_score]


def infer_intent(question: str) -> tuple[str, tuple[URIRef, ...]]:
    lowered = question.casefold()
    predicates: list[URIRef] = []
    for hint, relations in PREDICATE_HINTS.items():
        if hint in lowered:
            predicates.extend(relations)
    if "shared" in lowered or "similar" in lowered:
        predicates.extend((BASE.relatedTo, BASE.hasCauseCategory, BASE.accidentCategory))
    if not predicates:
        predicates.extend((BASE.ntsbId, BASE.eventDate, BASE.hasRootCause, BASE.hasWeather, BASE.hasFlightPhase))
    unique = tuple(dict.fromkeys(predicates))
    return "entity_lookup" if unique else "general_lookup", unique


def build_sparql_query(entities: list[tuple[URIRef, float]], question: str, predicates: tuple[URIRef, ...]) -> str:
    if entities:
        values = " ".join(entity.n3() for entity, _ in entities)
        filter_clause = ""
        if predicates:
            filter_clause = " FILTER (?p IN (" + ", ".join(predicate.n3() for predicate in predicates) + "))"
        return (
            "PREFIX sc: <https://w3id.org/skycause/>\n"
            "CONSTRUCT { ?s ?p ?o } WHERE {\n"
            "  {\n"
            f"    VALUES ?s {{ {values} }}\n"
            f"    ?s ?p ?o .{filter_clause}\n"
            "  } UNION {\n"
            f"    VALUES ?o {{ {values} }}\n"
            f"    ?s ?p ?o .{filter_clause}\n"
            "  }\n"
            "}\nLIMIT 500"
        )

    lowered = question.casefold()
    if "landing" in lowered and "imc" in lowered:
        return """PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT {
    ?acc ?p ?o . ?root ?rp ?ro . ?category ?cp ?co . ?precaution ?pp ?po
}
WHERE {
    ?acc a sc:Accident ; sc:hasFlightPhase <https://w3id.org/skycause/flight-phase/landing> ;
             sc:hasWeather <https://w3id.org/skycause/weather/imc> ; ?p ?o .
    FILTER (?p IN (sc:ntsbId, sc:eventDate, sc:hasFlightPhase, sc:hasWeather, sc:hasRootCause, sc:documentedIn))
    OPTIONAL { ?acc sc:hasRootCause ?root . ?root ?rp ?ro }
    OPTIONAL { ?root sc:hasCauseCategory ?category . ?category ?cp ?co }
    OPTIONAL { ?category sc:hasPrecaution ?precaution . ?precaution ?pp ?po }
}
LIMIT 500"""

    if "human" in lowered and "categor" in lowered:
        return """PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?category a sc:HumanFactorCategory . ?root sc:hasCauseCategory ?category . ?root sc:probableCauseText ?causeText }
WHERE {
    ?category a sc:HumanFactorCategory .
    OPTIONAL { ?root sc:hasCauseCategory ?category ; sc:probableCauseText ?causeText }
}
LIMIT 500"""

        if "fatal" in lowered and "categor" in lowered:
                return """PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?acc sc:fatalityCount ?fatalities ; sc:hasRootCause ?root . ?root sc:hasCauseCategory ?category . ?category a sc:CauseCategory }
WHERE {
    ?acc a sc:Accident ; sc:fatalityCount ?fatalities ; sc:hasRootCause ?root .
    ?root sc:hasCauseCategory ?category . ?category a sc:CauseCategory
}
LIMIT 500"""

        if "flight phase" in lowered and ("how many" in lowered or "each" in lowered):
                return """PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?acc sc:hasFlightPhase ?phase . ?phase sc:phaseName ?phaseName }
WHERE { ?acc a sc:Accident ; sc:hasFlightPhase ?phase . ?phase sc:phaseName ?phaseName }
LIMIT 500"""

    if "precaution" in lowered or "precautions" in lowered:
        return """PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?acc ?p ?o . ?category ?cp ?co . ?precaution ?pp ?po }
WHERE {
    ?acc a sc:Accident ; sc:suggestsPrecaution ?precaution ; sc:accidentCategory ?category ; ?p ?o .
    FILTER (?p IN (sc:ntsbId, sc:hasRootCause, sc:accidentCategory, sc:suggestsPrecaution))
    ?category ?cp ?co . ?precaution ?pp ?po
}
LIMIT 500"""

    if "finding" in lowered:
        return """PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?acc ?p ?o . ?factor ?fp ?fo . ?report ?rp ?ro }
WHERE {
    ?acc a sc:Accident ; sc:hasFactor ?factor ; sc:documentedIn ?report ; ?p ?o .
    FILTER (?p IN (sc:ntsbId, sc:hasFactor, sc:documentedIn))
    ?factor ?fp ?fo . ?report ?rp ?ro
}
LIMIT 500"""

    if "report" in lowered and ("probable" in lowered or "source" in lowered or "url" in lowered):
        return """PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?acc ?p ?o . ?root ?rp ?ro . ?report ?dp ?do }
WHERE {
    ?acc a sc:Accident ; sc:hasRootCause ?root ; sc:documentedIn ?report ; ?p ?o .
    FILTER (?p IN (sc:ntsbId, sc:hasRootCause, sc:documentedIn))
    ?root ?rp ?ro . ?report ?dp ?do
}
LIMIT 500"""

    return (
        "CONSTRUCT { ?s ?p ?o } WHERE { ?s ?p ?o . "
        "FILTER (?s = <urn:skycause:no-linked-entity>) }\nLIMIT 500"
    )


def retrieve_subgraph(
    reasoner: HybridReasoner,
    question: str,
    entities: list[tuple[URIRef, float]],
    predicates: tuple[URIRef, ...],
) -> Graph:
    query = build_sparql_query(entities, question, predicates)
    retrieved = reasoner.knowledge_graph.closure.query(query)
    return retrieved.graph


def _records(
    reasoner: HybridReasoner,
    triples: set[tuple[Any, Any, Any]],
    provenance: str,
) -> list[dict[str, str]]:
    return [
        {
            "subject": str(subject),
            "predicate": str(predicate),
            "object": str(obj),
            "triple": reasoner.render_triple((subject, predicate, obj)),
            "provenance": provenance,
        }
        for subject, predicate, obj in sorted(triples, key=lambda row: tuple(map(str, row)))
    ]


def _offline_grounded_answer(question: str, evidence: list[dict[str, str]], reasoner: HybridReasoner) -> str:
    if not evidence:
        return "The SkyCause Knowledge Graph lacks sufficient evidence to answer this question."
    graph = reasoner.knowledge_graph.closure
    sentences = []
    for record in evidence[:8]:
        subject = URIRef(record["subject"])
        predicate = URIRef(record["predicate"])
        obj = URIRef(record["object"]) if record["object"].startswith(("http://", "https://")) else Literal(record["object"])
        sentences.append(
            f"{node_label(graph, subject)}: {node_label(graph, predicate)} {node_label(graph, obj)}."
        )
    return f"SkyCause evidence for '{question}': " + " ".join(sentences)


def answer_question(
    question: str,
    reasoner: HybridReasoner | None = None,
    include_predictions: bool = True,
    temperature: float = 0.0,
) -> dict[str, Any]:
    if reasoner is None:
        checkpoint = PHASE2_DIR / "outputs" / "skycause_transe.npz"
        reasoner = load_reasoner(checkpoint if checkpoint.exists() else None)
    entities = link_entities(reasoner, question)
    intent, predicates = infer_intent(question)
    query = build_sparql_query(entities, question, predicates)
    retrieved = retrieve_subgraph(reasoner, question, entities, predicates)
    retrieved_triples = set(retrieved)
    explicit_triples = retrieved_triples & reasoner.explicit
    inferred_triples = (retrieved_triples & reasoner.inferred) - explicit_triples

    predictions: list[dict[str, str | float]] = []
    if include_predictions and entities:
        subject = entities[0][0]
        candidate_predicates = [predicate for predicate in predicates if str(predicate) in reasoner.model.relation_ids]
        if candidate_predicates:
            predictions = reasoner.predict_tails(subject, candidate_predicates[0], limit=3)

    explicit_records = _records(reasoner, explicit_triples, "[EXPLICIT FACT]")
    inferred_records = _records(reasoner, inferred_triples, "[SYMBOLICALLY INFERRED]")
    enough_evidence = bool(explicit_records or inferred_records)
    if not enough_evidence:
        answer = "The SkyCause Knowledge Graph lacks sufficient evidence to answer this question."
    elif backend_name() == "offline":
        answer = _offline_grounded_answer(question, explicit_records + inferred_records, reasoner)
    else:
        evidence = {
            "explicit": explicit_records,
            "inferred": inferred_records,
            "predicted_only_not_facts": predictions,
        }
        prompt = (
            f"Question: {question}\n\nRetrieved evidence (JSON):\n{json.dumps(evidence, ensure_ascii=True)}\n\n"
            "Answer only from explicit or inferred evidence. Never present predicted links as established facts. "
            "If evidence is insufficient, say so. Keep claims traceable to the supplied triples."
        )
        answer = _chat_completion(
            "You are a cautious SkyCause KG-grounded assistant. Treat supplied predictions as hypotheses only; never use them as evidence.",
            prompt,
            temperature,
        )

    return {
        "question": question,
        "intent": intent,
        "linked_entities": [{"uri": str(entity), "score": score} for entity, score in entities],
        "sparql_query": query,
        "explicit_knowledge": explicit_records,
        "inferred_knowledge": inferred_records,
        "predicted_knowledge": predictions,
        "generated_answer": answer,
        "llm_backend": backend_name(),
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Ask a provenance-aware question of the SkyCause graph.")
    parser.add_argument("question", nargs="+", help="Natural-language question")
    parser.add_argument("--no-predictions", action="store_true")
    args = parser.parse_args()
    result = answer_question(" ".join(args.question), include_predictions=not args.no_predictions)
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()