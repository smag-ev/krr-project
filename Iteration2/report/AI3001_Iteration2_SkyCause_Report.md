# SkyCause
## AI-3001 | Knowledge Representation & Reasoning
### Consolidated Iteration 1 + Iteration 2 Report

**Course instructor:** Ms. Mehreen Javaid  
**Project:** SkyCause aviation-safety knowledge-grounded reasoning  
**Submission deadline:** Sunday, 29 November 2026, 11:55 PM (PKT)

| Submission metadata | Complete before submission |
|---|---|
| Team members (names / Roll IDs / GitHub usernames) | Muhammad Aun / 24i-0003 / [GitHub username]; Muhammad Bin Shahid / 24i-2517 / [GitHub username]; Maaz Sher / 24i-0083 / [GitHub username] |
| Shared GitHub repository URL | [Insert repository URL and ensure instructor access] |
| Final submission commit hash | [Insert the exact commit hash after final review] |
| 3–5 minute demonstration video URL | [Insert externally hosted, accessible recording link] |

<!-- PAGEBREAK -->
## Executive Summary

SkyCause represents NTSB aviation accident records as a provenance-aware RDF knowledge graph using the `https://w3id.org/skycause/` namespace. The source snapshot has **3,977 instance-data triples** and **4,276 explicit triples** after combining the ontology schema with instance data. OWL 2 RL materialization adds **5,882 inferred triples**, producing a **10,158-triple closure**. The project implements a hybrid symbolic + TransE reasoning path and a SPARQL-grounded application.

**Evaluation qualification:** the checked-in benchmark output records backend `offline` and was generated offline. A Gemini backend and key are now configured in the ignored `.env`, but its readiness request returned HTTP 403 because this Google project is not eligible for the free tier and billing must be enabled. The current LLM-only column therefore remains unavailable, and KG-grounded text remains the deterministic offline evidence renderer, not an LLM response. A/B correctness and hallucination rates are **not measured**; do not report these tables as a completed live LLM comparison.

## 1. Problem Statement and Iteration 1 Knowledge Graph Foundation

### Domain and Problem Statement

Aviation accident analysis brings together event identifiers, aircraft, operators, weather, flight phase, probable causes, contributing findings, investigation reports, reviewed cause categories, and sourced safety guidance. SkyCause models these relationships so analysts can retrieve record-level evidence and follow multi-hop paths from an accident through its root cause and category to reports or precautions. The graph is an educational decision-support demonstrator; it does not replace NTSB investigation, engineering judgment, or operational aviation guidance.

### Data Cleaning, Preprocessing, and URI Design

The Iteration 1 cleaning notes describe a semicolon-delimited NTSB source with 7,462 records and 48 columns. The reproducible builder parses it with Python's CSV module, keeps distinct `ACC` events with non-empty NTSB identifiers and probable-cause text, then selects 120 events using seed 14, reserving up to 20 landing + IMC records and distributing the remainder across available years. Missing operator, phase, or location values are omitted rather than replaced with invented entities. Dates and counts are typed as `xsd:dateTime` and `xsd:integer`; source weather codes remain IMC/VMC. The source years are 2016–2019 and 2022–2023; 2020–2021 are absent.

The URI base is `https://w3id.org/skycause/`. Accident, aircraft, root-cause, factor, and report URIs include the stable NTSB event ID (for example `accident/ANC18LA058`); shared values use normalized slugs such as `flight-phase/landing`, `weather/imc`, and `location/Bettles-Alaska-United-States`. This preserves readable identifiers while allowing shared phase, weather, and location nodes to connect events.

Data-quality caveats: IMC does not establish fog or numeric visibility. Most source records are DirectorBrief, not full final reports. The cause-category mapping is an annotation layer and remains subject to team verification; precautions are general sourced FAA guidance, not event-specific recommendations.

### Ontology Architecture (T-Box and A-Box)

The **T-Box** declares 20 named classes, 17 object properties, and 24 datatype properties. The **A-Box** describes accident records and their connected individuals. The category hierarchy has HumanFactorCategory, MechanicalFactorCategory, and EnvironmentalFactorCategory branches; PilotError and MaintenanceError are human-factor subclasses, MechanicalFailure is mechanical, and WeatherRelatedCause is environmental.

**Classes:** `Accident`, `Aircraft`, `CauseCategory`, `ContributingFactor`, `EnvironmentalFactorCategory`, `FlightPhase`, `HumanFactorAccident`, `HumanFactorCategory`, `InvestigationReport`, `LandingIMCAccident`, `Location`, `MaintenanceError`, `MechanicalFactorCategory`, `MechanicalFailure`, `Operator`, `PilotError`, `Precaution`, `RootCause`, `WeatherCondition`, `WeatherRelatedCause`.

**Object properties:** `accidentCategory`, `documentedIn`, `documentsAccident`, `hasAccidentAt`, `hasAircraft`, `hasCauseCategory`, `hasFactor`, `hasFlightPhase`, `hasPrecaution`, `hasRootCause`, `hasWeather`, `isInvolvedInAccident`, `occurredAt`, `operatedBy`, `operatesAccident`, `relatedTo`, `suggestsPrecaution`.

**Datatype properties:** `city`, `country`, `eventDate`, `eventTypeCode`, `fatalityCount`, `findingText`, `highestInjuryLevel`, `make`, `model`, `ntsbId`, `phaseName`, `precautionSourceUrl`, `precautionText`, `probableCauseText`, `recommendationId`, `reportSourceUrl`, `reportType`, `sourceEvidenceNote`, `sourceReportText`, `sourceSection`, `sourceTitle`, `sourceUrl`, `state`, `weatherCode`.

Reasoning constructs include `rdfs:subClassOf`, four `owl:inverseOf` pairs, `owl:SymmetricProperty` for `relatedTo`, functional properties, domain/range typing, two property chains (`accidentCategory` and `suggestsPrecaution`), equivalent classes (`LandingIMCAccident`, `HumanFactorAccident`), disjointness axioms, and cardinality restrictions. OWL-RL inference is materialized by RDFLib + `owlrl` and recorded in a separate named graph.

> **Screenshot placeholder:** [INSERT SCREENSHOT: Protégé Ontology Class & Property Hierarchy]

### Knowledge Graph Statistics

| Statistic | Verified value |
|---|---:|
| Accident records | 120 |
| Explicit instance triples | 3,977 |
| Ontology schema triples | 299 |
| Combined explicit triples | 4,276 |
| OWL-RL inferred triples | 5,882 |
| Closure triples | 10,158 |
| Cause categories marked reviewed | 101 / 120 |
| Sourced precautions | 5 |

The graph exceeds the 500 meaningful-triple requirement. Instance counts and schema/data counts are taken from the generated build summary and the phase2 OWL-RL loader summary.

> **Screenshot placeholder:** [INSERT SCREENSHOT: GraphDB Knowledge Graph Visualization]

### Competency Questions and CQ-to-KG Mapping

