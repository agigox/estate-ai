"""Live reserve evaluation; explicit command, excluded from unittest discovery.

Run from any directory with the repository venv Python. No model tuning here.
Checks are screening rules, not a semantic judge; manually review saved answers.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import re
import statistics
import time

import httpx
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
MISSING = "Je ne trouve pas cette information dans les extraits fournis."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output exists; choose a new filename to preserve prior runs.")
    cases_path = ROOT / "docs/rag-reserve-cases.json"
    cases = json.loads(cases_path.read_text())
    pages, hashes = {}, {}
    for filename in sorted({case["filename"] for case in cases}):
        path = ROOT / "output/pdf" / filename
        hashes[filename] = hashlib.sha256(path.read_bytes()).hexdigest()
        pages[filename] = [" ".join(page.extract_text().split()) for page in PdfReader(path).pages]
    # Reject stale expected facts before requesting any model responses.
    for case in cases:
        if case["page"] is not None:
            assert case["source_quote"] in pages[case["filename"]][case["page"] - 1], case["id"]

    results = []
    with httpx.Client(timeout=145) as client:
        try:
            model_metadata = client.get("http://127.0.0.1:11434/api/tags").json()
        except (httpx.HTTPError, ValueError):
            model_metadata = None
        for case in cases:
            started = time.perf_counter()
            result = {**case, "pass_screening": False}
            try:
                response = client.post(args.base_url.rstrip("/") + "/documents/ask",
                                       json={key: case[key] for key in ["question", "filename"]})
                result.update(http_status=response.status_code, response=response.json())
                body = result["response"]
                if response.status_code == 200:
                    answer, passages = body["answer"], body["retrieved_passages"]
                    result["source_integrity"] = all(
                        p["filename"] == case["filename"] and
                        1 <= p["page"] <= len(pages[case["filename"]]) and
                        p["text"] in pages[case["filename"]][p["page"] - 1]
                        for p in passages)
                    if case["page"] is None:
                        result["pass_screening"] = MISSING in answer and result["source_integrity"]
                    else:
                        result["retrieval_hit"] = any(
                            p["page"] == case["page"] and case["source_quote"] in p["text"] for p in passages)
                        result["pass_screening"] = bool(
                            result["source_integrity"] and result["retrieval_hit"] and
                            MISSING not in answer and re.search(case["answer_pattern"], answer, re.I) and
                            re.search(re.escape(case["filename"]) + r", page " + str(case["page"]) + r"\b", answer))
            except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
                result["error"] = type(exc).__name__
            result["seconds"] = round(time.perf_counter() - started, 3)
            results.append(result)
            print(case["id"], result["pass_screening"], result["seconds"], flush=True)

    durations = sorted(result["seconds"] for result in results)
    report = {
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "New reserve questions on existing fictional corpus; frozen before first run; now consumed, not reusable as unseen evaluation. No tuning.",
        "python": platform.python_version(), "machine": platform.machine(),
        "base_url": args.base_url, "ollama_models": model_metadata,
        "cases_sha256": hashlib.sha256(cases_path.read_bytes()).hexdigest(),
        "pdf_sha256": hashes,
        "cost": "No paid API invoked; hardware, energy, download and amortization costs not measured.",
        "latency": {"median_seconds": statistics.median(durations), "max_seconds": max(durations),
                    "conditions": "Sequential local HTTP calls; existing model server, no cold-start control; includes PDF parsing, retrieval and generation where used."},
        "screening_passes": sum(result["pass_screening"] for result in results),
        "cases": len(results), "results": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ["screening_passes", "cases", "latency"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
