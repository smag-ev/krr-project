from __future__ import annotations

import argparse
import csv
import json
import random
import re
import shutil
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef, XSD


BASE = Namespace("https://w3id.org/skycause/")
SCHEMA_TTL = '''@prefix sc: <https://w3id.org/skycause/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

sc: a owl:Ontology ;
    rdfs:label "SkyCause aviation safety ontology" ;
    rdfs:comment "A provenance-aware model for NTSB aviation event records, reviewed cause categories, and sourced precautions." .

sc:Accident a owl:Class ; rdfs:label "Accident" .
sc:Aircraft a owl:Class ; rdfs:label "Aircraft" .
sc:Operator a owl:Class ; rdfs:label "Operator" .
sc:WeatherCondition a owl:Class ; rdfs:label "Weather condition" .
sc:FlightPhase a owl:Class ; rdfs:label "Flight phase" .
sc:ContributingFactor a owl:Class ; rdfs:label "Contributing factor" .
sc:RootCause a owl:Class ; rdfs:label "Root cause" .
sc:CauseCategory a owl:Class ; rdfs:label "Cause category" .
sc:HumanFactorCategory a owl:Class ; rdfs:subClassOf sc:CauseCategory ; rdfs:label "Human factor category" .
sc:MechanicalFactorCategory a owl:Class ; rdfs:subClassOf sc:CauseCategory ; rdfs:label "Mechanical factor category" .
sc:EnvironmentalFactorCategory a owl:Class ; rdfs:subClassOf sc:CauseCategory ; rdfs:label "Environmental factor category" .
sc:PilotError a owl:Class ; rdfs:subClassOf sc:HumanFactorCategory ; rdfs:label "Pilot error" .
sc:MaintenanceError a owl:Class ; rdfs:subClassOf sc:HumanFactorCategory ; rdfs:label "Maintenance error" .
sc:MechanicalFailure a owl:Class ; rdfs:subClassOf sc:MechanicalFactorCategory ; rdfs:label "Mechanical failure" .
sc:WeatherRelatedCause a owl:Class ; rdfs:subClassOf sc:EnvironmentalFactorCategory ; rdfs:label "Weather-related cause" .
sc:Precaution a owl:Class ; rdfs:label "Precaution" .
sc:InvestigationReport a owl:Class ; rdfs:label "Investigation report" .
sc:Location a owl:Class ; rdfs:label "Location" .

sc:hasAircraft a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:Aircraft ; owl:inverseOf sc:isInvolvedInAccident ; rdfs:label "has aircraft" .
sc:isInvolvedInAccident a owl:ObjectProperty ; rdfs:domain sc:Aircraft ; rdfs:range sc:Accident ; rdfs:label "is involved in accident" .
sc:operatedBy a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:Operator ; owl:inverseOf sc:operatesAccident ; rdfs:label "operated by" .
sc:operatesAccident a owl:ObjectProperty ; rdfs:domain sc:Operator ; rdfs:range sc:Accident ; rdfs:label "operates accident" .
sc:hasWeather a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:WeatherCondition ; rdfs:label "has weather condition" .
sc:hasFlightPhase a owl:ObjectProperty, owl:FunctionalProperty ; rdfs:domain sc:Accident ; rdfs:range sc:FlightPhase ; rdfs:label "has flight phase" .
sc:hasFactor a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:ContributingFactor ; rdfs:label "has contributing factor" .
sc:hasRootCause a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:RootCause ; rdfs:label "has root cause" .
sc:hasCauseCategory a owl:ObjectProperty ; rdfs:domain sc:RootCause ; rdfs:range sc:CauseCategory ; rdfs:label "has reviewed cause category" .
sc:hasPrecaution a owl:ObjectProperty ; rdfs:domain sc:CauseCategory ; rdfs:range sc:Precaution ; rdfs:label "has sourced precaution" .
sc:documentedIn a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:InvestigationReport ; owl:inverseOf sc:documentsAccident ; rdfs:label "documented in" .
sc:documentsAccident a owl:ObjectProperty ; rdfs:domain sc:InvestigationReport ; rdfs:range sc:Accident ; rdfs:label "documents accident" .
sc:occurredAt a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:Location ; owl:inverseOf sc:hasAccidentAt ; rdfs:label "occurred at" .
sc:hasAccidentAt a owl:ObjectProperty ; rdfs:domain sc:Location ; rdfs:range sc:Accident ; rdfs:label "has accident" .
sc:relatedTo a owl:ObjectProperty, owl:SymmetricProperty ; rdfs:domain sc:Accident ; rdfs:range sc:Accident ; rdfs:label "related to" .

sc:ntsbId a owl:DatatypeProperty, owl:FunctionalProperty ; rdfs:domain sc:Accident ; rdfs:range xsd:string ; rdfs:label "NTSB event identifier" .
sc:eventDate a owl:DatatypeProperty ; rdfs:domain sc:Accident ; rdfs:range xsd:dateTime ; rdfs:label "event date" .
sc:eventTypeCode a owl:DatatypeProperty ; rdfs:domain sc:Accident ; rdfs:range xsd:string ; rdfs:label "source event type code" .
sc:reportType a owl:DatatypeProperty ; rdfs:domain sc:InvestigationReport ; rdfs:range xsd:string ; rdfs:label "source report type" .
sc:make a owl:DatatypeProperty ; rdfs:domain sc:Aircraft ; rdfs:range xsd:string ; rdfs:label "aircraft make" .
sc:model a owl:DatatypeProperty ; rdfs:domain sc:Aircraft ; rdfs:range xsd:string ; rdfs:label "aircraft model" .
sc:weatherCode a owl:DatatypeProperty ; rdfs:domain sc:WeatherCondition ; rdfs:range xsd:string ; rdfs:label "source weather code" .
sc:phaseName a owl:DatatypeProperty ; rdfs:domain sc:FlightPhase ; rdfs:range xsd:string ; rdfs:label "source flight phase" .
sc:city a owl:DatatypeProperty ; rdfs:domain sc:Location ; rdfs:range xsd:string ; rdfs:label "city" .
sc:state a owl:DatatypeProperty ; rdfs:domain sc:Location ; rdfs:range xsd:string ; rdfs:label "state or region" .
sc:country a owl:DatatypeProperty ; rdfs:domain sc:Location ; rdfs:range xsd:string ; rdfs:label "country" .
sc:fatalityCount a owl:DatatypeProperty ; rdfs:domain sc:Accident ; rdfs:range xsd:integer ; rdfs:label "fatality count" .
sc:highestInjuryLevel a owl:DatatypeProperty ; rdfs:domain sc:Accident ; rdfs:range xsd:string ; rdfs:label "highest injury level" .
sc:probableCauseText a owl:DatatypeProperty ; rdfs:domain sc:RootCause ; rdfs:range xsd:string ; rdfs:label "verbatim probable cause" .
sc:findingText a owl:DatatypeProperty ; rdfs:domain sc:ContributingFactor ; rdfs:range xsd:string ; rdfs:label "verbatim finding" .
sc:sourceUrl a owl:DatatypeProperty ; rdfs:range xsd:anyURI ; rdfs:label "source URL" .
sc:reportSourceUrl a owl:DatatypeProperty ; rdfs:domain sc:InvestigationReport ; rdfs:range xsd:anyURI ; rdfs:label "source report URL" .
sc:precautionSourceUrl a owl:DatatypeProperty ; rdfs:domain sc:Precaution ; rdfs:range xsd:anyURI ; rdfs:label "precaution source URL" .
sc:sourceReportText a owl:DatatypeProperty ; rdfs:domain sc:InvestigationReport ; rdfs:range xsd:string ; rdfs:label "source report text" .
sc:precautionText a owl:DatatypeProperty ; rdfs:domain sc:Precaution ; rdfs:range xsd:string ; rdfs:label "precaution text" .
sc:sourceTitle a owl:DatatypeProperty ; rdfs:domain sc:Precaution ; rdfs:range xsd:string ; rdfs:label "precaution source title" .
sc:recommendationId a owl:DatatypeProperty ; rdfs:domain sc:Precaution ; rdfs:range xsd:string ; rdfs:label "NTSB safety recommendation identifier" .
sc:sourceSection a owl:DatatypeProperty ; rdfs:domain sc:Precaution ; rdfs:range xsd:string ; rdfs:label "precaution source section" .
sc:sourceEvidenceNote a owl:DatatypeProperty ; rdfs:domain sc:Precaution ; rdfs:range xsd:string ; rdfs:label "source evidence note" .

# --- Reasoning-enabling constructs (constraints and rules) ---
[] a owl:AllDisjointClasses ; owl:members ( sc:HumanFactorCategory sc:MechanicalFactorCategory sc:EnvironmentalFactorCategory ) .
[] a owl:AllDisjointClasses ; owl:members ( sc:Accident sc:Aircraft sc:Operator sc:Location sc:InvestigationReport sc:RootCause sc:Precaution sc:CauseCategory sc:FlightPhase sc:WeatherCondition sc:ContributingFactor ) .
sc:Accident rdfs:subClassOf [ a owl:Restriction ; owl:onProperty sc:hasRootCause ; owl:cardinality "1"^^xsd:nonNegativeInteger ] .
sc:RootCause rdfs:subClassOf [ a owl:Restriction ; owl:onProperty sc:hasCauseCategory ; owl:maxCardinality "1"^^xsd:nonNegativeInteger ] .

sc:accidentCategory a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:CauseCategory ; rdfs:label "accident cause category" ;
    owl:propertyChainAxiom ( sc:hasRootCause sc:hasCauseCategory ) .
sc:suggestsPrecaution a owl:ObjectProperty ; rdfs:domain sc:Accident ; rdfs:range sc:Precaution ; rdfs:label "suggests precaution" ;
    owl:propertyChainAxiom ( sc:hasRootCause sc:hasCauseCategory sc:hasPrecaution ) .

sc:LandingIMCAccident a owl:Class ; rdfs:label "Landing accident in IMC" ;
    owl:equivalentClass [ a owl:Class ; owl:intersectionOf ( sc:Accident
        [ a owl:Restriction ; owl:onProperty sc:hasFlightPhase ; owl:hasValue <https://w3id.org/skycause/flight-phase/landing> ]
        [ a owl:Restriction ; owl:onProperty sc:hasWeather ; owl:hasValue <https://w3id.org/skycause/weather/imc> ] ) ] .
sc:HumanFactorAccident a owl:Class ; rdfs:label "Accident with a human-factor cause" ;
    owl:equivalentClass [ a owl:Class ; owl:intersectionOf ( sc:Accident
        [ a owl:Restriction ; owl:onProperty sc:accidentCategory ; owl:someValuesFrom sc:HumanFactorCategory ] ) ] .

sc:hasPrecaution rdfs:comment "Links a cause category to general FAA guidance recorded in 03_Dataset/precautions_sourced.csv; not an accident-specific recommendation." .
sc:hasCauseCategory rdfs:comment "Category assigned from the NTSB probable-cause text (draft by Claude, pending team sign-off); no keyword-only inference at query time." .
'''

