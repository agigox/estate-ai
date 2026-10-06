# V1 — DVF Yvelines acquisition plan

Status: 2022–2025 acquisition, initial audit, bundled extraction, and experimental price policy completed 2026-10-06. Training and production validation remain pending.

## Experimental price policy and frozen chronological cohorts

- Policy v1: keep all structurally accepted candidates, including all 305 diagnostic flags; no price clipping, manual target correction, or quantile-based deletion. Their actual transaction semantics remain unresolved.
- Use a median-based baseline followed by a regressor optimized for absolute error as the initial robust experiment. This limits sensitivity to extreme magnitudes but does not correct bad labels or establish production readiness.
- Fit preprocessing, category vocabularies, baselines, and any later learned thresholds on 2022–2023 only. Compare choices on 2024; reserve 2025 for subsequent reported evaluation with its prior quality inspection disclosed.
- Report full-cohort MAE and median absolute error, counts, property-type breakdowns, and separate flagged/unflagged diagnostics. Never substitute the cleaner-looking subset score for full-cohort performance; flags are target-derived and cannot be inference inputs.
- `data/split_dvf.py` writes `data/processed/dvf/2026-10-06/splits-v1/{train,validation,holdout}.csv` plus a manifest containing source/output hashes and an explicit feature allowlist.
- Verified sizes: train 27,894 (187 flags), validation 10,323 (59 flags), holdout 12,407 (59 flags). No rows dropped; dates are ordered and transaction IDs are unique across all cohorts.
- Inputs: built area, main-room count, commune, property type, recorded-dependency indicator. Target: recorded bundled transaction value. Exclude identifiers, dates, review flags, and any target-derived price/m² from model inputs.
- Thirteen tests pass, including date routing, duplicate IDs, invalid inputs, extreme-price preservation, and exclusion of target-derived fields from the feature allowlist.
- These files are ready for a bounded experimental baseline, not validated product training. Parcel-overlap sensitivity, exceptional transfers, dependency-flag inference semantics, and departmental grouping limitations remain release blockers. No model trained in this step.

## Historical acquisition and price audit — 2026-10-06

Run `.venv/bin/python data/audit_dvf.py` to reproduce coverage assertions, extraction, price diagnostics, and local review exports. Downloads originate from `https://files.data.gouv.fr/geo-dvf/latest/csv/{year}/departements/78.csv.gz`, retrieved 2026-10-06; `latest` is mutable, so use the hashes below to identify this snapshot.

| Year | Bytes | Raw rows | Candidate sales | Price-review flags |
|---|---:|---:|---:|---:|
| 2022 | 1,911,306 | 71,257 | 15,995 | 96 |
| 2023 | 1,446,899 | 53,099 | 11,899 | 91 |
| 2024 | 1,244,790 | 46,769 | 10,323 | 59 |
| 2025 | 1,429,907 | 54,134 | 12,407 | 59 |

