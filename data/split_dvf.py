"""Prepare chronological experimental cohorts without price-based exclusions."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


FEATURES = ["surface_reelle_bati", "nombre_pieces_principales", "code_commune",
            "type_local", "has_dependency"]
TARGET = "valeur_fonciere"
YEARS = {"train": [2022, 2023], "validation": [2024], "holdout": [2025]}


def split_dvf(data):
    """Keep every candidate, validate identifiers/dates, and add review-only flags."""
    required = FEATURES + [TARGET, "id_mutation", "date_mutation"]
    missing = sorted(set(required) - set(data.columns))
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    frame = data[required].copy()
    if frame.isna().any().any():
        raise ValueError("Candidates must not contain missing required values")
    if frame["id_mutation"].eq("").any() or not frame["id_mutation"].is_unique:
        raise ValueError("Transaction identifiers must be nonempty and unique")
    dates = pd.to_datetime(frame["date_mutation"], errors="raise")
    if not dates.dt.year.isin([2022, 2023, 2024, 2025]).all():
        raise ValueError("Only 2022–2025 candidates are supported")
    for column in [TARGET, "surface_reelle_bati", "nombre_pieces_principales"]:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
        if not (np.isfinite(frame[column]) & frame[column].gt(0)).all():
            raise ValueError(f"Invalid positive numeric column: {column}")
    if not frame["code_commune"].str.fullmatch(r"78\d{3}", na=False).all():
        raise ValueError("Invalid Yvelines commune code")
    if not frame["type_local"].isin(["Maison", "Appartement"]).all():
        raise ValueError("Unexpected property type")
    if not pd.api.types.is_bool_dtype(frame["has_dependency"]):
        raise ValueError("has_dependency must be boolean")

    # This target-derived flag is for reporting only, never a model input/filter.
    ratio = frame[TARGET] / frame["surface_reelle_bati"]
    frame["price_review_flag"] = ratio.lt(500) | ratio.gt(15000)
    result = {}
    for name, years in YEARS.items():
        part = frame.loc[dates.dt.year.isin(years)].copy()
        if part.empty:
            raise ValueError(f"Empty partition: {name}")
        result[name] = part.sort_values(["date_mutation", "id_mutation"]).reset_index(drop=True)
    return result


def main():
    base = Path(__file__).resolve().parent / "processed/dvf/2026-10-06"
    sources = [base / f"{year}/bundled-v2/78_audit_candidates.csv"
               for year in [2022, 2023, 2024, 2025]]
    frames = []
    for year, source in zip([2022, 2023, 2024, 2025], sources):
        frame = pd.read_csv(source, dtype={"code_commune": str, "id_mutation": str})
        if not pd.to_datetime(frame["date_mutation"]).dt.year.eq(year).all():
            raise ValueError(f"Wrong year in {source}")
        frames.append(frame)
    partitions = split_dvf(pd.concat(frames, ignore_index=True))
    output = base / "splits-v1"
    output.mkdir(parents=True, exist_ok=True)
    manifest = {
        "features": FEATURES, "target": TARGET,
        "policy": "retain_all_structurally_accepted_candidates_no_price_clipping",
        "status": "experimental_not_production_validated",
        "sources": {str(p.relative_to(base)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sources},
        "partitions": {},
    }
    for name, frame in partitions.items():
        path = output / f"{name}.csv"
        frame.to_csv(path, index=False)
        manifest["partitions"][name] = {
            "rows": len(frame), "flagged": int(frame["price_review_flag"].sum()),
            "date_min": frame["date_mutation"].min(),
            "date_max": frame["date_mutation"].max(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest["partitions"], indent=2))


if __name__ == "__main__":
    main()
