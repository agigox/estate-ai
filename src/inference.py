"""Local, bounded scenario inference; never load client-supplied artifacts."""

import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from threadpoolctl import threadpool_limits

PROPERTY_TYPES = {"apartment": "Appartement", "house": "Maison"}
FEATURES = ["surface_reelle_bati", "nombre_pieces_principales", "code_commune",
            "type_local", "has_dependency"]
NOTICE = ("Simulation expérimentale fondée sur des ventes passées. Ce résultat n’est pas "
          "une expertise immobilière et ne garantit pas le prix de vente actuel.")
SCENARIO_NOTICE = ("Les scénarios décrivent la présence ou l’absence d’un enregistrement "
                   "de dépendance dans DVF, pas sa présence physique. Ils ne constituent "
                   "ni un intervalle de confiance ni la valeur ajoutée d’un garage ou d’une cave.")


def load_bundle(directory: Path):
    # This directory must be generated locally, never uploaded or downloaded untrusted.
    metadata = json.loads((directory / "metadata.json").read_text())
    path = directory / "pipeline.joblib"
    if hashlib.sha256(path.read_bytes()).hexdigest() != metadata["model_sha256"]:
        raise ValueError("Model checksum mismatch")
    if metadata["sklearn_version"] != sklearn.__version__ or metadata["features"] != FEATURES:
        raise ValueError("Incompatible model metadata")
    return joblib.load(path), metadata


def simulate(model, metadata, request):
    kind = PROPERTY_TYPES[request.property_type]
    support = metadata["support"].get(f"{request.commune_code}|{kind}")
    if not support or support["n"] < 20:
        raise ValueError("unsupported_commune_type")
    if not support["both_dependency_states"]:
        raise ValueError("unsupported_dependency_scenarios")
    if not support["area_min"] <= request.built_area_m2 <= support["area_max"]:
        raise ValueError("area_outside_training_support")
    if not support["rooms_min"] <= request.main_rooms <= support["rooms_max"]:
        raise ValueError("rooms_outside_training_support")
    rows = pd.DataFrame({
        "surface_reelle_bati": [request.built_area_m2] * 2,
        "nombre_pieces_principales": [request.main_rooms] * 2,
        "code_commune": [request.commune_code] * 2,
        "type_local": [kind] * 2, "has_dependency": [False, True],
    })[FEATURES]
    with threadpool_limits(limits=2):
        predictions = model.predict(rows)
    if len(predictions) != 2 or not (np.isfinite(predictions) & (predictions > 0)).all():
        raise RuntimeError("Invalid model result")
    return {
        "status": "experimental", "currency": "EUR",
        "model_version": metadata["model_version"], "data_version": metadata["data_version"],
        "scenarios": [
            {"dependency_recorded": False, "label": "Sans dépendance enregistrée dans DVF",
             "estimated_transaction_price_eur": round(float(predictions[0]), 2)},
            {"dependency_recorded": True, "label": "Avec dépendance enregistrée dans DVF",
             "estimated_transaction_price_eur": round(float(predictions[1]), 2)},
        ],
        "notices": [NOTICE, SCENARIO_NOTICE],
    }
