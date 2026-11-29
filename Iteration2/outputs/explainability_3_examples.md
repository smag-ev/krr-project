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

### Generated Natural Language Answer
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

### Generated Natural Language Answer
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

### Generated Natural Language Answer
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
