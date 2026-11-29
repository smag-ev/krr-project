from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from rdflib import Graph, Literal, OWL, RDF, RDFS, URIRef


WORKSPACE = Path(__file__).resolve().parents[2]
PHASE2 = WORKSPACE / "phase2"
ITERATION1 = (
    WORKSPACE
    / "AI3001_Iteration1_SkyCause"
    / "AI3001_Iteration1_SkyCause"
    / "AI3001_Iteration1_SkyCause"
)
REPORT_DIR = PHASE2 / "report"
OUTPUT_DIR = PHASE2 / "outputs"
ASSET_DIR = PHASE2 / "kg_assets"
BASE = "https://w3id.org/skycause/"
if str(PHASE2) not in sys.path:
    sys.path.insert(0, str(PHASE2))
QUERY_FILES = (
    "Q01_accident_list.rq",
    "Q02_landing_imc_multihop_filter.rq",
    "Q03_report_evidence_optional.rq",
    "Q05_top_fatal_cause_categories.rq",
    "Q06_shared_category_accidents.rq",
    "Q07_inferred_inverse_union.rq",
    "Q08_cause_to_precaution_path.rq",
    "Q11_accidents_by_phase.rq",
    "Q12_inferred_human_factor_categories.rq",
    "Q15_inferred_defined_classes.rq",
    "Q16_inferred_accident_precautions.rq",
)


def local_name(term: URIRef) -> str:
    return str(term).rstrip("/#").rsplit("/", 1)[-1].rsplit("#", 1)[-1]


def shorten(value: Any, maximum: int = 260) -> str:
    text = str(value).replace("\r", " ").replace("\n", " ")
    return text if len(text) <= maximum else text[: maximum - 3].rstrip() + "..."


def md_cell(value: Any) -> str:
    return shorten(value, 500).replace("|", "\\|").replace("\n", " ")


def table_markdown(headers: list[str], rows: list[list[Any]]) -> list[str]:
    lines = ["| " + " | ".join(md_cell(value) for value in headers) + " |"]
    lines.append("| " + " | ".join("---" for _ in headers) + " |")
    lines.extend("| " + " | ".join(md_cell(value) for value in row) + " |" for row in rows)
    return lines


def load_questions() -> list[dict[str, str]]:
    path = ASSET_DIR / "source" / "CQ_mapping.csv"
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def query_result_rows(query_result: Any, limit: int = 6) -> tuple[int, list[list[str]], list[str]]:
    if query_result.type == "CONSTRUCT":
        triples = sorted(
            ([subject.n3(), predicate.n3(), obj.n3()] for subject, predicate, obj in query_result.graph),
            key=lambda row: tuple(row),
        )
        return len(triples), [row[:3] for row in triples[:limit]], ["Subject", "Predicate", "Object"]
    if query_result.type == "ASK":
        return 1, [[str(bool(query_result))]], ["ASK result"]
    names = [str(variable) for variable in query_result.vars or []]
    rows = [[shorten(value if value is not None else "", 260) for value in row] for row in query_result]
    return len(rows), rows[:limit], names


def build_query_sections(knowledge_graph: Any) -> list[str]:
    lines = [
        "## SPARQL Query Outputs",
        "",
        "The following queries were executed locally against the loaded SkyCause OWL 2 RL closure. Counts and sample rows below are runtime results, not copied from the CQ mapping's expected-row-count column. Long literal values are shortened for report readability.",
        "",
    ]
    for filename in QUERY_FILES:
        query_path = ASSET_DIR / "sparql" / filename
        query_text = query_path.read_text(encoding="utf-8-sig")
        result = knowledge_graph.closure.query(query_text)
        count, rows, headers = query_result_rows(result)
        lines.extend(
            [
                f"### `{filename}`",
                "",
                "```sparql",
                query_text.strip(),
                "```",
                "",
                f"**Actual result:** {count} row(s)/triple(s). Sample of up to {len(rows)} returned result(s):",
                "",
            ]
        )
        if rows:
            lines.extend(table_markdown(headers, rows))
        else:
            lines.append("No rows returned.")
        lines.append("")
    return lines


