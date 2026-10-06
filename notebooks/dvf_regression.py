"""DVF regression experiment; pass --holdout for the frozen 2025 evaluation."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from threadpoolctl import threadpool_limits

try:
    from .dvf_baseline import error_metrics, fit_baselines, predict_baselines
except ImportError:
    from dvf_baseline import error_metrics, fit_baselines, predict_baselines

FEATURES = ["surface_reelle_bati", "nombre_pieces_principales", "code_commune",
            "type_local", "has_dependency"]
TARGET = "valeur_fonciere"


def build_model():
    """Keep encoding and regression together so only training data is fitted."""
    preprocessing = ColumnTransformer([
        ("categories", OneHotEncoder(handle_unknown="ignore", sparse_output=False),
         ["code_commune", "type_local"]),
        ("numbers", "passthrough", ["surface_reelle_bati", "nombre_pieces_principales", "has_dependency"]),
    ], remainder="drop")
    # Absolute error reduces sensitivity to extreme target magnitudes.
    # Fixed iterations avoid an implicit random early-stopping validation split.
    regression = HistGradientBoostingRegressor(
        loss="absolute_error", max_iter=100, learning_rate=0.1,
        max_leaf_nodes=31, min_samples_leaf=20, early_stopping=False,
        categorical_features=None, random_state=42,
    )
    return Pipeline([("preprocessing", preprocessing), ("regression", regression)])


def parcel_masks(root, train, validation, evaluation_year=2024):
    """Use raw parcel IDs for diagnostics only, never as model inputs."""
    audit_path = root / "data/processed/dvf/2026-10-06/audit_2022_2025.json"
    audit = json.loads(audit_path.read_text())
    expected_hashes = {item["year"]: item["sha256"] for item in audit["annual"]}
    tables = []
    for year in [2022, 2023, evaluation_year]:
        path = root / f"data/raw/dvf/2026-10-06/{year}/78.csv.gz"
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hashes[year]:
            raise ValueError(f"Raw {year} parcel source has changed")
        tables.append(pd.read_csv(path, usecols=["id_mutation", "id_parcelle"], dtype=str))
    mapping = pd.concat(tables, ignore_index=True).drop_duplicates()
    selected = set(train.id_mutation) | set(validation.id_mutation)
    mapping = mapping[mapping.id_mutation.isin(selected)]
    if not mapping.id_mutation.is_unique:
        raise ValueError("A selected transaction maps to multiple parcels")
    mapping = mapping.set_index("id_mutation")["id_parcelle"]
    train_parcels = train.id_mutation.map(mapping)
    validation_parcels = validation.id_mutation.map(mapping)
    if train_parcels.isna().any() or validation_parcels.isna().any():
        raise ValueError("Missing candidate parcel mapping")
    seen = validation_parcels.isin(set(train_parcels)).to_numpy()
    return {"parcel_seen_in_train": seen, "parcel_unseen_in_train": ~seen}


def verify_frozen_configuration(model, reference):
    """Reject changed feature lists, library versions, or estimator settings."""
    if reference["features"] != FEATURES or reference["sklearn_version"] != sklearn.__version__:
        raise ValueError("Features or library version changed since validation")
    if reference["parameters"] != model.named_steps["regression"].get_params():
        raise ValueError("Model settings changed since validation")


def main(holdout=False):
    root = Path(__file__).resolve().parents[1]
    base = root / "data/processed/dvf/2026-10-06"
    manifest = json.loads((base / "splits-v1/manifest.json").read_text())
    evaluation_name = "holdout" if holdout else "validation"
    model = build_model()
    reference = None
    if holdout:
        # Verify the previously evaluated configuration before reading holdout data.
        reference = json.loads((base / "regression-v1/validation_metrics.json").read_text())
        verify_frozen_configuration(model, reference)
    cohorts, hashes = {}, {}
    for name in ["train", evaluation_name]:
        path = base / f"splits-v1/{name}.csv"
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        if hashes[name] != manifest["partitions"][name]["sha256"]:
            raise ValueError(f"Frozen {name} cohort has changed")
        cohorts[name] = pd.read_csv(path, dtype={"code_commune": str, "id_mutation": str})
    if reference and hashes["train"] != reference["cohort_sha256"]["train"]:
        raise ValueError("Training data changed since validation")
    train, validation = cohorts["train"], cohorts[evaluation_name]
    if set(train.id_mutation) & set(validation.id_mutation):
        raise ValueError("Overlapping transaction IDs")
    if train.date_mutation.max() >= validation.date_mutation.min():
        raise ValueError("Training must precede validation")
    # Limit CPU parallelism for predictable local resource usage.
    with threadpool_limits(limits=2):
        model.fit(train[FEATURES], train[TARGET])
        predictions = model.predict(validation[FEATURES])
        training_predictions = model.predict(train[FEATURES])
    if reference and error_metrics(train[TARGET], training_predictions) != reference["train"]:
        raise ValueError("Refitted model does not reproduce previous training metrics")
    baseline = predict_baselines(fit_baselines(train), validation[["code_commune", "type_local"]])["commune_type_median"]
    masks = parcel_masks(root, train, validation, evaluation_year=2025 if holdout else 2024)
    for kind in ["Maison", "Appartement"]:
        masks[kind] = validation.type_local.eq(kind).to_numpy()
    for flag in [False, True]:
        masks[f"price_review_flag_{flag}"] = validation.price_review_flag.eq(flag).to_numpy()
    groups = {}
    for name, mask in masks.items():
        if mask.any():
            groups[name] = {
                "model": error_metrics(validation.loc[mask, TARGET], predictions[mask]),
                "baseline": error_metrics(validation.loc[mask, TARGET], baseline[mask]),
            }
    report = {
        "sklearn_version": sklearn.__version__, "cohort_sha256": hashes,
        "features": FEATURES, "parameters": model.named_steps["regression"].get_params(),
        "train": error_metrics(train[TARGET], training_predictions),
        evaluation_name: error_metrics(validation[TARGET], predictions),
        "baseline": error_metrics(validation[TARGET], baseline), "groups": groups,
        "prediction_min": float(predictions.min()), "prediction_max": float(predictions.max()),
        "nonpositive_predictions": int((predictions <= 0).sum()),
        "holdout_evaluated": holdout, "status": "experiment_not_deployed",
    }
    output = base / "regression-v1"
    output.mkdir(exist_ok=True)
    (output / f"{evaluation_name}_metrics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--holdout", action="store_true", help="Evaluate frozen settings on 2025")
    main(holdout=parser.parse_args().holdout)
