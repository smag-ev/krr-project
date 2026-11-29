from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
for directory in (ROOT, ROOT / "02_kg_grounded_llm", ROOT / "01_modern_kg_reasoning"):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

from kg_assets.kg_loader import load_knowledge_graph
from rag_pipeline import answer_question, backend_name, llm_only_answer
from reasoner import load_reasoner


OUTPUT_DIR = ROOT / "outputs"
CQ_PATH = ROOT / "kg_assets" / "source" / "CQ_mapping.csv"
SELECTED_CQS = ("CQ01", "CQ02", "CQ03", "CQ04", "CQ05", "CQ06", "CQ09", "CQ12", "CQ13", "CQ15")
REQUIRED_COLUMNS = (
    "CQ / Question",
    "Expected Answer",
    "LLM Only",
    "KG-Grounded",
    "Correct? (A / B)",
    "Evidence Available? (A / B)",
)


def expected_answer(cq: dict[str, str], knowledge_graph: Any) -> str:
    query_path = ROOT / "kg_assets" / "sparql" / cq.get("QueryFile", "")
    if not query_path.exists():
        return "No matching Iteration 1 SPARQL query was copied."
    try:
        result = knowledge_graph.closure.query(query_path.read_text(encoding="utf-8"))
        if result.type == "CONSTRUCT":
            rows = sorted(f"{subject.n3()} {predicate.n3()} {obj.n3()}" for subject, predicate, obj in result.graph)
        else:
            rows = [" | ".join("" if value is None else str(value) for value in row) for row in result]
        if not rows:
            return "No matching results in the current SkyCause graph."
        return f"{len(rows)} query result(s); sample: " + "; ".join(rows[:3])
    except Exception as error:
        return f"Query `{cq.get('QueryFile', '')}` could not execute: {error}"


def _correctness(answer: str, expected: str, configured_backend: str) -> str:
    if configured_backend == "offline" or answer.startswith("LLM-only answer unavailable:"):
        return "N/A"
    expected_terms = {
        token.casefold().strip(".,;:()[]{}<>\"'")
        for token in expected.replace("|", " ").split()
        if len(token.strip(".,;:()[]{}<>\"'")) > 3
    }
    if not expected_terms:
        return "N/A"
    answer_text = answer.casefold()
    matched = sum(term in answer_text for term in expected_terms)
    return "Yes" if matched / len(expected_terms) >= 0.3 else "No"


def write_explainability_examples(reasoner: Any) -> None:
    prompts = (
        "For NTSB event ANC18LA058, what aircraft, weather, flight phase, cause and report evidence are recorded?",
        "Which other accidents share a reviewed cause category with NTSB event ANC18LA058?",
        "Which report documents NTSB event ANC18LA058 and what is its probable cause?",
    )
    sections = ["# Explainability and Provenance Traces", ""]
    for index, question in enumerate(prompts, start=1):
        trace = answer_question(question, reasoner, include_predictions=True)
        sections.extend(
            [
                f"## Example {index}: {question}",
                "",
                "### Explicit Knowledge",
                *([f"- [EXPLICIT FACT] `{item['triple']}`" for item in trace["explicit_knowledge"][:8]] or ["- No explicit triples retrieved."]),
                "",
                "### Inferred Knowledge",
                *([f"- [SYMBOLICALLY INFERRED] `{item['triple']}`" for item in trace["inferred_knowledge"][:8]] or ["- No rule-derived triples retrieved."]),
                "",
                "### Predicted Links (Hypotheses Only)",
                *([
                    f"- [EMBEDDING PREDICTION (Score: {item['score']:.2f})] `{item['subject']} {item['predicate']} {item['object']}` (not asserted as fact)."
                    for item in trace["predicted_knowledge"][:5]
                ] or ["- No embedding predictions retrieved."]),
                "",
                "### Generated Natural Language Answer",
                trace["generated_answer"],
                "",
                "### SPARQL",
                "```sparql",
                trace["sparql_query"],
                "```",
                "",
            ]
        )
    (OUTPUT_DIR / "explainability_3_examples.md").write_text("\n".join(sections), encoding="utf-8")


def run_benchmark(temperature: float = 0.0) -> list[dict[str, str]]:
    with CQ_PATH.open(encoding="utf-8-sig", newline="") as source:
        all_questions = {row["CQ_ID"]: row for row in csv.DictReader(source)}
    selected = [all_questions[cq_id] for cq_id in SELECTED_CQS if cq_id in all_questions]
    knowledge_graph = load_knowledge_graph()
    checkpoint = OUTPUT_DIR / "skycause_transe.npz"
    reasoner = load_reasoner(checkpoint if checkpoint.exists() else None)
    configured_backend = backend_name()
    rows = []

    for cq in selected:
        question = cq["CompetencyQuestion"]
        expected = expected_answer(cq, knowledge_graph)
        llm_answer = llm_only_answer(question, temperature=temperature)
        grounded = answer_question(question, reasoner, include_predictions=True, temperature=temperature)
        grounded_answer = grounded["generated_answer"]
        correct_a = _correctness(llm_answer, expected, configured_backend)
        correct_b = _correctness(grounded_answer, expected, configured_backend)
        has_evidence = bool(grounded["explicit_knowledge"] or grounded["inferred_knowledge"])
        rows.append(
            {
                "CQ / Question": f"{cq['CQ_ID']}: {question}",
                "Expected Answer": expected,
                "LLM Only": llm_answer,
                "KG-Grounded": grounded_answer,
                "Correct? (A / B)": f"{correct_a} / {correct_b}",
                "Evidence Available? (A / B)": f"No / {'Yes' if has_evidence else 'No'}",
            }
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with (OUTPUT_DIR / "cq_evaluation_table.csv").open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    markdown = ["# LLM-Only vs. KG-Grounded CQ Benchmark", "", f"Backend: `{configured_backend}` | temperature: `{temperature}`", ""]
    markdown.append("| " + " | ".join(REQUIRED_COLUMNS) + " |")
    markdown.append("| " + " | ".join("---" for _ in REQUIRED_COLUMNS) + " |")
    for row in rows:
        markdown.append("| " + " | ".join(row[column].replace("|", "\\|").replace("\n", " ") for column in REQUIRED_COLUMNS) + " |")
    (OUTPUT_DIR / "cq_evaluation_table.md").write_text("\n".join(markdown) + "\n", encoding="utf-8")
    write_explainability_examples(reasoner)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark 10 original SkyCause competency questions.")
    parser.add_argument("--temperature", type=float, default=0.0)
    args = parser.parse_args()
    rows = run_benchmark(temperature=args.temperature)
    print(json.dumps({"questions": len(rows), "backend": backend_name(), "outputs": str(OUTPUT_DIR)}, indent=2))


if __name__ == "__main__":
    main()