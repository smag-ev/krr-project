# SkyCause ontology (T-Box / A-Box)

File: `skycause_schema.ttl` (namespace `https://w3id.org/skycause/`). Opened in Protégé; screenshots in `protege_screenshots/`.

## T-Box (schema)
- **20 classes**: Accident, Aircraft, Operator, WeatherCondition, FlightPhase, ContributingFactor, RootCause, CauseCategory, Precaution, InvestigationReport, Location; category hierarchy HumanFactorCategory / MechanicalFactorCategory / EnvironmentalFactorCategory with leaves PilotError, MaintenanceError (human), MechanicalFailure, WeatherRelatedCause; defined classes LandingIMCAccident, HumanFactorAccident.
- **17 object properties**: hasAircraft, operatedBy, hasWeather, hasFlightPhase, hasFactor, hasRootCause, hasCauseCategory, hasPrecaution, documentedIn, occurredAt, relatedTo, accidentCategory, suggestsPrecaution and the inverses isInvolvedInAccident, operatesAccident, documentsAccident, hasAccidentAt.
- **24 datatype properties**: ntsbId, eventDate, eventTypeCode, fatalityCount, highestInjuryLevel, make, model, weatherCode, phaseName, city, state, country, probableCauseText, findingText, reportType, reportSourceUrl, sourceReportText, precautionText, precautionSourceUrl, sourceTitle, recommendationId, sourceSection, sourceEvidenceNote, sourceUrl.

## Reasoning-enabling constructs, constraints and rules
| Construct | Where | Effect |
|---|---|---|
| `rdfs:subClassOf` hierarchy | CauseCategory tree | A PilotError category is also a HumanFactorCategory and CauseCategory |
| `owl:inverseOf` (4 pairs) | hasAircraft, operatedBy, documentedIn, occurredAt | Reverse links are inferred |
| `owl:SymmetricProperty` | relatedTo | Reverse related link inferred |
| `owl:FunctionalProperty` | ntsbId, hasFlightPhase | One value per accident |
| `owl:propertyChainAxiom` | accidentCategory; suggestsPrecaution (3-step chain) | Accident-level category and precaution derived |
| `owl:equivalentClass` with `hasValue` / `someValuesFrom` | LandingIMCAccident, HumanFactorAccident | Membership classified by the reasoner |
| `owl:cardinality 1` / `maxCardinality 1` | Accident-hasRootCause; RootCause-hasCauseCategory | Cardinality constraints |
| `owl:AllDisjointClasses` | the three category branches; the 11 core entity classes | Disjointness constraints |
| `rdfs:domain` / `rdfs:range` | all properties | Typing constraints |

## A-Box (instances)
120 Accident, 120 Aircraft, 120 RootCause, 120 ContributingFactor, 120 InvestigationReport, 117 Location, 47 Operator, 8 FlightPhase, 2 WeatherCondition, 4 CauseCategory individuals, 5 Precaution individuals. Operator exists for only 47 events because the source field is blank for the rest.
