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
