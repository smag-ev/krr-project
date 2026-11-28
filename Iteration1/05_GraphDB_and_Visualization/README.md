# GraphDB and visualization

- `graphdb_screenshots/`: repository setup (OWL2-RL), schema and data import, triple count, and query results for Q01-Q04, Q07, Q11-Q13.
- `visualizations/`: GraphDB Visual Graph of accident `ANC18LA058` (aircraft, operator, weather, flight phase, root cause, report, location), GraphDB class relationships and class hierarchy.
- Screenshots marked `BEFORE` were taken before the final data (101 categories, 5 precautions) and extended schema were loaded. To refresh: delete the `skycause` repository data, re-import `02_Ontology/skycause_schema.ttl` then `04_RDF_Knowledge_Graph/skycause_data.ttl`, re-run the queries in `06_SPARQL_Queries/`, and replace those screenshots. Expected results are in `06_SPARQL_Queries/outputs/`.
