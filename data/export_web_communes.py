"""Export public commune names only, using the frozen model's supported codes."""

import gzip
import csv
import json
from pathlib import Path


def commune_catalog(support, rows):
    # Names are UI labels; the API still validates each individual prediction.
    codes = {key.split("|")[0] for key, value in support.items()
             if value["n"] >= 20 and value["both_dependency_states"]}
    names = {}
    for row in rows:
        code, name = row["code_commune"], row["nom_commune"].strip()
        if code not in codes or not name:
            continue
        if code in names and names[code] != name:
            raise ValueError(f"Conflicting commune names for {code}")
        names[code] = name
    if codes != set(names):
        raise ValueError("Missing commune names for the supported model")
    return [{"code": code, "name": name} for code, name in sorted(names.items(), key=lambda pair: pair[1])]


def main():
    root = Path(__file__).resolve().parents[1]
    metadata = json.loads((root / "models/dvf-demo-v1/metadata.json").read_text())
    # Only names/codes are exported, never addresses, transaction rows, or prices.
    with gzip.open(root / "data/raw/dvf/2026-10-06/2023/78.csv.gz", "rt", encoding="utf-8") as source:
        communes = commune_catalog(metadata["support"], csv.DictReader(source))
    output = root / "web/data/communes.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"data_version": metadata["data_version"], "communes": communes},
                                 ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(communes)} commune names to {output}")


if __name__ == "__main__":
    main()
