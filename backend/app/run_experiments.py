import json
from datetime import datetime, timezone
from pathlib import Path

from app.llm_integration import MODEL_NAME, generate_rca
from app.retriever import retrieve_root_causes
from app.recovery_engine import retrieve_recovery_actions
from app.semantic_rca_generator import (
    retrieve_semantic_root_causes,
    retrieve_semantic_recovery_actions,
)
from app.structured_verification import generate_verified_rca


BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent
RESULTS_DIR = PROJECT_DIR / "research" / "results"

INPUT_FILE = RESULTS_DIR / "structured_retrieval_results.json"
OUTPUT_FILE = RESULTS_DIR / "four_way_rca_comparison.json"


def load_cases():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        source = json.load(file)

    cases = source["test_cases"]

    if len(cases) != 6:
        raise ValueError("Expected exactly six shared test cases.")

    return cases


def run_case(case):

    incident = case["incident"]
    classification = case["classification"]

    # Structured retrieval
    structured_roots = retrieve_root_causes(classification)
    structured_actions = retrieve_recovery_actions(classification)

    # Semantic retrieval
    semantic_roots = retrieve_semantic_root_causes(
        incident, classification, top_k=3
    )

    semantic_actions = retrieve_semantic_recovery_actions(
        incident, classification, top_k=3
    )

    # Generate both unverified baseline reports
    structured_rca = generate_rca(
        incident, classification,
        structured_roots, structured_actions
    )

    semantic_rca = generate_rca(
        incident, classification,
        semantic_roots, semantic_actions
    )

    # Verify the exact same baseline reports
    verified_structured = generate_verified_rca(
        incident, classification,
        structured_roots, structured_actions,
        structured_rca
    )

    verified_semantic = generate_verified_rca(
        incident, classification,
        semantic_roots, semantic_actions,
        semantic_rca
    )

    return {
        "case_id": case["case_id"],
        "name": case["name"],
        "incident": incident,
        "classification": classification,

        "structured_rca": {
            "retrieved_root_causes": structured_roots,
            "retrieved_recovery_actions": structured_actions,
            "generated_rca": structured_rca
        },

        "semantic_rca": {
            "retrieved_root_causes": semantic_roots,
            "retrieved_recovery_actions": semantic_actions,
            "generated_rca": semantic_rca
        },

        "verified_structured_rca": {
            "retrieved_root_causes": structured_roots,
            "retrieved_recovery_actions": structured_actions,
            **verified_structured
        },

        "verified_semantic_rca": {
            "retrieved_root_causes": semantic_roots,
            "retrieved_recovery_actions": semantic_actions,
            **verified_semantic
        }
    }


def main():

    results = []

    for index, case in enumerate(load_cases(), start=1):

        print(
            f"[{index}/6] Running {case['name']}...",
            flush=True
        )

        result = run_case(case)
        results.append(result)

        # Save progress after every completed case
        payload = {
            "experiment": "Four-Configuration RCA Comparison",
            "generated_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),

            "model": MODEL_NAME,

            "design": {
                "test_cases": 6,
                "retrieval_methods": [
                    "structured",
                    "semantic"
                ],
                "verification_conditions": [
                    "without verification",
                    "V2 verification and revision"
                ],
                "control": (
                    "Each verified configuration uses the "
                    "exact same initial RCA as its baseline."
                )
            },

            "test_cases": results
        }

        with OUTPUT_FILE.open("w", encoding="utf-8") as file:
            json.dump(
                payload,
                file,
                indent=2,
                ensure_ascii=False
            )

        print(f"Saved {case['name']}.")

    print("\nAll six cases completed.")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
