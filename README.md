# SkyCause Final Submission

This repository layout combines the finalized AI-3001 project iterations:

- `Iteration1/` is the submitted Iteration 1 project, including its ontology, RDF data, competency questions, SPARQL queries, inference examples, visualizations, and source documentation.
- `Iteration2/` contains the Iteration 2 reasoning pipeline, grounded QA app, benchmark, evaluation outputs, and consolidated report.

## Set Up Iteration 2

Install Python 3.10 or later, then from this repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r Iteration2/requirements.txt
```

For a live hosted LLM, copy `Iteration2/.env.example` to `Iteration2/.env` and configure one backend. Never commit `.env` or paste a key into source code. The repository ignore rules exclude environment files, model checkpoints, Python caches, and bytecode while retaining source, graph data, reports, and evaluation outputs.

## Run

```powershell
# Materialize the explicit and OWL-RL-inferred graph
python Iteration2/kg_assets/kg_loader.py

# Evaluate TransE link prediction
python Iteration2/01_modern_kg_reasoning/evaluate_reasoning.py

# Run the 10-CQ benchmark after configuring an accessible LLM backend
python Iteration2/03_evaluation/run_cq_benchmark.py --temperature 0.0

# Regenerate the consolidated Markdown and DOCX report
python Iteration2/report/build_report.py

# Launch the demo application
python -m streamlit run Iteration2/app.py
```

See [Iteration1/README.md](Iteration1/README.md) and [Iteration2/README.md](Iteration2/README.md) for iteration-specific instructions, methodology, and data caveats. Replace report placeholders with the actual team usernames, repository URL, final commit hash, screenshots, and demo recording link before submission.