| CQ ID | Competency question | Type | Classes | Properties | Query file | Mapped result rows |
| --- | --- | --- | --- | --- | --- | --- |
| CQ01 | Which root causes occur in landing accidents with IMC weather and which sourced precautions apply? | Multi-hop | Accident;FlightPhase;WeatherCondition;RootCause;CauseCategory;Precaution | hasFlightPhase;hasWeather;hasRootCause;hasCauseCategory;hasPrecaution | Q08_cause_to_precaution_path.rq | 100 |
| CQ02 | For a specified NTSB event ID what aircraft weather flight phase cause and report evidence are recorded? | Multi-hop | Accident;Aircraft;WeatherCondition;FlightPhase;RootCause;InvestigationReport | ntsbId;hasAircraft;hasWeather;hasFlightPhase;hasRootCause;documentedIn | Q03_report_evidence_optional.rq | 50 |
| CQ03 | Which findings are linked to an accident and which NTSB report documents them? | Multi-hop | Accident;ContributingFactor;InvestigationReport | hasFactor;findingText;documentedIn | Q03_report_evidence_optional.rq | 50 |
| CQ04 | Which report URL supports a probable-cause statement? | LLM-hard (needs this KG's NTSB record + report URL) | Accident;RootCause;InvestigationReport | hasRootCause;probableCauseText;documentedIn;reportSourceUrl | Q03_report_evidence_optional.rq | 50 |
| CQ05 | Which other accidents share a reviewed cause category with a selected accident? | Multi-hop (shared category) | Accident;RootCause;CauseCategory | hasRootCause;hasCauseCategory | Q06_shared_category_accidents.rq | 100 |
| CQ06 | Which reviewed cause categories are inferred to be human-factor categories through the subclass hierarchy? | Inference | RootCause;CauseCategory;HumanFactorCategory | hasCauseCategory;rdf:type;rdfs:subClassOf | Q12_inferred_human_factor_categories.rq | 89 |
| CQ07 | Which five reviewed cause categories are linked to the most fatal accidents? | Aggregation | Accident;RootCause;CauseCategory | fatalityCount;hasRootCause;hasCauseCategory | Q05_top_fatal_cause_categories.rq | 2 |
| CQ08 | How many accidents in the graph occur in each flight phase? | Aggregation | Accident;FlightPhase | hasFlightPhase;phaseName | Q11_accidents_by_phase.rq | 8 |
| CQ09 | Which landing accidents have IMC weather in this subset? | Filtering | Accident;FlightPhase;WeatherCondition | hasFlightPhase;hasWeather;phaseName;weatherCode | Q02_landing_imc_multihop_filter.rq | 20 |
| CQ10 | What source report text and probable-cause wording support an answer about a given event? | LLM-hard (verbatim source text for a specific event) | Accident;RootCause;InvestigationReport | ntsbId;probableCauseText;sourceReportText;reportSourceUrl | Q03_report_evidence_optional.rq | 50 |
| CQ11 | Which accidents have no linked sourced precaution for their reviewed cause category? | OPTIONAL/filtering | Accident;RootCause;CauseCategory;Precaution | hasRootCause;hasCauseCategory;hasPrecaution | Q04_optional_precautions.rq | 100 |
| CQ12 | Which accident-to-precaution paths can be traversed across root cause and category links? | Property path | Accident;RootCause;CauseCategory;Precaution | hasRootCause;hasCauseCategory;hasPrecaution | Q08_cause_to_precaution_path.rq | 100 |
| CQ13 | Which accidents are landing accidents in IMC, classified by the reasoner rather than stored as a type? | Inference (defined class) | Accident;LandingIMCAccident | hasFlightPhase;hasWeather;owl:equivalentClass | Q15_inferred_defined_classes.rq | 2 |
| CQ14 | How many accidents fall under each broad cause category (human, mechanical, environmental) through the class hierarchy? | Aggregation + property path | Accident;RootCause;CauseCategory | hasRootCause;hasCauseCategory;rdf:type;rdfs:subClassOf* | Q14_category_hierarchy_property_path.rq | 3 |
| CQ15 | Which sourced precautions apply to each accident, derived through root cause and category? | Inference (property chain) | Accident;RootCause;CauseCategory;Precaution | suggestsPrecaution (chain of hasRootCause;hasCauseCategory;hasPrecaution) | Q16_inferred_accident_precautions.rq | 50 |

> **Screenshot placeholder:** [INSERT SCREENSHOT: GraphDB SPARQL Query Execution]

## SPARQL Query Outputs

The following queries were executed locally against the loaded SkyCause OWL 2 RL closure. Counts and sample rows below are runtime results, not copied from the CQ mapping's expected-row-count column. Long literal values are shortened for report readability.

### `Q01_accident_list.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>

SELECT ?ntsbId ?date ?phase ?weather
WHERE {
  ?accident a sc:Accident ;
            sc:ntsbId ?ntsbId .
  OPTIONAL { ?accident sc:eventDate ?date }
  OPTIONAL { ?accident sc:hasFlightPhase/sc:phaseName ?phase }
  OPTIONAL { ?accident sc:hasWeather/sc:weatherCode ?weather }
}
ORDER BY ?ntsbId
LIMIT 100
```

**Actual result:** 100 row(s)/triple(s). Sample of up to 6 returned result(s):

| ntsbId | date | phase | weather |
| --- | --- | --- | --- |
| ANC18LA058 | 2018-07-29T09:12:00+00:00 | Enroute | VMC |
| ANC22LA055 | 2022-05-22T07:30:00+00:00 | Takeoff | VMC |
| ANC23LA051 | 2023-07-12T16:24:00+00:00 | Enroute | VMC |
| CEN16FA083 | 2016-01-12T20:54:00+00:00 | Approach | VMC |
| CEN16FA378 | 2016-09-20T18:20:00+00:00 | Takeoff | VMC |
| CEN16LA309 | 2016-08-02T18:30:00+00:00 | Enroute | VMC |

### `Q02_landing_imc_multihop_filter.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>

SELECT ?ntsbId ?causeText ?reportUrl
WHERE {
  ?accident a sc:Accident ;
            sc:ntsbId ?ntsbId ;
            sc:hasFlightPhase/sc:phaseName ?phase ;
            sc:hasWeather/sc:weatherCode ?weather ;
            sc:hasRootCause/sc:probableCauseText ?causeText ;
            sc:documentedIn/sc:reportSourceUrl ?reportUrl .
  FILTER (?phase = "Landing" && ?weather = "IMC")
}
ORDER BY ?ntsbId
```

**Actual result:** 20 row(s)/triple(s). Sample of up to 6 returned result(s):

| ntsbId | causeText | reportUrl |
| --- | --- | --- |
| CEN18CA058 | The pilot's inadequate compensation for crosswind conditions, which resulted in a hard landing and the right main landing gear collapsing. | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/96522/pdf |
| CEN19LA068 | The pilot's failure to maintain altitude during the hover operation while his view was obstructed due to the fogged-over windshield. | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/98887/pdf |
| CEN19LA090 | The flight crew's decision to continue an unstable approach under conditions that exceeded the airplane's landing performance capabilities, which resulted in a runway overrun and impact with terrain. | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/99038/pdf |
| CEN23LA138 | The pilot’s continued flight into icing conditions in an airplane that was not equipped for icing, which led to structural icing, subsequent loss of airplane control and impact with terrain. | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/106905/pdf |
| DCA19CA066 | an inadvertent loss of airspeed and increased pitch attitude prior to touchdown. | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/98874/pdf |
| DCA19MA143 | An extreme loss of braking friction due to heavy rain and the water depth on the ungrooved runway, which resulted in viscous hydroplaning. Contributing to the accident was the operator’s inadequate guidance for evaluating runway braking conditions and condu... | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/99367/pdf |

### `Q03_report_evidence_optional.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>

SELECT ?ntsbId ?causeText ?finding ?reportType ?reportUrl
WHERE {
  ?accident a sc:Accident ;
            sc:ntsbId ?ntsbId ;
            sc:hasRootCause/sc:probableCauseText ?causeText ;
            sc:documentedIn ?report .
  ?report sc:reportType ?reportType .
  OPTIONAL { ?report sc:reportSourceUrl ?reportUrl }
  OPTIONAL { ?accident sc:hasFactor/sc:findingText ?finding }
}
ORDER BY ?ntsbId
LIMIT 50
```

**Actual result:** 50 row(s)/triple(s). Sample of up to 6 returned result(s):

| ntsbId | causeText | finding | reportType | reportUrl |
| --- | --- | --- | --- | --- |
| ANC18LA058 | Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total l... | Aircraft - Aircraft power plant - Engine (reciprocating) - Recip eng rear section - Failure, Aircraft - Aircraft power plant - Engine (reciprocating) - Recip eng cyl section - Fatigue/wear/corrosion, Aircraft - Aircraft handling/service - Maintenance/inspec... | DirectorBrief | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/97949/pdf |
| ANC22LA055 | The pilot’s inadequate preflight inspection, which did not detect a screw in the control yoke column, and his failure to confirm flight control continuity before takeoff. | Personnel issues - Task performance - Inspection - Preflight inspection - Pilot, Personnel issues - Task performance - Use of equip/info - Use of equip/system - Pilot | DirectorBrief | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/105520/pdf |
| ANC23LA051 | A partial loss of engine power due to failure of the No. 1 cylinder intake valve head. | Aircraft - Aircraft power plant - Engine (reciprocating) - Recip eng cyl section - Failure | DirectorBrief | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/192643/pdf |
| CEN16FA083 | The pilot's inadequate preflight planning and inspection, which resulted in a total loss of engine power due to fuel exhaustion. Contributing to the accident was the pilot's failure to maintain an appropriate traffic pattern altitude and distance from the r... | Personnel issues - Task performance - Planning/preparation - Fuel planning - Pilot, Personnel issues - Task performance - Inspection - Preflight inspection - Pilot, Aircraft - Fluids/misc hardware - Fluids - Fuel - Fluid level, Aircraft - Aircraft oper/perf... | DirectorBrief | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/92568/pdf |
| CEN16FA378 | The pilot's improper control inputs during takeoff, which resulted in the exceedance of the airplane's critical angle of attack and subsequent departure stall, and loss of airplane control. | Personnel issues - Action/decision - Action - Incorrect action selection - Pilot, Personnel issues - Task performance - Use of equip/info - Aircraft control - Pilot, Aircraft - Aircraft oper/perf/capability - Performance/control parameters - Angle of attack... | DirectorBrief | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/94044/pdf |
| CEN16LA309 | A loss of engine power due to oil starvation, which resulted from the pilot, who was not a certified airframe and powerplant mechanic, removing the vacuum pump from the engine, and his misconception that he could operate the airplane without the pump. | Personnel issues - Experience/knowledge - Experience/qualifications - Qualification/certification - Pilot, Personnel issues - Task performance - Maintenance - Unauthorized maint/repair - Pilot, Personnel issues - Action/decision - Action - Incorrect action... | DirectorBrief | https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/93785/pdf |

### `Q05_top_fatal_cause_categories.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?category ?categoryLabel (COUNT(DISTINCT ?accident) AS ?fatalAccidentCount)
WHERE {
  ?accident a sc:Accident ;
            sc:fatalityCount ?fatalities ;
            sc:hasRootCause/sc:hasCauseCategory ?category .
  ?category rdfs:label ?categoryLabel .
  FILTER (?fatalities > 0)
}
GROUP BY ?category ?categoryLabel
ORDER BY DESC(?fatalAccidentCount)
LIMIT 5
```

**Actual result:** 2 row(s)/triple(s). Sample of up to 2 returned result(s):

| category | categoryLabel | fatalAccidentCount |
| --- | --- | --- |
| https://w3id.org/skycause/cause-category/PilotError | PilotError | 13 |
| https://w3id.org/skycause/cause-category/WeatherRelatedCause | WeatherRelatedCause | 1 |

### `Q06_shared_category_accidents.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?id1 ?id2 ?categoryLabel ?model1 ?model2
WHERE {
  ?accident1 sc:ntsbId ?id1 ;
             sc:hasRootCause/sc:hasCauseCategory ?category .
  ?accident2 sc:ntsbId ?id2 ;
             sc:hasRootCause/sc:hasCauseCategory ?category .
  ?category rdfs:label ?categoryLabel .
  OPTIONAL { ?accident1 sc:hasAircraft/sc:model ?model1 }
  OPTIONAL { ?accident2 sc:hasAircraft/sc:model ?model2 }
  FILTER (STR(?id1) < STR(?id2))
}
ORDER BY ?categoryLabel ?id1
LIMIT 100
```

**Actual result:** 100 row(s)/triple(s). Sample of up to 6 returned result(s):

| id1 | id2 | categoryLabel | model1 | model2 |
| --- | --- | --- | --- | --- |
| ANC18LA058 | CEN17LA070 | MaintenanceError | R44 | 15AC |
| ANC18LA058 | ERA20LA008 | MaintenanceError | R44 | HAWKER |
| CEN17LA070 | ERA20LA008 | MaintenanceError | 15AC | HAWKER |
| ANC23LA051 | ERA23LA112 | MechanicalFailure | 108 | PA-31-350 |
| ANC23LA051 | WPR18LA248 | MechanicalFailure | 108 | PA28 |
| ANC23LA051 | ERA22LA333 | MechanicalFailure | 108 | 108 |

### `Q07_inferred_inverse_union.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>

SELECT ?subject ?inferredPredicate ?object
WHERE {
  {
    ?subject sc:isInvolvedInAccident ?object .
    BIND(sc:isInvolvedInAccident AS ?inferredPredicate)
  }
  UNION
  {
    ?subject sc:operatesAccident ?object .
    BIND(sc:operatesAccident AS ?inferredPredicate)
  }
  UNION
  {
    ?subject sc:documentsAccident ?object .
    BIND(sc:documentsAccident AS ?inferredPredicate)
  }
  UNION
  {
    ?subject sc:hasAccidentAt ?object .
    BIND(sc:hasAccidentAt AS ?inferredPredicate)
  }
}
LIMIT 20
```

**Actual result:** 20 row(s)/triple(s). Sample of up to 6 returned result(s):

| subject | inferredPredicate | object |
| --- | --- | --- |
| https://w3id.org/skycause/aircraft/GAA19CA585 | https://w3id.org/skycause/isInvolvedInAccident | https://w3id.org/skycause/accident/GAA19CA585 |
| https://w3id.org/skycause/aircraft/DCA20LA013 | https://w3id.org/skycause/isInvolvedInAccident | https://w3id.org/skycause/accident/DCA20LA013 |
| https://w3id.org/skycause/aircraft/CEN18LA341 | https://w3id.org/skycause/isInvolvedInAccident | https://w3id.org/skycause/accident/CEN18LA341 |
| https://w3id.org/skycause/aircraft/GAA17CA365 | https://w3id.org/skycause/isInvolvedInAccident | https://w3id.org/skycause/accident/GAA17CA365 |
| https://w3id.org/skycause/aircraft/GAA18CA363 | https://w3id.org/skycause/isInvolvedInAccident | https://w3id.org/skycause/accident/GAA18CA363 |
| https://w3id.org/skycause/aircraft/ERA19LA221 | https://w3id.org/skycause/isInvolvedInAccident | https://w3id.org/skycause/accident/ERA19LA221 |

### `Q08_cause_to_precaution_path.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?ntsbId ?causeText ?categoryLabel ?precautionText ?sourceUrl
WHERE {
  ?accident a sc:Accident ;
            sc:ntsbId ?ntsbId ;
            sc:hasRootCause/sc:probableCauseText ?causeText ;
            sc:hasRootCause/sc:hasCauseCategory/sc:hasPrecaution ?precaution .
  ?precaution sc:precautionText ?precautionText ;
              sc:precautionSourceUrl ?sourceUrl .
  ?accident sc:hasRootCause/sc:hasCauseCategory/rdfs:label ?categoryLabel .
}
ORDER BY ?ntsbId
LIMIT 100
```

**Actual result:** 100 row(s)/triple(s). Sample of up to 6 returned result(s):

| ntsbId | causeText | categoryLabel | precautionText | sourceUrl |
| --- | --- | --- | --- | --- |
| ANC18LA058 | Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total l... | MaintenanceError | Install, inspect and repair aircraft parts using acceptable methods and techniques and the manufacturer's data, and verify installation before release to service. | https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/99861 |
| ANC22LA055 | The pilot’s inadequate preflight inspection, which did not detect a screw in the control yoke column, and his failure to confirm flight control continuity before takeoff. | PilotError | Assess landing distance before each landing, fly a stabilized approach, and go around when the approach is unstabilized or the runway cannot be used safely. | https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-79A.pdf |
| ANC22LA055 | The pilot’s inadequate preflight inspection, which did not detect a screw in the control yoke column, and his failure to confirm flight control continuity before takeoff. | PilotError | Apply aeronautical decision making: identify hazards, assess risk and use a go/no-go process before and during flight (including fuel, weight and weather decisions). | https://www.faasafety.gov/files/notices/2013/Dec/AC_60-22_ADM.pdf |
| ANC23LA051 | A partial loss of engine power due to failure of the No. 1 cylinder intake valve head. | MechanicalFailure | Inspect engines and components at the intervals and by the methods given in acceptable inspection practices and manufacturer service information to find fatigue, wear and sealing defects early. | https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/99861 |
| CEN16FA083 | The pilot's inadequate preflight planning and inspection, which resulted in a total loss of engine power due to fuel exhaustion. Contributing to the accident was the pilot's failure to maintain an appropriate traffic pattern altitude and distance from the r... | PilotError | Assess landing distance before each landing, fly a stabilized approach, and go around when the approach is unstabilized or the runway cannot be used safely. | https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-79A.pdf |
| CEN16FA083 | The pilot's inadequate preflight planning and inspection, which resulted in a total loss of engine power due to fuel exhaustion. Contributing to the accident was the pilot's failure to maintain an appropriate traffic pattern altitude and distance from the r... | PilotError | Apply aeronautical decision making: identify hazards, assess risk and use a go/no-go process before and during flight (including fuel, weight and weather decisions). | https://www.faasafety.gov/files/notices/2013/Dec/AC_60-22_ADM.pdf |

### `Q11_accidents_by_phase.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>

SELECT ?phase (COUNT(DISTINCT ?accident) AS ?accidentCount)
WHERE {
  ?accident a sc:Accident ;
            sc:hasFlightPhase ?phaseNode .
  ?phaseNode sc:phaseName ?phase .
}
GROUP BY ?phase
ORDER BY DESC(?accidentCount)
```

**Actual result:** 8 row(s)/triple(s). Sample of up to 6 returned result(s):

| phase | accidentCount |
| --- | --- |
| Landing | 54 |
| Enroute | 23 |
| Takeoff | 12 |
| Maneuvering | 10 |
| Initial Climb | 9 |
| Approach | 9 |

### `Q12_inferred_human_factor_categories.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?ntsbId ?causeText ?category
WHERE {
  ?accident a sc:Accident ;
            sc:ntsbId ?ntsbId ;
            sc:hasRootCause ?cause .
  ?cause sc:probableCauseText ?causeText ;
        sc:hasCauseCategory ?category .
  ?category a sc:HumanFactorCategory .
}
ORDER BY ?ntsbId
LIMIT 100
```

**Actual result:** 89 row(s)/triple(s). Sample of up to 6 returned result(s):

| ntsbId | causeText | category |
| --- | --- | --- |
| ANC18LA058 | Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total l... | https://w3id.org/skycause/cause-category/MaintenanceError |
| ANC22LA055 | The pilot’s inadequate preflight inspection, which did not detect a screw in the control yoke column, and his failure to confirm flight control continuity before takeoff. | https://w3id.org/skycause/cause-category/PilotError |
| CEN16FA083 | The pilot's inadequate preflight planning and inspection, which resulted in a total loss of engine power due to fuel exhaustion. Contributing to the accident was the pilot's failure to maintain an appropriate traffic pattern altitude and distance from the r... | https://w3id.org/skycause/cause-category/PilotError |
| CEN16FA378 | The pilot's improper control inputs during takeoff, which resulted in the exceedance of the airplane's critical angle of attack and subsequent departure stall, and loss of airplane control. | https://w3id.org/skycause/cause-category/PilotError |
| CEN17FA147 | The failure of the pilot receiving instruction to recover from the practice stall before the airplane entered a spin and the flight instructor's inadequate monitoring of the pilot receiving instruction and delayed remedial action to recover the airplane. | https://w3id.org/skycause/cause-category/PilotError |
| CEN17LA070 | The improper installation of the left wheel brake torque plate by maintenance personnel, which resulted in the separation of the torque plate from the axle endplate and a loss of directional control during landing. | https://w3id.org/skycause/cause-category/MaintenanceError |

### `Q15_inferred_defined_classes.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>

# Inference-dependent: membership in the two defined (equivalentClass) classes is never stored.
SELECT ?definedClass (COUNT(DISTINCT ?accident) AS ?inferredMembers)
WHERE {
  VALUES ?definedClass { sc:LandingIMCAccident sc:HumanFactorAccident }
  ?accident a ?definedClass .
}
GROUP BY ?definedClass
```

**Actual result:** 2 row(s)/triple(s). Sample of up to 2 returned result(s):

| definedClass | inferredMembers |
| --- | --- |
| https://w3id.org/skycause/LandingIMCAccident | 20 |
| https://w3id.org/skycause/HumanFactorAccident | 89 |

### `Q16_inferred_accident_precautions.rq`

```sparql
PREFIX sc: <https://w3id.org/skycause/>

# Inference-dependent: sc:suggestsPrecaution is derived by a 3-step property chain.
SELECT ?ntsbId ?precautionText ?sourceUrl
WHERE {
  ?accident sc:ntsbId ?ntsbId ;
            sc:suggestsPrecaution ?precaution .
  ?precaution sc:precautionText ?precautionText ;
              sc:precautionSourceUrl ?sourceUrl .
}
ORDER BY ?ntsbId
LIMIT 50
```

**Actual result:** 50 row(s)/triple(s). Sample of up to 6 returned result(s):

| ntsbId | precautionText | sourceUrl |
| --- | --- | --- |
| ANC18LA058 | Install, inspect and repair aircraft parts using acceptable methods and techniques and the manufacturer's data, and verify installation before release to service. | https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/99861 |
| ANC22LA055 | Assess landing distance before each landing, fly a stabilized approach, and go around when the approach is unstabilized or the runway cannot be used safely. | https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-79A.pdf |
| ANC22LA055 | Apply aeronautical decision making: identify hazards, assess risk and use a go/no-go process before and during flight (including fuel, weight and weather decisions). | https://www.faasafety.gov/files/notices/2013/Dec/AC_60-22_ADM.pdf |
| ANC23LA051 | Inspect engines and components at the intervals and by the methods given in acceptable inspection practices and manufacturer service information to find fatigue, wear and sealing defects early. | https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/99861 |
| CEN16FA083 | Assess landing distance before each landing, fly a stabilized approach, and go around when the approach is unstabilized or the runway cannot be used safely. | https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-79A.pdf |
| CEN16FA083 | Apply aeronautical decision making: identify hazards, assess risk and use a go/no-go process before and during flight (including fuel, weight and weather decisions). | https://www.faasafety.gov/files/notices/2013/Dec/AC_60-22_ADM.pdf |

## Symbolic Inference Examples

### Aircraft inverse property

**Explicit facts:** `<https://w3id.org/skycause/accident/ANC18LA058> sc:hasAircraft <https://w3id.org/skycause/aircraft/ANC18LA058>`

**Schema / rule knowledge:** `sc:hasAircraft owl:inverseOf sc:isInvolvedInAccident`

**Inferred fact:** `<https://w3id.org/skycause/aircraft/ANC18LA058> sc:isInvolvedInAccident <https://w3id.org/skycause/accident/ANC18LA058>`

### Subclass inheritance

**Explicit facts:** `<https://w3id.org/skycause/cause-category/MaintenanceError> rdf:type sc:MaintenanceError`

**Schema / rule knowledge:** `sc:MaintenanceError rdfs:subClassOf sc:HumanFactorCategory`

**Inferred fact:** `<https://w3id.org/skycause/cause-category/MaintenanceError> rdf:type sc:HumanFactorCategory`

### Accident-to-precaution property chain

**Explicit facts:** `<https://w3id.org/skycause/accident/ANC18LA058> sc:hasRootCause <https://w3id.org/skycause/root-cause/ANC18LA058>`; `<https://w3id.org/skycause/root-cause/ANC18LA058> sc:hasCauseCategory <https://w3id.org/skycause/cause-category/MaintenanceError>`; `<https://w3id.org/skycause/cause-category/MaintenanceError> sc:hasPrecaution <https://w3id.org/skycause/precaution/MaintenanceError-Install-inspect-and-repair-aircraft-parts-using-acceptable-methods-and-techniques-and-the-manufacturer-s-data-and-verify-installation-before-release-to-service.-https-www.faa.gov-regulations_policies-advisory_circulars-index.cfm-go-document.information-documentID-99861>`

**Schema / rule knowledge:** `sc:suggestsPrecaution` is the chain `hasRootCause / hasCauseCategory / hasPrecaution`.

**Inferred fact:** `<https://w3id.org/skycause/accident/ANC18LA058> sc:suggestsPrecaution <https://w3id.org/skycause/precaution/MaintenanceError-Install-inspect-and-repair-aircraft-parts-using-acceptable-methods-and-techniques-and-the-manufacturer-s-data-and-verify-installation-before-release-to-service.-https-www.faa.gov-regulations_policies-advisory_circulars-index.cfm-go-document.information-documentID-99861>`

## 2. Independent Research and Literature Review

### Knowledge Graph Embeddings and Link Prediction

TransE represents entities and relations as vectors and scores a candidate triple using a translation such as **h + r ≈ t**. A lower distance indicates a more compatible triple within the learned model; the score is not a probability and must not be interpreted as verified evidence. SkyCause trains a NumPy TransE model with negative sampling on URI-to-URI instance triples, then evaluates a deterministic held-out set using filtered head and tail ranks. This reference informed the translation-based scoring function and the decision to keep predicted links separately labeled from OWL-RL facts [1].

### Symbolic Ontology Reasoning

OWL 2 RL is a rule-oriented OWL profile designed to support scalable rule-based reasoning over RDF graphs. RDFS subclass statements, inverse properties, symmetric properties, property chains, and class expressions can derive additional statements from explicit facts and schema axioms. SkyCause applies the `owlrl` OWL-RL closure over the exact Iteration 1 schema and instance data, preserving explicit triples and materializing only set-difference additions into a named inferred graph [2]. The ontology documentation and source inference examples informed the three verifiable demonstrations above.

### Knowledge-Grounded LLMs and GraphRAG

Retrieval-Augmented Generation conditions a language model on retrieved evidence rather than relying only on model parameters [3]. GraphRAG and KG-RAG extend retrieval around graph entities, relationships, and multi-hop context; recent work surveys ways to connect LLM reasoning with structured KG knowledge [4, 5]. These works informed the query-time entity/intent linking, SPARQL subgraph retrieval, structured provenance, and prompt instruction that predictions are hypotheses rather than facts. The current benchmark artifacts were generated offline, and the newly configured Gemini request is blocked by the Google project's HTTP 403 free-tier billing restriction; the generated answer fields in these artifacts are offline evidence renderings and **must not be described as LLM generations**.

### References and Implementation Influence

1. Bordes, A., Usunier, N., Garcia-Duran, A., Weston, J., & Yakhnenko, O. (2013). *Translating Embeddings for Modeling Multi-relational Data*. NeurIPS. https://papers.nips.cc/paper/5071-translating-embeddings-for-modeling-multi-relational-data. **Informed:** TransE translation scoring and link prediction evaluation; the SkyCause implementation applies a lightweight NumPy version to its URI graph.
2. W3C. (2012). *OWL 2 Web Ontology Language Profiles (Second Edition), OWL 2 RL*. https://www.w3.org/TR/owl2-profiles/. **Informed:** selection of the OWL-RL entailment regime and the interpretation of subclass, inverse, and chain-based inferences.
3. Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS. DOI: 10.48550/arXiv.2005.11401. https://arxiv.org/abs/2005.11401. **Informed:** retrieving external evidence at answer time and constraining responses to retrieved context.
4. Edge, D. et al. (2024). *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*. arXiv:2404.16130. https://arxiv.org/abs/2404.16130. **Informed:** graph-oriented retrieval and query-focused context construction; SkyCause uses local SPARQL/subgraph retrieval rather than claiming to reproduce Microsoft's GraphRAG system.
5. Pan, S. et al. (2024). *Unifying Large Language Models and Knowledge Graphs: A Roadmap*. IEEE Transactions on Knowledge and Data Engineering. DOI: 10.1109/TKDE.2024.3352100. https://arxiv.org/abs/2306.08302. **Informed:** the integration framing for LLMs and structured knowledge, including retrieval, reasoning, and grounding as separate stages.
6. RDFLib project. *RDFLib documentation*. https://rdflib.readthedocs.io/; OWL-RL project. https://owl-rl.readthedocs.io/. **Informed:** parsing, SPARQL execution, graph handling, and rule-closure implementation used by the loader and evaluation scripts.

## 3. Modern Knowledge Graph Reasoning: Option D

The hybrid pipeline maintains two complementary reasoning modes. The symbolic branch runs OWL 2 RL over the source ontology and instance graph; matching closure statements are labeled `[SYMBOLICALLY INFERRED]`. The embedding branch learns TransE vectors over URI-to-URI instance links and returns similarity scores or ranked missing-link candidates; these are labeled `[EMBEDDING PREDICTION (Score: X.XX)]`, are not calibrated probabilities, and never count as evidence for an answer. Source triples retain `[EXPLICIT FACT]` provenance. The application uses retrieved explicit/inferred evidence to answer and exposes predictions separately as optional hypotheses.

**Evaluation split:** 1,789 training triples; 199 held-out triples; 922 entities; 14 relations; 20 epochs; embedding dimension 64. The split preserves a training occurrence for every test entity and relation.

| Metric | Value |
|---|---:|
| MRR | 0.1455 |
| Hits@1 | 0.0829 |
| Hits@3 | 0.1608 |
| Hits@10 | 0.2814 |

MRR is the mean reciprocal filtered rank; Hits@K is the fraction of target entities ranked within the top K after filtering other known true triples. The current values are one seeded run on a small, sparsely annotated graph; they are not evidence of operational aviation performance.

> **Screenshot placeholder:** [INSERT SCREENSHOT: Modern KG Reasoning Output]

### Representative Embedding Results

The following actual held-out rankings, cosine similarities, and predicted links are copied from `outputs/reasoning_examples.md`. Similarity and prediction values are model scores only.

# SkyCause Link Prediction Evaluation

TransE is trained on URI-to-URI instance triples only. A deterministic held-out split is evaluated with filtered head and tail ranks; ranking scores are not probabilities.

## Metrics

| Metric | Value |
|---|---:|
| training_triples | 1789 |
| test_triples | 199 |
| entities | 922 |
| relations | 14 |
| epochs | 20 |
| dimension | 64 |
| mrr | 0.1455 |
| hits_at_1 | 0.0829 |
| hits_at_3 | 0.1608 |
| hits_at_10 | 0.2814 |

## Held-out examples

- `https://w3id.org/skycause/accident/ERA16LA162 https://w3id.org/skycause/hasAircraft https://w3id.org/skycause/aircraft/ERA16LA162`; head rank 779, tail rank 180.
- `https://w3id.org/skycause/accident/WPR23LA099 https://w3id.org/skycause/occurredAt https://w3id.org/skycause/location/Rich-County-Utah-United-States`; head rank 126, tail rank 208.
- `https://w3id.org/skycause/accident/GAA18CA238 https://w3id.org/skycause/hasRootCause https://w3id.org/skycause/root-cause/GAA18CA238`; head rank 119, tail rank 298.
- `https://w3id.org/skycause/accident/ERA18FA200 http://www.w3.org/1999/02/22-rdf-syntax-ns#type https://w3id.org/skycause/Accident`; head rank 362, tail rank 29.
- `https://w3id.org/skycause/accident/GAA17CA524 https://w3id.org/skycause/occurredAt https://w3id.org/skycause/location/Oshkosh-Wisconsin-United-States`; head rank 727, tail rank 155.
- `https://w3id.org/skycause/report/ERA19CA002 http://www.w3.org/1999/02/22-rdf-syntax-ns#type https://w3id.org/skycause/InvestigationReport`; head rank 555, tail rank 4.
- `https://w3id.org/skycause/accident/WPR23LA292 http://www.w3.org/1999/02/22-rdf-syntax-ns#type https://w3id.org/skycause/Accident`; head rank 159, tail rank 6.
- `https://w3id.org/skycause/root-cause/ANC22LA055 https://w3id.org/skycause/hasCauseCategory https://w3id.org/skycause/cause-category/PilotError`; head rank 380, tail rank 1.
- `https://w3id.org/skycause/root-cause/GAA18CA018 http://www.w3.org/1999/02/22-rdf-syntax-ns#type https://w3id.org/skycause/RootCause`; head rank 376, tail rank 44.
- `https://w3id.org/skycause/root-cause/ERA22LA132 http://www.w3.org/1999/02/22-rdf-syntax-ns#type https://w3id.org/skycause/RootCause`; head rank 164, tail rank 5.

## Entity Similarity

Anchor entity: `https://w3id.org/skycause/accident/ANC18LA058`

- `https://w3id.org/skycause/accident/ERA23LA020`; cosine similarity 0.5623.
- `https://w3id.org/skycause/accident/WPR22FA197`; cosine similarity 0.5459.
- `https://w3id.org/skycause/accident/CEN17FA147`; cosine similarity 0.4772.
- `https://w3id.org/skycause/accident/GAA18CA187`; cosine similarity 0.4747.
- `https://w3id.org/skycause/accident/GAA18CA477`; cosine similarity 0.4725.

## Predicted Links (Unverified)

- [EMBEDDING PREDICTION (Score: 0.04)] `(https://w3id.org/skycause/accident/ANC18LA058, https://w3id.org/skycause/hasRootCause, https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/174544/pdf)`; not asserted as a fact.
- [EMBEDDING PREDICTION (Score: 0.04)] `(https://w3id.org/skycause/accident/ANC18LA058, https://w3id.org/skycause/hasRootCause, https://w3id.org/skycause/root-cause/GAA16CA344)`; not asserted as a fact.
- [EMBEDDING PREDICTION (Score: 0.04)] `(https://w3id.org/skycause/accident/ANC18LA058, https://w3id.org/skycause/hasRootCause, https://w3id.org/skycause/root-cause/ERA22LA150)`; not asserted as a fact.
- [EMBEDDING PREDICTION (Score: 0.04)] `(https://w3id.org/skycause/accident/ANC18LA058, https://w3id.org/skycause/hasRootCause, https://w3id.org/skycause/root-cause/ERA23LA112)`; not asserted as a fact.
- [EMBEDDING PREDICTION (Score: 0.04)] `(https://w3id.org/skycause/accident/ANC18LA058, https://w3id.org/skycause/hasRootCause, https://w3id.org/skycause/root-cause/CEN19LA068)`; not asserted as a fact.

## 4. Knowledge-Grounded LLM Application Architecture

The implemented flow is **User question → entity/intent linking → generated SPARQL and subgraph retrieval → provenance separation → grounded prompt → natural-language answer + evidence**. The pipeline returns linked URI entities, the query, explicit records, inferred records, predicted hypotheses, answer text, and backend name as structured fields. OpenAI, Gemini, and local Ollama backends are selected through environment configuration; secrets are read from `.env` and are not embedded in source.

The anti-hallucination guardrail checks retrieved explicit and inferred records before any answer-generation call. If both are empty, the pipeline returns: **“The SkyCause Knowledge Graph lacks sufficient evidence to answer this question.”** Predicted links alone do not pass this evidence check. The app also exposes a SPARQL runner and an LLM-only comparison panel.

**Audited output status:** benchmark artifact backend `offline`. The current `.env` selects Gemini and contains a key, but preflight returned HTTP 403 because billing must be enabled for this Google project. The existing outputs therefore still contain an unavailable LLM-only message and deterministic offline graph rendering. No claim is made that these are real LLM responses.

> **Screenshot placeholder:** [INSERT SCREENSHOT: Streamlit App Answering a Domain Question with Provenance]

> **Screenshot placeholder:** [INSERT SCREENSHOT: Streamlit App Refusing an Out-of-Scope / Insufficient-Evidence Question]

## 5. LLM-Only vs. KG-Grounded Comparative Evaluation (10 CQs)

The current table contains all 10 selected original competency questions. Expected-answer excerpts are generated from each CQ's mapped Iteration 1 SPARQL query on the reasoned graph. The table was generated with backend offline: no external LLM was called. The current Gemini config passed key-presence detection but its preflight request returned HTTP 403 due the project's free-tier billing restriction. Consequently, the first answer column is unavailable, the second is a deterministic offline graph renderer, and correctness is N/A rather than an assessed score.

**Quantitative status:** LLM-only correctness assessed: 0/10; KG-grounded correctness assessed: 0/10. Correct answers recorded: A=0, B=0, but neither count is an accuracy estimate because no answers were judged. Evidence available in the KG-grounded run: A=0/10 for LLM-only KG evidence (none by design), B=8/10 for graph retrieval. Unsupported-claim/hallucination rate: **not assessable without actual LLM outputs and human fact checking**.

Qualitatively, named-event lookup and graph-wide landing/IMC or hierarchy queries can return useful graph context. A generic question referring to an unspecified “selected accident” lacks the entity needed for a specific shared-category answer and is refused. Current evidence rendering may return a limited subgraph rather than a concise answer, and benchmark correctness uses no automatic verdict in offline mode. A valid final A/B study requires configuring one model, using the same model and temperature in both conditions, recording the actual responses, and reviewing each against verified references.

<!-- LANDSCAPE START -->
| CQ / Question | Expected Answer | LLM Only | KG-Grounded | Correct? (A / B) | Evidence Available? (A / B) |
| --- | --- | --- | --- | --- | --- |
| CQ01: Which root causes occur in landing accidents with IMC weather and which sourced precautions apply? | 100 query result(s); sample: ANC18LA058 \| Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total loss of engine power. Contributing to the accident was a mechanic's failure to identify metallic particles contained in the oil filter element at the most recent 100-hour inspection. \| MaintenanceErr... | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | SkyCause evidence for 'Which root causes occur in landing accidents with IMC weather and which sourced precautions apply?': CEN19LA068: has root cause The pilot's failure to maintain altitude during the hover operation while his view was obstructed due to the fogged-over windshield.. PilotError: 22 rdf syntax ns#type Cause category. PilotError: 22 rdf syntax ns#type Pilot error. PilotError: rdf schema#label PilotError. PilotError: has sourced precaution PilotError Apply aeronautical decision... | N/A / N/A | No / Yes |
| CQ02: For a specified NTSB event ID what aircraft weather flight phase cause and report evidence are recorded? | 50 query result(s); sample: ANC18LA058 \| Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total loss of engine power. Contributing to the accident was a mechanic's failure to identify metallic particles contained in the oil filter element at the most recent 100-hour inspection. \| Aircraft - Airc... | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | The SkyCause Knowledge Graph lacks sufficient evidence to answer this question. | N/A / N/A | No / No |
| CQ03: Which findings are linked to an accident and which NTSB report documents them? | 50 query result(s); sample: ANC18LA058 \| Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total loss of engine power. Contributing to the accident was a mechanic's failure to identify metallic particles contained in the oil filter element at the most recent 100-hour inspection. \| Aircraft - Airc... | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | SkyCause evidence for 'Which findings are linked to an accident and which NTSB report documents them?': CEN17LA166: documented in CEN17LA166. CEN17LA166: has contributing factor CEN17LA166. CEN17LA166: NTSB event identifier CEN17LA166. CEN19LA068: documented in CEN19LA068. CEN19LA068: has contributing factor CEN19LA068. CEN19LA068: NTSB event identifier CEN19LA068. CEN23LA138: documented in CEN23LA138. CEN23LA138: has contributing factor CEN23LA138. | N/A / N/A | No / Yes |
| CQ04: Which report URL supports a probable-cause statement? | 50 query result(s); sample: ANC18LA058 \| Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total loss of engine power. Contributing to the accident was a mechanic's failure to identify metallic particles contained in the oil filter element at the most recent 100-hour inspection. \| Aircraft - Airc... | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | SkyCause evidence for 'Which report URL supports a probable-cause statement?': CEN19LA068: documented in CEN19LA068. CEN19LA068: has root cause The pilot's failure to maintain altitude during the hover operation while his view was obstructed due to the fogged-over windshield.. CEN19LA068: NTSB event identifier CEN19LA068. ERA22LA182: documented in ERA22LA182. ERA22LA182: NTSB event identifier ERA22LA182. WPR18FA074: documented in WPR18FA074. WPR18FA074: has root cause A loss of control follow... | N/A / N/A | No / Yes |
| CQ05: Which other accidents share a reviewed cause category with a selected accident? | 100 query result(s); sample: ANC18LA058 \| ERA20LA008 \| MaintenanceError \| R44 \| HAWKER; ANC18LA058 \| CEN17LA070 \| MaintenanceError \| R44 \| 15AC; CEN17LA070 \| ERA20LA008 \| MaintenanceError \| 15AC \| HAWKER | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | The SkyCause Knowledge Graph lacks sufficient evidence to answer this question. | N/A / N/A | No / No |
| CQ06: Which reviewed cause categories are inferred to be human-factor categories through the subclass hierarchy? | 89 query result(s); sample: ANC18LA058 \| Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total loss of engine power. Contributing to the accident was a mechanic's failure to identify metallic particles contained in the oil filter element at the most recent 100-hour inspection. \| https://w3id.or... | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | SkyCause evidence for 'Which reviewed cause categories are inferred to be human-factor categories through the subclass hierarchy?': Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the s: has reviewed cause category MaintenanceError. Maintenance personnel's application of insufficient preload on the attachment... | N/A / N/A | No / Yes |
| CQ09: Which landing accidents have IMC weather in this subset? | 20 query result(s); sample: CEN18CA058 \| The pilot's inadequate compensation for crosswind conditions, which resulted in a hard landing and the right main landing gear collapsing. \| https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/96522/pdf; CEN19LA068 \| The pilot's failure to maintain altitude during the hover operation while his view was obstructed due to the fogged-over windshield. \| https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestRep... | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | SkyCause evidence for 'Which landing accidents have IMC weather in this subset?': CEN19LA068: has root cause The pilot's failure to maintain altitude during the hover operation while his view was obstructed due to the fogged-over windshield.. PilotError: 22 rdf syntax ns#type Cause category. PilotError: 22 rdf syntax ns#type Pilot error. PilotError: rdf schema#label PilotError. PilotError: has sourced precaution PilotError Apply aeronautical decision making identify hazards assess risk and us... | N/A / N/A | No / Yes |
| CQ12: Which accident-to-precaution paths can be traversed across root cause and category links? | 100 query result(s); sample: ANC18LA058 \| Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the subsequent total loss of engine power. Contributing to the accident was a mechanic's failure to identify metallic particles contained in the oil filter element at the most recent 100-hour inspection. \| MaintenanceErr... | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | SkyCause evidence for 'Which accident-to-precaution paths can be traversed across root cause and category links?': CEN16FA083: has root cause The pilot's inadequate preflight planning and inspection, which resulted in a total loss of engine power due to fuel exhaustion. Contributing to the accident was the pilot's failure to maintain an appropriate traffic pattern altitude and di. CEN17FA071: has root cause The loss of control in flight for reasons that could not be determined because of the... | N/A / N/A | No / Yes |
| CQ13: Which accidents are landing accidents in IMC, classified by the reasoner rather than stored as a type? | 2 query result(s); sample: https://w3id.org/skycause/LandingIMCAccident \| 20; https://w3id.org/skycause/HumanFactorAccident \| 89 | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | SkyCause evidence for 'Which accidents are landing accidents in IMC, classified by the reasoner rather than stored as a type?': ERA23FA194: has root cause The pilot’s failure to engage the turbocharger for takeoff and his improper decision to continue the takeoff with partial power, rather than reject the takeoff.. | N/A / N/A | No / Yes |
| CQ15: Which sourced precautions apply to each accident, derived through root cause and category? | 50 query result(s); sample: ANC18LA058 \| Install, inspect and repair aircraft parts using acceptable methods and techniques and the manufacturer's data, and verify installation before release to service. \| https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/99861; ANC22LA055 \| Apply aeronautical decision making: identify hazards, assess risk and use a go/no-go process before and during flight (including fuel, weight and weather decisions).... | LLM-only answer unavailable: configure OpenAI, Gemini, or Ollama to run this baseline. | SkyCause evidence for 'Which sourced precautions apply to each accident, derived through root cause and category?': CEN19LA068: has root cause The pilot's failure to maintain altitude during the hover operation while his view was obstructed due to the fogged-over windshield.. CEN19LA068: NTSB event identifier CEN19LA068. PilotError: 22 rdf syntax ns#type Cause category. PilotError: 22 rdf syntax ns#type Pilot error. PilotError: rdf schema#label PilotError. PilotError: has sourced precaution P... | N/A / N/A | No / Yes |
<!-- LANDSCAPE END -->

## 6. Explainability and Provenance: Three System Traces

The three traces below preserve the generated example outputs. `[EXPLICIT FACT]` denotes a stored source triple; `[SYMBOLICALLY INFERRED]` denotes an OWL-RL addition; `[EMBEDDING PREDICTION (Score: X.XX)]` denotes an unverified candidate. Since the audited backend is offline, the text is not an LLM-generated response.

# Explainability and Provenance Traces

## Example 1: For NTSB event ANC18LA058, what aircraft, weather, flight phase, cause and report evidence are recorded?

### Explicit Knowledge
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/documentedIn> <https://w3id.org/skycause/report/ANC18LA058> .`
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/hasAircraft> <https://w3id.org/skycause/aircraft/ANC18LA058> .`
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/hasFlightPhase> <https://w3id.org/skycause/flight-phase/enroute> .`
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/hasRootCause> <https://w3id.org/skycause/root-cause/ANC18LA058> .`
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/hasWeather> <https://w3id.org/skycause/weather/vmc> .`

### Inferred Knowledge
- [SYMBOLICALLY INFERRED] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/accidentCategory> <https://w3id.org/skycause/cause-category/MaintenanceError> .`

### Predicted Links (Hypotheses Only)
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/174544/pdf` (not asserted as fact).
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://w3id.org/skycause/root-cause/GAA16CA344` (not asserted as fact).
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://w3id.org/skycause/root-cause/ERA22LA150` (not asserted as fact).

### Generated Text (offline deterministic evidence rendering; not an LLM response)
SkyCause evidence for 'For NTSB event ANC18LA058, what aircraft, weather, flight phase, cause and report evidence are recorded?': ANC18LA058: documented in ANC18LA058. ANC18LA058: has aircraft ANC18LA058. ANC18LA058: has flight phase enroute. ANC18LA058: has root cause Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the s. ANC18LA058: has weather condition vmc. ANC18LA058: accident cause category MaintenanceError.

### SPARQL
```sparql
PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?s ?p ?o } WHERE {
  {
    VALUES ?s { <https://w3id.org/skycause/accident/ANC18LA058> }
    ?s ?p ?o . FILTER (?p IN (<https://w3id.org/skycause/hasRootCause>, <https://w3id.org/skycause/hasCauseCategory>, <https://w3id.org/skycause/accidentCategory>, <https://w3id.org/skycause/documentedIn>, <https://w3id.org/skycause/reportSourceUrl>, <https://w3id.org/skycause/sourceReportText>, <https://w3id.org/skycause/hasAircraft>, <https://w3id.org/skycause/make>, <https://w3id.org/skycause/model>, <https://w3id.org/skycause/hasWeather>, <https://w3id.org/skycause/weatherCode>, <https://w3id.org/skycause/hasFlightPhase>, <https://w3id.org/skycause/phaseName>))
  } UNION {
    VALUES ?o { <https://w3id.org/skycause/accident/ANC18LA058> }
    ?s ?p ?o . FILTER (?p IN (<https://w3id.org/skycause/hasRootCause>, <https://w3id.org/skycause/hasCauseCategory>, <https://w3id.org/skycause/accidentCategory>, <https://w3id.org/skycause/documentedIn>, <https://w3id.org/skycause/reportSourceUrl>, <https://w3id.org/skycause/sourceReportText>, <https://w3id.org/skycause/hasAircraft>, <https://w3id.org/skycause/make>, <https://w3id.org/skycause/model>, <https://w3id.org/skycause/hasWeather>, <https://w3id.org/skycause/weatherCode>, <https://w3id.org/skycause/hasFlightPhase>, <https://w3id.org/skycause/phaseName>))
  }
}
LIMIT 500
```

## Example 2: Which other accidents share a reviewed cause category with NTSB event ANC18LA058?

### Explicit Knowledge
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/hasFlightPhase> <https://w3id.org/skycause/flight-phase/enroute> .`
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/hasRootCause> <https://w3id.org/skycause/root-cause/ANC18LA058> .`

### Inferred Knowledge
- [SYMBOLICALLY INFERRED] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/accidentCategory> <https://w3id.org/skycause/cause-category/MaintenanceError> .`

### Predicted Links (Hypotheses Only)
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/174544/pdf` (not asserted as fact).
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://w3id.org/skycause/root-cause/GAA16CA344` (not asserted as fact).
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://w3id.org/skycause/root-cause/ERA22LA150` (not asserted as fact).

### Generated Text (offline deterministic evidence rendering; not an LLM response)
SkyCause evidence for 'Which other accidents share a reviewed cause category with NTSB event ANC18LA058?': ANC18LA058: has flight phase enroute. ANC18LA058: has root cause Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the s. ANC18LA058: accident cause category MaintenanceError.

### SPARQL
```sparql
PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?s ?p ?o } WHERE {
  {
    VALUES ?s { <https://w3id.org/skycause/accident/ANC18LA058> }
    ?s ?p ?o . FILTER (?p IN (<https://w3id.org/skycause/hasRootCause>, <https://w3id.org/skycause/hasCauseCategory>, <https://w3id.org/skycause/accidentCategory>, <https://w3id.org/skycause/relatedTo>, <https://w3id.org/skycause/hasFlightPhase>))
  } UNION {
    VALUES ?o { <https://w3id.org/skycause/accident/ANC18LA058> }
    ?s ?p ?o . FILTER (?p IN (<https://w3id.org/skycause/hasRootCause>, <https://w3id.org/skycause/hasCauseCategory>, <https://w3id.org/skycause/accidentCategory>, <https://w3id.org/skycause/relatedTo>, <https://w3id.org/skycause/hasFlightPhase>))
  }
}
LIMIT 500
```

## Example 3: Which report documents NTSB event ANC18LA058 and what is its probable cause?

### Explicit Knowledge
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/documentedIn> <https://w3id.org/skycause/report/ANC18LA058> .`
- [EXPLICIT FACT] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/hasRootCause> <https://w3id.org/skycause/root-cause/ANC18LA058> .`

### Inferred Knowledge
- [SYMBOLICALLY INFERRED] `<https://w3id.org/skycause/accident/ANC18LA058> <https://w3id.org/skycause/accidentCategory> <https://w3id.org/skycause/cause-category/MaintenanceError> .`

### Predicted Links (Hypotheses Only)
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/174544/pdf` (not asserted as fact).
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://w3id.org/skycause/root-cause/GAA16CA344` (not asserted as fact).
- [EMBEDDING PREDICTION (Score: 0.04)] `https://w3id.org/skycause/accident/ANC18LA058 https://w3id.org/skycause/hasRootCause https://w3id.org/skycause/root-cause/ERA22LA150` (not asserted as fact).

### Generated Text (offline deterministic evidence rendering; not an LLM response)
SkyCause evidence for 'Which report documents NTSB event ANC18LA058 and what is its probable cause?': ANC18LA058: documented in ANC18LA058. ANC18LA058: has root cause Maintenance personnel's application of insufficient preload on the attachment hardware for the idler gear shaft during engine overhaul, which resulted in the dismounting of the idler gear shaft assembly due to wear and deformation and the s. ANC18LA058: accident cause category MaintenanceError.

### SPARQL
```sparql
PREFIX sc: <https://w3id.org/skycause/>
CONSTRUCT { ?s ?p ?o } WHERE {
  {
    VALUES ?s { <https://w3id.org/skycause/accident/ANC18LA058> }
    ?s ?p ?o . FILTER (?p IN (<https://w3id.org/skycause/hasRootCause>, <https://w3id.org/skycause/hasCauseCategory>, <https://w3id.org/skycause/accidentCategory>, <https://w3id.org/skycause/documentedIn>, <https://w3id.org/skycause/reportSourceUrl>, <https://w3id.org/skycause/sourceReportText>))
  } UNION {
    VALUES ?o { <https://w3id.org/skycause/accident/ANC18LA058> }
    ?s ?p ?o . FILTER (?p IN (<https://w3id.org/skycause/hasRootCause>, <https://w3id.org/skycause/hasCauseCategory>, <https://w3id.org/skycause/accidentCategory>, <https://w3id.org/skycause/documentedIn>, <https://w3id.org/skycause/reportSourceUrl>, <https://w3id.org/skycause/sourceReportText>))
  }
}
LIMIT 500
```

## 7. Team Contributions

| Team Member | GitHub Username | Iteration 1 & 2 Responsibilities | Representative Commit Hashes / Links |
| --- | --- | --- | --- |
| Muhammad Aun (24i-0003) | [Insert username] | [Enter verified individual responsibilities] | [Insert representative commit links] |
| Muhammad Bin Shahid (24i-2517) | [Insert username] | [Enter verified individual responsibilities] | [Insert representative commit links] |
| Maaz Sher (24i-0083) | [Insert username] | [Enter verified individual responsibilities] | [Insert representative commit links] |

## Limitations and Finalization Checklist

- The cause-category annotations are drafts and require team verification; 19 event mappings are unfilled.
- Five precautions are general category-level guidance; they are not event-specific recommendations and paragraph-level citations remain incomplete.
- Weather codes are limited to IMC/VMC; the graph does not establish fog or measured visibility.
- TransE scores are uncalibrated ranking values from a small graph; predictions must not be presented as confirmed facts.
- The audited A/B outputs are offline fallbacks, not LLM evaluation. Enable billing for the configured Gemini project (or configure an accessible backend), rerun the benchmark, and complete human correctness review before claiming comparative results.
- Insert actual, captioned Protégé, GraphDB, application, reasoning, and refusal screenshots. Add the accessible external demo link, repository URL, usernames, contributions, and final commit hash.
- Verify the repository history, instructor access, live laptop setup, and final PDF export before the deadline.

## Submission Metadata to Complete

**GitHub repository:** [Insert URL]  
**Final commit hash:** [Insert exact hash]  
**Demo recording:** [Insert external 3–5 minute link]  
**Exported PDF:** `AI3001_Iteration2_SkyCause.pdf` (upload only this consolidated PDF to Google Classroom).

---
Generated from the checked-in SkyCause Iteration 1 assets and current `phase2/outputs/`. Query results were re-executed against the local OWL-RL closure during report generation.