CAUSE_TYPES = {
    "PilotError": BASE.PilotError,
    "MaintenanceError": BASE.MaintenanceError,
    "MechanicalFailure": BASE.MechanicalFailure,
    "WeatherRelatedCause": BASE.WeatherRelatedCause,
}


def slug(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._~-]+", "-", value.strip()).strip("-")
    return quote(value or "unknown", safe="-._~")


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source, delimiter=";"))


def choose_subset(rows: list[dict[str, str]], limit: int, seed: int) -> list[dict[str, str]]:
    eligible = {}
    for row in rows:
        ntsb_id = (row.get("NtsbNo") or "").strip()
        if (row.get("EventType") or "").strip().upper() == "ACC" and ntsb_id and (row.get("ProbableCause") or "").strip():
            eligible.setdefault(ntsb_id, row)
    candidates = list(eligible.values())
    if len(candidates) < limit:
        raise ValueError(f"Requested {limit} records, but only found {len(candidates)} eligible distinct ACC records.")

    rng = random.Random(seed)
    targeted = [
        row for row in candidates
        if (row.get("BroadPhaseofFlight") or "").strip().casefold() == "landing"
        and (row.get("WeatherCondition") or "").strip().casefold() == "imc"
    ]
    chosen = rng.sample(targeted, min(20, len(targeted), limit))
    chosen_ids = {row["NtsbNo"].strip() for row in chosen}
    remaining = [row for row in candidates if row["NtsbNo"].strip() not in chosen_ids]
    needed = limit - len(chosen)

    by_year: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in remaining:
        year = (row.get("EventDate") or "")[:4]
        if year:
            by_year[year].append(row)
    years = sorted(by_year)
    allocations = {year: needed // len(years) for year in years}
    for year in years[:needed % len(years)]:
        allocations[year] += 1
    selected_remaining = []
    for year in years:
        year_rows = by_year[year]
        count = min(allocations[year], len(year_rows))
        selected_remaining.extend(rng.sample(year_rows, count))
    if len(selected_remaining) < needed:
        selected_ids = chosen_ids | {row["NtsbNo"].strip() for row in selected_remaining}
        pool = [row for row in remaining if row["NtsbNo"].strip() not in selected_ids]
        selected_remaining.extend(rng.sample(pool, needed - len(selected_remaining)))
    chosen.extend(selected_remaining)
    return sorted(chosen, key=lambda row: ((row.get("EventDate") or ""), row["NtsbNo"]))


def load_mapping(path: Path, key: str) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        return {(row.get(key) or "").strip(): row for row in csv.DictReader(source) if (row.get(key) or "").strip()}


def add_literal(graph: Graph, subject: URIRef, predicate: URIRef, value: str | None, datatype=None) -> None:
    if value is not None and value.strip():
        graph.add((subject, predicate, Literal(value.strip(), datatype=datatype)))


def make_graph(rows: list[dict[str, str]], categories: dict[str, dict[str, str]], precautions: list[dict[str, str]]) -> Graph:
    graph = Graph()
    graph.bind("sc", BASE)
    graph.bind("rdf", RDF)
    graph.bind("rdfs", RDFS)
    graph.bind("xsd", XSD)

    precaution_ids = set()
    for item in precautions:
        category_name = (item.get("CauseCategory") or "").strip()
        text = (item.get("PrecautionText") or "").strip()
        source_url = (item.get("SourceUrl") or "").strip()
        if not category_name or not text or not source_url:
            continue
        category = BASE[f"cause-category/{slug(category_name)}"]
        precaution_key = "|".join((category_name, text, source_url))
        precaution = BASE[f"precaution/{slug(precaution_key)}"]
        if precaution_key in precaution_ids:
            continue
        precaution_ids.add(precaution_key)
        graph.add((category, RDF.type, BASE.CauseCategory))
        graph.add((category, RDFS.label, Literal(category_name)))
        graph.add((category, BASE.hasPrecaution, precaution))
        graph.add((precaution, RDF.type, BASE.Precaution))
        graph.add((precaution, BASE.precautionText, Literal(text)))
        add_literal(graph, precaution, BASE.sourceTitle, item.get("SourceTitle"))
        add_literal(graph, precaution, BASE.recommendationId, item.get("RecommendationId"))
        add_literal(graph, precaution, BASE.sourceSection, item.get("SourceSection"))
        add_literal(graph, precaution, BASE.sourceEvidenceNote, item.get("EvidenceNote"))
        graph.add((precaution, BASE.precautionSourceUrl, URIRef(source_url)))

    for row in rows:
        ntsb_id = row["NtsbNo"].strip()
        accident = BASE[f"accident/{slug(ntsb_id)}"]
        aircraft = BASE[f"aircraft/{slug(ntsb_id)}"]
        cause = BASE[f"root-cause/{slug(ntsb_id)}"]
        report = BASE[f"report/{slug(ntsb_id)}"]
        graph.add((accident, RDF.type, BASE.Accident))
        graph.add((accident, BASE.ntsbId, Literal(ntsb_id)))
        add_literal(graph, accident, BASE.eventTypeCode, row.get("EventType"))
        event_date = (row.get("EventDate") or "").strip()
        if event_date:
            try:
                parsed_date = datetime.fromisoformat(event_date.replace("Z", "+00:00"))
                graph.add((accident, BASE.eventDate, Literal(parsed_date, datatype=XSD.dateTime)))
            except ValueError:
                add_literal(graph, accident, BASE.eventDate, event_date)
        for field, predicate in (("FatalInjuryCount", BASE.fatalityCount), ("HighestInjuryLevel", BASE.highestInjuryLevel)):
            value = (row.get(field) or "").strip()
            if value:
                graph.add((accident, predicate, Literal(int(value), datatype=XSD.integer)) if field == "FatalInjuryCount" and value.isdigit() else (accident, predicate, Literal(value)))

        make = (row.get("Make") or "").strip()
        model = (row.get("Model") or "").strip()
        if make or model:
            graph.add((accident, BASE.hasAircraft, aircraft))
            graph.add((aircraft, RDF.type, BASE.Aircraft))
            add_literal(graph, aircraft, BASE.make, make)
            add_literal(graph, aircraft, BASE.model, model)

        phase = (row.get("BroadPhaseofFlight") or "").strip()
        if phase:
            phase_uri = BASE[f"flight-phase/{slug(phase.casefold())}"]
            graph.add((accident, BASE.hasFlightPhase, phase_uri))
            graph.add((phase_uri, RDF.type, BASE.FlightPhase))
            graph.add((phase_uri, BASE.phaseName, Literal(phase)))

        weather = (row.get("WeatherCondition") or "").strip()
        if weather:
            weather_uri = BASE[f"weather/{slug(weather.casefold())}"]
            graph.add((accident, BASE.hasWeather, weather_uri))
            graph.add((weather_uri, RDF.type, BASE.WeatherCondition))
            graph.add((weather_uri, BASE.weatherCode, Literal(weather)))

        city = (row.get("City") or "").strip()
        state = (row.get("State") or "").strip()
        country = (row.get("Country") or "").strip()
        location_label = ", ".join(value for value in (city, state, country) if value)
        if location_label:
            location = BASE[f"location/{slug(location_label)}"]
            graph.add((accident, BASE.occurredAt, location))
            graph.add((location, RDF.type, BASE.Location))
            graph.add((location, RDFS.label, Literal(location_label)))
            add_literal(graph, location, BASE.city, city)
            add_literal(graph, location, BASE.state, state)
            add_literal(graph, location, BASE.country, country)

        operator_name = (row.get("Operator") or "").strip()
        if operator_name:
            operator = BASE[f"operator/{slug(operator_name)}"]
            graph.add((accident, BASE.operatedBy, operator))
            graph.add((operator, RDF.type, BASE.Operator))
            graph.add((operator, RDFS.label, Literal(operator_name)))

        probable_cause = (row.get("ProbableCause") or "").strip()
        graph.add((accident, BASE.hasRootCause, cause))
        graph.add((cause, RDF.type, BASE.RootCause))
        graph.add((cause, BASE.probableCauseText, Literal(probable_cause)))
        graph.add((cause, RDFS.label, Literal(probable_cause[:240])))
        category_row = categories.get(ntsb_id, {})
        category_name = (category_row.get("CauseCategory") or "").strip()
        category_class = CAUSE_TYPES.get(category_name)
        if category_class:
            category_uri = BASE[f"cause-category/{slug(category_name)}"]
            graph.add((cause, BASE.hasCauseCategory, category_uri))
            graph.add((category_uri, RDF.type, category_class))
            graph.add((category_uri, RDFS.label, Literal(category_name)))
        elif category_name:
            raise ValueError(f"Unsupported CauseCategory {category_name!r} for {ntsb_id}. Allowed: {', '.join(CAUSE_TYPES)}")

        finding = (row.get("Findings") or "").strip()
        if finding:
            factor = BASE[f"factor/{slug(ntsb_id)}"]
            graph.add((accident, BASE.hasFactor, factor))
            graph.add((factor, RDF.type, BASE.ContributingFactor))
            graph.add((factor, BASE.findingText, Literal(finding)))

        graph.add((accident, BASE.documentedIn, report))
        graph.add((report, RDF.type, BASE.InvestigationReport))
        graph.add((report, BASE.reportType, Literal((row.get("ReportType") or "").strip())))
        report_url = (row.get("ReportUrl") or "").strip()
        if report_url:
            graph.add((report, BASE.reportSourceUrl, URIRef(report_url)))
        report_text = (row.get("rep_text") or "").strip()
        if report_text:
            graph.add((report, BASE.sourceReportText, Literal(report_text)))
    # derived link: accidents sharing a cause category and flight phase
    by_key = {}
    for acc in graph.subjects(RDF.type, BASE.Accident):
        cat = next(graph.objects(next(graph.objects(acc, BASE.hasRootCause), None), BASE.hasCauseCategory), None)
        ph = next(graph.objects(acc, BASE.hasFlightPhase), None)
        if cat and ph:
            by_key.setdefault((cat, ph), []).append(acc)
    for group in by_key.values():
        group.sort()
        for a, b in zip(group, group[1:]):
            graph.add((a, BASE.relatedTo, b))
    return graph


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the SkyCause sample RDF graph from the NTSB semicolon CSV.")
    parser.add_argument("--input", type=Path, default=Path(__file__).resolve().parent.parent / "03_Dataset" / "final_reports_2016-23_cons_2024-12-24.csv")
    parser.add_argument("--limit", type=int, default=120)
    parser.add_argument("--seed", type=int, default=14)
    args = parser.parse_args()
    if not args.input.exists():
        raise FileNotFoundError(f"CSV not found: {args.input}")

    root = Path(__file__).resolve().parent.parent
    for folder in ("03_Dataset", "02_Ontology", "04_RDF_Knowledge_Graph"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    rows = choose_subset(read_rows(args.input), args.limit, args.seed)
    dataset_dir = root / "03_Dataset"
    original_copy = dataset_dir / args.input.name
    if args.input.resolve() != original_copy.resolve():
        shutil.copy2(args.input, original_copy)
    with (dataset_dir / "cleaned_subset.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    category_path = dataset_dir / "cause_categories_reviewed.csv"
    if not category_path.exists():
        with category_path.open("w", encoding="utf-8", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(("NtsbNo", "CauseCategory", "ReviewedBy", "EvidenceNote"))
            for row in rows:
                writer.writerow((row["NtsbNo"], "", "", ""))
    precaution_path = dataset_dir / "precautions_sourced.csv"
    if not precaution_path.exists():
        with precaution_path.open("w", encoding="utf-8", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(("CauseCategory", "PrecautionText", "SourceTitle", "RecommendationId", "SourceUrl", "SourceSection", "EvidenceNote"))

    schema_path = root / "02_Ontology" / "skycause_schema.ttl"
    schema_path.write_text(SCHEMA_TTL, encoding="utf-8")
    categories = load_mapping(category_path, "NtsbNo")
    with precaution_path.open("r", encoding="utf-8-sig", newline="") as source:
        precautions = list(csv.DictReader(source))
    graph = make_graph(rows, categories, precautions)
    graph.serialize(root / "04_RDF_Knowledge_Graph" / "skycause_data.ttl", format="turtle", encoding="utf-8")

    phases = Counter((row.get("BroadPhaseofFlight") or "Unknown").strip() or "Unknown" for row in rows)
    weather = Counter((row.get("WeatherCondition") or "Unknown").strip() or "Unknown" for row in rows)
    years = Counter((row.get("EventDate") or "")[:4] for row in rows)
    summary = {
        "source_file": str(args.input.name),
        "selection": f"{args.limit} distinct ACC records with a non-empty probable cause; up to 20 landing+IMC records are reserved, remaining records are sampled by event year",
        "random_seed": args.seed,
        "records": len(rows),
        "explicit_triples": len(graph),
        "event_years": dict(sorted(years.items())),
        "flight_phases": dict(sorted(phases.items())),
        "weather_codes": dict(sorted(weather.items())),
        "cause_categories_reviewed": sum(bool((row.get("CauseCategory") or "").strip()) for row in categories.values()),
        "precautions_loaded": sum(bool((row.get("PrecautionText") or "").strip() and (row.get("SourceUrl") or "").strip()) for row in precautions),
        "notes": ["IMC/VMC is the available weather granularity; the CSV does not establish fog or a numeric visibility measurement.", "Cause categories are a Claude draft from the NTSB probable-cause text and need team sign-off; precautions are general FAA guidance per category, not accident-specific."],
    }
    (root / "04_RDF_Knowledge_Graph" / "build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()