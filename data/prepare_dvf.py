"""Build a conservative DVF review dataset, not a production-ready training set."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


def prepare_dvf(raw):
    """Return candidate sales and mutually exclusive first-rejection counts."""
    # Work on a copy so the downloaded source stays unchanged.
    data = raw.copy().reset_index(drop=True)
    required = [
        "id_mutation", "date_mutation", "code_departement", "code_commune",
        "nature_mutation", "type_local", "nombre_lots", "valeur_fonciere",
        "surface_reelle_bati", "nombre_pieces_principales",
    ]
    missing = sorted(set(required) - set(data.columns))
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Count complete transaction groups before filtering any component rows.
    group_size = data.groupby("id_mutation")["id_mutation"].transform("size")
    dates = pd.to_datetime(data["date_mutation"], errors="coerce")
    numeric = ["nombre_lots", "valeur_fonciere", "surface_reelle_bati",
               "nombre_pieces_principales"]
    for column in numeric:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    # Each row receives only its first rejection reason, making counts additive.
    reason = pd.Series("retained", index=data.index)
    rules = [
        ("missing_transaction", data["id_mutation"].isna() | data["id_mutation"].eq("")),
        ("multirow_transaction", group_size.ne(1)),
        ("outside_yvelines", data["code_departement"].ne("78")),
        ("not_ordinary_sale", data["nature_mutation"].ne("Vente")),
        ("not_residential", ~data["type_local"].isin(["Maison", "Appartement"])),
        ("ambiguous_lots", ~data["nombre_lots"].isin([0, 1])),
        ("invalid_date", dates.isna()),
        ("invalid_commune", ~data["code_commune"].str.fullmatch(r"78\d{3}", na=False)),
    ]
    for column in ["valeur_fonciere", "surface_reelle_bati", "nombre_pieces_principales"]:
        valid = np.isfinite(data[column]) & data[column].gt(0)
        rules.append((f"invalid_{column}", ~valid))
    for label, rejected in rules:
        reason.loc[reason.eq("retained") & rejected.fillna(True)] = label

    # Retain only audit identifiers, candidate inputs, and the target price.
    columns = ["id_mutation", "date_mutation", "code_commune", "type_local",
               "surface_reelle_bati", "nombre_pieces_principales", "valeur_fonciere"]
    candidates = data.loc[reason.eq("retained"), columns].copy()
    report = {
        "input_rows": len(data),
        "candidate_rows": len(candidates),
        "first_reason_counts": reason.value_counts().to_dict(),
        "candidate_types": candidates["type_local"].value_counts().to_dict(),
        "status": "review_only_not_ready_for_training",
    }
    return candidates, report


def main():
    # Resolve paths from this script rather than the terminal working directory.
    data_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path,
                        default=data_dir / "raw/dvf/2026-10-06/2025/78.csv.gz")
    parser.add_argument("--output-dir", type=Path,
                        default=data_dir / "processed/dvf/2026-10-06/2025")
    args = parser.parse_args()
    raw = pd.read_csv(args.input, dtype=str)
    candidates, report = prepare_dvf(raw)
    report["source_sha256"] = hashlib.sha256(args.input.read_bytes()).hexdigest()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    # Generated outputs are reproducible and excluded from Git.
    candidates.to_csv(args.output_dir / "78_candidates.csv", index=False)
    (args.output_dir / "78_quality.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
