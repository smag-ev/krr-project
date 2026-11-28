# Inference examples (Explicit facts -> Rule/Schema knowledge -> Inferred fact)

Reasoner: OWL 2 RL (GraphDB ruleset `OWL2-RL`; the saved outputs were produced with the equivalent `owlrl` engine, see `scripts/run_queries.py`). Namespace `sc:` = `https://w3id.org/skycause/`.

| # | Explicit facts (stored) | Rule / schema knowledge | Inferred fact (not stored) |
|---|---|---|---|
| 1 Subclass | `cause-category/MaintenanceError a sc:MaintenanceError` | `sc:MaintenanceError rdfs:subClassOf sc:HumanFactorCategory` | `cause-category/MaintenanceError a sc:HumanFactorCategory` (Q12) |
| 2 Inverse | `accident/ANC18LA058 sc:hasAircraft aircraft/ANC18LA058` | `sc:hasAircraft owl:inverseOf sc:isInvolvedInAccident` | `aircraft/ANC18LA058 sc:isInvolvedInAccident accident/ANC18LA058` (Q13) |
| 3 Inverse | `accident/ANC18LA058 sc:documentedIn report/ANC18LA058` | `sc:documentedIn owl:inverseOf sc:documentsAccident` | `report/ANC18LA058 sc:documentsAccident accident/ANC18LA058` (Q13) |
| 4 Property chain | `accident/ANC18LA058 sc:hasRootCause root-cause/ANC18LA058`; `root-cause/ANC18LA058 sc:hasCauseCategory cause-category/MaintenanceError`; `cause-category/MaintenanceError sc:hasPrecaution precaution/MaintenanceError-...` | `sc:suggestsPrecaution` = chain(hasRootCause, hasCauseCategory, hasPrecaution) | `accident/ANC18LA058 sc:suggestsPrecaution precaution/MaintenanceError-...` (Q16) |
| 5 Defined class | `accident/GAA19CA001 sc:hasFlightPhase flight-phase/landing`; `accident/GAA19CA001 sc:hasWeather weather/imc` | `sc:LandingIMCAccident owl:equivalentClass (Accident and hasFlightPhase value landing and hasWeather value imc)` | `accident/GAA19CA001 a sc:LandingIMCAccident` (20 accidents, Q15) |
| 6 Symmetric | `accident/ANC22LA055 sc:relatedTo accident/CEN16FA378` | `sc:relatedTo a owl:SymmetricProperty` | `accident/CEN16FA378 sc:relatedTo accident/ANC22LA055` |
| 7 Chain + restriction | `ANC18LA058` has root cause with category MaintenanceError (Human factor) | `sc:accidentCategory` chain; `sc:HumanFactorAccident` equivalent to Accident with accidentCategory some HumanFactorCategory | `accident/ANC18LA058 a sc:HumanFactorAccident` (89 accidents, Q15) |

Total triples: 4,276 explicit (schema + data) and 10,158 after OWL 2 RL closure, so the reasoner adds 5,882 inferred triples. Protégé screenshots of inferences 2-3 and the DL query for inference 1 are in this folder.
