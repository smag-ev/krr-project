# SPARQL queries and outputs

16 queries (`Q01`-`Q16`). Outputs in `outputs/` are CSV (Q09 is Turtle) produced by `scripts/run_queries.py` on schema + data with OWL 2 RL reasoning (same rules as GraphDB's OWL2-RL ruleset). Row limits in the queries (LIMIT 50/100) are kept.

| Query | Demonstrates | Rows |
|---|---|---|
| Q01 accident list | basic graph pattern, OPTIONAL, ORDER BY | 100 |
| Q02 landing + IMC | multi-hop path, FILTER | 20 |
| Q03 report evidence | multi-hop, OPTIONAL | 50 |
| Q04 optional precautions | OPTIONAL across category and precaution | 100 |
| Q05 top fatal categories | aggregation, FILTER, GROUP BY | 2 |
| Q06 shared category accidents | multi-hop self-join, FILTER | 100 |
| Q07 inverse properties | UNION, inference | 20 |
| Q08 cause to precaution path | property path sequence, multi-hop | 100 |
| Q09 related accidents | CONSTRUCT rule | 3,689 triples |
| Q10 triple count | aggregation (10,158 with inference) | 1 |
| Q11 accidents by phase | aggregation | 8 |
| Q12 human-factor categories | inference-dependent (subclass) | 89 |
| Q13 inverse examples | inference-dependent | 3 |
| Q14 category hierarchy | transitive property path `rdfs:subClassOf*`, aggregation | 3 |
| Q15 defined classes | inference-dependent (equivalentClass) | 2 |
| Q16 accident precautions | inference-dependent (property chain) | 50 |