def build_markdown() -> str:
    from kg_assets.kg_loader import graph_summary, load_knowledge_graph

    knowledge_graph = load_knowledge_graph()
    summary_path = OUTPUT_DIR / "kg_summary.json"
    stats = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else graph_summary(knowledge_graph)
    metrics = json.loads((OUTPUT_DIR / "reasoning_metrics.json").read_text(encoding="utf-8"))
    reasoning_examples = (OUTPUT_DIR / "reasoning_examples.md").read_text(encoding="utf-8").strip()
    evaluation_path = OUTPUT_DIR / "cq_evaluation_table.csv"
    with evaluation_path.open(encoding="utf-8-sig", newline="") as source:
        evaluation_rows = list(csv.DictReader(source))
    evaluation_headers = list(evaluation_rows[0]) if evaluation_rows else [
        "CQ / Question", "Expected Answer", "LLM Only", "KG-Grounded", "Correct? (A / B)", "Evidence Available? (A / B)"
    ]
    questions = load_questions()

    classes = sorted(local_name(term) for term in knowledge_graph.explicit.subjects(RDF.type, OWL.Class) if isinstance(term, URIRef))
    object_properties = sorted(
        local_name(term) for term in knowledge_graph.explicit.subjects(RDF.type, OWL.ObjectProperty) if isinstance(term, URIRef)
    )
    datatype_properties = sorted(
        local_name(term) for term in knowledge_graph.explicit.subjects(RDF.type, OWL.DatatypeProperty) if isinstance(term, URIRef)
    )
    backend_line = next((line for line in (OUTPUT_DIR / "cq_evaluation_table.md").read_text(encoding="utf-8").splitlines() if line.startswith("Backend:")), "Backend: unknown")
    backend = backend_line.split("`", 2)[1] if "`" in backend_line else "unknown"
    correct_a = sum(row["Correct? (A / B)"].split(" / ")[0].strip().casefold() == "yes" for row in evaluation_rows)
    correct_b = sum(row["Correct? (A / B)"].split(" / ")[-1].strip().casefold() == "yes" for row in evaluation_rows)
    assessed_a = sum(row["Correct? (A / B)"].split(" / ")[0].strip().casefold() in {"yes", "no"} for row in evaluation_rows)
    assessed_b = sum(row["Correct? (A / B)"].split(" / ")[-1].strip().casefold() in {"yes", "no"} for row in evaluation_rows)
    evidence_a = sum(row["Evidence Available? (A / B)"].split(" / ")[0].strip().casefold() == "yes" for row in evaluation_rows)
    evidence_b = sum(row["Evidence Available? (A / B)"].split(" / ")[-1].strip().casefold() == "yes" for row in evaluation_rows)

    lines: list[str] = [
        "# SkyCause",
        "## AI-3001 | Knowledge Representation & Reasoning",
        "### Consolidated Iteration 1 + Iteration 2 Report",
        "",
        "**Course instructor:** Ms. Mehreen Javaid  ",
        "**Project:** SkyCause aviation-safety knowledge-grounded reasoning  ",
        "**Submission deadline:** Sunday, 29 November 2026, 11:55 PM (PKT)",
        "",
        "| Submission metadata | Complete before submission |",
        "|---|---|",
        "| Team members (names / Roll IDs / GitHub usernames) | Muhammad Aun / 24i-0003 / [GitHub username]; Muhammad Bin Shahid / 24i-2517 / [GitHub username]; Maaz Sher / 24i-0083 / [GitHub username] |",
        "| Shared GitHub repository URL | [Insert repository URL and ensure instructor access] |",
        "| Final submission commit hash | [Insert the exact commit hash after final review] |",
        "| 3–5 minute demonstration video URL | [Insert externally hosted, accessible recording link] |",
        "",
        "<!-- PAGEBREAK -->",
        "## Executive Summary",
        "",
        f"SkyCause represents NTSB aviation accident records as a provenance-aware RDF knowledge graph using the `{BASE}` namespace. The source snapshot has **{stats['instance_triples']:,} instance-data triples** and **{stats['explicit_triples']:,} explicit triples** after combining the ontology schema with instance data. OWL 2 RL materialization adds **{stats['inferred_triples']:,} inferred triples**, producing a **{stats['closure_triples']:,}-triple closure**. The project implements a hybrid symbolic + TransE reasoning path and a SPARQL-grounded application.",
        "",
        f"**Evaluation qualification:** the checked-in benchmark output records backend `{backend}` and was generated offline. A Gemini backend and key are now configured in the ignored `.env`, but its readiness request returned HTTP 403 because this Google project is not eligible for the free tier and billing must be enabled. The current LLM-only column therefore remains unavailable, and KG-grounded text remains the deterministic offline evidence renderer, not an LLM response. A/B correctness and hallucination rates are **not measured**; do not report these tables as a completed live LLM comparison.",
        "",
        "## 1. Problem Statement and Iteration 1 Knowledge Graph Foundation",
        "",
        "### Domain and Problem Statement",
        "",
        "Aviation accident analysis brings together event identifiers, aircraft, operators, weather, flight phase, probable causes, contributing findings, investigation reports, reviewed cause categories, and sourced safety guidance. SkyCause models these relationships so analysts can retrieve record-level evidence and follow multi-hop paths from an accident through its root cause and category to reports or precautions. The graph is an educational decision-support demonstrator; it does not replace NTSB investigation, engineering judgment, or operational aviation guidance.",
        "",
        "### Data Cleaning, Preprocessing, and URI Design",
        "",
        "The Iteration 1 cleaning notes describe a semicolon-delimited NTSB source with 7,462 records and 48 columns. The reproducible builder parses it with Python's CSV module, keeps distinct `ACC` events with non-empty NTSB identifiers and probable-cause text, then selects 120 events using seed 14, reserving up to 20 landing + IMC records and distributing the remainder across available years. Missing operator, phase, or location values are omitted rather than replaced with invented entities. Dates and counts are typed as `xsd:dateTime` and `xsd:integer`; source weather codes remain IMC/VMC. The source years are 2016–2019 and 2022–2023; 2020–2021 are absent.",
        "",
        "The URI base is `https://w3id.org/skycause/`. Accident, aircraft, root-cause, factor, and report URIs include the stable NTSB event ID (for example `accident/ANC18LA058`); shared values use normalized slugs such as `flight-phase/landing`, `weather/imc`, and `location/Bettles-Alaska-United-States`. This preserves readable identifiers while allowing shared phase, weather, and location nodes to connect events.",
        "",
        "Data-quality caveats: IMC does not establish fog or numeric visibility. Most source records are DirectorBrief, not full final reports. The cause-category mapping is an annotation layer and remains subject to team verification; precautions are general sourced FAA guidance, not event-specific recommendations.",
        "",
        "### Ontology Architecture (T-Box and A-Box)",
        "",
        f"The **T-Box** declares {len(classes)} named classes, {len(object_properties)} object properties, and {len(datatype_properties)} datatype properties. The **A-Box** describes accident records and their connected individuals. The category hierarchy has HumanFactorCategory, MechanicalFactorCategory, and EnvironmentalFactorCategory branches; PilotError and MaintenanceError are human-factor subclasses, MechanicalFailure is mechanical, and WeatherRelatedCause is environmental.",
        "",
        "**Classes:** " + ", ".join(f"`{name}`" for name in classes) + ".",
        "",
        "**Object properties:** " + ", ".join(f"`{name}`" for name in object_properties) + ".",
        "",
        "**Datatype properties:** " + ", ".join(f"`{name}`" for name in datatype_properties) + ".",
        "",
        "Reasoning constructs include `rdfs:subClassOf`, four `owl:inverseOf` pairs, `owl:SymmetricProperty` for `relatedTo`, functional properties, domain/range typing, two property chains (`accidentCategory` and `suggestsPrecaution`), equivalent classes (`LandingIMCAccident`, `HumanFactorAccident`), disjointness axioms, and cardinality restrictions. OWL-RL inference is materialized by RDFLib + `owlrl` and recorded in a separate named graph.",
        "",
        "> **Screenshot placeholder:** [INSERT SCREENSHOT: Protégé Ontology Class & Property Hierarchy]",
        "",
        "### Knowledge Graph Statistics",
        "",
        f"| Statistic | Verified value |\n|---|---:|\n| Accident records | 120 |\n| Explicit instance triples | {stats['instance_triples']:,} |\n| Ontology schema triples | {stats['explicit_triples'] - stats['instance_triples']:,} |\n| Combined explicit triples | {stats['explicit_triples']:,} |\n| OWL-RL inferred triples | {stats['inferred_triples']:,} |\n| Closure triples | {stats['closure_triples']:,} |\n| Cause categories marked reviewed | 101 / 120 |\n| Sourced precautions | 5 |",
        "",
        "The graph exceeds the 500 meaningful-triple requirement. Instance counts and schema/data counts are taken from the generated build summary and the phase2 OWL-RL loader summary.",
        "",
        "> **Screenshot placeholder:** [INSERT SCREENSHOT: GraphDB Knowledge Graph Visualization]",
        "",
        "### Competency Questions and CQ-to-KG Mapping",
        "",
    ]
    cq_headers = ["CQ ID", "Competency question", "Type", "Classes", "Properties", "Query file", "Mapped result rows"]
    cq_rows = [
        [row["CQ_ID"], row["CompetencyQuestion"], row["Type"], row["Classes"], row["Properties"], row["QueryFile"], row["ResultRows"]]
        for row in questions
    ]
    lines.extend(table_markdown(cq_headers, cq_rows))
    lines.extend(("", "> **Screenshot placeholder:** [INSERT SCREENSHOT: GraphDB SPARQL Query Execution]", ""))
    lines.extend(build_query_sections(knowledge_graph))

    aircraft = URIRef(BASE + "aircraft/ANC18LA058")
    accident = URIRef(BASE + "accident/ANC18LA058")
    human_category = URIRef(BASE + "cause-category/MaintenanceError")
    precaution_candidates = list(knowledge_graph.instances.objects(URIRef(BASE + "cause-category/MaintenanceError"), URIRef(BASE + "hasPrecaution")))
    precaution = precaution_candidates[0] if precaution_candidates else URIRef(BASE + "precaution/none-recorded")
    root_cause = URIRef(BASE + "root-cause/ANC18LA058")
    rule_examples = [
        (
            "Aircraft inverse property",
            f"`{accident.n3()} sc:hasAircraft {aircraft.n3()}`",
            "`sc:hasAircraft owl:inverseOf sc:isInvolvedInAccident`",
            f"`{aircraft.n3()} sc:isInvolvedInAccident {accident.n3()}`",
        ),
        (
            "Subclass inheritance",
            f"`{human_category.n3()} rdf:type sc:MaintenanceError`",
            "`sc:MaintenanceError rdfs:subClassOf sc:HumanFactorCategory`",
            f"`{human_category.n3()} rdf:type sc:HumanFactorCategory`",
        ),
        (
            "Accident-to-precaution property chain",
            f"`{accident.n3()} sc:hasRootCause {root_cause.n3()}`; `{root_cause.n3()} sc:hasCauseCategory {human_category.n3()}`; `{human_category.n3()} sc:hasPrecaution {precaution.n3()}`",
            "`sc:suggestsPrecaution` is the chain `hasRootCause / hasCauseCategory / hasPrecaution`.",
            f"`{accident.n3()} sc:suggestsPrecaution {precaution.n3()}`",
        ),
    ]
    lines.extend(("## Symbolic Inference Examples", ""))
    for title, explicit, schema, inferred in rule_examples:
        lines.extend((f"### {title}", "", f"**Explicit facts:** {explicit}", "", f"**Schema / rule knowledge:** {schema}", "", f"**Inferred fact:** {inferred}", ""))
    lines.extend(
        [
            "## 2. Independent Research and Literature Review",
            "",
            "### Knowledge Graph Embeddings and Link Prediction",
            "",
            "TransE represents entities and relations as vectors and scores a candidate triple using a translation such as **h + r ≈ t**. A lower distance indicates a more compatible triple within the learned model; the score is not a probability and must not be interpreted as verified evidence. SkyCause trains a NumPy TransE model with negative sampling on URI-to-URI instance triples, then evaluates a deterministic held-out set using filtered head and tail ranks. This reference informed the translation-based scoring function and the decision to keep predicted links separately labeled from OWL-RL facts [1].",
            "",
            "### Symbolic Ontology Reasoning",
            "",
            "OWL 2 RL is a rule-oriented OWL profile designed to support scalable rule-based reasoning over RDF graphs. RDFS subclass statements, inverse properties, symmetric properties, property chains, and class expressions can derive additional statements from explicit facts and schema axioms. SkyCause applies the `owlrl` OWL-RL closure over the exact Iteration 1 schema and instance data, preserving explicit triples and materializing only set-difference additions into a named inferred graph [2]. The ontology documentation and source inference examples informed the three verifiable demonstrations above.",
            "",
            "### Knowledge-Grounded LLMs and GraphRAG",
            "",
            "Retrieval-Augmented Generation conditions a language model on retrieved evidence rather than relying only on model parameters [3]. GraphRAG and KG-RAG extend retrieval around graph entities, relationships, and multi-hop context; recent work surveys ways to connect LLM reasoning with structured KG knowledge [4, 5]. These works informed the query-time entity/intent linking, SPARQL subgraph retrieval, structured provenance, and prompt instruction that predictions are hypotheses rather than facts. The current benchmark artifacts were generated offline, and the newly configured Gemini request is blocked by the Google project's HTTP 403 free-tier billing restriction; the generated answer fields in these artifacts are offline evidence renderings and **must not be described as LLM generations**.",
            "",
            "### References and Implementation Influence",
            "",
            "1. Bordes, A., Usunier, N., Garcia-Duran, A., Weston, J., & Yakhnenko, O. (2013). *Translating Embeddings for Modeling Multi-relational Data*. NeurIPS. https://papers.nips.cc/paper/5071-translating-embeddings-for-modeling-multi-relational-data. **Informed:** TransE translation scoring and link prediction evaluation; the SkyCause implementation applies a lightweight NumPy version to its URI graph.",
            "2. W3C. (2012). *OWL 2 Web Ontology Language Profiles (Second Edition), OWL 2 RL*. https://www.w3.org/TR/owl2-profiles/. **Informed:** selection of the OWL-RL entailment regime and the interpretation of subclass, inverse, and chain-based inferences.",
            "3. Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS. DOI: 10.48550/arXiv.2005.11401. https://arxiv.org/abs/2005.11401. **Informed:** retrieving external evidence at answer time and constraining responses to retrieved context.",
            "4. Edge, D. et al. (2024). *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*. arXiv:2404.16130. https://arxiv.org/abs/2404.16130. **Informed:** graph-oriented retrieval and query-focused context construction; SkyCause uses local SPARQL/subgraph retrieval rather than claiming to reproduce Microsoft's GraphRAG system.",
            "5. Pan, S. et al. (2024). *Unifying Large Language Models and Knowledge Graphs: A Roadmap*. IEEE Transactions on Knowledge and Data Engineering. DOI: 10.1109/TKDE.2024.3352100. https://arxiv.org/abs/2306.08302. **Informed:** the integration framing for LLMs and structured knowledge, including retrieval, reasoning, and grounding as separate stages.",
            "6. RDFLib project. *RDFLib documentation*. https://rdflib.readthedocs.io/; OWL-RL project. https://owl-rl.readthedocs.io/. **Informed:** parsing, SPARQL execution, graph handling, and rule-closure implementation used by the loader and evaluation scripts.",
            "",
            "## 3. Modern Knowledge Graph Reasoning: Option D",
            "",
            "The hybrid pipeline maintains two complementary reasoning modes. The symbolic branch runs OWL 2 RL over the source ontology and instance graph; matching closure statements are labeled `[SYMBOLICALLY INFERRED]`. The embedding branch learns TransE vectors over URI-to-URI instance links and returns similarity scores or ranked missing-link candidates; these are labeled `[EMBEDDING PREDICTION (Score: X.XX)]`, are not calibrated probabilities, and never count as evidence for an answer. Source triples retain `[EXPLICIT FACT]` provenance. The application uses retrieved explicit/inferred evidence to answer and exposes predictions separately as optional hypotheses.",
            "",
            f"**Evaluation split:** {metrics['training_triples']:,} training triples; {metrics['test_triples']:,} held-out triples; {metrics['entities']:,} entities; {metrics['relations']:,} relations; {metrics['epochs']} epochs; embedding dimension {metrics['dimension']}. The split preserves a training occurrence for every test entity and relation.",
            "",
            f"| Metric | Value |\n|---|---:|\n| MRR | {metrics['mrr']:.4f} |\n| Hits@1 | {metrics['hits_at_1']:.4f} |\n| Hits@3 | {metrics['hits_at_3']:.4f} |\n| Hits@10 | {metrics['hits_at_10']:.4f} |",
            "",
            "MRR is the mean reciprocal filtered rank; Hits@K is the fraction of target entities ranked within the top K after filtering other known true triples. The current values are one seeded run on a small, sparsely annotated graph; they are not evidence of operational aviation performance.",
            "",
            "> **Screenshot placeholder:** [INSERT SCREENSHOT: Modern KG Reasoning Output]",
            "",
            "### Representative Embedding Results",
            "",
            "The following actual held-out rankings, cosine similarities, and predicted links are copied from `outputs/reasoning_examples.md`. Similarity and prediction values are model scores only.",
            "",
            reasoning_examples,
            "",
            "## 4. Knowledge-Grounded LLM Application Architecture",
            "",
            "The implemented flow is **User question → entity/intent linking → generated SPARQL and subgraph retrieval → provenance separation → grounded prompt → natural-language answer + evidence**. The pipeline returns linked URI entities, the query, explicit records, inferred records, predicted hypotheses, answer text, and backend name as structured fields. OpenAI, Gemini, and local Ollama backends are selected through environment configuration; secrets are read from `.env` and are not embedded in source.",
            "",
            "The anti-hallucination guardrail checks retrieved explicit and inferred records before any answer-generation call. If both are empty, the pipeline returns: **“The SkyCause Knowledge Graph lacks sufficient evidence to answer this question.”** Predicted links alone do not pass this evidence check. The app also exposes a SPARQL runner and an LLM-only comparison panel.",
            "",
            f"**Audited output status:** benchmark artifact backend `{backend}`. The current `.env` selects Gemini and contains a key, but preflight returned HTTP 403 because billing must be enabled for this Google project. The existing outputs therefore still contain an unavailable LLM-only message and deterministic offline graph rendering. No claim is made that these are real LLM responses.",
            "",
            "> **Screenshot placeholder:** [INSERT SCREENSHOT: Streamlit App Answering a Domain Question with Provenance]",
            "",
            "> **Screenshot placeholder:** [INSERT SCREENSHOT: Streamlit App Refusing an Out-of-Scope / Insufficient-Evidence Question]",
            "",
            "## 5. LLM-Only vs. KG-Grounded Comparative Evaluation (10 CQs)",
            "",
            "The current table contains all 10 selected original competency questions. Expected-answer excerpts are generated from each CQ's mapped Iteration 1 SPARQL query on the reasoned graph. The table was generated with backend offline: no external LLM was called. The current Gemini config passed key-presence detection but its preflight request returned HTTP 403 due the project's free-tier billing restriction. Consequently, the first answer column is unavailable, the second is a deterministic offline graph renderer, and correctness is N/A rather than an assessed score.",
            "",
            f"**Quantitative status:** LLM-only correctness assessed: {assessed_a}/{len(evaluation_rows)}; KG-grounded correctness assessed: {assessed_b}/{len(evaluation_rows)}. Correct answers recorded: A={correct_a}, B={correct_b}, but neither count is an accuracy estimate because no answers were judged. Evidence available in the KG-grounded run: A={evidence_a}/{len(evaluation_rows)} for LLM-only KG evidence (none by design), B={evidence_b}/{len(evaluation_rows)} for graph retrieval. Unsupported-claim/hallucination rate: **not assessable without actual LLM outputs and human fact checking**.",
            "",
            "Qualitatively, named-event lookup and graph-wide landing/IMC or hierarchy queries can return useful graph context. A generic question referring to an unspecified “selected accident” lacks the entity needed for a specific shared-category answer and is refused. Current evidence rendering may return a limited subgraph rather than a concise answer, and benchmark correctness uses no automatic verdict in offline mode. A valid final A/B study requires configuring one model, using the same model and temperature in both conditions, recording the actual responses, and reviewing each against verified references.",
            "",
            "<!-- LANDSCAPE START -->",
        ]
    )
    lines.extend(table_markdown(evaluation_headers, [[row.get(header, "") for header in evaluation_headers] for row in evaluation_rows]))
    lines.extend(("<!-- LANDSCAPE END -->", "", "## 6. Explainability and Provenance: Three System Traces", ""))
    trace_path = OUTPUT_DIR / "explainability_3_examples.md"
    trace_text = trace_path.read_text(encoding="utf-8").strip()
    trace_text = trace_text.replace("### Generated Natural Language Answer", "### Generated Text (offline deterministic evidence rendering; not an LLM response)")
    lines.extend(
        [
            "The three traces below preserve the generated example outputs. `[EXPLICIT FACT]` denotes a stored source triple; `[SYMBOLICALLY INFERRED]` denotes an OWL-RL addition; `[EMBEDDING PREDICTION (Score: X.XX)]` denotes an unverified candidate. Since the audited backend is offline, the text is not an LLM-generated response.",
            "",
            trace_text,
            "",
            "## 7. Team Contributions",
            "",
        ]
    )
    lines.extend(
        table_markdown(
            ["Team Member", "GitHub Username", "Iteration 1 & 2 Responsibilities", "Representative Commit Hashes / Links"],
            [
                ["Muhammad Aun (24i-0003)", "[Insert username]", "[Enter verified individual responsibilities]", "[Insert representative commit links]"],
                ["Muhammad Bin Shahid (24i-2517)", "[Insert username]", "[Enter verified individual responsibilities]", "[Insert representative commit links]"],
                ["Maaz Sher (24i-0083)", "[Insert username]", "[Enter verified individual responsibilities]", "[Insert representative commit links]"],
            ],
        )
    )
    lines.extend(
        [
            "",
            "## Limitations and Finalization Checklist",
            "",
            "- The cause-category annotations are drafts and require team verification; 19 event mappings are unfilled.",
            "- Five precautions are general category-level guidance; they are not event-specific recommendations and paragraph-level citations remain incomplete.",
            "- Weather codes are limited to IMC/VMC; the graph does not establish fog or measured visibility.",
            "- TransE scores are uncalibrated ranking values from a small graph; predictions must not be presented as confirmed facts.",
            "- The audited A/B outputs are offline fallbacks, not LLM evaluation. Enable billing for the configured Gemini project (or configure an accessible backend), rerun the benchmark, and complete human correctness review before claiming comparative results.",
            "- Insert actual, captioned Protégé, GraphDB, application, reasoning, and refusal screenshots. Add the accessible external demo link, repository URL, usernames, contributions, and final commit hash.",
            "- Verify the repository history, instructor access, live laptop setup, and final PDF export before the deadline.",
            "",
            "## Submission Metadata to Complete",
            "",
            "**GitHub repository:** [Insert URL]  ",
            "**Final commit hash:** [Insert exact hash]  ",
            "**Demo recording:** [Insert external 3–5 minute link]  ",
            "**Exported PDF:** `AI3001_Iteration2_SkyCause.pdf` (upload only this consolidated PDF to Google Classroom).",
            "",
            "---",
            "Generated from the checked-in SkyCause Iteration 1 assets and current `phase2/outputs/`. Query results were re-executed against the local OWL-RL closure during report generation.",
        ]
    )
    return "\n".join(lines) + "\n"


