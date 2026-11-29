import json
import math
import os
from datetime import datetime
from pathlib import Path
from textwrap import dedent

from app.parser import parse_uipath_log
from app.classifier import classify_incident
from app.retriever import retrieve_root_causes
from app.recovery_engine import retrieve_recovery_actions
from app.semantic_rca_generator import (
    retrieve_semantic_root_causes,
    retrieve_semantic_recovery_actions,
)
from app.llm_integration import generate_rca, MODEL_NAME
from app.structured_verification import generate_verified_rca


# ---------------------------------------------------------
# Test cases
# ---------------------------------------------------------

TEST_CASES = [
    {
        "case_id": "001",
        "name": "Missing File",
        "input_type": "known_incident",
        "log": dedent("""
            State
            Faulted

            Process: Invoice_Processing
            Package: UiPath.Excel.Activities
            Package version: 2.24.2

            Workflow: Invoice_Processing.xaml
            Activity: Read Invoice Workbook

            Raw message: Workbook does not exist
            Exception: System.IO.FileNotFoundException

            Start Time: 09/05/2026, 10:15:22 AM
            End Time: 09/05/2026, 10:15:24 AM

            Robot: TestRobot
            Hostname: TEST-MACHINE
            Account: test_account

            Input Values: Invoice_2026_09.xlsx
            Output Values: None
            Has Recording: False
        """).strip(),
    },
    {
        "case_id": "002",
        "name": "UI Selector",
        "input_type": "known_incident",
        "log": dedent("""
            State
            Faulted

            Process: Loan_Disbursal
            Package: UiPath.UIAutomation.Activities
            Package version: 23.10.6

            Workflow: Loan_Disbursal.xaml
            Activity: Click Submit

            Raw message: NodeNotFoundException
            Exception: UiPath.Core.SelectorNotFoundException

            Start Time: 09/05/2026, 11:20:10 AM
            End Time: 09/05/2026, 11:20:12 AM

            Robot: TestRobot
            Hostname: TEST-MACHINE
            Account: test_account

            Input Values: Submit Button
            Output Values: None
            Has Recording: False
        """).strip(),
    },
    {
        "case_id": "003",
        "name": "Network Path",
        "input_type": "known_incident",
        "log": dedent(r"""
            State
            Faulted

            Process: Customer_Onboarding
            Package: UiPath.System.Activities
            Package version: 24.10.3

            Workflow: Customer_Onboarding.xaml
            Activity: Read Customer Document

            Raw message: Network path not found
            Exception: System.IO.IOException

            Start Time: 09/05/2026, 12:05:14 PM
            End Time: 09/05/2026, 12:05:17 PM

            Robot: TestRobot
            Hostname: TEST-MACHINE
            Account: test_account

            Input Values: \\TEST-SERVER\CustomerDocs\customer_001.pdf
            Output Values: None
            Has Recording: False
        """).strip(),
    },
    {
        "case_id": "004",
        "name": "Terminal Session",
        "input_type": "known_incident",
        "log": dedent("""
            State
            Faulted

            Process: Customer_Onboarding
            Package: UiPath.Terminal.Activities
            Package version: 2.4.0

            Workflow: Customer_Onboarding.xaml
            Activity: Read Customer Account

            Raw message: Terminal session not found
            Exception: UiPath.Terminal.SessionNotFoundException

            Start Time: 09/05/2026, 01:10:05 PM
            End Time: 09/05/2026, 01:10:07 PM

            Robot: TestRobot
            Hostname: TEST-MACHINE
            Account: test_account

            Input Values: Customer Account Screen
            Output Values: None
            Has Recording: False
        """).strip(),
    },
    {
        "case_id": "005",
        "name": "Timeout Session",
        "input_type": "known_incident",
        "log": dedent("""
            State
            Faulted

            Process: Payment_Processing
            Package: UiPath.System.Activities
            Package version: 24.10.3

            Workflow: Payment_Processing.xaml
            Activity: Submit Payment

            Raw message: Operation timed out
            Exception: System.TimeoutException

            Start Time: 09/05/2026, 02:30:00 PM
            End Time: 09/05/2026, 02:35:00 PM

            Robot: TestRobot
            Hostname: TEST-MACHINE
            Account: test_account

            Input Values: Payment Transaction
            Output Values: None
            Has Recording: False
        """).strip(),
    },
    {
        "case_id": "006",
        "name": "Unknown Incident",
        "input_type": "unknown_incident",
        "log": dedent("""
            State
            Faulted

            Process: Customer_Onboarding
            Package: UiPath.System.Activities
            Package version: 24.10.3

            Workflow: Customer_Onboarding.xaml
            Activity: Process Customer Record

            Raw message: The operation is not valid for the current state.
            Exception: System.InvalidOperationException

            Start Time: 09/05/2026, 03:15:20 PM
            End Time: 09/05/2026, 03:15:22 PM

            Robot: TestRobot
            Hostname: TEST-MACHINE
            Account: test_account

            Input Values: Customer Record
            Output Values: None
            Has Recording: False
        """).strip(),
    },
]


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def make_json_safe(value):
    """Convert values such as NumPy scalars into JSON-safe values."""

    if isinstance(value, dict):
        return {
            str(key): make_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]

    if hasattr(value, "item"):
        value = value.item()

    if isinstance(value, float) and math.isnan(value):
        return None

    return value


