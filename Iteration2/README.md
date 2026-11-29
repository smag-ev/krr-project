# SkyCause Iteration 2

AI-3001 Knowledge Representation & Reasoning, KRR-14. This phase extends the Iteration 1 aviation-safety knowledge graph with OWL 2 RL materialization, TransE link prediction, provenance-aware QA, and an interactive demo.

## Source Snapshot

`kg_assets/source/` contains the exact Iteration 1 Turtle ontology, RDF instance graph, and CQ mapping. The namespace is `https://w3id.org/skycause/`. The source snapshot has 20 named ontology classes, 299 schema triples, 3,977 instance triples, and 15 competency questions. Loading schema and data together yields 4,276 explicit triples. OWL-RL adds 5,882 distinct inferred triples in the current closure (10,158 total). The inferred set is computed by set subtraction; it never relabels a source triple as inferred.

Data constraints matter: 120 accidents are represented; 101 cause-category mappings are marked reviewed, and five sourced precautions are present. Cause labels remain draft annotations pending team sign-off. Weather is recorded as IMC/VMC, not a visibility measurement. Precautions are general FAA guidance, not event-specific recommendations.

## Architecture

| Path | Responsibility |
|---|---|
| `kg_assets/source/` | Self-contained Iteration 1 ontology, RDF data, CQ mapping |
| `kg_assets/sparql/` | The 16 Iteration 1 SPARQL queries for the runner and CQ references |
| `kg_assets/kg_loader.py` | RDFLib loading, OWL-RL closure, explicit/inferred provenance graphs |
| `01_modern_kg_reasoning/` | NumPy TransE training, filtered link prediction, hybrid symbolic/embedding API |
| `02_kg_grounded_llm/` | Entity linking, SPARQL retrieval, grounded prompts, structured provenance |
| `03_evaluation/` | Ten-CQ comparison and three explainability traces |
| `app.py` | Streamlit live demo |
| `outputs/` | Generated metrics, model checkpoint, QA benchmark tables and traces |

The TransE implementation intentionally trains only on URI-to-URI instance triples; literals and schema statements are excluded from the embedding vocabulary. Link-prediction scores are ranking scores, not calibrated probabilities. Predictions are hypotheses and never count as evidence for generated answers. QA refuses when explicit and symbolic evidence are both empty.

## Setup

Use Python 3.10 or later. From this directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

The default backend is offline and requires no API key. To enable a hosted model, set `LLM_BACKEND=openai` or `LLM_BACKEND=gemini` and provide the matching key in `.env`. For a local model, set `LLM_BACKEND=ollama`, set `OLLAMA_MODEL`, and start Ollama. Never commit `.env` or paste credentials into source files.

## Run

Commands below assume the current directory is `phase2/`.

```powershell
# Materialize OWL 2 RL and save provenance-separated TriG plus summary
python kg_assets/kg_loader.py

# Train TransE, evaluate the held-out split, and save MRR/Hits@K plus examples
python 01_modern_kg_reasoning/evaluate_reasoning.py

# Ask the graph; use --no-predictions to omit embedding candidates
python 02_kg_grounded_llm/rag_pipeline.py "For NTSB event ANC18LA058, what weather and flight phase are recorded?"
python 02_kg_grounded_llm/rag_pipeline.py --no-predictions "What is the capital of Mars?"

# Run the 10-CQ LLM-only vs. KG-grounded benchmark at the same temperature
python 03_evaluation/run_cq_benchmark.py --temperature 0.0

# Launch the live demo
streamlit run app.py

# Build the consolidated Iteration 1 + Iteration 2 report (.md and .docx)
python report/build_report.py
```

`kg_assets/kg_loader.py` writes `outputs/skycause_provenance.trig` and `outputs/kg_summary.json`. Link prediction writes `outputs/reasoning_metrics.json`, `outputs/reasoning_examples.md`, and a local `outputs/skycause_transe.npz` checkpoint. The benchmark writes `outputs/cq_evaluation_table.md`, `outputs/cq_evaluation_table.csv`, and `outputs/explainability_3_examples.md`. The `.npz` checkpoint is excluded from Git; regenerate it with the evaluator.

`report/build_report.py` re-executes the selected SPARQL queries against the local OWL-RL closure and creates `report/AI3001_Iteration2_SkyCause_Report.md` plus the formatted `report/AI3001_Iteration2_SkyCause_Report.docx`. It requires `python-docx` (listed in `requirements.txt`). Review all offline/LLM evaluation caveats and replace submission placeholders before exporting the final PDF.

## Evaluation Notes

The CQ benchmark chooses CQ01-06, CQ09, CQ12, CQ13, and CQ15 to emphasize multi-hop and inference-dependent questions. Expected results are obtained by running each mapped Iteration 1 query against the materialized graph. With no configured LLM, generated LLM-only answers and correctness are explicitly marked unavailable; configure a backend to run a genuine A/B answer comparison. Automated correctness in configured mode is a lexical reference-overlap heuristic, not a human or model judge, so review the evidence and answers before reporting accuracy.

The filtered link-prediction split keeps at least one training occurrence for every test entity and relation, avoiding cold-start ranking. Its deterministic seed defaults to 14. Adjust `--epochs`, `--dimension`, `--test-fraction`, and `--seed` to document alternative runs.

## References

- Bordes, A., Usunier, N., Garcia-Duran, A., Weston, J., & Yakhnenko, O. (2013). *Translating Embeddings for Modeling Multi-relational Data*. NeurIPS. https://papers.nips.cc/paper/5071-translating-embeddings-for-modeling-multi-relational-data
- W3C. (2012). *OWL 2 Web Ontology Language Profiles (Second Edition), OWL 2 RL*. https://www.w3.org/TR/owl2-profiles/
- Edge, D. et al. (2024). *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*. arXiv:2404.16130. https://arxiv.org/abs/2404.16130
- Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS. https://arxiv.org/abs/2005.11401

## Contributions

| Team member | Student ID | Iteration 2 contribution |
|---|---|---|
| Muhammad Aun | 24i-0003 | [Complete with verified contribution] |
| Muhammad Bin Shahid | 24i-2517 | [Complete with verified contribution] |
| Maaz Sher | 24i-0083 | [Complete with verified contribution] |

## GitHub Contribution Table Template

| Contributor | Feature / files | Tests or evidence | Review status |
|---|---|---|---|
| [Name] | [Describe actual work] | [Commands, screenshots, or query outputs] | [Pending / reviewed] |