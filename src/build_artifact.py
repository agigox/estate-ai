"""Build the local demo artifact from the unchanged evaluated training cohort."""

import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from threadpoolctl import threadpool_limits

from notebooks.dvf_regression import FEATURES, TARGET, build_model, verify_frozen_configuration
from notebooks.dvf_baseline import error_metrics


def main():
    root = Path(__file__).resolve().parents[1]
    base = root / "data/processed/dvf/2026-10-06"
    reference = json.loads((base / "regression-v1/validation_metrics.json").read_text())
    source = base / "splits-v1/train.csv"
    training_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    if training_hash != reference["cohort_sha256"]["train"]:
        raise ValueError("Training snapshot changed")
    train = pd.read_csv(source, dtype={"code_commune": str})
    model = build_model()
    verify_frozen_configuration(model, reference)
    with threadpool_limits(limits=2):
        model.fit(train[FEATURES], train[TARGET])
        predictions = model.predict(train[FEATURES])
    if error_metrics(train[TARGET], predictions) != reference["train"]:
        raise ValueError("Training results do not match evaluated model")

    # Only training observations define the input-support guardrails.
    support = {}
    for (commune, kind), group in train.groupby(["code_commune", "type_local"]):
        if len(group) < 20:
            continue
        support[f"{commune}|{kind}"] = {
            "n": len(group), "area_min": float(group.surface_reelle_bati.min()),
            "area_max": float(group.surface_reelle_bati.max()),
            "rooms_min": int(group.nombre_pieces_principales.min()),
            "rooms_max": int(group.nombre_pieces_principales.max()),
            "both_dependency_states": group.has_dependency.nunique() == 2,
        }
    output = root / "models/dvf-demo-v1"
    # Do not replace an existing serving artifact silently.
    output.mkdir(parents=True, exist_ok=False)
    model_path = output / "pipeline.joblib"
    joblib.dump(model, model_path)
    reloaded = joblib.load(model_path)
    with threadpool_limits(limits=2):
        np.testing.assert_allclose(reloaded.predict(train[FEATURES]), predictions, rtol=0, atol=0)
    metadata = {
        "model_version": "dvf-demo-v1", "data_version": "dvf-2026-10-06-train-2022-2023",
        "sklearn_version": sklearn.__version__, "features": FEATURES,
        "training_sha256": training_hash,
        "model_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest(),
        "support": support,
    }
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Verified artifact: {output}; supported pairs: {len(support)}")


if __name__ == "__main__":
    main()
