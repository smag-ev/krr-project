# Refreshed GraphDB Screenshot Checklist

Capture these screenshots after loading the final schema and data. Save each image in this folder with the exact filename shown below.

## Repository and import evidence

1. `01_repository_setup_owl2rl.png` - GraphDB repository `skycause` settings showing the OWL2-RL ruleset.
2. `02_schema_import.png` - import result showing `02_Ontology/skycause_schema.ttl` loaded successfully.
3. `03_data_import.png` - import result showing `04_RDF_Knowledge_Graph/skycause_data.ttl` loaded successfully.
4. `04_triple_count_Q10.png` - Q10 result showing the inferred triple count.

## Query evidence

5. `Q01_accident_list_top.png` - Q01 result, top rows.
6. `Q01_accident_list_more.png` - Q01 result, lower rows or additional result evidence.
7. `Q02_landing_imc_top.png` - Q02 landing plus IMC multi-hop result.
8. `Q02_landing_imc_more.png` - additional Q02 result rows if needed.
9. `Q03_report_evidence_top.png` - Q03 result showing report evidence URLs.
10. `Q03_report_evidence_more.png` - additional Q03 result rows if needed.
11. `Q04_optional_precautions.png` - Q04 result showing optional precaution matches.
12. `Q05_top_fatal_cause_categories.png` - Q05 aggregation result.
13. `Q06_shared_category_accidents.png` - Q06 shared-category result.
14. `Q07_Q13_inverse_inference.png` - Q07 or Q13 result showing inverse-property inference.
15. `Q08_cause_to_precaution_path.png` - Q08 property-path result.
16. `Q09_construct_related_accidents.png` - Q09 CONSTRUCT result or GraphDB query confirmation.
17. `Q11_accidents_by_phase.png` - Q11 aggregation result.
18. `Q12_inferred_human_factor_categories.png` - Q12 subclass-inference result.
19. `Q14_category_hierarchy_property_path.png` - Q14 category hierarchy result.
20. `Q15_inferred_defined_classes.png` - Q15 equivalent-class inference result.
21. `Q16_inferred_accident_precautions.png` - Q16 property-chain inference result.

## Visualization evidence

22. `graphdb_visual_graph_ANC18LA058.png` - Visual Graph for accident `ANC18LA058`.
23. `graphdb_class_relationships.png` - class relationship visualization.
24. `graphdb_class_hierarchy.png` - class hierarchy visualization.

## Upload sequence

1. Open GraphDB Workbench and create/open repository `skycause`.
2. Set the ruleset to `OWL2-RL` and enable inferred statements in query results.
3. Import `02_Ontology/skycause_schema.ttl` first.
4. Import `04_RDF_Knowledge_Graph/skycause_data.ttl` second.
5. Open each query from `06_SPARQL_Queries/`, run it with inferred statements enabled, and save the screenshot using the matching name above.
6. Do not reuse the old images whose names contain `BEFORE`; they were captured before the final categories and precautions were loaded.
