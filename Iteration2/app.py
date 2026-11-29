from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st
from rdflib import RDF, URIRef

ROOT = Path(__file__).resolve().parent
for directory in (ROOT, ROOT / "01_modern_kg_reasoning", ROOT / "02_kg_grounded_llm"):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

from kg_assets.kg_loader import BASE, load_knowledge_graph
from rag_pipeline import answer_question, backend_name, llm_only_answer
from reasoner import load_reasoner, node_label


@st.cache_resource
def get_reasoner():
    checkpoint = ROOT / "outputs" / "skycause_transe.npz"
    return load_reasoner(checkpoint if checkpoint.exists() else None)


@st.cache_resource
def get_knowledge_graph():
    return load_knowledge_graph()


def show_records(title: str, records: list[dict], empty_text: str) -> None:
    with st.expander(f"{title} ({len(records)})", expanded=bool(records)):
        if records:
            for record in records:
                provenance = record.get("provenance", "")
                triple = record.get("triple", json.dumps(record, ensure_ascii=True))
                st.code(f"{provenance} {triple}".strip(), language="text")
        else:
            st.caption(empty_text)


st.set_page_config(page_title="SkyCause | KRR Iteration 2", layout="wide")
st.title("SkyCause | Knowledge Representation & Reasoning")
st.caption(f"Iteration 2 live demo | LLM backend: {backend_name()}")
qa_tab, reasoning_tab, sparql_tab = st.tabs(
    ["KG-Grounded Q&A", "Modern KG Reasoning", "Symbolic Inference & SPARQL"]
)

with qa_tab:
    question = st.text_input(
        "Ask the SkyCause graph",
        value="For NTSB event ANC18LA058, what aircraft, weather, flight phase, cause and report evidence are recorded?",
    )
    compare = st.toggle("Compare with LLM-only", value=False)
    include_predictions = st.toggle("Show embedding predictions", value=True)
    if st.button("Run grounded question", type="primary"):
        with st.spinner("Linking entities and retrieving provenance..."):
            result = answer_question(question, get_reasoner(), include_predictions=include_predictions)
            st.session_state["qa_result"] = result
            st.session_state["qa_question"] = question
    result = st.session_state.get("qa_result")
    if result:
        if compare:
            left, right = st.columns(2)
            with left:
                st.subheader("LLM-only")
                st.write(llm_only_answer(st.session_state["qa_question"], temperature=0.0))
            with right:
                st.subheader("KG-grounded")
                st.write(result["generated_answer"])
        else:
            st.subheader("Grounded answer")
            st.write(result["generated_answer"])
        st.caption(f"Linked entities: {len(result['linked_entities'])} | Intent: {result['intent']}")
        with st.expander("Generated SPARQL", expanded=False):
            st.code(result["sparql_query"], language="sparql")
        show_records("Explicit knowledge", result["explicit_knowledge"], "No explicit triples retrieved.")
        show_records("Inferred knowledge", result["inferred_knowledge"], "No rule-derived triples retrieved.")
        show_records("Predicted links (not facts)", result["predicted_knowledge"], "No embedding predictions available.")

with reasoning_tab:
    reasoner = get_reasoner()
    kg = reasoner.knowledge_graph
    entity_uris = sorted(
        {subject for subject in kg.instances.subjects(RDF.type, BASE.Accident) if isinstance(subject, URIRef)},
        key=str,
    )
    labels = {uri: f"{node_label(kg.closure, uri)} | {uri}" for uri in entity_uris}
    selected_entity = st.selectbox("Accident entity", entity_uris, format_func=lambda uri: labels[uri])
    relation_uris = [
        URIRef(relation)
        for relation in reasoner.model.relations
        if relation.startswith(str(BASE))
    ]
    selected_relation = st.selectbox("Relation for missing-link predictions", relation_uris, format_func=lambda uri: node_label(kg.explicit, uri))
    if st.button("Explore entity"):
        st.session_state["explored_entity"] = selected_entity
        st.session_state["explored_relation"] = selected_relation
    entity = st.session_state.get("explored_entity", selected_entity)
    relation = st.session_state.get("explored_relation", selected_relation)
    similar = reasoner.similar_entities(entity, limit=8)
    predictions = reasoner.predict_tails(entity, relation, limit=8)
    left, right = st.columns(2)
    with left:
        st.subheader("Embedding similarity")
        st.dataframe(similar, use_container_width=True, hide_index=True)
    with right:
        st.subheader("Predicted missing links")
        st.caption("Scores rank candidates; they are not probabilities or established facts.")
        st.dataframe(predictions, use_container_width=True, hide_index=True)
    metrics_path = ROOT / "outputs" / "reasoning_metrics.json"
    if metrics_path.exists():
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        metric_cols = st.columns(4)
        for column, key in zip(metric_cols, ("mrr", "hits_at_1", "hits_at_3", "hits_at_10")):
            label = "MRR" if key == "mrr" else f"HITS@{key.rsplit('_', 1)[-1]}"
            column.metric(label, f"{metrics[key]:.3f}")
    else:
        st.info("Run `python 01_modern_kg_reasoning/evaluate_reasoning.py` to generate ranking metrics.")

with sparql_tab:
    kg = get_knowledge_graph()
    query_dir = ROOT / "kg_assets" / "sparql"
    query_files = sorted(query_dir.glob("*.rq"))
    chosen_query = st.selectbox("Iteration 1 query", query_files, format_func=lambda path: path.name)
    query_text = st.text_area("SPARQL", chosen_query.read_text(encoding="utf-8"), height=260)
    if st.button("Run query"):
        try:
            query_result = kg.closure.query(query_text)
            if query_result.type == "CONSTRUCT":
                st.success(f"Returned {len(query_result.graph)} triples")
                for subject, predicate, obj in query_result.graph:
                    st.code(f"{subject.n3()} {predicate.n3()} {obj.n3()} .", language="text")
            else:
                rows = [
                    {str(variable): "" if value is None else str(value) for variable, value in zip(query_result.vars, row)}
                    for row in query_result
                ]
                st.success(f"Returned {len(rows)} rows")
                st.dataframe(rows, use_container_width=True, hide_index=True)
        except Exception as error:
            st.error(f"SPARQL query failed: {error}")