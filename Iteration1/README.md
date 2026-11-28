# SkyCause: Knowledge-Grounded Aviation Accident Root-Cause and Safety Precaution Reasoner
AI-3001 Knowledge Representation & Reasoning, Iteration 1 (due 15 Nov 2026)

## Where each submission item is
| Submission requirement | Location |
|---|---|
| 12-15 competency questions + CQ-to-KG mapping (15 CQs) | `01_Competency_Questions/CQ_mapping.csv` (also Section 2 of the report) |
| Ontology/schema file (Turtle) | `02_Ontology/skycause_schema.ttl`, described in `02_Ontology/ontology_documentation.md` |
| RDF/Turtle instance data | `04_RDF_Knowledge_Graph/skycause_data.ttl` (3,977 triples); schema + data combined: `skycause_full.ttl` (4,276 triples) |
| Protégé evidence (classes, properties, individuals, OntoGraf, reasoner) | `02_Ontology/protege_screenshots/`, `07_Inference/protege_*.png` |
| Original dataset/source material | `03_Dataset/final_reports_2016-23_cons_2024-12-24.csv`; subset `cleaned_subset.csv` |
| Data cleaning/transformation description + URI design | `03_Dataset/data_cleaning_and_URI_design.md` |
| Annotation layers | `03_Dataset/cause_categories_reviewed.csv`, `03_Dataset/precautions_sourced.csv` |
| Graph with at least 500 triples | `04_RDF_Knowledge_Graph/` (4,276 explicit, 10,158 with inference) |
| GraphDB load, visualization | `05_GraphDB_and_Visualization/` |
| At least 8 SPARQL queries with outputs | `06_SPARQL_Queries/Q01-Q16.rq`, results in `outputs/` |
| At least 3 inference examples (Explicit -> Rule -> Inferred) | `07_Inference/inference_examples.md` (7 examples) |
| Progress report (completed, incomplete, issues, contributions) | `08_Report/SkyCause_Iteration1_Progress_Report.docx` |
| Rebuild scripts | `scripts/build_graph.py`, `scripts/run_queries.py` (`pip install -r scripts/requirements.txt owlrl`) |

## Rebuild
`python scripts/build_graph.py` regenerates schema, data TTL and the subset; `python scripts/run_queries.py` re-runs all queries with OWL 2 RL reasoning.

## GraphDB demo steps
Repository `skycause` with ruleset OWL2-RL. Import `02_Ontology/skycause_schema.ttl`, then `04_RDF_Knowledge_Graph/skycause_data.ttl`. Run the queries in `06_SPARQL_Queries/` with "include inferred" on.

## Honest status notes
- Cause categories (101/120) are a draft from NTSB probable-cause text and need team verification.
- Precautions are general FAA guidance per category; paragraph-level citations are still to be added.
- GraphDB screenshots marked `BEFORE` predate the final data; refresh them after re-importing (see `05_GraphDB_and_Visualization/README.md`).
