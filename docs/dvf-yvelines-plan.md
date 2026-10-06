# V1 — DVF Yvelines acquisition plan

Status: source review, 2025 download, initial profiling, and conservative candidate extraction completed 2026-10-06. Candidate review and training remain pending.

## Conservative extraction v1

- Run `.venv/bin/python data/prepare_dvf.py`; six unit tests pass with `.venv/bin/python -m unittest discover -s tests -v`.
- Outputs: ignored `data/processed/dvf/2026-10-06/2025/78_candidates.csv` and `78_quality.json`; raw snapshot unchanged.
- Group all raw rows before filtering; reject every multirow mutation, including identical rows and dependencies. Do not sum repeated transaction prices.
- Require department 78, ordinary Vente, Maison/Appartement, 0 or 1 lot, valid date/commune, finite positive price, area, and room count.
- First-rejection counts: 47,371 multirow rows; 281 non-ordinary-sale rows; 2,225 non-residential rows; 194 ambiguous-lot rows; 1 invalid-price row; 4,062 retained. Counts total 54,134.
- Candidates: 3,414 houses and 648 apartments. Strict selection excludes many legitimate sales and disproportionately excludes apartments with dependencies; this is not a representative Yvelines training dataset yet.
- No arbitrary price/area cutoffs applied. Extreme positive prices remain for review; a single row alone cannot prove a normal arm's-length sale or full ownership.
- Next: review candidate coverage/exceptional prices and decide whether to extend transaction handling before acquiring training years. No model has been trained or evaluated on this candidate file.

## Acquired snapshot and initial profile

- Local raw file: `data/raw/dvf/2026-10-06/2025/78.csv.gz` (excluded from Git).
- Downloaded 2026-10-06 from the 2025 Yvelines URL below; source-directory timestamp recorded during review: 2026-05-18.
- Size: 1,429,907 bytes; SHA-256: `56a864345398486b78496e488f8f7000bcc976687ddb5072f0ab2129a0bd1731`.
- Read successfully with project pandas: 54,134 rows, 40 columns; all department codes are `78`.
- Dates: 2025-01-02 through 2025-12-31, all 12 months present; this does not prove every sale has been reported.
- 20,924 distinct `id_mutation` values; 14,161 groups span multiple rows. A row is not necessarily a distinct property or sale.
- 5,342 exactly duplicated rows observed; no rows removed yet. Identical published rows require semantic review, not blind deletion.
- Residential row counts before cleaning: 10,670 Appartement and 8,827 Maison; these are not unique-property counts.
- Other rows: 20,584 Dépendance, 1,765 commercial/industrial, 12,288 with no `type_local`.
- 47,018 rows have nature `Vente`; other transaction types remain in the raw file.
- Missing values: 428 prices, 32,934 built areas, 12,307 room counts; no missing mutation or commune identifiers.
- Among residential rows: 11 missing prices, no missing built areas, no non-positive recorded prices/areas. Prices range from €0.15 to €20,000,000 and areas from 6 to 625 m²; repeated transaction totals and exceptional transfers make these unsuitable for naive modeling.
- Next: inspect transaction semantics, define auditable exclusion rules, then acquire earlier years for chronological evaluation. No cleaned dataset, performance claim, or model artifact exists yet.

## Agreed scope

- Estimate sale prices for apartments and houses in Yvelines (78).
- Deliver real data/model → FastAPI → Next.js → deployment; pause MLCC milestones without marking them complete.
- Do not transfer synthetic good-deal probabilities or synthetic accuracy claims into V1.

## Verified sources

- [DGFiP DVF](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres): recorded transactions, refreshed semiannually; older annual files can also be revised.
- [Geolocated DVF](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees): normalized UTF-8 CSVs, departmental extracts, parcel-centre coordinates, documented schema.
- [Annual directory](https://files.data.gouv.fr/geo-dvf/latest/csv/): currently lists 2021–2025.
- [2025 departmental directory](https://files.data.gouv.fr/geo-dvf/latest/csv/2025/departements/): lists `78.csv.gz`, 1,429,907 bytes, timestamp 2026-05-18. Directory metadata is not proof of row coverage.
- [2025 Yvelines file](https://files.data.gouv.fr/geo-dvf/latest/csv/2025/departements/78.csv.gz): downloaded snapshot recorded above. `latest` is mutable.
- [Official field notice](https://www.data.gouv.fr/fr/datasets/r/d573456c-76eb-4276-b91c-e6b9c89d6656): review mutation/disposition and multi-property semantics during profiling.

## Licence and publication safeguards

- [Licence Ouverte 2.0](https://www.data.gouv.fr/pages/legal/licences/etalab-2.0) permits reuse, including commercial reuse, with source attribution and the reused information's update date.
- DGFiP also warns against indirect re-identification and external search-engine indexing of transaction data; open licensing does not remove privacy obligations.
- Proposed V1 publishes estimates, not an address-level transaction directory; do not put raw transactions in public Git or frontend bundles.
- Record DGFiP and data.gouv.fr attribution in dataset documentation and the application; review applicable DVF terms before public launch.

## Proposed acquisition and cleaning

1. Start with the 2025 department-78 file to inspect the schema; acquire 2022–2024 from the same release only after verifying their links and coverage.
2. Store immutable local raw copies separately from synthetic CSVs; record URL, retrieval date, source update metadata, size, and SHA-256. Exclude raw/processed datasets from Git before acquisition.
3. Keep department/commune/postal codes as strings; parse mutation dates and numerical fields explicitly.
4. Inspect complete mutation groups before filtering residential rows: a transaction can include several properties, parcels, or dependencies and repeat its total price. Never sum repeated prices or assign the whole sale price to every dwelling.
5. For an initial conservative dataset, retain unambiguous single-residential-property sales; exclude ambiguous mixed/multi-property groups with reason counts. Final grouping/deduplication rules require actual-file inspection; `id_mutation` is not stable across releases.
6. Keep ordinary `Vente`, `Maison`/`Appartement`, positive price and built area, and usable commune identifiers. Report missingness and exclusions; do not invent rooms or silently equate built area with Carrez area.
7. Inspect extreme prices/areas; document any thresholds and derive learned preprocessing from training data only. Do not discard test outliers merely to improve scores.

## Model and verification proposal

- Target: `valeur_fonciere`, only where attributable to the retained property.
- Initial candidates: `surface_reelle_bati`, `type_local`, `nombre_pieces_principales`, `code_commune`; assess `surface_terrain` separately for houses.
- Dates and transaction identifiers support splitting/auditing; never use target-derived price-per-square-metre as an input. No listing price, DPE, condition, or profitability label is supplied by this selected schema.
- Proposed chronology, subject to coverage: train 2022–2023, validate 2024, final test 2025. Keep each transaction in one partition; check repeated properties and never mix snapshots that duplicate sales.
- Compare a simple baseline with a regression pipeline; report MAE and median absolute error overall and by property type/commune, with sample counts.
- Acquisition success: readable file, expected schema, department/date coverage, checksum/provenance, no synthetic-file changes.
- Cleaning success: auditable row/group counts, exclusion reasons, no ambiguous price duplication, and disjoint partitions.
- Do not promise real-world accuracy or deploy based on synthetic scores. API/frontend follow only after evaluation; hosting and cost remain open.
