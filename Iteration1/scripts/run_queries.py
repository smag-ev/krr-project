# Loads schema+data, applies OWL 2 RL reasoning (as GraphDB's OWL2-RL ruleset does) and saves every query result.
import csv, sys, glob
from pathlib import Path
import rdflib, owlrl
root = Path(__file__).resolve().parent.parent
g = rdflib.Graph()
g.parse(root / "02_Ontology/skycause_schema.ttl"); g.parse(root / "04_RDF_Knowledge_Graph/skycause_data.ttl")
explicit = len(g)
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
print("explicit", explicit, "with inference", len(g))
for q in sorted(glob.glob(str(root / "06_SPARQL_Queries/*.rq"))):
    res = g.query(Path(q).read_text(encoding="utf-8"))
    out = root / "06_SPARQL_Queries/outputs" / (Path(q).stem + ".csv")
    if res.type == "CONSTRUCT":
        out = out.with_suffix(".ttl"); res.graph.serialize(out, format="turtle"); n = len(res.graph)
    else:
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow([str(v) for v in res.vars])
            n = 0
            for row in res:
                w.writerow(["" if x is None else str(x) for x in row]); n += 1
    print(Path(q).stem, n)
pass
