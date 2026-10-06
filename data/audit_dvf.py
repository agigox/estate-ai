"""Reproduce annual coverage and price diagnostics without removing outliers."""

import hashlib
import json
from pathlib import Path

import pandas as pd

from prepare_dvf import prepare_dvf


def main():
    # Keep downloads and generated reports separate from synthetic datasets.
    root = Path(__file__).resolve().parent
    snapshot = "2026-10-06"
    annual = []
    seen_ids = set()
    schemas = []
    parcel_sets = {}
    for year in [2022, 2023, 2024, 2025]:
        source = root / f"raw/dvf/{snapshot}/{year}/78.csv.gz"
        raw = pd.read_csv(source, dtype=str)
        dates = pd.to_datetime(raw["date_mutation"], errors="raise")
        assert raw["code_departement"].eq("78").all()
        assert dates.dt.year.eq(year).all()
        schemas.append(list(raw.columns))
        candidates, quality = prepare_dvf(raw)
        assert candidates["id_mutation"].is_unique
        ids = set(candidates["id_mutation"])
        assert not ids.intersection(seen_ids), "Mutation IDs overlap across years"
        seen_ids.update(ids)
        assert sum(quality["first_reason_counts"].values()) == len(raw)
        selected = raw[raw["id_mutation"].isin(ids)]
        parcel_sets[year] = set(selected["id_parcelle"].dropna())

        # These fixed review bands flag unusual values; they never delete rows.
        price_m2 = candidates["valeur_fonciere"] / candidates["surface_reelle_bati"]
        diagnostics = candidates.assign(price_per_m2=price_m2)
        by_type = {}
        for kind, rows in diagnostics.groupby("type_local"):
            by_type[kind] = {
                "count": len(rows),
                "price_quantiles": rows["valeur_fonciere"].quantile([0, .01, .5, .99, 1]).to_dict(),
                "price_per_m2_quantiles": rows["price_per_m2"].quantile([0, .01, .5, .99, 1]).to_dict(),
                "below_500_per_m2": int(rows["price_per_m2"].lt(500).sum()),
                "above_15000_per_m2": int(rows["price_per_m2"].gt(15000).sum()),
            }
        report = {
            "year": year,
            "retrieved_on": snapshot,
            "source_url": f"https://files.data.gouv.fr/geo-dvf/latest/csv/{year}/departements/78.csv.gz",
            "bytes": source.stat().st_size,
            "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "columns": len(raw.columns),
            "date_min": str(dates.min().date()),
            "date_max": str(dates.max().date()),
            "rows_by_month": dates.dt.strftime("%Y-%m").value_counts().sort_index().to_dict(),
            "quality": quality,
            "price_review": by_type,
        }
        output = root / f"processed/dvf/{snapshot}/{year}/bundled-v2"
        output.mkdir(parents=True, exist_ok=True)
        # Save a separate audit candidate copy without altering earlier outputs.
        candidates.to_csv(output / "78_audit_candidates.csv", index=False)
        # Export suspicious rows for local review, without removing them from candidates.
        flagged = diagnostics.loc[price_m2.lt(500) | price_m2.gt(15000)].copy()
        flagged["review_reason"] = "above_15000_eur_per_m2"
        flagged.loc[flagged["price_per_m2"].lt(500), "review_reason"] = "below_500_eur_per_m2"
        flagged.to_csv(output / "78_price_review.csv", index=False)
        annual.append(report)
        print(year, len(raw), len(candidates), quality["candidate_types"], by_type)

    assert all(schema == schemas[0] for schema in schemas)
    # A shared parcel is only a warning: apartment buildings contain many dwellings.
    overlap = {
        f"{left}-{right}": len(parcel_sets[left] & parcel_sets[right])
        for left in parcel_sets for right in parcel_sets if left < right
    }
    report_path = root / f"processed/dvf/{snapshot}/audit_2022_2025.json"
    report_path.write_text(json.dumps({"annual": annual, "parcel_overlap": overlap},
                                     indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Shared parcels (not necessarily the same dwelling):", overlap)
    print("Total candidates:", sum(item["quality"]["candidate_rows"] for item in annual))


if __name__ == "__main__":
    main()