def save_results_atomically(output_files):
    """
    Prepare all four JSON files before replacing any existing result file.
    If preparation fails, the existing files remain untouched.
    """

    temporary_files = []

    try:
        for file_path, data in output_files.items():
            file_path.parent.mkdir(parents=True, exist_ok=True)

            temporary_path = file_path.with_suffix(
                file_path.suffix + ".tmp"
            )

            temporary_path.write_text(
                json.dumps(
                    make_json_safe(data),
                    indent=2,
                    ensure_ascii=False,
                    default=str,
                ),
                encoding="utf-8",
            )

            temporary_files.append((temporary_path, file_path))

        for temporary_path, file_path in temporary_files:
            temporary_path.replace(file_path)

    finally:
        for temporary_path, _ in temporary_files:
            if temporary_path.exists():
                temporary_path.unlink()


def run_experiments():

    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError(
            "GROQ_API_KEY is missing. Set it in PowerShell before running."
        )

    from app.llm_integration import get_client
    get_client()

    project_root = Path(__file__).resolve().parent.parent
    results_dir = project_root / "research" / "results"

    structured_results = []
    semantic_results = []
    structured_verified_results = []
    semantic_verified_results = []

    print("\nStarting four-way RCA experiment.")
    print(f"Test cases: {len(TEST_CASES)}")
    print(f"LLM model: {MODEL_NAME}")
    print("Each case requires six LLM calls.\n")

    for index, test_case in enumerate(TEST_CASES, start=1):

        name = test_case["name"]

        print("\n" + "=" * 65)
        print(f"CASE {index}/{len(TEST_CASES)}: {name}")
        print("=" * 65)

        incident = parse_uipath_log(test_case["log"])
        classification = classify_incident(incident)

        print("Parsed incident and completed classification.")

        structured_root_causes = retrieve_root_causes(
            classification
        )

        structured_recovery_actions = retrieve_recovery_actions(
            classification
        )

        print("Completed structured retrieval.")

        semantic_root_causes = retrieve_semantic_root_causes(
            incident,
            classification,
            top_k=3,
        )

        semantic_recovery_actions = retrieve_semantic_recovery_actions(
            incident,
            classification,
            top_k=3,
        )

        print("Completed semantic retrieval.")

        structured_rca = generate_rca(
            incident,
            classification,
            structured_root_causes,
            structured_recovery_actions,
        )

        print("Generated structured baseline RCA.")

        semantic_rca = generate_rca(
            incident,
            classification,
            semantic_root_causes,
            semantic_recovery_actions,
        )

        print("Generated semantic baseline RCA.")

        structured_verified = generate_verified_rca(
            incident,
            classification,
            structured_root_causes,
            structured_recovery_actions,
            structured_rca,
        )

        print("Completed structured verification and revision.")

        semantic_verified = generate_verified_rca(
            incident,
            classification,
            semantic_root_causes,
            semantic_recovery_actions,
            semantic_rca,
        )

        print("Completed semantic verification and revision.")


        structured_results.append({
            "case_id": f"BASE-{index:03d}",
            "name": name,
            "input_type": test_case["input_type"],
            "original_log": test_case["log"],
            "incident": incident,
            "classification": classification,
            "root_causes": structured_root_causes,
            "recovery_actions": structured_recovery_actions,
            "generated_rca": structured_rca,
        })

        semantic_results.append({
            "id": f"SEM-{index:03d}",
            "name": name,
            "test_type": test_case["input_type"],
            "original_log": test_case["log"],
            "incident": incident,
            "classification": classification,
            "semantic_root_causes": semantic_root_causes,
            "semantic_recovery_actions": semantic_recovery_actions,
            "generated_rca": semantic_rca,
        })

        structured_verified_results.append({
            "case_id": f"VER-STR-{index:03d}",
            "test_case": name,
            "original_log": test_case["log"],
            "incident": incident,
            "classification": classification,
            "retrieved_root_causes": structured_root_causes,
            "retrieved_recovery_actions": structured_recovery_actions,
            "initial_rca": structured_verified["initial_rca"],
            "verification_result": structured_verified[
                "verification_result"
            ],
            "revised_rca": structured_verified["revised_rca"],
        })

        semantic_verified_results.append({
            "case_id": f"VER-SEM-{index:03d}",
            "test_case": name,
            "original_log": test_case["log"],
            "incident": incident,
            "classification": classification,
            "semantic_root_causes": semantic_root_causes,
            "semantic_recovery_actions": semantic_recovery_actions,
            "initial_rca": semantic_verified["initial_rca"],
            "verification_result": semantic_verified[
                "verification_result"
            ],
            "revised_rca": semantic_verified["revised_rca"],
        })

        print(f"Finished all four configurations for {name}.")

    experiment_date = datetime.now().date().isoformat()

    output_files = {
        results_dir / "structured_retrieval_results.json": {
            "experiment": "Structured RCA Baseline Evaluation",
            "experiment_date": experiment_date,
            "system_configuration": {
                "classification": "Structured incident classification",
                "root_cause_retrieval": "Structured retrieval",
                "recovery_retrieval": "Structured retrieval",
                "llm": MODEL_NAME,
                "embedding_model": None,
            },
            "test_cases": structured_results,
        },

        results_dir / "semantic_retrieval_results.json": {
            "experiment": {
                "name": "Semantic RCA Baseline Evaluation",
                "method": "Embedding-based semantic retrieval using Sentence Transformers",
                "embedding_model": "all-MiniLM-L6-v2",
                "retrieval_method": "Cosine similarity",
                "top_k": 3,
                "llm_used": MODEL_NAME,
            },
            "experiment_date": experiment_date,
            "test_cases": semantic_results,
        },

        results_dir / "structured_verification_results.json": {
            "experiment": "Verified Structured RCA",
            "experiment_date": experiment_date,
            "method": {
                "retrieval": "Structured",
                "generation": "Baseline LLM RCA generation",
                "verification": "V2 iterative verification and revision",
                "llm": MODEL_NAME,
                "test_cases": len(TEST_CASES),
            },
            "results": structured_verified_results,
        },

        results_dir / "semantic_verification.json": {
            "experiment": "Verified Semantic RCA",
            "experiment_date": experiment_date,
            "method": {
                "retrieval": "Semantic",
                "generation": "Baseline LLM RCA generation",
                "verification": "V2 iterative verification and revision",
                "llm": MODEL_NAME,
                "retrieval_top_k": 3,
                "test_cases": len(TEST_CASES),
            },
            "results": semantic_verified_results,
        },
    }

    # Only overwrite the existing files after every case succeeds.
    print("\nAll six cases completed.")
    print("Writing the four result files...")

    save_results_atomically(output_files)

    print("\n" + "=" * 65)
    print("EXPERIMENT COMPLETED SUCCESSFULLY")
    print("=" * 65)

    for file_path in output_files:
        print(f"Updated: {file_path}")

    print("\nTotal test cases:", len(TEST_CASES))
    print("Total experiment configurations: 4")
    print("Total baseline/verifier/revision LLM calls: 36")


if __name__ == "__main__":
    run_experiments()
