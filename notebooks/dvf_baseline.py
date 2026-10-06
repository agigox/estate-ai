"""First DVF baseline experiment: fit on 2022–2023, evaluate on 2024 only."""

# %% Imports and fixed experiment choices.
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

TARGET = "valeur_fonciere"
KEYS = ["code_commune", "type_local"]
# Require this many training sales before using a local median (not tuned on 2024).
MIN_LOCAL_SALES = 20


def fit_baselines(train):
    """Learn all reference prices exclusively from training sales."""
    prices = train[TARGET].to_numpy(dtype=float)
    if not len(prices) or not (np.isfinite(prices) & (prices > 0)).all():
        raise ValueError("Training prices must be finite, positive, and nonempty")
    grouped = train.groupby(KEYS)[TARGET].agg(["median", "count"])
    supported = grouped.loc[grouped["count"] >= MIN_LOCAL_SALES, "median"]
    return {
        "global": float(np.median(prices)),
        "type": train.groupby("type_local")[TARGET].median().to_dict(),
        "local": supported.to_dict(),
    }


def predict_baselines(model, features):
    """Predict without reading evaluation prices, dates, or review flags."""
    global_predictions = np.full(len(features), model["global"])
    type_predictions = features["type_local"].map(model["type"]).fillna(model["global"]).to_numpy()
    # Unknown or undersupported communes fall back to the property-type median.
    local_predictions = np.array([
        model["local"].get((commune, kind), fallback)
        for commune, kind, fallback in zip(features["code_commune"], features["type_local"], type_predictions)
    ])
    return {"global_median": global_predictions, "type_median": type_predictions,
            "commune_type_median": local_predictions}


def error_metrics(actual, predicted):
    """Measure mean and median absolute error in euros, with a tail diagnostic."""
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    if actual.shape != predicted.shape or not len(actual):
        raise ValueError("Evaluation requires matching nonempty arrays")
    if not (np.isfinite(actual).all() and np.isfinite(predicted).all()):
        raise ValueError("Evaluation values must be finite")
    errors = np.abs(actual - predicted)
    return {"n": len(errors), "mae_eur": float(errors.mean()),
            "median_absolute_error_eur": float(np.median(errors)),
            "p90_absolute_error_eur": float(np.quantile(errors, .9))}


def main():
    # Resolve the frozen cohorts from the project, regardless of terminal location.
    root = Path(__file__).resolve().parents[1]
    split_dir = root / "data/processed/dvf/2026-10-06/splits-v1"
    manifest = json.loads((split_dir / "manifest.json").read_text())
    cohorts = {}
    hashes = {}
    # Deliberately do not open holdout.csv during model comparison.
    for name in ["train", "validation"]:
        path = split_dir / f"{name}.csv"
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        if hashes[name] != manifest["partitions"][name]["sha256"]:
            raise ValueError(f"Frozen {name} cohort has changed")
        cohorts[name] = pd.read_csv(path, dtype={"code_commune": str, "id_mutation": str})
    train, validation = cohorts["train"], cohorts["validation"]
    if set(train["id_mutation"]) & set(validation["id_mutation"]):
        raise ValueError("Training and validation share transactions")
    if train["date_mutation"].max() >= validation["date_mutation"].min():
        raise ValueError("Training must precede validation")
    model = fit_baselines(train)
    predictions = predict_baselines(model, validation[KEYS])
    results = {}
    for name, values in predictions.items():
        groups = {}
        for kind in ["Maison", "Appartement"]:
            mask = validation["type_local"].eq(kind).to_numpy()
            if mask.any():
                groups[kind] = error_metrics(validation.loc[mask, TARGET], values[mask])
        for flag in [False, True]:
            mask = validation["price_review_flag"].eq(flag).to_numpy()
            if mask.any():
                groups[f"review_flag_{flag}"] = error_metrics(validation.loc[mask, TARGET], values[mask])
        results[name] = {"overall": error_metrics(validation[TARGET], values), "groups": groups}
    local_support = [(commune, kind) in model["local"]
                     for commune, kind in zip(validation["code_commune"], validation["type_local"])]
    report = {"train_rows": len(train), "validation_rows": len(validation),
              "cohort_sha256": hashes, "min_local_training_sales": MIN_LOCAL_SALES,
              "training_global_median_eur": model["global"], "training_type_medians_eur": model["type"],
              "local_fallback_rows": len(validation) - sum(local_support),
              "results": results, "holdout_evaluated": False}
    output = split_dir.parent / "baseline-v1"
    output.mkdir(exist_ok=True)
    (output / "validation_metrics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
