# Data cleaning, transformation and URI design

**Source:** NTSB aviation records, `final_reports_2016-23_cons_2024-12-24.csv` (Zenodo record 17096333). Semicolon-delimited, 7,462 rows, 48 columns (7,380 ACC, 81 INC, 1 OCC). Event years present: 2016-2019 and 2022-2023.

## Cleaning and selection (script: `scripts/build_graph.py`, seed 14)
1. Parse with Python's csv module so multiline report text is preserved.
2. Keep `EventType = ACC` rows with a non-empty `NtsbNo` and `ProbableCause`; de-duplicate on `NtsbNo`.
3. Sample 120 rows: up to 20 landing + IMC rows first, the rest spread evenly across years. Result: `cleaned_subset.csv`.
4. Dates are converted to `xsd:dateTime`; injury counts to `xsd:integer`; blank operator/phase/location fields produce no triple (no placeholder values).
5. Weather is kept as the source code (IMC/VMC). IMC is not treated as fog or as a visibility value. `ReportType` is preserved because most rows are DirectorBrief, not full final reports.

## Annotation (human-review layer)
- `cause_categories_reviewed.csv`: 101 of 120 events assigned PilotError (86), MechanicalFailure (7), WeatherRelatedCause (5) or MaintenanceError (3), from the NTSB probable-cause wording. 19 are left blank (wildlife strikes, undetermined causes, other cases). **Draft prepared by Claude; team members must verify and replace the ReviewedBy field.**
- `precautions_sourced.csv`: 5 precautions from FAA advisory circulars (AC 91-79A, AC 60-22, AC 43.13-1B, AC 00-45H), each with a source URL. They are general guidance per category, not accident-specific recommendations. Exact paragraph numbers are still to be added.
- The builder derives `relatedTo` links between accidents with the same cause category and flight phase.

## URI design
Base `https://w3id.org/skycause/`. Classes and properties sit directly under it (`sc:Accident`, `sc:hasRootCause`).
| Resource | Pattern | Example |
|---|---|---|
| Accident (per event) | `accident/{NtsbNo}` | `accident/ANC18LA058` |
| Aircraft, RootCause, ContributingFactor, Report | `aircraft/`, `root-cause/`, `factor/`, `report/` + `{NtsbNo}` | `root-cause/ANC18LA058` |
| Shared resources | slug of normalized label | `flight-phase/landing`, `weather/imc`, `location/Bettles-Alaska-United-States`, `operator/Quicksilver-Air-Inc` |
| Cause category | category name | `cause-category/MaintenanceError` |
| Precaution | slug of category + text + URL | `precaution/MaintenanceError-...` |
Rationale: the NTSB number gives stable, human-readable, per-event URIs; shared entities (phase, weather, location) get one URI so they connect many accidents and make multi-hop queries possible.