def set_cell_shading(cell: Any, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def add_rich_text(paragraph: Any, text: str, font_size: float = 9.5) -> None:
    token_pattern = re.compile(r"(\*\*.*?\*\*|`.*?`|\*.*?\*|\[[^\]]+\]\([^)]+\))")
    for token in token_pattern.split(text):
        if not token:
            continue
        bold = token.startswith("**") and token.endswith("**")
        italic = not bold and token.startswith("*") and token.endswith("*")
        code = token.startswith("`") and token.endswith("`")
        link = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", token)
        content = token[2:-2] if bold else token[1:-1] if italic or code else link.group(1) if link else token
        run = paragraph.add_run(content)
        run.bold = bold
        run.italic = italic
        run.font.size = Pt(font_size)
        if code:
            run.font.name = "Consolas"
            run.font.color.rgb = RGBColor(30, 75, 110)
        if link:
            run.font.color.rgb = RGBColor(5, 95, 155)
            run.underline = True


def set_orientation(section: Any, orientation: WD_ORIENT) -> None:
    section.orientation = orientation
    if orientation == WD_ORIENT.LANDSCAPE:
        section.page_width = Inches(11)
        section.page_height = Inches(8.5)
    else:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11)
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.65)
    section.right_margin = Inches(0.65)


def add_markdown_table(document: Document, table_lines: list[str]) -> None:
    def split_row(line: str) -> list[str]:
        return [cell.replace("\\|", "|").strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]

    rows = [split_row(line) for line in table_lines]
    if len(rows) < 2:
        return
    headers = rows[0]
    data_rows = [row for row in rows[2:] if row]
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Light Shading Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for index, value in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = ""
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        set_cell_shading(cell, "1F4E79")
        paragraph = cell.paragraphs[0]
        run = paragraph.add_run(value)
        run.bold = True
        run.font.size = Pt(7.5)
        run.font.color.rgb = RGBColor(255, 255, 255)
    for row in data_rows:
        cells = table.add_row().cells
        for index, cell in enumerate(cells):
            value = row[index] if index < len(row) else ""
            cell.text = ""
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            paragraph = cell.paragraphs[0]
            add_rich_text(paragraph, value, font_size=7.0)
    document.add_paragraph()