- 50,624 candidates total; 305 flagged for review, not deleted. Bands below €500/m² or above €15,000/m² are diagnostics, not validated market boundaries.
- SHA-256 2022: `cc42b933e2e3900954d2448493d720f1a1d9261f8158e52814d074c49022c71c`.
- SHA-256 2023: `ce5f9b4c6f953e9d455e19e747153872bd344f5fc3739ffb0688532d618e6c12`.
- SHA-256 2024: `0e3c410d0f8254498f222c04c1827a3a047b25abb4a3a27fd9ab90fcddeaab6c`.
- SHA-256 2025: `56a864345398486b78496e488f8f7000bcc976687ddb5072f0ab2129a0bd1731` (unchanged).
- All four schemas match (40 columns), only department 78 is present, all rows belong to their named year, and all 12 months are represented. Candidate mutation IDs are unique within and disjoint across annual files.
- Annual review files: `data/processed/dvf/2026-10-06/{year}/bundled-v2/78_price_review.csv`; candidates: `78_audit_candidates.csv`. Full aggregate report/provenance: `data/processed/dvf/2026-10-06/audit_2022_2025.json`. All excluded from Git.
- Very low recorded prices (as low as €0.15) and a 2022 house-associated total of €467,200,000 survive structural filters. These could represent exceptional rights/transfers, data errors, or transactions with components outside the departmental extract; their cause is not established. A departmental group alone cannot prove the transaction is complete nationwide.
- Median candidate prices, apartments/houses: 2022 €230,700/€405,070; 2023 €220,500/€379,900; 2024 €214,000/€363,000; 2025 €220,000/€365,000. These reflect the selected sample, not a controlled market price index.
- Shared candidate parcels across year pairs range from 2,018 to 2,403. Parcels can contain several apartments; shared parcels are not proof of duplicate dwellings. Review parcel-group sensitivity before claiming generalization to unseen properties.
- Proposed splits contain 27,894 training candidates (2022–2023), 10,323 validation candidates (2024), and 12,407 future-year candidates (2025), before further policies. Since 2025 labels have been inspected for quality, describe it transparently as an inspected holdout, not a pristine untouched test set; do not tune exclusions to its scores.
- Next: define a documented robust-training/outlier-review policy using training years only; report full-cohort and any separately justified scoped evaluation. No final price exclusions or model training in this step.

## Current extraction v2 — approved bundled-sale target

- User approved estimating the dwelling together with its recorded dependencies on 2026-10-06; this supersedes the pending scope decision below.
- Run `.venv/bin/python data/prepare_dvf.py`; current default writes to `data/processed/dvf/2026-10-06/2025/bundled-v2/`, preserving v1 outputs.
- Exactly one residential row per complete mutation; all other rows must be Dépendance. Multiple residential rows (even identical), unknown/commercial components, multiple parcels or dispositions, inconsistent dates/locations/prices, or missing component values are excluded.
- Require one common positive price, an ordinary Vente in 78, valid commune/date, and positive finite residential area/room count. Multiple lots alone no longer imply several dwellings.
- Select the residential row and its transaction price once; never sum price across component rows. Add `has_dependency` from the presence of dependency rows; false does not prove physical absence, and the flag does not distinguish parking from cellar or measure their number/value.
- Reproduced: 12,407 candidates, 7,851 apartments and 4,556 houses; 8,151 have recorded dependencies.
- Additive row dispositions: 22,068 not-one-dwelling; 4,827 unsupported-component; 797 inconsistent-transaction; 418 non-ordinary-sale; 3 invalid-room-count; 13,614 dependency component rows folded into transactions rather than retained as separate examples; 12,407 retained residential rows. Total: 54,134.
- Nine tests cover source preservation, unchanged total price, ambiguous groups, missing fields, dependency-specific missing area, duplicate dwellings, multiple lots, and positive extreme prices. Source checksum remains unchanged.
- Still review-only: exceptional transfers/prices, partial ownership, land effects, selection bias, historical data, and inference semantics need work before model training. No claim of representativeness or price accuracy.

## Historical conservative extraction v1

- Follow-up diagnostics: candidates cover 220 communes; 125 communes have fewer than 10 candidates. Coverage is too uneven to claim reliable commune-level estimates.
- Diagnostic flags only (not exclusion rules): 17 candidates below €500/m² and 14 above €15,000/m². These arbitrary review bands do not establish errors and must not become test-set-tuned cleaning thresholds.
- Candidate price/area ratio ranges: apartments €2.33–€17,345/m²; houses €108.70–€89,411.76/m². Land value, partial rights, and exceptional transactions require investigation; no cause is proven by these ratios.
- Potential extension identified in raw groups: 7,039 apartment and 1,115 house rows in multirow ordinary sales with exactly one residential row, only residential/dependency types, one parcel, one distinct non-null price, and one nature. These 8,154 groups are not yet accepted or cleaned; null prices on individual component rows and disposition consistency still need checks.
- Scope decision pending: including these groups means estimating a dwelling-plus-dependencies transaction, not a dwelling-only price. Never sum repeated transaction values. Confirm this target meaning before changing extraction, then model/describe dependency information consistently at inference.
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