def markdown_to_docx(markdown: str, destination: Path) -> None:
    document = Document()
    document.core_properties.title = "SkyCause | AI-3001 Iteration 1 + Iteration 2 Report"
    document.core_properties.subject = "Knowledge Representation & Reasoning course project"
    document.core_properties.author = "SkyCause Team"
    for section in document.sections:
        set_orientation(section, WD_ORIENT.PORTRAIT)
    normal = document.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = RGBColor(36, 45, 54)
    for style_name, size, color in (
        ("Title", 28, RGBColor(20, 54, 92)),
        ("Heading 1", 18, RGBColor(20, 54, 92)),
        ("Heading 2", 14, RGBColor(31, 78, 121)),
        ("Heading 3", 11, RGBColor(56, 90, 120)),
    ):
        style = document.styles[style_name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color

    for section in document.sections:
        footer = section.footer.paragraphs[0]
        footer.alignment = 2
        run = footer.add_run("SkyCause | AI-3001 Knowledge Representation & Reasoning")
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(100, 110, 120)

    lines = markdown.splitlines()
    index = 0
    code_block = False
    first_title = True
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if stripped == "<!-- LANDSCAPE START -->":
            section = document.add_section(WD_SECTION.NEW_PAGE)
            set_orientation(section, WD_ORIENT.LANDSCAPE)
            index += 1
            continue
        if stripped == "<!-- LANDSCAPE END -->":
            section = document.add_section(WD_SECTION.NEW_PAGE)
            set_orientation(section, WD_ORIENT.PORTRAIT)
            index += 1
            continue
        if stripped == "<!-- PAGEBREAK -->":
            document.add_page_break()
            index += 1
            continue
        if stripped.startswith("```"):
            code_block = not code_block
            index += 1
            continue
        if code_block:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(0)
            run = paragraph.add_run(line or " ")
            run.font.name = "Consolas"
            run.font.size = Pt(7)
            run.font.color.rgb = RGBColor(38, 64, 82)
            index += 1
            continue
        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index])
                index += 1
            add_markdown_table(document, table_lines)
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2)
            if level == 1 and first_title:
                paragraph = document.add_paragraph(style="Title")
                add_rich_text(paragraph, title, font_size=26)
                first_title = False
            else:
                paragraph = document.add_heading(level=level)
                add_rich_text(paragraph, title, font_size={1: 18, 2: 14, 3: 11}[level])
            index += 1
            continue
        if not stripped:
            index += 1
            continue
        if stripped.startswith("> **Screenshot placeholder:**"):
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.space_before = Pt(6)
            paragraph.paragraph_format.space_after = Pt(8)
            add_rich_text(paragraph, stripped[2:].strip(), font_size=10)
            for run in paragraph.runs:
                run.bold = True
                run.font.color.rgb = RGBColor(130, 86, 0)
            properties = paragraph._p.get_or_add_pPr()
            shading = OxmlElement("w:shd")
            shading.set(qn("w:fill"), "FFF2CC")
            properties.append(shading)
        elif stripped.startswith("- "):
            paragraph = document.add_paragraph(style="List Bullet")
            add_rich_text(paragraph, stripped[2:])
        elif re.match(r"^\d+\.\s", stripped):
            paragraph = document.add_paragraph(style="List Number")
            add_rich_text(paragraph, re.sub(r"^\d+\.\s", "", stripped))
        elif stripped == "---":
            paragraph = document.add_paragraph()
            run = paragraph.add_run("─" * 45)
            run.font.color.rgb = RGBColor(150, 160, 170)
        else:
            paragraph = document.add_paragraph()
            add_rich_text(paragraph, stripped)
        index += 1

    destination.parent.mkdir(parents=True, exist_ok=True)
    document.save(destination)


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    markdown = build_markdown()
    markdown_path = REPORT_DIR / "AI3001_Iteration2_SkyCause_Report.md"
    docx_path = REPORT_DIR / "AI3001_Iteration2_SkyCause_Report.docx"
    markdown_path.write_text(markdown, encoding="utf-8")
    markdown_to_docx(markdown, docx_path)
    print(json.dumps({"markdown": str(markdown_path), "docx": str(docx_path), "markdown_characters": len(markdown)}, indent=2))


if __name__ == "__main__":
    main()